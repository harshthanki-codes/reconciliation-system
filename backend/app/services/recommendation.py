def generate_recommendation(mismatch_type: str, company: dict, customer: dict):
    if mismatch_type == "quantity_mismatch":
        diff = abs(company.get("qty", 0) - customer.get("qty", 0))
        return f"Raise claim for quantity difference of {diff} units. Verify delivery proof (POD)."

    if mismatch_type == "price_mismatch":
        return (
            f"Validate pricing agreement. Company price={company.get('price')} "
            f"vs customer price={customer.get('price')}."
        )

    if mismatch_type == "financial_mismatch":
        company_net = (company.get("qty", 0) * company.get("price", 0)) - (
            company.get("returns", 0)
            + company.get("discount", 0)
            + company.get("damage", 0)
            + company.get("credit_note", 0)
        )

        customer_net = (customer.get("qty", 0) * customer.get("price", 0)) - (
            customer.get("returns", 0)
            + customer.get("discount", 0)
            + customer.get("damage", 0)
            + customer.get("credit_note", 0)
        )

        diff = abs(company_net - customer_net)

        return (
            f"Raise claim of {diff}. Difference due to deductions mismatch "
            f"(returns/discount/damage/credit note). Verify supporting documents."
        )

    if mismatch_type == "missing_in_customer":
        return "Share invoice and proof of delivery with customer."

    if mismatch_type == "missing_in_company":
        return "Check internal posting. Invoice missing in company records."

    return "No action required."