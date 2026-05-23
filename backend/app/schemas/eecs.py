from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime, date
from uuid import UUID

# Certificate Schemas
class CertificateBase(BaseModel):
    energy_source_code: str
    technology_code: str
    energy_medium_code: str = "E"
    capacity_mw: float
    output_mwh: float
    production_start: datetime
    production_end: datetime

class CertificateCreate(CertificateBase):
    production_device_id: UUID
    account_holder_id: UUID
    ghg_emission_produced: Optional[int] = None
    purpose: Optional[str] = None

class CertificateResponse(CertificateBase):
    certificate_id: UUID
    gs1_id: str # 30-digit GIAI
    issuer_code: str
    sequence_number: int
    start_serial: int
    end_serial: int
    face_value: float
    issue_date: datetime
    expiry_date: datetime
    account_holder_id: UUID
    country_of_origin: str
    status: str
    created_by: str
    created_at: datetime
    
    class Config:
        from_attributes = True

# Production Device Schemas
class ProductionDeviceBase(BaseModel):
    device_code: str # MAE Code
    device_name: str
    capacity_mw: float
    energy_source_code: str
    technology_code: str
    commissioned_date: date
    country_code: str

class ProductionDeviceCreate(ProductionDeviceBase):
    owner_id: UUID
    latitude: Optional[float] = None
    longitude: Optional[float] = None
    address_street: Optional[str] = None
    city: Optional[str] = None
    postal_code: Optional[str] = None
    fuel_category: Optional[str] = None
    emission_factor: Optional[float] = None
    gsrn: Optional[str] = None
    grid_reference: Optional[str] = None
    meter_manufacturer: Optional[str] = None
    meter_model: Optional[str] = None
    meter_serial: Optional[str] = None
    auxiliary_power_deduction: bool = True
    support_scheme_type: Optional[str] = None
    label_scheme: Optional[str] = None

class ProductionDeviceResponse(ProductionDeviceBase):
    id: UUID
    owner_id: UUID
    status: str
    latitude: Optional[float]
    longitude: Optional[float]
    address_street: Optional[str]
    city: Optional[str]
    postal_code: Optional[str]
    meter_manufacturer: Optional[str]
    meter_model: Optional[str]
    meter_serial: Optional[str]
    auxiliary_power_deduction: bool
    support_scheme_type: Optional[str]
    label_scheme: Optional[str]
    grid_reference: Optional[str]
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True

# Account Holder Schemas
class AccountHolderBase(BaseModel):
    account_number: str
    account_name: str # Full Corporate Name
    account_type: str
    email: str
    country_code: str

class AccountHolderCreate(AccountHolderBase):
    registry_code: str
    phone: Optional[str] = None
    street_address: Optional[str] = None
    city: Optional[str] = None
    postal_code: Optional[str] = None
    vat_number: Optional[str] = None
    legal_representative: Optional[str] = None
    organization_type: Optional[str] = None
    standard_terms_accepted: bool = False

class AccountHolderResponse(AccountHolderBase):
    id: UUID
    registry_code: str
    status: str
    phone: Optional[str]
    street_address: Optional[str]
    city: Optional[str]
    postal_code: Optional[str]
    vat_number: Optional[str]
    legal_representative: Optional[str]
    organization_type: Optional[str]
    standard_terms_accepted: bool
    created_at: datetime
    updated_at: datetime

    
    class Config:
        from_attributes = True

# Transfer Schemas
class TransferBase(BaseModel):
    certificate_id: UUID
    from_holder_id: UUID
    to_holder_id: UUID
    amount_mwh: float

class TransferCreate(TransferBase):
    from_registry: str
    to_registry: Optional[str] = None
    
class TransferResponse(TransferBase):
    transfer_id: UUID
    from_registry: str
    to_registry: Optional[str]
    transfer_status: str
    transfer_date: datetime
    created_at: datetime
    
    class Config:
        from_attributes = True

# User Schemas
class UserBase(BaseModel):
    username: str
    email: str
    full_name: str

class UserCreate(UserBase):
    password: str
    role: str = "ACCOUNT_HOLDER"

class UserResponse(UserBase):
    id: UUID
    role: str
    is_active: bool
    is_verified: bool
    created_at: datetime
    
    class Config:
        from_attributes = True

# Auth Schemas
class TokenResponse(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"
    expires_in: int

class LoginRequest(BaseModel):
    username: str
    password: str
