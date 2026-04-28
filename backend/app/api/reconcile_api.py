from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
import pandas as pd

from app.db import get_db
from app.services.reconcile import reconcile

router = APIRouter(prefix="/reconcile", tags=["Reconciliation"])


@router.post("/full")
def run_full_reconciliation(db: Session = Depends(get_db)):
    """
    Full intelligent reconciliation using:
    - CSV data
    - AI explanation
    - AI recommendation
    - Auto claim creation
    """

    # Load CSV data
    company_df = pd.read_csv("backend/data/company.csv")
    customer_df = pd.read_csv("backend/data/customer.csv")

    company_data = company_df.to_dict(orient="records")
    customer_data = customer_df.to_dict(orient="records")

    results = reconcile(company_data, customer_data, db)

    return {
        "total_records": len(results),
        "results": results
    }