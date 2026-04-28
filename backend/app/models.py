from sqlalchemy import Column, Integer, String, Float, DateTime
from datetime import datetime

from .db import Base


class Claim(Base):
    __tablename__ = "claims"

    id = Column(Integer, primary_key=True, index=True)

    # business identifier (used in APIs)
    claim_id = Column(String, unique=True, index=True)

    invoice_id = Column(String, index=True)
    issue_type = Column(String)

    amount = Column(Float)
    status = Column(String, default="open")

    # required for analytics (aging + trends)
    created_at = Column(DateTime, default=datetime.utcnow)