from sqlalchemy.orm import Session
from app.models import Claim


VALID_TRANSITIONS = {
    "open": ["under_review"],
    "under_review": ["approved", "rejected"],
    "approved": ["closed"],
    "rejected": ["closed"],
    "closed": []
}


def serialize_claim(claim: Claim):
    return {
        "claim_id": claim.claim_id,
        "invoice_id": claim.invoice_id,
        "issue_type": claim.issue_type,
        "amount": claim.amount,
        "status": claim.status,
        "created_at": claim.created_at
    }


def create_claim(db: Session, invoice_id: str, issue_type: str, amount: float):
    # prevent duplicates per invoice + issue_type
    existing = (
        db.query(Claim)
        .filter(
            Claim.invoice_id == invoice_id,
            Claim.issue_type == issue_type
        )
        .first()
    )

    if existing:
        return serialize_claim(existing)

    claim = Claim(
        claim_id=f"CLM{invoice_id}{issue_type[:3].upper()}",
        invoice_id=invoice_id,
        issue_type=issue_type,
        amount=amount,
        status="open"
    )

    db.add(claim)
    db.commit()
    db.refresh(claim)

    return serialize_claim(claim)


def get_claims(db: Session):
    claims = db.query(Claim).all()
    return [serialize_claim(c) for c in claims]


def update_claim_status(db: Session, claim_id: str, new_status: str):
    claim = (
        db.query(Claim)
        .filter(Claim.claim_id == claim_id)
        .first()
    )

    if not claim:
        raise ValueError("Claim not found")

    current_status = claim.status

    if new_status not in VALID_TRANSITIONS[current_status]:
        raise ValueError(
            f"Invalid transition from {current_status} to {new_status}"
        )

    claim.status = new_status
    db.commit()
    db.refresh(claim)

    return serialize_claim(claim)