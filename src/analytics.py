from collections import Counter
from datetime import date

from src.models import Policy


def summary_stats(policies: list[Policy]) -> dict:
    total = len(policies)
    overdue = sum(1 for p in policies if p.is_overdue())
    expiring = sum(1 for p in policies if p.is_expiring_soon(30) and not p.is_overdue())
    current = sum(1 for p in policies if p.compliance_status() == "Current")
    active = sum(1 for p in policies if p.status == "Active")

    return {
        "total": total,
        "active": active,
        "overdue": overdue,
        "expiring_soon": expiring,
        "current": current,
        "overdue_pct": round(overdue / active * 100, 1) if active else 0.0,
        "current_pct": round(current / active * 100, 1) if active else 0.0,
    }


def by_category(policies: list[Policy]) -> dict[str, int]:
    return dict(Counter(p.category for p in policies))


def by_status(policies: list[Policy]) -> dict[str, int]:
    return dict(Counter(p.compliance_status() for p in policies))


def by_owner(policies: list[Policy]) -> dict[str, int]:
    return dict(Counter(p.owner for p in policies))


def upcoming_reviews(policies: list[Policy], days: int = 60) -> list[Policy]:
    today = date.today()
    return sorted(
        [p for p in policies if 0 <= p.days_until_review() <= days and p.status == "Active"],
        key=lambda p: p.next_review_date,
    )


def overdue_policies(policies: list[Policy]) -> list[Policy]:
    return sorted(
        [p for p in policies if p.is_overdue()],
        key=lambda p: p.next_review_date,
    )
