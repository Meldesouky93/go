from fastapi import APIRouter, Depends, HTTPException, Header, status
from sqlalchemy.orm import Session
from typing import List
from uuid import UUID
from app.core.database import get_db
from app.models.eecs import Certificate, CertificateTransfer, AuditLog, AccountHolder, TransferMessage, User
from app.schemas.eecs import TransferCreate, TransferResponse
from app.core.xml_validator import RegistryXMLValidator
import logging
import hashlib
import json
import uuid

logger = logging.getLogger(__name__)
router = APIRouter()

@router.get("")
async def list_transfers(
    skip: int = 0,
    limit: int = 100,
    x_user_role: str = Header(None),
    x_user_email: str = Header(None),
    db: Session = Depends(get_db)
):
    """List certificate transfers, with joined account names for UI readability"""
    query = db.query(
        CertificateTransfer,
        AccountHolder.account_name.label("to_holder_name")
    ).outerjoin(
        AccountHolder, CertificateTransfer.to_holder_id == AccountHolder.id
    )
    
    if x_user_role and x_user_role != "ADMIN" and x_user_email:
        user = db.query(User).filter(User.email == x_user_email).first()
        if user and user.account_holder_id:
            query = query.filter(
                (CertificateTransfer.from_holder_id == user.account_holder_id) |
                (CertificateTransfer.to_holder_id == user.account_holder_id)
            )
        else:
            return []

    results = query.offset(skip).limit(limit).all()
    
    # Safely serialize each transfer, handling binary/UUID/datetime fields
    flat_transfers = []
    for t, name in results:
        d = {}
        for c in t.__table__.columns:
            val = getattr(t, c.name)
            if isinstance(val, bytes):
                # SHA-256 hash — skip binary in API response
                val = val.hex()
            elif hasattr(val, '__str__') and type(val).__name__ in ('UUID', 'Decimal'):
                val = str(val)
            elif hasattr(val, 'isoformat'):
                val = val.isoformat()
            d[c.name] = val
        d["to_holder_name"] = name or "External Participant"
        flat_transfers.append(d)
        
    return flat_transfers

