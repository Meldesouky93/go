-- EECS/AIB Compliance Migration (The 'Holy Fields' Update)

-- 1. Certificates Table
ALTER TABLE certificates ADD COLUMN IF NOT EXISTS gs1_id VARCHAR(30) UNIQUE;
ALTER TABLE certificates ADD COLUMN IF NOT EXISTS start_serial NUMERIC(30, 0);
ALTER TABLE certificates ADD COLUMN IF NOT EXISTS end_serial NUMERIC(30, 0);
ALTER TABLE certificates ADD COLUMN IF NOT EXISTS face_value NUMERIC(11, 3) DEFAULT 1.000;
ALTER TABLE certificates ADD COLUMN IF NOT EXISTS production_start TIMESTAMP;
ALTER TABLE certificates ADD COLUMN IF NOT EXISTS production_end TIMESTAMP;
ALTER TABLE certificates ADD COLUMN IF NOT EXISTS expiry_date TIMESTAMP;
ALTER TABLE certificates ADD COLUMN IF NOT EXISTS country_of_origin VARCHAR(2);
ALTER TABLE certificates ADD COLUMN IF NOT EXISTS cancellation_beneficiary VARCHAR(255);
ALTER TABLE certificates ADD COLUMN IF NOT EXISTS cancellation_purpose VARCHAR(100);
ALTER TABLE certificates ADD COLUMN IF NOT EXISTS cancellation_statement_id VARCHAR(100);
ALTER TABLE certificates ADD COLUMN IF NOT EXISTS co2_emissions NUMERIC(10, 6);

-- Handle capacity rename (preserving data if possible)
DO $$ 
BEGIN 
    IF EXISTS (SELECT 1 FROM information_schema.columns WHERE table_name='certificates' AND column_name='capacity_kw') THEN
        ALTER TABLE certificates RENAME COLUMN capacity_kw TO capacity_mw;
    END IF;
END $$;

-- Update types for precision
ALTER TABLE certificates ALTER COLUMN capacity_mw TYPE NUMERIC(15, 3);
ALTER TABLE certificates ALTER COLUMN output_mwh TYPE NUMERIC(15, 3);

-- 2. Production Devices Table
ALTER TABLE production_devices ADD COLUMN IF NOT EXISTS auxiliary_power_deduction BOOLEAN DEFAULT TRUE;
ALTER TABLE production_devices ADD COLUMN IF NOT EXISTS support_scheme_type VARCHAR(100);
ALTER TABLE production_devices ADD COLUMN IF NOT EXISTS label_scheme VARCHAR(100);

DO $$ 
BEGIN 
    IF EXISTS (SELECT 1 FROM information_schema.columns WHERE table_name='production_devices' AND column_name='capacity_kw') THEN
        ALTER TABLE production_devices RENAME COLUMN capacity_kw TO capacity_mw;
    END IF;
END $$;
ALTER TABLE production_devices ALTER COLUMN capacity_mw TYPE NUMERIC(15, 3);

-- 3. Account Holders Table
ALTER TABLE account_holders ADD COLUMN IF NOT EXISTS standard_terms_accepted BOOLEAN DEFAULT FALSE;
