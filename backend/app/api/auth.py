from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from pydantic import BaseModel
from app.core.database import get_db
from app.models.eecs import User
from app.core.security import verify_password
import logging

logger = logging.getLogger(__name__)
router = APIRouter()

class LoginRequest(BaseModel):
    email: str
    password: str

class LoginResponse(BaseModel):
    email: str
    role: str
    full_name: str

@router.post("/login", response_model=LoginResponse)
async def login(request: LoginRequest, db: Session = Depends(get_db)):
    """Authenticates a registry participant or administrator"""
    # 1. Check for hardcoded development admin (legacy support)
    if request.email == "admin@map.go" and request.password == "pass@1234":
        return LoginResponse(email=request.email, role="ADMIN", full_name="Global Administrator")

    # 2. Query dynamic User table
    user = db.query(User).filter(User.email == request.email).first()
    
    if not user:
        logger.warning(f"Failed login attempt: {request.email} - User not found")
        raise HTTPException(status_code=401, detail="Invalid credentials or unauthorized account.")
    
    # 3. Verify BCrypt Hash
    if not verify_password(request.password, user.hashed_password):
        logger.warning(f"Failed login attempt: {request.email} - Incorrect password")
        raise HTTPException(status_code=401, detail="Invalid credentials or unauthorized account.")
    
    if not user.is_active:
        raise HTTPException(status_code=403, detail="Account is suspended or inactive.")

    logger.info(f"Successful login: {request.email} ({user.role})")
    return LoginResponse(
        email=user.email,
        role=user.role,
        full_name=user.full_name
    )
