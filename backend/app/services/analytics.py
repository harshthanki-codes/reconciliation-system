from sqlalchemy.orm import Session
from sqlalchemy import func
from datetime import datetime
from collections import defaultdict

from ..models import Claim


def get_overview(db: Session):
    claims = db.query(Claim).all()

    total_claims = len(claims)
    open_claims = [c for c in claims if c.status != "closed"]

    return {
        "total_claims": total_claims,
        "open_claims": len(open_claims),
        "closed_claims": len([c for c in claims if c.status == "closed"]),
        "blocked_amount": sum(c.amount for c in open_claims),
        "recovered_amount": sum(c.amount for c in claims if c.status == "closed")
    }


def get_mismatch_breakdown(db: Session):
    data = (
        db.query(Claim.issue_type, func.count(Claim.id))
        .group_by(Claim.issue_type)
        .all()
    )

    return [
        {"issue_type": issue, "count": count}
        for issue, count in data
    ]


def get_claims_aging(db: Session):
    now = datetime.utcnow()

    buckets = {
        "0-7": 0,
        "8-15": 0,
        "16-30": 0,
        "30+": 0
    }

    claims = db.query(Claim).all()

    for c in claims:
        if not c.created_at:
            continue

        days = (now - c.created_at).days

        if days <= 7:
            buckets["0-7"] += 1
        elif days <= 15:
            buckets["8-15"] += 1
        elif days <= 30:
            buckets["16-30"] += 1
        else:
            buckets["30+"] += 1

    return buckets


def get_trends(db: Session):
    claims = db.query(Claim).all()

    trend = defaultdict(lambda: {"count": 0, "amount": 0})

    for c in claims:
        if not c.created_at:
            continue

        key = c.created_at.strftime("%Y-%m")

        trend[key]["count"] += 1
        trend[key]["amount"] += c.amount

    return [
        {
            "month": k,
            "claims": v["count"],
            "amount": v["amount"]
        }
        for k, v in sorted(trend.items())
    ]