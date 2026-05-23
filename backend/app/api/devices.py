from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
from uuid import UUID
from app.core.database import get_db
from app.models.eecs import ProductionDevice
from app.schemas.eecs import ProductionDeviceCreate, ProductionDeviceResponse
import logging

logger = logging.getLogger(__name__)
router = APIRouter()

from fastapi import Header
from app.models.eecs import User, AuditLog

@router.get("")
async def list_devices(
    skip: int = 0,
    limit: int = 100,
    x_user_role: str = Header(None),
    x_user_email: str = Header(None),
    db: Session = Depends(get_db)
):
    """List production devices, with joined owner names for UI readability"""
    from app.models.eecs import AccountHolder
    
    query = db.query(
        ProductionDevice,
        AccountHolder.account_name.label("owner_name")
    ).outerjoin(
        AccountHolder, ProductionDevice.owner_id == AccountHolder.id
    )
    
    if x_user_role and x_user_role != "ADMIN" and x_user_email:
        user = db.query(User).filter(User.email == x_user_email).first()
        if user and user.account_holder_id:
            query = query.filter(ProductionDevice.owner_id == user.account_holder_id)
        else:
            return []

    results = query.offset(skip).limit(limit).all()
    
    # Safely flatten into serializable list of dicts (handling UUID/Decimal/Date)
    devices = []
    for device, owner_name in results:
        d = {}
        for c in device.__table__.columns:
            val = getattr(device, c.name)
            if hasattr(val, '__str__') and type(val).__name__ in ('UUID', 'Decimal'):
                val = str(val)
            elif hasattr(val, 'isoformat'):
                val = val.isoformat()
            d[c.name] = val
        
        # Priority: Joined Account Name -> Fallback to ID-based name
        d["owner_name"] = owner_name or f"Participant {str(device.owner_id)[:8]}"
        devices.append(d)
        
    return devices

@router.get("/status/pending")
async def list_pending_devices(
    db: Session = Depends(get_db)
):
    """List pending production devices for qualification, with joined owner names"""
    from app.models.eecs import AccountHolder
    
    results = db.query(
        ProductionDevice,
        AccountHolder.account_name.label("owner_name")
    ).outerjoin(
        AccountHolder, ProductionDevice.owner_id == AccountHolder.id
    ).filter(
        ProductionDevice.status == "REGISTERED"
    ).all()
    
    # Safely flatten into serializable list of dicts
    pending = []
    for device, owner_name in results:
        d = {}
        for c in device.__table__.columns:
            val = getattr(device, c.name)
            if hasattr(val, '__str__') and type(val).__name__ in ('UUID', 'Decimal'):
                val = str(val)
            elif hasattr(val, 'isoformat'):
                val = val.isoformat()
            d[c.name] = val
            
        d["owner_name"] = owner_name or f"Participant {str(device.owner_id)[:8]}"
        pending.append(d)
        
    return pending

@router.get("/{device_id}", response_model=ProductionDeviceResponse)
async def get_device(
    device_id: UUID,
    db: Session = Depends(get_db)
):
    """Get production device by ID"""
    device = db.query(ProductionDevice).filter(ProductionDevice.id == device_id).first()
    if not device:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Device not found"
        )
    return device

@router.post("", response_model=ProductionDeviceResponse)
async def create_device(
    device_data: ProductionDeviceCreate,
    x_user_email: str = Header(None),
    x_user_role: str = Header(None),
    db: Session = Depends(get_db)
):
    """Register a new production device"""
    try:
        # User resolution for Asset Identity Linkage
        owner_id = device_data.owner_id
        if x_user_email and x_user_role != "ADMIN":
            user = db.query(User).filter(User.email == x_user_email).first()
            if user and user.account_holder_id:
                owner_id = user.account_holder_id

        # XSD Fact Sheet 16 Coordinate Validation (WGS-84 bounding)
        if device_data.latitude is not None and (device_data.latitude < -90 or device_data.latitude > 90):
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Latitude out of WGS-84 bounds (XSD validation failed)")
        if device_data.longitude is not None and (device_data.longitude < -180 or device_data.longitude > 180):
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Longitude out of WGS-84 bounds (XSD validation failed)")
            
        # XSD Fact Sheet 05 Technology Code Format Validation
        if device_data.technology_code and not device_data.technology_code.startswith("T"):
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid Technology Code, must match EECS Fact Sheet 05 format (XSD validation failed)")

        # GS1 GSRN length validation (XSD rules)
        if device_data.gsrn and len(device_data.gsrn) != 18:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="GSRN must be an 18-digit GS1 identifier (XSD validation failed)")

        # Check if device code already exists
        existing = db.query(ProductionDevice).filter(
            ProductionDevice.device_code == device_data.device_code
        ).first()
        
        if existing:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Device code {device_data.device_code} already exists"
            )
        
        payload = device_data.dict()
        if owner_id:
            payload['owner_id'] = owner_id

        device = ProductionDevice(**payload)
        db.add(device)
        db.commit()
        db.refresh(device)
        
        # Audit Log Entry for Notifications
        audit = AuditLog(
            entity_type="device",
            entity_id=device.id,
            action="DEVICE_REGISTRATION",
            actor_id=str(owner_id) if owner_id else "SYSTEM",
            actor_role=x_user_role or "SYSTEM",
            status="COMPLETED"
        )
        db.add(audit)
        db.commit()
        
        logger.info(f"Production device registered: {device.id}")
        return device
    except HTTPException:
        raise
    except Exception as e:
        db.rollback()
        logger.error(f"Error creating device: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(e)
        )

@router.put("/{device_id}", response_model=ProductionDeviceResponse)
async def update_device(
    device_id: UUID,
    device_data: ProductionDeviceCreate,
    x_user_email: str = Header(None),
    x_user_role: str = Header(None),
    db: Session = Depends(get_db)
):
    """Update production device"""
    device = db.query(ProductionDevice).filter(ProductionDevice.id == device_id).first()
    if not device:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Device not found"
        )
    
    try:
        user = None
        if x_user_email:
            user = db.query(User).filter(User.email == x_user_email).first()
            
        payload = device_data.dict(exclude_unset=False)
        logger.info(f"Updating device {device_id} with data: {payload}")
        
        for key, value in payload.items():
            if hasattr(device, key):
                setattr(device, key, value)
                
        # Force set grid_reference if it's in payload
        if "grid_reference" in payload:
            device.grid_reference = payload["grid_reference"]
            
        db.commit()
        db.refresh(device)
        
        # Audit Log Entry for Notifications
        audit = AuditLog(
            entity_type="device",
            entity_id=device.id,
            action="DEVICE_UPDATE",
            actor_id=str(user.account_holder_id) if user and user.account_holder_id else "SYSTEM",
            actor_role=x_user_role or "SYSTEM",
            status="COMPLETED"
        )
        db.add(audit)
        db.commit()
        
        logger.info(f"Device updated: {device_id}")
        return device
    except Exception as e:
        db.rollback()
        logger.error(f"Error updating device: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(e)
        )

@router.put("/{device_id}/approve", response_model=ProductionDeviceResponse)
async def approve_device(
    device_id: UUID,
    db: Session = Depends(get_db)
):
    """Qualify a registered production device"""
    device = db.query(ProductionDevice).filter(ProductionDevice.id == device_id).first()
    if not device:
        raise HTTPException(status_code=404, detail="Device not found")
    
    device.status = "QUALIFIED"
    db.commit()
    db.refresh(device)
    return device
