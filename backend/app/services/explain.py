def generate_explanation(mismatch_type: str, company, customer):
    # quantity mismatch
    if mismatch_type == "quantity_mismatch":
        diff = company.get("qty", 0) - customer.get("qty", 0)
        return (
            f"Short supply: {abs(diff)} units "
            f"{'less' if diff > 0 else 'more'} delivered than invoiced."
        )

    # price mismatch
    if mismatch_type == "price_mismatch":
        return (
            f"Pricing issue: company price {company.get('price', 0)} "
            f"vs customer price {customer.get('price', 0)}."
        )

    # new: financial mismatch (ledger-level)
    if mismatch_type == "financial_mismatch":
        company_base = company.get("qty", 0) * company.get("price", 0)
        customer_base = customer.get("qty", 0) * customer.get("price", 0)

        company_deductions = (
            company.get("returns", 0)
            + company.get("discount", 0)
            + company.get("damage", 0)
            + company.get("credit_note", 0)
        )

        customer_deductions = (
            customer.get("returns", 0)
            + customer.get("discount", 0)
            + customer.get("damage", 0)
            + customer.get("credit_note", 0)
        )

        return (
            f"Financial mismatch: company net={company_base - company_deductions}, "
            f"customer net={customer_base - customer_deductions}. "
            f"Difference driven by deductions (returns/discount/damage/credit note)."
        )

    if mismatch_type == "missing_in_customer":
        return "Invoice missing in customer records."

    if mismatch_type == "missing_in_company":
        return "Invoice missing in company records."

    return "No issue detected"