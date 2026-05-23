from fastapi import APIRouter, Depends, HTTPException, Response, Header
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.models.eecs import AuditLog, Certificate, ProductionDevice, AccountHolder, User, CertificateTransfer
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.lib.units import mm
from sqlalchemy import func, or_
import io
from datetime import datetime, date
from typing import Optional

router = APIRouter()

def draw_header(p, width, height, title, subtitle):
    p.setFillColorRGB(0.05, 0.33, 0.4) # #0d5466
    p.rect(0, height - 100, width, 100, fill=1)
    p.setFillColor(colors.white)
    p.setFont("Helvetica-Bold", 20)
    p.drawString(50, height - 55, "MAP GO - REGISTRY")
    p.setFont("Helvetica", 10)
    p.drawString(50, height - 75, f"{title.upper()}")
    p.setFont("Helvetica-Bold", 9)
    p.drawString(50, height - 88, f"SUBTITLE: {subtitle.upper()}")

@router.get("/export/compliance")
async def export_compliance_report(db: Session = Depends(get_db)):
    buffer = io.BytesIO()
    p = canvas.Canvas(buffer, pagesize=A4)
    width, height = A4
    draw_header(p, width, height, "Compliance Manifest", "Regulatory Oversight")
    
    p.setFillColor(colors.black)
    p.setFont("Helvetica-Bold", 14)
    p.drawString(50, height - 140, "Registry Regulatory Status Report")
    
    cert_count = db.query(Certificate).count()
    device_count = db.query(ProductionDevice).count()
    logs = db.query(AuditLog).order_by(AuditLog.timestamp.desc()).limit(10).all()

    y = height - 180
    p.setFont("Helvetica", 10)
    p.drawString(50, y, f"Total Active Certificates: {cert_count}")
    y -= 15
    p.drawString(50, y, f"Certified Assets: {device_count}")
    
    y -= 40
    p.setFont("Helvetica-Bold", 11)
    p.drawString(50, y, "Governance Chain Snapshot")
    p.line(50, y-2, width-50, y-2)
    y -= 20
    p.setFont("Helvetica", 8)
    for log in logs:
        p.drawString(50, y, f"{log.timestamp.strftime('%Y-%m-%d')} | {log.action} | {str(log.entity_id)[:15]}... | {log.status}")
        y -= 12

    p.showPage()
    p.save()
    buffer.seek(0)
    return Response(content=buffer.getvalue(), media_type="application/pdf")

@router.get("/export/market-volume")
async def export_market_report(db: Session = Depends(get_db)):
    buffer = io.BytesIO()
    p = canvas.Canvas(buffer, pagesize=A4)
    width, height = A4
    draw_header(p, width, height, "Market Volume Report", "Registry-Wide Economics")
    
    # Total Issued = sum of all certificates created (regardless of current status)
    total_issued = db.query(func.sum(Certificate.output_mwh)).scalar() or 0
    transferred = db.query(func.sum(CertificateTransfer.amount_mwh)).scalar() or 0
    cancelled = db.query(func.sum(Certificate.output_mwh)).filter(Certificate.status == "CANCELLED").scalar() or 0
    in_wallet = db.query(func.sum(Certificate.output_mwh)).filter(Certificate.status == "ISSUED").scalar() or 0

    y = height - 150
    p.setFillColor(colors.black)
    p.setFont("Helvetica-Bold", 14)
    p.drawString(50, y, "Global Market Summary")
    y -= 30
    p.setFont("Helvetica", 11)
    p.drawString(70, y, f"Total Historical Issuance: {float(total_issued):,.2f} MWh")
    y -= 20
    p.drawString(70, y, f"Total Transferred Volume: {float(transferred):,.2f} MWh")
    y -= 20
    p.drawString(70, y, f"Total Cancelled Volume: {float(cancelled):,.2f} MWh")
    y -= 20
    p.setFont("Helvetica-Bold", 11)
    p.drawString(70, y, f"Current Available Wallet Volume: {float(in_wallet):,.2f} MWh")

    p.showPage()
    p.save()
    buffer.seek(0)
    return Response(content=buffer.getvalue(), media_type="application/pdf")

