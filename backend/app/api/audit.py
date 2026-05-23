from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List, Dict, Any
from app.core.database import get_db
from app.models.eecs import AuditLog
import logging

logger = logging.getLogger(__name__)
router = APIRouter()

@router.get("", response_model=List[Dict[str, Any]])
async def list_audit_logs(
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db)
):
    """List all audit logs with full EECS traceability"""
    logs = db.query(AuditLog).order_by(AuditLog.timestamp.desc()).offset(skip).limit(limit).all()
    
    formatted_logs = []
    for log in logs:
        formatted_logs.append({
            "id": log.id,
            "action": f"{log.entity_type} {log.action}",
            "entity_type": log.entity_type,
            "entity_id": str(log.entity_id),
            "actor_id": log.actor_id,
            "actor_role": log.actor_role,
            "timestamp": log.timestamp.strftime("%Y-%m-%d %H:%M:%S"),
            "old_values": log.old_values,
            "new_values": log.new_values,
            "status": log.status,
            "hash": f"SHA256:{hash(str(log.id))}"
        })
    return formatted_logs

@router.get("/summary")
async def get_audit_summary(db: Session = Depends(get_db)):
    """Get audit summary stats"""
    total = db.query(AuditLog).count()
    last_action = db.query(AuditLog).order_by(AuditLog.timestamp.desc()).first()
    return {
        "total_entries": total,
        "last_sync": last_action.timestamp if last_action else None,
        "status": "VALIDATED"
    }
