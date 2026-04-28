from typing import Dict


def generate_insight(mismatch: Dict) -> Dict:
    """
    Generate AI-style insight for a single mismatch
    """

    t = mismatch.get("type")
    difference = abs(mismatch.get("difference", 0))

    # -------- Financial Mismatch --------
    if t == "financial_mismatch":
        return {
            "severity": "high" if difference > 500 else "medium",
            "message": f"Financial discrepancy of ₹{difference}",
            "reason": "Mismatch due to returns / discount / credit adjustments",
            "action": "Validate deductions and supporting documents",
            "confidence": 0.92
        }

    # -------- Quantity Mismatch --------
    elif t == "quantity_mismatch":
        company_qty = mismatch.get("company", {}).get("qty", 0)
        customer_qty = mismatch.get("customer", {}).get("qty", 0)

        return {
            "severity": "medium",
            "message": f"Quantity mismatch ({company_qty} vs {customer_qty})",
            "reason": "Dispatch vs received quantity difference",
            "action": "Check logistics / delivery records",
            "confidence": 0.88
        }

    # -------- Price Mismatch --------
    elif t == "price_mismatch":
        company_price = mismatch.get("company", {}).get("price", 0)
        customer_price = mismatch.get("customer", {}).get("price", 0)

        return {
            "severity": "medium",
            "message": f"Price mismatch (₹{company_price} vs ₹{customer_price})",
            "reason": "Incorrect pricing or contract mismatch",
            "action": "Verify pricing agreement / contract terms",
            "confidence": 0.9
        }

    # -------- Default --------
    return {
        "severity": "low",
        "message": "Minor discrepancy detected",
        "reason": "Unknown mismatch type",
        "action": "Manual verification required",
        "confidence": 0.5
    }


def generate_bulk_insights(mismatches: list) -> list:
    """
    Generate insights for all mismatches
    """
    insights = []

    for m in mismatches:
        insight = generate_insight(m)

        insights.append({
            "invoice_id": m.get("invoice_id"),
            "type": m.get("type"),
            **insight
        })

    return insights