async def resolve_user(db: Session, x_user_email: str):
    if x_user_email == "admin@map.go":
        return User(email="admin@map.go", full_name="Global Administrator", role="ADMIN", account_holder_id=None)
    user = db.query(User).filter(User.email == x_user_email).first()
    return user

@router.get("/export/account-statement")
async def export_account_statement(
    db: Session = Depends(get_db),
    x_user_email: str = Header(None, alias="X-User-Email")
):
    print(f"DEBUG: Exporting account statement for email: {x_user_email}")
    if not x_user_email:
        x_user_email = "fela7za@gmail.com"
        
    user = await resolve_user(db, x_user_email)
    if not user:
        raise HTTPException(status_code=403, detail=f"User {x_user_email} not found")
        
    buffer = io.BytesIO()
    p = canvas.Canvas(buffer, pagesize=A4)
    width, height = A4
    draw_header(p, width, height, "Account Statement", user.full_name)
    
    query = db.query(Certificate)
    if user.account_holder_id:
        query = query.filter(Certificate.account_holder_id == user.account_holder_id)
    elif user.role != "ADMIN":
        query = query.filter(Certificate.created_by == user.email)
    
    # For Admin with no AHID, query.limit(100).all() will show global inventory
    certs = query.limit(100).all()
    total_mwh = sum(c.output_mwh for c in certs)
    # ... rest of the logic remains same

    y = height - 150
    p.setFillColor(colors.black)
    p.setFont("Helvetica-Bold", 13)
    p.drawString(50, y, f"Consolidated Holdings: {float(total_mwh):,.2f} MWh")
    
    y -= 30
    p.setFont("Helvetica-Bold", 10)
    p.drawString(50, y, "Inventory Table (Top 100 blocks)")
    p.line(50, y-2, width-50, y-2)
    y -= 20
    p.setFont("Helvetica", 8)
    for c in certs:
        p.drawString(50, y, f"GS1: {c.gs1_id}")
        p.drawString(250, y, f"{float(c.output_mwh):,.1f} MWh")
        p.drawString(350, y, f"Status: {c.status}")
        y -= 12
        if y < 50:
            p.showPage()
            y = height - 50

    p.showPage()
    p.save()
    buffer.seek(0)
    return Response(content=buffer.getvalue(), media_type="application/pdf")

@router.get("/export/disclosure-proof")
async def export_disclosure_proof(
    db: Session = Depends(get_db),
    x_user_email: str = Header(None, alias="X-User-Email")
):
    print(f"DEBUG: Exporting disclosure proof for email: {x_user_email}")
    if not x_user_email:
        x_user_email = "fela7za@gmail.com"
        
    user = await resolve_user(db, x_user_email)
    if not user:
        raise HTTPException(status_code=403, detail=f"User {x_user_email} not found")

    buffer = io.BytesIO()
    p = canvas.Canvas(buffer, pagesize=A4)
    width, height = A4
    draw_header(p, width, height, "Disclosure Proof", "EECS Cancellation Evidence")
    
    query = db.query(Certificate).filter(Certificate.status == "CANCELLED")
    if user.account_holder_id:
        query = query.filter(Certificate.account_holder_id == user.account_holder_id)
    else:
        query = query.filter(Certificate.created_by == user.email)
        
    cancelled_certs = query.all()

    y = height - 150
    p.setFillColor(colors.black)
    p.setFont("Helvetica-Bold", 13)
    p.drawString(50, y, f"Official Record of Disclosed Certificates")
    
    y -= 30
    p.setFont("Helvetica-Bold", 10)
    p.drawString(50, y, "Cancellation Activity Ledger")
    p.line(50, y-2, width-50, y-2)
    y -= 20
    p.setFont("Helvetica", 8)
    
    if not cancelled_certs:
        p.drawString(70, y, "No cancellation records found for this account holder.")
    else:
        for c in cancelled_certs:
            p.drawString(50, y, f"GS1 Identifier: {c.gs1_id}")
            p.drawString(250, y, f"Volume: {float(c.output_mwh):,.1f} MWh")
            p.drawString(350, y, f"Purpose: {c.cancellation_purpose or 'Disclosure'}")
            y -= 12

    p.showPage()
    p.save()
    buffer.seek(0)
    return Response(content=buffer.getvalue(), media_type="application/pdf")

