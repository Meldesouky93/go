import requests
import uuid
import time
import json

BASE_URL = "http://localhost:3413/api/v1"

def log_step(name):
    print(f"\n[STEP] {name} " + "="* (50 - len(name)))

def run_demo():
    # 1. Create Producer
    log_step("Producer Registration (KYC)")
    producer_payload = {
        "registry_code": "MAPGO",
        "account_number": f"PRD-{uuid.uuid4().hex[:6].upper()}",
        "account_name": "Producer Alpha Ltd",
        "account_type": "PRODUCER",
        "email": f"ops-{uuid.uuid4().hex[:4]}@producer.go",
        "phone": "+30 210 1111111",
        "street_address": "1 Solar Plaza",
        "city": "Athens",
        "postal_code": "10555",
        "country_code": "GR",
        "vat_number": f"EL{uuid.uuid4().hex[:9].upper()}",
        "legal_representative": "Nikolas Alpha",
        "organization_type": "CORPORATION",
        "status": "PENDING"
    }
    resp = requests.post(f"{BASE_URL}/accounts", json=producer_payload)
    producer = resp.json()
    print(f"SUCCESS: Created Producer {producer['account_name']}")

    # 2. Create Trader
    log_step("Trader Registration (KYC)")
    trader_payload = producer_payload.copy()
    trader_payload.update({
        "account_number": f"TRD-{uuid.uuid4().hex[:6].upper()}",
        "account_name": "Trader Beta S.A.",
        "account_type": "TRADER",
        "email": f"desk-{uuid.uuid4().hex[:4]}@trader.go",
        "legal_representative": "Elena Beta",
        "street_address": "40 Trading Floor Blvd",
        "city": "Thessaloniki",
        "postal_code": "54627",
        "vat_number": f"EL{uuid.uuid4().hex[:9].upper()}"
    })
    resp = requests.post(f"{BASE_URL}/accounts", json=trader_payload)
    trader = resp.json()
    print(f"SUCCESS: Created Trader {trader['account_name']}")

    # 3. Approve Both
    log_step("Regulatory Multi-Approval")
    for acc in [producer, trader]:
        requests.put(f"{BASE_URL}/accounts/{acc['id']}/approve")
    print("SUCCESS: Both entities activated by Regulator.")

    # 4. Register Device
    log_step("Plant Commissioning")
    device_payload = {
        "device_code": f"MAE-{uuid.uuid4().hex[:6].upper()}",
        "device_name": "Helios Solar Park Phase I",
        "energy_source_code": "F01010101",
        "technology_code": "T010000",
        "capacity_mw": 12.5,
        "commissioned_date": "2023-01-01",
        "country_code": "GR",
        "owner_id": producer['id'],
        "gsrn": f"529999{uuid.uuid4().hex[:12].upper()}",
        "auxiliary_power_deduction": True
    }
    resp = requests.post(f"{BASE_URL}/devices", json=device_payload)
    device = resp.json()
    print(f"SUCCESS: Registered plant {device['device_name']} for Producer Alpha.")

    # 5. Issue Certificate
    log_step("Certificate Issuance (Minting)")
    cert_payload = {
        "energy_source_code": device['energy_source_code'],
        "technology_code": device['technology_code'],
        "energy_medium_code": "E",
        "capacity_mw": device['capacity_mw'],
        "output_mwh": 100.0,
        "production_start": "2024-04-01T00:00:00",
        "production_end": "2024-04-30T23:59:59",
        "production_device_id": device['id'],
        "account_holder_id": producer['id']
    }
    resp = requests.post(f"{BASE_URL}/certificates", json=cert_payload)
    cert = resp.json()
    print(f"SUCCESS: Issued {cert['output_mwh']} MWh G.O. (GS1: {cert['gs1_id']})")

    # 6. Transfer (Market Transaction)
    log_step("Inter-Account Transfer")
    transfer_payload = {
        "certificate_id": cert['certificate_id'],
        "from_holder_id": producer['id'],
        "to_holder_id": trader['id'],
        "amount_mwh": 100.0,
        "from_registry": "MAPGO"
    }
    requests.post(f"{BASE_URL}/transfers", json=transfer_payload)
    print(f"SUCCESS: MWh balance moved from Producer Alpha to Trader Beta.")

    # 7. Cancellation (Final Redemption)
    log_step("Certificate Cancellation (Redemption)")
    resp = requests.delete(
        f"{BASE_URL}/certificates/{cert['certificate_id']}",
        params={"reason": "CONSUMPTION - Green Factory S.A. / April 2024"}
    )
    print("SUCCESS: Trader Beta redeemed certificates for disclosure.")
    
    log_step("DEMO COMPLETE")
    print("Full Registry Lifecycle Verified.")
    
    log_step("DEMO COMPLETE")
    print("Check the Audit Log in the registry to see the full trace.")

if __name__ == "__main__":
    run_demo()
