from typing import List, Dict, Optional
from sqlalchemy.orm import Session

from .explain import generate_explanation
from .recommendation import generate_recommendation
from .claims import create_claim
from ..models import Claim


def index_by_invoice(data: List[Dict]):
    return {item["invoice_id"]: item for item in data}


def calculate_net(record: Dict) -> float:
    qty = record.get("qty", 0)
    price = record.get("price", 0)

    returns = record.get("returns", 0)
    discount = record.get("discount", 0)
    damage = record.get("damage", 0)
    credit_note = record.get("credit_note", 0)

    gross = qty * price
    deductions = returns + discount + damage + credit_note

    return gross - deductions


def get_root_causes(company: Dict, customer: Dict):
    fields = ["returns", "discount", "damage", "credit_note"]
    causes = []

    for f in fields:
        c_val = company.get(f, 0)
        cust_val = customer.get(f, 0)

        if c_val != cust_val:
            causes.append({
                "field": f,
                "company": c_val,
                "customer": cust_val,
                "difference": c_val - cust_val
            })

    return causes


def maybe_create_claim(
    db: Optional[Session],
    invoice_id: str,
    mismatch_type: str,
    difference: float
):
    if not db:
        return None

    if mismatch_type not in ["financial_mismatch", "quantity_mismatch"]:
        return None

    amount = abs(difference)

    # ignore very small noise
    if amount < 50:
        return None

    # 🔥 check if claim already exists
    existing_claim = (
        db.query(Claim)
        .filter(
            Claim.invoice_id == invoice_id,
            Claim.issue_type == mismatch_type,
        )
        .first()
    )

    if existing_claim:
        return {
            "claim_id": existing_claim.claim_id,
            "amount": existing_claim.amount,
            "status": existing_claim.status,
            "note": "existing claim reused"
        }

    claim = create_claim(db, invoice_id, mismatch_type, amount)

    return {
        "claim_id": claim.claim_id,
        "amount": claim.amount,
        "status": claim.status
    }


def reconcile(
    company_data: List[Dict],
    customer_data: List[Dict],
    db: Optional[Session] = None
):
    results = []

    company_map = index_by_invoice(company_data)
    customer_map = index_by_invoice(customer_data)

    all_invoice_ids = set(company_map.keys()).union(customer_map.keys())

    for invoice_id in all_invoice_ids:
        company = company_map.get(invoice_id)
        customer = customer_map.get(invoice_id)

        if company and not customer:
            mismatch_type = "missing_in_customer"
            explanation = generate_explanation(mismatch_type, company, {})

            results.append({
                "invoice_id": invoice_id,
                "status": "mismatch",
                "type": mismatch_type,
                "company": company,
                "customer": None,
                "explanation": explanation
            })
            continue

        if customer and not company:
            mismatch_type = "missing_in_company"
            explanation = generate_explanation(mismatch_type, {}, customer)

            results.append({
                "invoice_id": invoice_id,
                "status": "mismatch",
                "type": mismatch_type,
                "company": None,
                "customer": customer,
                "explanation": explanation
            })
            continue

        # Step 1: quantity mismatch
        if company.get("qty") != customer.get("qty"):
            mismatch_type = "quantity_mismatch"
            diff = company.get("qty", 0) - customer.get("qty", 0)

            explanation = generate_explanation(mismatch_type, company, customer)
            recommendation = generate_recommendation(mismatch_type, company, customer)

            claim = maybe_create_claim(db, invoice_id, mismatch_type, diff)

            results.append({
                "invoice_id": invoice_id,
                "status": "mismatch",
                "type": mismatch_type,
                "difference": diff,
                "company": company,
                "customer": customer,
                "explanation": explanation,
                "recommended_action": recommendation,
                "auto_claim": claim
            })
            continue

        # Step 2: price mismatch
        if company.get("price") != customer.get("price"):
            mismatch_type = "price_mismatch"

            explanation = generate_explanation(mismatch_type, company, customer)
            recommendation = generate_recommendation(mismatch_type, company, customer)

            results.append({
                "invoice_id": invoice_id,
                "status": "mismatch",
                "type": mismatch_type,
                "company": company,
                "customer": customer,
                "explanation": explanation,
                "recommended_action": recommendation
            })
            continue

        # Step 3: financial mismatch
        company_net = calculate_net(company)
        customer_net = calculate_net(customer)

        if company_net != customer_net:
            mismatch_type = "financial_mismatch"
            diff = company_net - customer_net

            root_causes = get_root_causes(company, customer)
            explanation = generate_explanation(mismatch_type, company, customer)
            recommendation = generate_recommendation(mismatch_type, company, customer)

            claim = maybe_create_claim(db, invoice_id, mismatch_type, diff)

            results.append({
                "invoice_id": invoice_id,
                "status": "mismatch",
                "type": mismatch_type,
                "company_net": company_net,
                "customer_net": customer_net,
                "difference": diff,
                "root_causes": root_causes,
                "company": company,
                "customer": customer,
                "explanation": explanation,
                "recommended_action": recommendation,
                "auto_claim": claim
            })
            continue

        # matched
        results.append({
            "invoice_id": invoice_id,
            "status": "matched",
            "type": None,
            "company_net": company_net,
            "customer_net": customer_net,
            "company": company,
            "customer": customer,
            "explanation": "Financials match"
        })

    return results