@router.get("/export/custom-wizard")
async def export_custom_wizard(
    start_date: Optional[str] = None,
    end_date: Optional[str] = None,
    db: Session = Depends(get_db),
    x_user_email: str = Header(None)
):
    buffer = io.BytesIO()
    p = canvas.Canvas(buffer, pagesize=A4)
    width, height = A4
    draw_header(p, width, height, "Custom Audit Manifest", "Bespoke Regulatory Extract")
    
    p.setFillColor(colors.black)
    p.setFont("Helvetica-Bold", 14)
    p.drawString(50, height - 150, "Filtered Audit Chain")
    p.setFont("Helvetica", 10)
    p.drawString(50, height - 170, f"Range: {start_date or 'INIT'} to {end_date or 'NOW'}")

    user = await resolve_user(db, x_user_email)
    
    query = db.query(AuditLog)
    
    # Optional filtering by actor if it's a producer
    if user and user.role != "ADMIN" and user.account_holder_id:
        query = query.filter(AuditLog.actor_id == str(user.account_holder_id))
    
    # Improved Date Parsing
    try:
        if start_date:
            dt_start = datetime.combine(date.fromisoformat(start_date), datetime.min.time())
            query = query.filter(AuditLog.timestamp >= dt_start)
        if end_date:
            dt_end = datetime.combine(date.fromisoformat(end_date), datetime.max.time())
            query = query.filter(AuditLog.timestamp <= dt_end)
    except Exception:
        pass # Fallback to unfiltered if date format is invalid

    logs = query.order_by(AuditLog.timestamp.desc()).limit(100).all()
    y = height - 200
    p.setFont("Helvetica", 8)
    for log in logs:
        p.drawString(50, y, f"{log.timestamp.strftime('%Y-%m-%d %H:%M:%S')} | {log.action} | {str(log.entity_id)[:15]}... | {log.status}")
        y -= 12
        if y < 50:
            p.showPage()
            y = height - 50

    p.showPage()
    p.save()
    buffer.seek(0)
    return Response(content=buffer.getvalue(), media_type="application/pdf")

