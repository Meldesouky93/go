import uuid
import hashlib
from datetime import datetime, timedelta
from typing import Optional
from sqlalchemy import Column, String, Integer, DateTime, Boolean, LargeBinary, Float, Date, DECIMAL, JSON, Text, Enum
from sqlalchemy.dialects.postgresql import UUID, JSONB
from app.core.database import Base

class Certificate(Base):
    """Immutable Certificate Record (EECS/AIB Compliant)"""
    __tablename__ = "certificates"
    
    # Primary Key
    certificate_id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    
    # Certificate Identity (Annex A2.3 HubCom)
    gs1_id = Column(String(30), nullable=False, unique=True, index=True) # 30-digit GIAI
    issuer_code = Column(String(10), nullable=False, index=True) # FS04
    sequence_number = Column(Integer, nullable=False, index=True)
    
    # Batch Serials (B4.6.1 / B4.6.2)
    start_serial = Column(DECIMAL(30, 0), nullable=False)
    end_serial = Column(DECIMAL(30, 0), nullable=False)
    face_value = Column(DECIMAL(11, 3), nullable=False, default=1.000) # 1 MWh
    
    # Energy Information (FS 05)
    energy_source_code = Column(String(10), nullable=False) # e.g. F01010101
    technology_code = Column(String(10), nullable=False)    # e.g. T010101
    energy_medium_code = Column(String(5), nullable=False, default="E") # E for Electricity
    
    # Production Device
    production_device_id = Column(UUID(as_uuid=True), nullable=False)
    device_name = Column(String(255), nullable=True)
    capacity_mw = Column(DECIMAL(15, 3), nullable=False)
    output_mwh = Column(DECIMAL(15, 3), nullable=False)
    
    # Generation Period (B4.6.6)
    production_start = Column(DateTime, nullable=False)
    production_end = Column(DateTime, nullable=False)
    issue_date = Column(DateTime, nullable=False, default=datetime.utcnow)
    
    # Expiry Logic (Section E9)
    expiry_date = Column(DateTime, nullable=False) # production_end + 12 months
    
    # Account Information
    account_holder_id = Column(UUID(as_uuid=True), nullable=False, index=True)
    country_of_origin = Column(String(2), nullable=False) # ISO 3166
    
    # Certificate Status (Section C6)
    status = Column(String(20), nullable=False, default="ISSUED")  # ISSUED, TRANSFERRED, CANCELLED, EXPIRED, WITHDRAWN
    purpose = Column(String(50), nullable=True) # Disclosure, Support, etc.
    
    # Cancellation Details (Annex 7)
    cancellation_beneficiary = Column(String(255), nullable=True)
    cancellation_purpose = Column(String(100), nullable=True)
    cancellation_statement_id = Column(String(100), nullable=True)
    
    # Environmental Data
    ghg_emission_produced = Column(Integer, nullable=True)
    co2_emissions = Column(DECIMAL(10, 6), nullable=True)
    
    # Metadata
    data_hash = Column(LargeBinary, nullable=False)  # SHA-256 hash for integrity
    created_by = Column(String(100), nullable=False)
    created_at = Column(DateTime, nullable=False, default=datetime.utcnow)
    
    # Additional Data
    certificate_metadata = Column(JSONB, nullable=True, default={})
    
    __table_args__ = (
        {'extend_existing': True},
    )

class ProductionDevice(Base):
    """Production Device Registration (EECS/AIB Compliant)"""
    __tablename__ = "production_devices"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    device_code = Column(String(50), nullable=False, unique=True, index=True) # MAE Code
    device_name = Column(String(255), nullable=False)
    capacity_mw = Column(DECIMAL(15, 3), nullable=False)
    
    # Energy Classification (Fact Sheet 05)
    energy_source_code = Column(String(10), nullable=False)
    technology_code = Column(String(10), nullable=False)
    fuel_category = Column(String(50), nullable=True)
    
    # Location (Geolocation WGS-84 Standard)
    latitude = Column(Float, nullable=True)
    longitude = Column(Float, nullable=True)
    address_street = Column(String(255), nullable=True)
    city = Column(String(255), nullable=True)
    country_code = Column(String(2), nullable=False)
    postal_code = Column(String(20), nullable=True)
    
    # Operational Data (EECS C3.5.4)
    commissioned_date = Column(Date, nullable=False)
    gsrn = Column(String(100), nullable=True, unique=True)  # Grid Connection Number
    grid_reference = Column(String(255), nullable=True) # Connection point/operator
    owner_id = Column(UUID(as_uuid=True), nullable=False)
    status = Column(String(20), nullable=False, default="REGISTERED")  # REGISTERED, QUALIFIED, SUSPENDED, DEREGISTERED
    
    # Meter & Support Data
    meter_manufacturer = Column(String(255), nullable=True)
    meter_model = Column(String(255), nullable=True)
    meter_serial = Column(String(255), nullable=True)
    auxiliary_power_deduction = Column(Boolean, default=True) # Nett Production Rule
    support_scheme_type = Column(String(100), nullable=True) # FiT, FiP, etc.
    label_scheme = Column(String(100), nullable=True) # quality labels
    
    # Environmental Data
    emission_factor = Column(DECIMAL(10, 6), nullable=True)
    
    # Timestamps
    created_at = Column(DateTime, nullable=False, default=datetime.utcnow)
    updated_at = Column(DateTime, nullable=False, default=datetime.utcnow, onupdate=datetime.utcnow)

