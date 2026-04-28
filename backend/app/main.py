from fastapi import FastAPI, UploadFile, File, Depends
from fastapi.responses import FileResponse
from fastapi.middleware.cors import CORSMiddleware
import pandas as pd
from sqlalchemy.orm import Session
import uuid

from .schemas import ReconcileRequest
from .services.reconcile import reconcile
from .services.claims import create_claim, get_claims, update_claim_status
from .services.insights import generate_bulk_insights
from .services.report import generate_pdf
from .services.analytics import (
    get_overview,
    get_mismatch_breakdown,
    get_claims_aging,
    get_trends
)

from .db import SessionLocal, engine
from .models import Base

app = FastAPI(title="Reconciliation Engine", version="1.0.0")

# ---------- CORS ----------
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ---------- DB INIT ----------
Base.metadata.create_all(bind=engine)

# ---------- DB DEP ----------
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# ---------- RESPONSE BUILDER ----------
def build_response(results):
    mismatches = [r for r in results if r["status"] == "mismatch"]

    total_impact = 0

    for r in mismatches:
        t = r.get("type")

        if t == "quantity_mismatch":
            diff = abs(r["company"]["qty"] - r["customer"]["qty"])
            total_impact += diff * r["company"]["price"]

        elif t == "price_mismatch":
            diff = abs(r["company"]["price"] - r["customer"]["price"])
            total_impact += diff * r["company"]["qty"]

        elif t == "financial_mismatch":
            total_impact += abs(r.get("difference", 0))

    return {
        "total_records": len(results),
        "total_mismatches": len(mismatches),
        "financial_impact": total_impact,
        "mismatches": mismatches,
        "results": results
    }

# =========================================================
# 🔥 CORE RECONCILIATION (JSON INPUT)
# =========================================================
@app.post("/reconcile")
def reconcile_endpoint(request: ReconcileRequest, db: Session = Depends(get_db)):
    company_data = [item.dict() for item in request.company_data]
    customer_data = [item.dict() for item in request.customer_data]

    results = reconcile(company_data, customer_data, db=db)
    return build_response(results)

# =========================================================
# 🔥 CSV UPLOAD RECONCILIATION
# =========================================================
@app.post("/reconcile/upload")
async def reconcile_upload(
    company_file: UploadFile = File(...),
    customer_file: UploadFile = File(...),
    db: Session = Depends(get_db)
):
    company_df = pd.read_csv(company_file.file)
    customer_df = pd.read_csv(customer_file.file)

    company_data = company_df.to_dict(orient="records")
    customer_data = customer_df.to_dict(orient="records")

    results = reconcile(company_data, customer_data, db=db)
    return build_response(results)

# =========================================================
# 🚀 ENTERPRISE MODE (AUTO CSV PIPELINE)
# =========================================================
@app.post("/reconcile/full")
def reconcile_full(db: Session = Depends(get_db)):
    company_df = pd.read_csv("backend/data/company.csv")
    customer_df = pd.read_csv("backend/data/customer.csv")

    company_data = company_df.to_dict(orient="records")
    customer_data = customer_df.to_dict(orient="records")

    results = reconcile(company_data, customer_data, db=db)
    return build_response(results)

# =========================================================
# CLAIMS
# =========================================================
@app.post("/claims/create")
def create_claim_endpoint(
    invoice_id: str,
    issue_type: str,
    amount: float,
    db: Session = Depends(get_db)
):
    return create_claim(db, invoice_id, issue_type, amount)

@app.get("/claims")
def get_claims_endpoint(db: Session = Depends(get_db)):
    return get_claims(db)

@app.put("/claims/update-status")
def update_claim_status_endpoint(
    claim_id: str,
    status: str,
    db: Session = Depends(get_db)
):
    try:
        return update_claim_status(db, claim_id, status)
    except ValueError as e:
        return {"error": str(e)}

# =========================================================
# SUMMARY
# =========================================================
@app.get("/summary")
def get_summary(db: Session = Depends(get_db)):
    claims = get_claims(db)

    return {
        "total_invoices": len(claims),
        "open_claims": len([c for c in claims if c.status == "open"]),
        "blocked_amount": sum(c.amount for c in claims if c.status != "closed"),
    }

# =========================================================
# DOCUMENT AI (SIMULATED → FUTURE REAL OCR)
# =========================================================
@app.post("/documents/analyze")
def analyze_document(file_name: str):
    return {
        "file": file_name,
        "extracted_data": {
            "invoice_id": "INV001",
            "qty": 100,
            "status": "parsed"
        }
    }

# =========================================================
# ERP INTEGRATION (SIMULATED)
# =========================================================
@app.get("/erp/sync")
def erp_sync():
    return {
        "status": "connected",
        "system": "SAP",
        "message": "Data sync successful"
    }

# =========================================================
# ANALYTICS
# =========================================================
@app.get("/analytics/overview")
def analytics_overview(db: Session = Depends(get_db)):
    return get_overview(db)

@app.get("/analytics/mismatch-breakdown")
def analytics_breakdown(db: Session = Depends(get_db)):
    return get_mismatch_breakdown(db)

@app.get("/analytics/claims-aging")
def analytics_aging(db: Session = Depends(get_db)):
    return get_claims_aging(db)

@app.get("/analytics/trends")
def analytics_trends(db: Session = Depends(get_db)):
    return get_trends(db)

# =========================================================
# AI INSIGHTS
# =========================================================
@app.post("/ai/insights")
def ai_insights(payload: dict):
    try:
        mismatches = payload.get("mismatches", [])
        insights = generate_bulk_insights(mismatches)

        return {
            "total": len(insights),
            "insights": insights
        }
    except Exception as e:
        return {"error": str(e)}

# =========================================================
# PDF EXPORT
# =========================================================
@app.post("/export/pdf")
def export_pdf(payload: dict):
    try:
        filename = f"report_{uuid.uuid4().hex}.pdf"
        path = generate_pdf(payload, path=filename)

        return FileResponse(
            path,
            media_type="application/pdf",
            filename="reconciliation_report.pdf"
        )
    except Exception as e:
        return {"error": str(e)}

# =========================================================
# BONUS (INTERVIEW TOOL)
# =========================================================
@app.get("/generate")
def generate_questions(role: str, level: str):
    return {
        "role": role,
        "level": level,
        "technical_questions": [
            f"What is {role} architecture?",
            f"Explain scaling challenges in {role}",
            f"How would you optimize performance as a {role}?"
        ],
        "behavioral_questions": [
            "Tell me about a challenging project",
            "How do you handle deadlines?",
            "Describe a failure and what you learned"
        ],
        "evaluation_rubric": {
            "technical_depth": "0-5",
            "problem_solving": "0-5",
            "communication": "0-5"
        }
    }