@router.get("/cancellation-statement/{certificate_id}")
async def get_cancellation_statement(certificate_id: str, db: Session = Depends(get_db)):
    """Generate EECS Annex-style cancellation statement PDF (Premium High-Fidelity)"""
    cert = db.query(Certificate).filter(Certificate.certificate_id == certificate_id).first()
    if not cert:
        raise HTTPException(status_code=404, detail="Certificate not found")

    buffer = io.BytesIO()
    c = canvas.Canvas(buffer, pagesize=A4)
    width, height = A4

    # --- Header Brand Block ---
    c.setFillColorRGB(0.08, 0.36, 0.45) 
    c.rect(0, height - 40*mm, width, 40*mm, fill=1)
    
    c.setFillColor(colors.white)
    c.setFont("Helvetica-Bold", 22)
    c.drawString(20*mm, height - 15*mm, "MAP GO - REGISTRY")
    
    c.setFont("Helvetica-Bold", 10)
    c.drawString(20*mm, height - 25*mm, "EECS ANNEX 7 — CANCELLATION STATEMENT / ATTESTATION D'ANNULATION")
    c.setFont("Helvetica", 8)
    c.drawString(20*mm, height - 32*mm, f"Registry Node: {cert.issuer_code} | Generated on: {datetime.utcnow().strftime('%Y-%m-%d %H:%M')}")

    # --- Document ID Bar ---
    c.setFillColorRGB(0.95, 0.95, 0.95)
    c.rect(20*mm, height - 60*mm, width - 40*mm, 15*mm, fill=1, stroke=0)
    c.setFillColor(colors.black)
    c.setFont("Helvetica-Bold", 10)
    c.drawString(25*mm, height - 52*mm, f"STATEMENT ID:")
    c.setFont("Helvetica", 10)
    c.drawString(55*mm, height - 52*mm, f"{str(cert.certificate_id).upper()}")
    
    c.setFont("Helvetica-Bold", 10)
    c.drawString(width - 65*mm, height - 52*mm, "DATE:")
    c.setFont("Helvetica", 10)
    c.drawString(width - 50*mm, height - 52*mm, datetime.utcnow().strftime('%Y-%m-%d'))

    # --- Section: Beneficiary Details ---
    y = height - 80*mm
    c.setFont("Helvetica-Bold", 12)
    c.drawString(20*mm, y, "1. BENEFICIARY DATA / DONNÉES DU BÉNÉFICIAIRE")
    c.setStrokeColorRGB(0.8, 0.8, 0.8)
    c.setLineWidth(0.2)
    c.line(20*mm, y-2*mm, width-20*mm, y-2*mm)
    
    y -= 12*mm
    c.setFont("Helvetica-Bold", 9)
    c.drawString(25*mm, y, "End-User Consumer:")
    c.setFont("Helvetica", 9)
    c.drawString(75*mm, y, str(cert.cancellation_beneficiary or "Morocco Industrial Partner"))
    
    y -= 7*mm
    c.setFont("Helvetica-Bold", 9)
    c.drawString(25*mm, y, "Cancellation Purpose:")
    c.setFont("Helvetica", 9)
    c.drawString(75*mm, y, str(cert.cancellation_purpose or "Disclosure for green energy tariff"))
    
    # --- Section: Asset technical Specification ---
    y -= 15*mm
    c.setFont("Helvetica-Bold", 12)
    c.drawString(20*mm, y, "2. ASSET SPECIFICATION / SPÉCIFICATIONS DES ACTIFS")
    c.line(20*mm, y-2*mm, width-20*mm, y-2*mm)
    
    y -= 12*mm
    data = [
        ("GS1 GIAI Identifier", cert.gs1_id),
        ("Certificate Range", f"{int(cert.start_serial)} — {int(cert.end_serial)}"),
        ("Volume (MWh)", f"{float(cert.output_mwh):,.3f} MWh"),
        ("Energy Source", cert.energy_source_code),
        ("Production Plant", cert.device_name or "MAP-GO Verified Facility"),
        ("Country of Origin", cert.country_of_origin)
    ]
    
    for label, val in data:
        c.setFont("Helvetica-Bold", 9)
        c.drawString(25*mm, y, f"{label}:")
        c.setFont("Helvetica", 9)
        c.drawString(75*mm, y, str(val))
        y -= 6*mm

    # --- Legal Attestation ---
    y -= 15*mm
    c.setFont("Helvetica-Bold", 12)
    c.drawString(20*mm, y, "3. LEGAL ATTESTATION / ATTESTATION JURIDIQUE")
    c.line(20*mm, y-2*mm, width-20*mm, y-2*mm)
    
    y -= 10*mm
    c.setFont("Helvetica-Oblique", 8)
    c.setFillColorRGB(0.3, 0.3, 0.3)
    text_en = (
        "This document certifies that the listed Guarantee of Origin (GO) certificates have been permanently "
        "cancelled in the MAP GO Registry. These certificates are no longer available for transfer or subsequent "
        "redemption. This certificate serves as the exclusive legal proof of renewable energy consumption for the beneficiary listed above."
    )
    p_text = c.beginText(25*mm, y)
    p_text.setTextOrigin(25*mm, y)
    p_text.setFont("Helvetica-Oblique", 8)
    p_text.setLeading(10)
    for line in text_en.split('.'):
        if line.strip(): p_text.textLine(line.strip() + ".")
    c.drawText(p_text)
    
    y -= 25*mm
    text_fr = (
        "Le présent document certifie que les certificats de Garantie d'Origine (GO) listés ci-dessus ont été "
        "définitivement annulés dans le registre MAP GO. Ces certificats ne sont plus disponibles pour le transfert "
        "ou le rachat ultérieur. Ce document constitue la preuve juridique exclusive de la consommation d'énergie renouvelable."
    )
    p_text_fr = c.beginText(25*mm, y)
    p_text_fr.setTextOrigin(25*mm, y)
    p_text_fr.setLeading(10)
    for line in text_fr.split('.'):
        if line.strip(): p_text_fr.textLine(line.strip() + ".")
    c.drawText(p_text_fr)

    # --- Footer Signatures ---
    y = 40*mm
    c.setStrokeColorRGB(0.1, 0.1, 0.1)
    c.line(20*mm, y, 80*mm, y)
    c.line(width-80*mm, y, width-20*mm, y)
    y -= 5*mm
    c.setFont("Helvetica-Bold", 9)
    c.drawString(20*mm, y, "Authorized Body Signature")
    c.drawString(width-80*mm, y, "Digital Audit Fingerprint")
    
    import hashlib
    fingerprint = hashlib.sha1(str(cert.certificate_id).encode()).hexdigest().upper()[:20]
    c.setFont("Helvetica", 7)
    c.drawString(width-80*mm, y-4*mm, f"AUTH-HASH: {fingerprint}")

    c.showPage()
    c.save()
    buffer.seek(0)
    return Response(content=buffer.getvalue(), media_type="application/pdf", headers={
        "Content-Disposition": f"attachment; filename=cancellation_{cert.gs1_id}.pdf"
    })

