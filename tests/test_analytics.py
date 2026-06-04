import pytest
from datetime import date, timedelta
from src.models import Policy
from src.analytics import (
    summary_stats, by_category, by_status, upcoming_reviews, overdue_policies,
)


def make_policy(pid, days_until_review=90, status="Active", category="AML/BSA") -> Policy:
    return Policy(
        policy_id=pid,
        title=f"Policy {pid}",
        category=category,
        owner="Owner",
        effective_date=date(2023, 1, 1),
        next_review_date=date.today() + timedelta(days=days_until_review),
        status=status,
    )


POLICIES = [
    make_policy("P001", days_until_review=90),
    make_policy("P002", days_until_review=20),
    make_policy("P003", days_until_review=-5),
    make_policy("P004", days_until_review=200),
    make_policy("P005", days_until_review=-10),
    make_policy("P006", days_until_review=90, status="Expired"),
]


class TestSummaryStats:
    def test_total_count(self):
        stats = summary_stats(POLICIES)
        assert stats["total"] == 6

    def test_active_count(self):
        stats = summary_stats(POLICIES)
        assert stats["active"] == 5

    def test_overdue_count(self):
        stats = summary_stats(POLICIES)
        assert stats["overdue"] == 2

    def test_expiring_soon_count(self):
        stats = summary_stats(POLICIES)
        assert stats["expiring_soon"] == 1

    def test_empty_list(self):
        stats = summary_stats([])
        assert stats["total"] == 0
        assert stats["overdue_pct"] == 0.0


class TestByCategory:
    def test_counts_by_category(self):
        policies = [
            make_policy("A", category="AML/BSA"),
            make_policy("B", category="AML/BSA"),
            make_policy("C", category="KYC/CDD"),
        ]
        result = by_category(policies)
        assert result["AML/BSA"] == 2
        assert result["KYC/CDD"] == 1

    def test_empty(self):
        assert by_category([]) == {}


class TestByStatus:
    def test_counts_compliance_status(self):
        result = by_status(POLICIES)
        assert isinstance(result, dict)
        assert result.get("Overdue", 0) == 2

    def test_includes_non_active(self):
        result = by_status(POLICIES)
        assert "Expired" in result


class TestUpcomingReviews:
    def test_returns_only_within_window(self):
        result = upcoming_reviews(POLICIES, days=30)
        assert all(0 <= p.days_until_review() <= 30 for p in result)

    def test_sorted_by_date(self):
        result = upcoming_reviews(POLICIES, days=365)
        dates = [p.next_review_date for p in result]
        assert dates == sorted(dates)

    def test_excludes_overdue(self):
        result = upcoming_reviews(POLICIES, days=30)
        assert all(not p.is_overdue() for p in result)

    def test_empty(self):
        assert upcoming_reviews([], days=30) == []


class TestOverduePolicies:
    def test_returns_only_overdue(self):
        result = overdue_policies(POLICIES)
        assert all(p.is_overdue() for p in result)
        assert len(result) == 2

    def test_sorted_by_date(self):
        result = overdue_policies(POLICIES)
        dates = [p.next_review_date for p in result]
        assert dates == sorted(dates)

    def test_empty(self):
        assert overdue_policies([]) == []
