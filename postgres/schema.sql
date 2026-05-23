-- EECS Platform Database Schema
-- European Energy Certificate System - Guarantee of Origin

-- Enable Extensions
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";
CREATE EXTENSION IF NOT EXISTS "pgcrypto";

-- Immutable Certificates Table
CREATE TABLE IF NOT EXISTS certificates (
    certificate_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    issuer_code VARCHAR(10) NOT NULL,
    sequence_number BIGINT NOT NULL,
    issue_date TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    
    -- Energy Information
    energy_source_code VARCHAR(10) NOT NULL,
    technology_code VARCHAR(10) NOT NULL,
    energy_medium_code VARCHAR(5) NOT NULL,
    
    -- Production Device
    production_device_id UUID NOT NULL,
    device_name VARCHAR(255),
    capacity_kw NUMERIC(15,3) NOT NULL,
    output_mwh NUMERIC(15,3) NOT NULL,
    
    -- Generation Period
    generation_start_date DATE NOT NULL,
    generation_end_date DATE NOT NULL,
    
    -- Account Information
    account_holder_id UUID NOT NULL,
    status VARCHAR(20) NOT NULL DEFAULT 'ACTIVE',
    purpose VARCHAR(50),
    
    -- Environmental Data
    ghg_emission_produced INTEGER,
    
    -- Audit
    data_hash BYTEA NOT NULL,
    created_by VARCHAR(100) NOT NULL,
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    
    -- Metadata
    metadata JSONB DEFAULT '{}',
    
    UNIQUE(issuer_code, sequence_number),
    CHECK (status IN ('ACTIVE', 'EXPIRED', 'CANCELLED', 'WITHDRAWN'))
);

CREATE INDEX idx_certificates_holder ON certificates(account_holder_id);
CREATE INDEX idx_certificates_device ON certificates(production_device_id);
CREATE INDEX idx_certificates_status ON certificates(status);
CREATE INDEX idx_certificates_issue_date ON certificates(issue_date);

-- Production Devices
CREATE TABLE IF NOT EXISTS production_devices (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    device_code VARCHAR(50) NOT NULL UNIQUE,
    device_name VARCHAR(255) NOT NULL,
    capacity_kw NUMERIC(15,3) NOT NULL,
    
    -- Energy Classification
    energy_source_code VARCHAR(10) NOT NULL,
    technology_code VARCHAR(10) NOT NULL,
    fuel_category VARCHAR(50),
    
    -- Location
    latitude FLOAT,
    longitude FLOAT,
    address_street VARCHAR(255),
    city VARCHAR(255),
    country_code VARCHAR(2) NOT NULL,
    postal_code VARCHAR(20),
    
    -- Operational
    commissioned_date DATE NOT NULL,
    owner_id UUID NOT NULL,
    status VARCHAR(20) NOT NULL DEFAULT 'REGISTERED',
    
    -- Environmental
    emission_factor NUMERIC(10,6),
    
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    
    CHECK (status IN ('REGISTERED', 'SUSPENDED', 'DEREGISTERED'))
);

CREATE INDEX idx_devices_code ON production_devices(device_code);
CREATE INDEX idx_devices_owner ON production_devices(owner_id);
CREATE INDEX idx_devices_status ON production_devices(status);

-- Account Holders
CREATE TABLE IF NOT EXISTS account_holders (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    registry_code VARCHAR(10) NOT NULL,
    account_number VARCHAR(50) NOT NULL,
    account_name VARCHAR(255) NOT NULL,
    account_type VARCHAR(20) NOT NULL,
    
    -- Contact
    email VARCHAR(255) NOT NULL,
    phone VARCHAR(20),
    
    -- Address
    street_address VARCHAR(255),
    city VARCHAR(255),
    postal_code VARCHAR(20),
    country_code VARCHAR(2) NOT NULL,
    
    status VARCHAR(20) NOT NULL DEFAULT 'ACTIVE',
    
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    
    UNIQUE(registry_code, account_number),
    CHECK (status IN ('ACTIVE', 'SUSPENDED', 'TERMINATED'))
);

CREATE INDEX idx_accounts_number ON account_holders(account_number);
CREATE INDEX idx_accounts_registry ON account_holders(registry_code);

