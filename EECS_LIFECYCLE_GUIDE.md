# MAP GO — National EECS Registry Lifecycle Guide

This document outlines the full end-to-end workflow for tracking energy attributes within the MAP GO platform, following the **European Energy Certificate System (EECS)** standards.

---

## 🔄 The 6-Stage Certificate Journey

### 1. Entity Onboarding (KYC)
Before participating in the market, companies must register as an **Account Holder**.
- **Roles**: Producer (Power Plant owners) or Trader (Brokers/Suppliers).
- **Required Data**: VAT Number, Legal Representative, Street Address, and Registry Code.
- **Rules**: Accounts are created in `PENDING` status and cannot perform trades until Regulator approval.

### 2. Regulatory Approval
The Regulator (DAPEEP / MAP GO Admin) vets the physical existence of the company.
- **Action**: Transition from `PENDING` to `ACTIVE`.
- **Traceability**: An entry is created in the **Immutable Ledger** documenting who approved the entity and when.

### 3. Production Device Qualification
Producers register their generation assets (Solar, Wind, Hydro, etc.).
- **Holy Fields**: 
    - **MAE Code**: Unique registry identifier.
    - **GSRN**: Global Service Relation Number (GS1 Standard).
    - **Capacity (MW)**: Rated output to 3 decimal places.
- **Workflow**: Plants start as `REGISTERED` and move to `QUALIFIED` after technical inspection.

### 4. Issuance (The "Minting" Event)
Once a plant is qualified, certificates are issued for a specific production period.
- **Net-of-Auxiliaries**: Generation volume is calculated minus the plant's internal consumption.
- **GS1 GIAI**: Each certificate is assigned a 30-digit unique identifier.
- **Expiry**: Certificates are valid for 12 months from the end of the production period.

### 5. Market Transfer
Certificates move from Producers to Traders or between different Trader accounts.
- **Integrity**: The registry ensures no double-spending. Once a certificate is transferred, it disappears from the sender's wallet and appears in the recipient's.
- **AIB Hub**: High-level support for international transfers (export envelopes).

### 6. Cancellation (Redemption)
The final stage where a certificate is "burned" to prove green energy consumption for an end-client.
- **Irreversibility**: Once cancelled, the certificate can never be transferred or used again.
- **EECS Annex 7**: A professional PDF Cancellation Statement is generated as legal proof.

---

## 🛠️ Testing the Lifecycle

We have provided two automated scripts to verify this entire workflow programmatically.

### Baseline Reset
To ensure a clean environment, reset the registry to its initial state:
```bash
python3 /root/go/eecs-platform/backend/scripts/reset_registry.py
```

### Full Cycle Test
Run the comprehensive simulation which mimics two market participants interacting:
```bash
python3 /root/go/eecs-platform/backend/scripts/demo_lifecycle.py
```

**What the script verifies:**
1.  **KYC Simulation**: Creates `Producer Alpha Ltd` and `Trader Beta S.A.`.
2.  **Audit Trace**: Records account creation in the ledger.
3.  **Qualification**: Activates accounts for the market.
4.  **Device Setup**: Links a 12.5MW Solar Park to Producer Alpha.
5.  **Issuance**: Mints 100MWh of Guarantees of Origin (GO).
6.  **Secondary Market**: Transfers the 100MWh from Producer to Trader.
7.  **Final Disclosure**: Trader Beta redeems the certificates for an industrial client.

---

## 🕵️ Monitoring & Verification

1.  **Public Dashboard**: View the live total volume and entity count at `http://localhost:3413/`.
2.  **Registry Ledger**: Access the Admin area (`/admin/audit`) to view the cryptographically signed trace of every step in the demo.
3.  **Account Management**: Toggle between Table and Card views at `/accounts` to manage the lifecycle of market participants.

---

### Security Note
**Hardcoded Credentials for Admin Verification:**
- **Email**: `admin@map.go`
- **Password**: `pass@1234`
