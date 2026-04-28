from typing import List, Dict


class ReconciliationEngine:

    @staticmethod
    def reconcile(company_data: List[Dict], customer_data: List[Dict]) -> List[Dict]:
        customer_map = {c["invoice_id"]: c for c in customer_data}

        results = []

        for comp in company_data:
            invoice_id = comp["invoice_id"]

            if invoice_id not in customer_map:
                results.append({
                    "invoice_id": invoice_id,
                    "mismatch_type": "missing_in_customer",
                    "status": "investigate",
                    "difference": None
                })
                continue

            cust = customer_map[invoice_id]

            if comp["amount"] != cust["amount"]:
                mismatch_type = "price_mismatch"
                difference = comp["amount"] - cust["amount"]

            elif comp["quantity"] != cust["quantity"]:
                mismatch_type = "quantity_mismatch"
                difference = comp["quantity"] - cust["quantity"]

            else:
                mismatch_type = "matched"
                difference = 0

            results.append({
                "invoice_id": invoice_id,
                "mismatch_type": mismatch_type,
                "difference": difference,
                "status": ReconciliationEngine._get_status(mismatch_type)
            })

        return results

    @staticmethod
    def _get_status(mismatch_type: str) -> str:
        if mismatch_type == "matched":
            return "closed"
        elif mismatch_type in ["price_mismatch", "quantity_mismatch"]:
            return "claim_required"
        elif mismatch_type == "missing_in_customer":
            return "investigate"
        return "unknown"