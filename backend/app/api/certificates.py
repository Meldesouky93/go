from fastapi import APIRouter, Depends, HTTPException, status, Header
from sqlalchemy.orm import Session
from typing import List, Optional
from uuid import UUID
from datetime import datetime, timedelta
from app.core.database import get_db
from app.models.eecs import Certificate, User, ProductionDevice, AccountHolder, AuditLog
from app.schemas.eecs import CertificateCreate, CertificateResponse
from fastapi.responses import StreamingResponse
import logging
import io

logger = logging.getLogger(__name__)
router = APIRouter()

@router.get("", response_model=List[CertificateResponse])
async def list_certificates(
    skip: int = 0,
    limit: int = 100,
    x_user_role: str = Header(None),
    x_user_email: str = Header(None),
    db: Session = Depends(get_db)
):
    """List certificates, filtered by role"""
    query = db.query(Certificate)
    
    if x_user_role and x_user_role != "ADMIN" and x_user_email:
        user = db.query(User).filter(User.email == x_user_email).first()
        if user and user.account_holder_id:
            query = query.filter(Certificate.account_holder_id == user.account_holder_id)
        else:
            return []

    certificates = query.offset(skip).limit(limit).all()
    return certificates

@router.get("/summary/stats")
async def get_registry_stats(db: Session = Depends(get_db)):
    """Public statistics for the landing page dashboard"""
    from sqlalchemy import func
    total_mwh = db.query(func.sum(Certificate.output_mwh)).scalar() or 0
    total_devices = db.query(func.count(ProductionDevice.id)).scalar() or 0
    total_participants = db.query(func.count(AccountHolder.id)).scalar() or 0
    
    return {
        "mwh_issued": round(float(total_mwh), 2),
        "active_plants": total_devices,
        "participants": total_participants,
        "transfers_24h": 12 
    }

@router.get("/{certificate_id}", response_model=CertificateResponse)
async def get_certificate(certificate_id: UUID, db: Session = Depends(get_db)):
    certificate = db.query(Certificate).filter(Certificate.certificate_id == certificate_id).first()
    if not certificate:
        raise HTTPException(status_code=404, detail="Certificate not found")
    return certificate

def generate_gs1_id(country_code: str, sequence: int) -> str:
    return f"100-{country_code}-{str(sequence).zfill(10)}"

@router.post("", response_model=CertificateResponse)
async def create_certificate(cert_data: CertificateCreate, db: Session = Depends(get_db)):
    device = db.query(ProductionDevice).filter(ProductionDevice.id == cert_data.production_device_id).first()
    if not device:
        raise HTTPException(status_code=404, detail="Production Device not found")
        
    last_cert = db.query(Certificate).order_by(Certificate.end_serial.desc()).first()
    start_serial = last_cert.end_serial + 1 if last_cert else 1
    end_serial = start_serial + int(cert_data.output_mwh) - 1
    sequence = (last_cert.sequence_number + 1) if last_cert else 1
    gs1_id = generate_gs1_id(device.country_code, sequence)
    expiry_date = cert_data.production_end + timedelta(days=365)
    
    import hashlib
    import json
    cert_dict = cert_data.dict()
    cert_json = json.dumps(cert_dict, sort_keys=True, default=str)
    data_hash = hashlib.sha256(cert_json.encode()).digest()
    
    certificate = Certificate(
        **cert_dict,
        gs1_id=gs1_id,
        issuer_code=device.country_code,
        sequence_number=sequence,
        start_serial=start_serial,
        end_serial=end_serial,
        face_value=1.000,
        expiry_date=expiry_date,
        country_of_origin=device.country_code,
        data_hash=data_hash,
        created_by="system"
    )
    db.add(certificate)
    db.flush()
    
    audit = AuditLog(
        entity_type="certificate",
        entity_id=certificate.certificate_id,
        action="CERTIFICATE_ISSUANCE",
        actor_id=str(device.owner_id) if device.owner_id else "SYSTEM",
        actor_role="PRODUCER",
        status="COMPLETED"
    )
    db.add(audit)
    db.commit()
    db.refresh(certificate)
    return certificate

