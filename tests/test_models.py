import pytest
from datetime import date, timedelta
from src.models import Policy


def make_policy(**kwargs) -> Policy:
    defaults = dict(
        policy_id="POL-001",
        title="AML Policy",
        category="AML/BSA",
        owner="Compliance Officer",
        effective_date=date(2023, 1, 1),
        next_review_date=date.today() + timedelta(days=90),
        status="Active",
    )
    defaults.update(kwargs)
    return Policy(**defaults)


class TestPolicyDaysUntilReview:
    def test_positive_when_future(self):
        p = make_policy(next_review_date=date.today() + timedelta(days=30))
        assert p.days_until_review() == 30

    def test_negative_when_past(self):
        p = make_policy(next_review_date=date.today() - timedelta(days=10))
        assert p.days_until_review() == -10

    def test_zero_when_today(self):
        p = make_policy(next_review_date=date.today())
        assert p.days_until_review() == 0


class TestPolicyIsOverdue:
    def test_overdue_when_past_and_active(self):
        p = make_policy(next_review_date=date.today() - timedelta(days=1), status="Active")
        assert p.is_overdue()

    def test_not_overdue_when_future(self):
        p = make_policy(next_review_date=date.today() + timedelta(days=1))
        assert not p.is_overdue()

    def test_not_overdue_when_expired_status(self):
        p = make_policy(next_review_date=date.today() - timedelta(days=1), status="Expired")
        assert not p.is_overdue()


class TestPolicyIsExpiringSoon:
    def test_expiring_within_30_days(self):
        p = make_policy(next_review_date=date.today() + timedelta(days=15))
        assert p.is_expiring_soon(30)

    def test_not_expiring_when_far_out(self):
        p = make_policy(next_review_date=date.today() + timedelta(days=60))
        assert not p.is_expiring_soon(30)

    def test_not_expiring_when_overdue(self):
        p = make_policy(next_review_date=date.today() - timedelta(days=1))
        assert not p.is_expiring_soon(30)

    def test_expiring_on_exact_day(self):
        p = make_policy(next_review_date=date.today() + timedelta(days=30))
        assert p.is_expiring_soon(30)


class TestComplianceStatus:
    def test_overdue(self):
        p = make_policy(next_review_date=date.today() - timedelta(days=5), status="Active")
        assert p.compliance_status() == "Overdue"

    def test_expiring_soon(self):
        p = make_policy(next_review_date=date.today() + timedelta(days=20), status="Active")
        assert p.compliance_status() == "Expiring Soon"

    def test_current(self):
        p = make_policy(next_review_date=date.today() + timedelta(days=90), status="Active")
        assert p.compliance_status() == "Current"

    def test_inactive_status_returned_as_is(self):
        p = make_policy(status="Expired", next_review_date=date.today() - timedelta(days=5))
        assert p.compliance_status() == "Expired"

    def test_draft_status(self):
        p = make_policy(status="Draft")
        assert p.compliance_status() == "Draft"


class TestToDict:
    def test_returns_dict(self):
        p = make_policy()
        assert isinstance(p.to_dict(), dict)

    def test_contains_required_keys(self):
        p = make_policy()
        d = p.to_dict()
        for key in ["policy_id", "title", "category", "owner", "compliance_status", "days_until_review"]:
            assert key in d

    def test_compliance_status_in_dict(self):
        p = make_policy(next_review_date=date.today() + timedelta(days=90))
        assert p.to_dict()["compliance_status"] == "Current"