@router.post("", response_model=TransferResponse)
async def execute_transfer(
    transfer_data: TransferCreate,
    db: Session = Depends(get_db)
):
    """Executes a certificate transfer with EECS splitting logic & XML Hub Validation"""
    # 1. Fetch participants
    from_acc = db.query(AccountHolder).filter(AccountHolder.id == transfer_data.from_holder_id).first()
    to_acc = db.query(AccountHolder).filter(AccountHolder.id == transfer_data.to_holder_id).first()
    
    if not from_acc or not to_acc:
        raise HTTPException(status_code=404, detail="One or more account holders not found")

    # 2. Fetch source certificate
    cert = db.query(Certificate).filter(Certificate.certificate_id == transfer_data.certificate_id).first()
    if not cert:
        raise HTTPException(status_code=404, detail="Source certificate not found")
    
    if cert.status != "ISSUED" and cert.status != "ACTIVE":
        raise HTTPException(status_code=400, detail=f"Certificate status is {cert.status}. Only ISSUED/ACTIVE certificates can be transferred.")

    total_available = float(cert.end_serial - cert.start_serial + 1)
    requested = float(transfer_data.amount_mwh)

    if requested > total_available:
        raise HTTPException(status_code=400, detail=f"Insufficient volume. Available: {total_available} MWh")

    try:
        # EECS LOGIC: SPLITTING ENGINE
        # EECS LOGIC: TRANSFER & ARCHIVE
        if requested < total_available:
            # PARTIAL TRANSFER (SPLIT)
            remainder_amount = total_available - requested
            new_end_serial = cert.start_serial + int(requested) - 1
            orig_old_end = cert.end_serial
            
            # 1. Archive the transferred portion for the SENDER
            transferred_archive = Certificate(
                gs1_id=f"{cert.gs1_id}-XFR",
                issuer_code=cert.issuer_code,
                sequence_number=cert.sequence_number,
                start_serial=cert.start_serial,
                end_serial=new_end_serial,
                face_value=1.000,
                energy_source_code=cert.energy_source_code,
                technology_code=cert.technology_code,
                production_device_id=cert.production_device_id,
                device_name=cert.device_name,
                capacity_mw=cert.capacity_mw,
                output_mwh=requested,
                production_start=cert.production_start,
                production_end=cert.production_end,
                issue_date=cert.issue_date,
                expiry_date=cert.expiry_date,
                account_holder_id=from_acc.id,
                country_of_origin=cert.country_of_origin,
                status="TRANSFERRED",
                data_hash=cert.data_hash,
                created_by="system_transfer_engine"
            )
            db.add(transferred_archive)

            # 2. Update existing cert into the RETAINED portion for the SENDER
            cert.start_serial = new_end_serial + 1
            cert.end_serial = orig_old_end
            cert.output_mwh = remainder_amount
            # remains ISSUED for the sender
            
            # 3. Create fresh ISSUED cert for the RECIPIENT
            recipient_cert = Certificate(
                gs1_id=cert.gs1_id,
                issuer_code=cert.issuer_code,
                sequence_number=cert.sequence_number,
                start_serial=transferred_archive.start_serial,
                end_serial=transferred_archive.end_serial,
                face_value=1.000,
                energy_source_code=cert.energy_source_code,
                technology_code=cert.technology_code,
                production_device_id=cert.production_device_id,
                device_name=cert.device_name,
                capacity_mw=cert.capacity_mw,
                output_mwh=requested,
                production_start=cert.production_start,
                production_end=cert.production_end,
                issue_date=cert.issue_date,
                expiry_date=cert.expiry_date,
                account_holder_id=to_acc.id,
                country_of_origin=cert.country_of_origin,
                status="ISSUED",
                data_hash=cert.data_hash,
                created_by="system_transfer_engine"
            )
            db.add(recipient_cert)
            audit_msg = f"SPLIT: {requested} MWh transferred to {to_acc.account_name}, {remainder_amount} MWh retained."
        else:
            # FULL TRANSFER
            # 1. Archive the sender's copy
            cert.status = "TRANSFERRED"
            
            # 2. Create fresh ISSUED cert for the RECIPIENT
            recipient_cert = Certificate(
                gs1_id=cert.gs1_id,
                issuer_code=cert.issuer_code,
                sequence_number=cert.sequence_number,
                start_serial=cert.start_serial,
                end_serial=cert.end_serial,
                face_value=1.000,
                energy_source_code=cert.energy_source_code,
                technology_code=cert.technology_code,
                production_device_id=cert.production_device_id,
                device_name=cert.device_name,
                capacity_mw=cert.capacity_mw,
                output_mwh=cert.output_mwh,
                production_start=cert.production_start,
                production_end=cert.production_end,
                issue_date=cert.issue_date,
                expiry_date=cert.expiry_date,
                account_holder_id=to_acc.id,
                country_of_origin=cert.country_of_origin,
                status="ISSUED",
                data_hash=cert.data_hash,
                created_by="system_transfer_engine"
            )
            db.add(recipient_cert)
            audit_msg = f"FULL TRANSFER: {requested} MWh transferred to {to_acc.account_name}."

        db.flush()

        # Create transfer record
        transfer_dict = transfer_data.dict()
        transfer_json = json.dumps(transfer_dict, sort_keys=True, default=str)
        message_hash = hashlib.sha256(transfer_json.encode()).digest()
        
        transfer = CertificateTransfer(
            **transfer_dict,
            message_hash=message_hash,
            transfer_status="COMPLETED"
        )
        db.add(transfer)
        db.flush()

        # TECHNICAL BENCHMARK 3: GENERATE & VALIDATE REAL EECS XML
        hub_xml = RegistryXMLValidator.generate_transfer_xml(transfer, cert, from_acc, to_acc)
        is_valid, validation_msg = RegistryXMLValidator.validate_hub_message(hub_xml)
        
        if not is_valid:
            logger.error(f"HUB COMPLIANCE FAILURE: {validation_msg}")
            raise Exception(f"EECS Hub Protocol Violation: {validation_msg}")

        # Store the qualified message for Hub Transmission
        msg = TransferMessage(
            message_type="REQUEST",
            direction="OUTBOUND",
            sender_registry=transfer.from_registry,
            recipient_registry=transfer.to_registry or "GR",
            xml_content=hub_xml,
            status="COMPLETED",
            hub_status="QUALIFIED",
            metadata={"validation": validation_msg}
        )
        db.add(msg)

        # Log to Immutable Audit Trail
        audit = AuditLog(
            entity_type="CERTIFICATE",
            entity_id=cert.certificate_id,
            action="TRANSFER_SPLIT",
            actor_id="system_engine",
            actor_role="REGISTRY",
            status="SUCCESS",
            change_reason=f"{audit_msg} | XML VALIDATED: SUCCESS",
            new_values={
                "to_holder": str(transfer_data.to_holder_id), 
                "amount": requested,
                "hub_message_id": str(msg.message_id)
            }
        )
        db.add(audit)

        db.commit()
        db.refresh(transfer)
        return transfer

    except Exception as e:
        db.rollback()
        logger.error(f"EECS Hub Transaction Failure: {str(e)}")
        raise HTTPException(status_code=500, detail=f"EECS Protocol Error: {str(e)}")