-- Certificate Transfers
CREATE TABLE IF NOT EXISTS certificate_transfers (
    transfer_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    certificate_id UUID NOT NULL REFERENCES certificates(certificate_id),
    
    from_holder_id UUID NOT NULL,
    to_holder_id UUID NOT NULL,
    from_registry VARCHAR(10) NOT NULL,
    to_registry VARCHAR(10),
    
    amount_mwh NUMERIC(15,3) NOT NULL,
    transfer_status VARCHAR(20) NOT NULL DEFAULT 'PENDING',
    
    hub_message_id VARCHAR(100),
    message_hash BYTEA NOT NULL,
    
    transfer_date TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    
    metadata JSONB DEFAULT '{}',
    
    CHECK (transfer_status IN ('PENDING', 'CONFIRMED', 'REJECTED', 'COMPLETED'))
);

CREATE INDEX idx_transfers_cert ON certificate_transfers(certificate_id);
CREATE INDEX idx_transfers_holder ON certificate_transfers(from_holder_id, to_holder_id);
CREATE INDEX idx_transfers_status ON certificate_transfers(transfer_status);

-- Transfer Messages (Hub Communication)
CREATE TABLE IF NOT EXISTS transfer_messages (
    message_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    message_type VARCHAR(20) NOT NULL,
    direction VARCHAR(10) NOT NULL,
    
    sender_registry VARCHAR(10) NOT NULL,
    recipient_registry VARCHAR(10) NOT NULL,
    
    xml_content TEXT NOT NULL,
    status VARCHAR(20) NOT NULL DEFAULT 'PENDING',
    
    xsd_version VARCHAR(10) NOT NULL DEFAULT 'v80',
    hub_status VARCHAR(50),
    hub_response_id VARCHAR(100),
    
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    sent_at TIMESTAMP,
    received_at TIMESTAMP,
    
    metadata JSONB DEFAULT '{}',
    
    CHECK (message_type IN ('REQUEST', 'RESPONSE', 'ACKNOWLEDGEMENT')),
    CHECK (direction IN ('OUTBOUND', 'INBOUND'))
);

CREATE INDEX idx_messages_registry ON transfer_messages(sender_registry, recipient_registry);
CREATE INDEX idx_messages_status ON transfer_messages(status);
CREATE INDEX idx_messages_created ON transfer_messages(created_at);

-- Audit Log (Immutable)
CREATE TABLE IF NOT EXISTS audit_log (
    id BIGSERIAL PRIMARY KEY,
    
    entity_type VARCHAR(50) NOT NULL,
    entity_id UUID NOT NULL,
    
    action VARCHAR(50) NOT NULL,
    actor_id VARCHAR(100) NOT NULL,
    actor_role VARCHAR(50) NOT NULL,
    
    old_values JSONB,
    new_values JSONB,
    change_reason VARCHAR(500),
    
    status VARCHAR(20) NOT NULL,
    timestamp TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_audit_entity ON audit_log(entity_type, entity_id);
CREATE INDEX idx_audit_timestamp ON audit_log(timestamp);

-- Users
CREATE TABLE IF NOT EXISTS users (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    username VARCHAR(100) NOT NULL UNIQUE,
    email VARCHAR(255) NOT NULL UNIQUE,
    hashed_password VARCHAR(255) NOT NULL,
    
    full_name VARCHAR(255) NOT NULL,
    role VARCHAR(50) NOT NULL,
    
    account_holder_id UUID,
    
    is_active BOOLEAN DEFAULT TRUE,
    is_verified BOOLEAN DEFAULT FALSE,
    
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    last_login TIMESTAMP,
    
    CHECK (role IN ('ADMIN', 'ISSUER', 'ACCOUNT_HOLDER', 'AUDITOR'))
);

CREATE INDEX idx_users_username ON users(username);
CREATE INDEX idx_users_email ON users(email);

-- Grant permissions
GRANT ALL PRIVILEGES ON DATABASE eecs_db TO eecs_admin;
GRANT ALL PRIVILEGES ON ALL TABLES IN SCHEMA public TO eecs_admin;
GRANT ALL PRIVILEGES ON ALL SEQUENCES IN SCHEMA public TO eecs_admin;