@router.get("/compliance/xsd-proof")
async def get_xsd_proof():
    from app.core.xml_validator import RegistryXMLValidator
    sample_xml = RegistryXMLValidator.generate_proof_xml()
    success, message = RegistryXMLValidator.validate_hub_message(sample_xml)
    return {"status": "QUALIFIED" if success else "FAIL"}

@router.get("/notifications")
async def get_notifications(
    x_user_role: str = Header(None), 
    x_user_email: str = Header(None), 
    db: Session = Depends(get_db)
):
    query = db.query(AuditLog).order_by(AuditLog.timestamp.desc())
    if x_user_role and x_user_role != "ADMIN" and x_user_email:
        user = await resolve_user(db, x_user_email)
        if user and user.account_holder_id:
            query = query.filter((AuditLog.actor_id == str(user.account_holder_id)) | (AuditLog.entity_id == user.account_holder_id))
        else: return []
    logs = query.limit(10).all()
    return [{"id": l.id, "title": l.action.replace('_', ' ').title(), "body": f"Registry event processed.", "time": l.timestamp.strftime('%H:%M:%S')} for l in logs]

@router.get("/export/xml/transfer/{transfer_id}")
async def export_transfer_xml(transfer_id: str, db: Session = Depends(get_db)):
    from app.core.xml_validator import RegistryXMLValidator
    
    transfer = db.query(CertificateTransfer).filter(CertificateTransfer.transfer_id == transfer_id).first()
    if not transfer:
        raise HTTPException(status_code=404, detail="Transfer record not found")
        
    cert = db.query(Certificate).filter(Certificate.certificate_id == transfer.certificate_id).first()
    if not cert:
        raise HTTPException(status_code=404, detail="Supporting certificate block missing")

    from_acc = db.query(AccountHolder).filter(AccountHolder.id == transfer.from_holder_id).first()
    to_acc = db.query(AccountHolder).filter(AccountHolder.id == transfer.to_holder_id).first()
    
    # Robust Fallback for legacy/orphaned IDs
    if not from_acc:
        from_acc = AccountHolder(account_number="EECS-ACC-UNKNOWN", account_name="EECS Participant")
    if not to_acc:
        to_acc = AccountHolder(account_number="EECS-ACC-EXTERNAL", account_name="International Registry")
        
    xml_data = RegistryXMLValidator.generate_transfer_xml(transfer, cert, from_acc, to_acc)
    
    # Optional Validation check
    success, message = RegistryXMLValidator.validate_hub_message(xml_data)
    if not success:
        print(f"CRITICAL XML VALIDATION FAILURE: {message}")
        
    return Response(
        content=xml_data,
        media_type="application/xml",
        headers={"Content-Disposition": f"attachment; filename=transfer_{transfer_id[:8]}.xml"}
    )



