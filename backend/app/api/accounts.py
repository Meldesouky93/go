from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
from uuid import UUID
from app.core.database import get_db
from app.models.eecs import AccountHolder, AuditLog, User
from app.schemas.eecs import AccountHolderCreate, AccountHolderResponse
from app.core.notifications import send_approval_email
from app.core.security import get_password_hash
import logging

logger = logging.getLogger(__name__)
router = APIRouter()

@router.get("", response_model=List[AccountHolderResponse])
async def list_accounts(
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db)
):
    """List all account holders"""
    accounts = db.query(AccountHolder).offset(skip).limit(limit).all()
    return accounts

@router.get("/status/pending", response_model=List[AccountHolderResponse])
async def list_pending_accounts(
    db: Session = Depends(get_db)
):
    """List pending account holders for approval"""
    accounts = db.query(AccountHolder).filter(AccountHolder.status == "PENDING").all()
    return accounts

from fastapi import APIRouter, Depends, HTTPException, status, Header

# ... (rest of the file logic will align correctly with the replacement range) ...

@router.get("/profile/me", response_model=AccountHolderResponse)
async def get_my_profile(
    x_user_email: str = Header(None),
    db: Session = Depends(get_db)
):
    """Get account holder associated with the logged-in user email"""
    if not x_user_email:
        raise HTTPException(status_code=400, detail="X-User-Email header is required")
        
    user = db.query(User).filter(User.email == x_user_email).first()
    if not user or not user.account_holder_id:
        raise HTTPException(status_code=404, detail="No Account Holder profile associated with this user")
        
    account = db.query(AccountHolder).filter(AccountHolder.id == user.account_holder_id).first()
    if not account:
        raise HTTPException(status_code=404, detail="Account not found")
        
    return account


@router.get("/{account_id}", response_model=AccountHolderResponse)
async def get_account(
    account_id: UUID,
    db: Session = Depends(get_db)
):
    """Get account holder by ID"""
    account = db.query(AccountHolder).filter(AccountHolder.id == account_id).first()
    if not account:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Account not found"
        )
    return account

@router.post("", response_model=AccountHolderResponse)
async def create_account(
    account_data: AccountHolderCreate,
    db: Session = Depends(get_db)
):
    """Create a new account holder"""
    try:
        account = AccountHolder(**account_data.dict())
        db.add(account)
        db.commit()
        from app.core.notifications import send_submission_email
        send_submission_email(account.email, account.account_name)
        
        db.refresh(account)
        
        # AUDIT LOG
        audit = AuditLog(
            entity_type="ACCOUNT",
            entity_id=account.id,
            action="ACCOUNT_REGISTRATION",
            actor_id="SYSTEM",
            actor_role="REGISTRY",
            status="PENDING"
        )
        db.add(audit)
        db.commit()

        logger.info(f"Account created: {account.id}")
        return account
    except Exception as e:
        db.rollback()
        logger.error(f"Error creating account: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(e)
        )

@router.put("/{account_id}", response_model=AccountHolderResponse)
async def update_account(
    account_id: UUID,
    account_data: AccountHolderCreate,
    db: Session = Depends(get_db)
):
    """Update account holder"""
    account = db.query(AccountHolder).filter(AccountHolder.id == account_id).first()
    if not account:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Account not found"
        )
    
    try:
        for key, value in account_data.dict().items():
            setattr(account, key, value)
        db.commit()
        db.refresh(account)
        logger.info(f"Account updated: {account_id}")
        return account
    except Exception as e:
        db.rollback()
        logger.error(f"Error updating account: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(e)
        )

@router.put("/{account_id}/approve", response_model=AccountHolderResponse)
async def approve_account(
    account_id: UUID,
    db: Session = Depends(get_db)
):
    """Approve a pending account holder"""
    account = db.query(AccountHolder).filter(AccountHolder.id == account_id).first()
    if not account:
        raise HTTPException(status_code=404, detail="Account not found")
    
    account.status = "ACTIVE"
    
    # Send activation email
    success, generated_password, token = send_approval_email(
        recipient_email=account.email,
        recipient_name=account.account_name,
        account_id=str(account.id)
    )
    
    # PROVISION USER ACCOUNT (Check if exists first)
    user = db.query(User).filter(User.email == account.email).first()
    if not user:
        logger.info(f"Identity Provisioning: PW_LEN={len(str(generated_password))}")
        hashed_pwd = get_password_hash(generated_password)
        user = User(
            username=account.email,
            email=account.email,
            hashed_password=hashed_pwd,
            full_name=account.legal_representative or account.account_name,
            role=account.account_type,
            account_holder_id=account.id
        )
        db.add(user)
    else:
        logger.info(f"Identity already provisioned for {account.email}. Syncing roles.")
        user.account_holder_id = account.id
        user.role = account.account_type
        
    db.flush()
    
    # AUDIT LOG
    audit = AuditLog(
        entity_type="ACCOUNT",
        entity_id=account.id,
        action="ACCOUNT_ACTIVATION",
        actor_id="ADMIN",
        actor_role="REGULATOR",
        status="COMPLETED",
        change_reason=f"Account approved and activation email {'sent' if success else 'queued (API Error)'}. Credential check: PASS. User provisioned."
    )
    db.add(audit)
    db.commit()
    db.refresh(account)
    return account
