import pytest
import tempfile
from datetime import date, timedelta
from pathlib import Path

from src.database import (
    init_db, insert_policy, get_all_policies, get_policy,
    update_policy, delete_policy, policy_id_exists, add_review, get_review_history,
)
from src.models import Policy


@pytest.fixture
def tmp_db(tmp_path):
    db_path = tmp_path / "test.db"
    init_db(db_path)
    return db_path


def sample_policy(pid="POL-001") -> Policy:
    return Policy(
        policy_id=pid,
        title="AML Policy",
        category="AML/BSA",
        owner="Compliance Officer",
        effective_date=date(2023, 1, 1),
        next_review_date=date.today() + timedelta(days=90),
        status="Active",
        description="Core AML policy",
        regulatory_ref="BSA",
        version="1.0",
    )


class TestInitDb:
    def test_creates_tables(self, tmp_db):
        from src.database import get_conn
        with get_conn(tmp_db) as conn:
            tables = conn.execute("SELECT name FROM sqlite_master WHERE type='table'").fetchall()
            names = [t["name"] for t in tables]
        assert "policies" in names
        assert "review_history" in names

    def test_idempotent(self, tmp_db):
        init_db(tmp_db)
        init_db(tmp_db)


class TestInsertAndGet:
    def test_insert_and_retrieve(self, tmp_db):
        p = sample_policy()
        insert_policy(p, tmp_db)
        result = get_policy("POL-001", tmp_db)
        assert result is not None
        assert result.title == "AML Policy"
        assert result.category == "AML/BSA"

    def test_get_nonexistent_returns_none(self, tmp_db):
        assert get_policy("NOTEXIST", tmp_db) is None

    def test_get_all_empty(self, tmp_db):
        assert get_all_policies(tmp_db) == []

    def test_get_all_returns_all(self, tmp_db):
        insert_policy(sample_policy("P001"), tmp_db)
        insert_policy(sample_policy("P002"), tmp_db)
        insert_policy(sample_policy("P003"), tmp_db)
        assert len(get_all_policies(tmp_db)) == 3


class TestPolicyIdExists:
    def test_returns_true_when_exists(self, tmp_db):
        insert_policy(sample_policy(), tmp_db)
        assert policy_id_exists("POL-001", tmp_db)

    def test_returns_false_when_not_exists(self, tmp_db):
        assert not policy_id_exists("GHOST", tmp_db)


class TestUpdatePolicy:
    def test_update_title(self, tmp_db):
        p = sample_policy()
        insert_policy(p, tmp_db)
        p.title = "Updated AML Policy"
        update_policy(p, tmp_db)
        result = get_policy("POL-001", tmp_db)
        assert result.title == "Updated AML Policy"

    def test_update_status(self, tmp_db):
        p = sample_policy()
        insert_policy(p, tmp_db)
        p.status = "Under Review"
        update_policy(p, tmp_db)
        result = get_policy("POL-001", tmp_db)
        assert result.status == "Under Review"


class TestDeletePolicy:
    def test_delete_removes_policy(self, tmp_db):
        insert_policy(sample_policy(), tmp_db)
        delete_policy("POL-001", tmp_db)
        assert get_policy("POL-001", tmp_db) is None

    def test_delete_nonexistent_no_error(self, tmp_db):
        delete_policy("NOTEXIST", tmp_db)


class TestReviewHistory:
    def test_add_and_get_review(self, tmp_db):
        insert_policy(sample_policy(), tmp_db)
        add_review("POL-001", "John Doe", "No Changes — Reaffirmed", "Looks good", "1.0", tmp_db)
        history = get_review_history("POL-001", tmp_db)
        assert len(history) == 1
        assert history[0]["reviewed_by"] == "John Doe"

    def test_multiple_reviews(self, tmp_db):
        insert_policy(sample_policy(), tmp_db)
        add_review("POL-001", "Alice", "No Changes — Reaffirmed", db_path=tmp_db)
        add_review("POL-001", "Bob", "Minor Updates — Version Bumped", db_path=tmp_db)
        history = get_review_history("POL-001", tmp_db)
        assert len(history) == 2

    def test_empty_history(self, tmp_db):
        insert_policy(sample_policy(), tmp_db)
        assert get_review_history("POL-001", tmp_db) == []