class AccountHolder(Base):
    """Account Holder Registration (KYC & EECS Compliant)"""
    __tablename__ = "account_holders"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    registry_code = Column(String(10), nullable=False)
    account_number = Column(String(50), nullable=False, index=True)
    account_name = Column(String(255), nullable=False) # Full Corporate Name
    account_type = Column(String(20), nullable=False)  # PRODUCER, CONSUMER, TRADER
    
    # Contact Information
    email = Column(String(255), nullable=False)
    phone = Column(String(20), nullable=True)
    
    # Registered Address (Full)
    street_address = Column(String(255), nullable=True)
    city = Column(String(255), nullable=True)
    postal_code = Column(String(20), nullable=True)
    country_code = Column(String(2), nullable=False) # ISO 3166
    
    # Detailed Information (KYC)
    vat_number = Column(String(50), nullable=True)
    legal_representative = Column(String(255), nullable=True)
    organization_type = Column(String(100), nullable=True) # Dropdown
    standard_terms_accepted = Column(Boolean, default=False) # Section E7
    
    # Status
    status = Column(String(20), nullable=False, default="PENDING") # PENDING, ACTIVE, SUSPENDED
    
    # Timestamps
    created_at = Column(DateTime, nullable=False, default=datetime.utcnow)
    updated_at = Column(DateTime, nullable=False, default=datetime.utcnow, onupdate=datetime.utcnow)


class CertificateTransfer(Base):
    """Immutable Transfer Record (Audit Trail)"""
    __tablename__ = "certificate_transfers"
    
    transfer_id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    certificate_id = Column(UUID(as_uuid=True), nullable=False, index=True)
    
    # Transfer Details
    from_holder_id = Column(UUID(as_uuid=True), nullable=False)
    to_holder_id = Column(UUID(as_uuid=True), nullable=False)
    from_registry = Column(String(10), nullable=False)
    to_registry = Column(String(10), nullable=True)
    
    # Amount
    amount_mwh = Column(DECIMAL(15, 3), nullable=False)
    
    # Transfer Status
    transfer_status = Column(String(20), nullable=False, default="PENDING")  # PENDING, CONFIRMED, REJECTED, COMPLETED
    
    # Hub Integration
    hub_message_id = Column(String(100), nullable=True)
    message_hash = Column(LargeBinary, nullable=False)
    
    # Timestamps
    transfer_date = Column(DateTime, nullable=False, default=datetime.utcnow)
    created_at = Column(DateTime, nullable=False, default=datetime.utcnow)
    
    # Metadata
    transfer_metadata = Column(JSONB, nullable=True, default={})

class TransferMessage(Base):
    """Transfer Message Storage (Hub Communication)"""
    __tablename__ = "transfer_messages"
    
    message_id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    message_type = Column(String(20), nullable=False)  # REQUEST, RESPONSE, ACKNOWLEDGEMENT
    
    # Direction
    direction = Column(String(10), nullable=False)  # OUTBOUND, INBOUND
    
    # Registries
    sender_registry = Column(String(10), nullable=False)
    recipient_registry = Column(String(10), nullable=False)
    
    # Message Content
    xml_content = Column(Text, nullable=False)
    status = Column(String(20), nullable=False, default="PENDING")
    
    # XSD Version
    xsd_version = Column(String(10), nullable=False, default="v80")
    
    # Hub Status
    hub_status = Column(String(50), nullable=True)
    hub_response_id = Column(String(100), nullable=True)
    
    # Timestamps
    created_at = Column(DateTime, nullable=False, default=datetime.utcnow)
    sent_at = Column(DateTime, nullable=True)
    received_at = Column(DateTime, nullable=True)
    
    # Metadata
    message_metadata = Column(JSONB, nullable=True, default={})

class AuditLog(Base):
    """Audit Trail (Compliance & Traceability)"""
    __tablename__ = "audit_log"
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    
    # Entity Information
    entity_type = Column(String(50), nullable=False, index=True)
    entity_id = Column(UUID(as_uuid=True), nullable=False, index=True)
    
    # Action Details
    action = Column(String(50), nullable=False)  # CREATE, READ, UPDATE, TRANSFER, CANCEL, VALIDATE
    actor_id = Column(String(100), nullable=False)
    actor_role = Column(String(50), nullable=False)
    
    # Data Changes
    old_values = Column(JSONB, nullable=True)
    new_values = Column(JSONB, nullable=True)
    change_reason = Column(String(500), nullable=True)
    
    # Status
    status = Column(String(20), nullable=False)
    
    # Timestamp (Immutable)
    timestamp = Column(DateTime, nullable=False, default=datetime.utcnow, index=True)
    
    __table_args__ = (
        {'extend_existing': True},
    )

class User(Base):
    """User Accounts"""
    __tablename__ = "users"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    username = Column(String(100), nullable=False, unique=True, index=True)
    email = Column(String(255), nullable=False, unique=True, index=True)
    hashed_password = Column(String(255), nullable=False)
    
    # User Information
    full_name = Column(String(255), nullable=False)
    role = Column(String(50), nullable=False)  # ADMIN, ISSUER, ACCOUNT_HOLDER, AUDITOR
    
    # Account
    account_holder_id = Column(UUID(as_uuid=True), nullable=True)
    
    # Status
    is_active = Column(Boolean, default=True)
    is_verified = Column(Boolean, default=False)
    
    # Timestamps
    created_at = Column(DateTime, nullable=False, default=datetime.utcnow)
    updated_at = Column(DateTime, nullable=False, default=datetime.utcnow, onupdate=datetime.utcnow)
    last_login = Column(DateTime, nullable=True)