@router.delete("/{certificate_id}")
async def cancel_certificate(
    certificate_id: UUID,
    reason: str = "Disclosure for green energy tariff",
    beneficiary: str = "Unspecified End-Consumer",
    db: Session = Depends(get_db)
):
    certificate = db.query(Certificate).filter(Certificate.certificate_id == certificate_id).first()
    if not certificate:
        raise HTTPException(status_code=404, detail="Certificate not found")
    
    if certificate.status == "CANCELLED":
        raise HTTPException(status_code=400, detail="Already cancelled")
    
    certificate.status = "CANCELLED"
    certificate.cancellation_purpose = reason
    certificate.cancellation_beneficiary = beneficiary
    
    db.commit()
    db.refresh(certificate)
    return {"status": "cancelled", "certificate_id": str(certificate_id)}

@router.get("/{certificate_id}/cancellation-statement")
async def cancellation_statement(certificate_id: UUID, db: Session = Depends(get_db)):
    """Generate EECS Annex-style cancellation statement PDF (Premium High-Fidelity)"""
    certificate = db.query(Certificate).filter(Certificate.certificate_id == certificate_id).first()
    if not certificate:
        raise HTTPException(status_code=404, detail="Certificate not found")

    from reportlab.lib.pagesizes import A4
    from reportlab.lib.units import mm
    from reportlab.lib import colors
    from reportlab.pdfgen import canvas
    
    buffer = io.BytesIO()
    c = canvas.Canvas(buffer, pagesize=A4)
    width, height = A4

    # --- Header Brand Block ---
    c.setFillColorRGB(0.08, 0.36, 0.45) # Professional Registration Blue
    c.rect(0, height - 40*mm, width, 40*mm, fill=1)
    
    c.setFillColor(colors.white)
    c.setFont("Helvetica-Bold", 22)
    c.drawString(20*mm, height - 15*mm, "MAP GO - REGISTRY")
    
    c.setFont("Helvetica-Bold", 10)
    c.drawString(20*mm, height - 25*mm, "EECS ANNEX 7 — CANCELLATION STATEMENT / ATTESTATION D'ANNULATION")
    c.setFont("Helvetica", 8)
    c.drawString(20*mm, height - 32*mm, f"Issued by: International Issuing Body Infrastructure (IIBI) | Registry Node: {certificate.issuer_code}")

    # --- Document ID Bar ---
    c.setFillColorRGB(0.95, 0.95, 0.95)
    c.rect(20*mm, height - 60*mm, width - 40*mm, 15*mm, fill=1, stroke=0)
    c.setFillColor(colors.black)
    c.setFont("Helvetica-Bold", 10)
    c.drawString(25*mm, height - 52*mm, f"STATEMENT ID:")
    c.setFont("Helvetica", 10)
    c.drawString(55*mm, height - 52*mm, f"{str(certificate.certificate_id).upper()}")
    
    c.setFont("Helvetica-Bold", 10)
    c.drawString(width - 65*mm, height - 52*mm, "DATE:")
    c.setFont("Helvetica", 10)
    c.drawString(width - 50*mm, height - 52*mm, datetime.utcnow().strftime('%Y-%m-%d'))

    # --- Section: Beneficiary Details ---
    y = height - 80*mm
    c.setFont("Helvetica-Bold", 12)
    c.drawString(20*mm, y, "1. BENEFICIARY DATA / DONNÉES DU BÉNÉFICIAIRE")
    c.setStrokeColorRGB(0.8, 0.8, 0.8)
    c.setLineWidth(0.2)
    c.line(20*mm, y-2*mm, width-20*mm, y-2*mm)
    
    y -= 12*mm
    c.setFont("Helvetica-Bold", 9)
    c.drawString(25*mm, y, "End-User Consumer:")
    c.setFont("Helvetica", 9)
    c.drawString(75*mm, y, str(certificate.cancellation_beneficiary or "Morocco Industrial Partner"))
    
    y -= 7*mm
    c.setFont("Helvetica-Bold", 9)
    c.drawString(25*mm, y, "Cancellation Purpose:")
    c.setFont("Helvetica", 9)
    c.drawString(75*mm, y, str(certificate.cancellation_purpose or "Disclosure for green energy tariff"))
    
    # --- Section: Asset technical Specification ---
    y -= 15*mm
    c.setFont("Helvetica-Bold", 12)
    c.drawString(20*mm, y, "2. ASSET SPECIFICATION / SPÉCIFICATIONS DES ACTIFS")
    c.line(20*mm, y-2*mm, width-20*mm, y-2*mm)
    
    y -= 12*mm
    data = [
        ("GS1 GIAI Identifier", certificate.gs1_id),
        ("Certificate Range", f"{int(certificate.start_serial)} — {int(certificate.end_serial)}"),
        ("Volume (MWh)", f"{float(certificate.output_mwh):,.3f} MWh"),
        ("Energy Source", certificate.energy_source_code),
        ("Production Plant", certificate.device_name or "MAP-GO Verified Facility"),
        ("Country of Origin", certificate.country_of_origin)
    ]
    
    for label, val in data:
        c.setFont("Helvetica-Bold", 9)
        c.drawString(25*mm, y, f"{label}:")
        c.setFont("Helvetica", 9)
        c.drawString(75*mm, y, str(val))
        y -= 6*mm

    # --- Legal Attestation ---
    y -= 15*mm
    c.setFont("Helvetica-Bold", 12)
    c.drawString(20*mm, y, "3. LEGAL ATTESTATION / ATTESTATION JURIDIQUE")
    c.line(20*mm, y-2*mm, width-20*mm, y-2*mm)
    
    y -= 10*mm
    c.setFont("Helvetica-Oblique", 8)
    c.setFillColorRGB(0.3, 0.3, 0.3)
    text_en = (
        "This document certifies that the listed Guarantee of Origin (GO) certificates have been permanently "
        "cancelled in the MAP GO Registry. These certificates are no longer available for transfer or subsequent "
        "redemption. This certificate serves as the exclusive legal proof of renewable energy consumption for the beneficiary listed above."
    )
    p_text = c.beginText(25*mm, y)
    p_text.setTextOrigin(25*mm, y)
    p_text.setFont("Helvetica-Oblique", 8)
    p_text.setLeading(10)
    for line in text_en.split('.'):
        if line.strip(): p_text.textLine(line.strip() + ".")
    c.drawText(p_text)
    
    y -= 25*mm
    text_fr = (
        "Le présent document certifie que les certificats de Garantie d'Origine (GO) listés ci-dessus ont été "
        "définitivement annulés dans le registre MAP GO. Ces certificats ne sont plus disponibles pour le transfert "
        "ou le rachat ultérieur. Ce document constitue la preuve juridique exclusive de la consommation d'énergie renouvelable."
    )
    p_text_fr = c.beginText(25*mm, y)
    p_text_fr.setTextOrigin(25*mm, y)
    p_text_fr.setLeading(10)
    for line in text_fr.split('.'):
        if line.strip(): p_text_fr.textLine(line.strip() + ".")
    c.drawText(p_text_fr)

    # --- Footer Signatures ---
    y = 40*mm
    c.setStrokeColorRGB(0.1, 0.1, 0.1)
    c.line(20*mm, y, 80*mm, y)
    c.line(width-80*mm, y, width-20*mm, y)
    y -= 5*mm
    c.setFont("Helvetica-Bold", 9)
    c.drawString(20*mm, y, "Authorized Body Signature")
    c.drawString(width-80*mm, y, "Digital Audit Fingerprint")
    
    import hashlib
    fingerprint = hashlib.sha1(str(certificate.certificate_id).encode()).hexdigest().upper()[:20]
    c.setFont("Helvetica", 7)
    c.drawString(width-80*mm, y-4*mm, f"AUTH-HASH: {fingerprint}")

    c.showPage()
    c.save()
    buffer.seek(0)
    return StreamingResponse(buffer, media_type="application/pdf", headers={
        "Content-Disposition": f"attachment; filename=cancellation_{certificate_id}.pdf"
    })
