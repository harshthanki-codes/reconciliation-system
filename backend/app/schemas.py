from pydantic import BaseModel
from typing import List


class Transaction(BaseModel):
    invoice_id: str
    product: str
    qty: float
    price: float

    returns: float = 0
    discount: float = 0
    damage: float = 0
    credit_note: float = 0


class ReconcileRequest(BaseModel):
    company_data: List[Transaction]
    customer_data: List[Transaction]