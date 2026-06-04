import sqlite3
from contextlib import contextmanager
from datetime import date, datetime
from pathlib import Path
from typing import Optional

from src.models import Policy

DB_PATH = Path("data/policies.db")


def _connect(db_path: Path = DB_PATH) -> sqlite3.Connection:
    db_path.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(str(db_path))
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA journal_mode=WAL")
    return conn


@contextmanager
def get_conn(db_path: Path = DB_PATH):
    conn = _connect(db_path)
    try:
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def init_db(db_path: Path = DB_PATH) -> None:
    with get_conn(db_path) as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS policies (
                policy_id     TEXT PRIMARY KEY,
                title         TEXT NOT NULL,
                category      TEXT NOT NULL,
                owner         TEXT NOT NULL,
                effective_date     TEXT NOT NULL,
                next_review_date   TEXT NOT NULL,
                status        TEXT NOT NULL DEFAULT 'Active',
                description   TEXT DEFAULT '',
                regulatory_ref TEXT DEFAULT '',
                version       TEXT DEFAULT '1.0',
                last_updated  TEXT,
                created_at    TEXT NOT NULL
            )
        """)
        conn.execute("""
            CREATE TABLE IF NOT EXISTS review_history (
                id            INTEGER PRIMARY KEY AUTOINCREMENT,
                policy_id     TEXT NOT NULL,
                reviewed_by   TEXT NOT NULL,
                review_date   TEXT NOT NULL,
                outcome       TEXT NOT NULL,
                notes         TEXT DEFAULT '',
                new_version   TEXT,
                FOREIGN KEY (policy_id) REFERENCES policies(policy_id)
            )
        """)


def _row_to_policy(row: sqlite3.Row) -> Policy:
    return Policy(
        policy_id=row["policy_id"],
        title=row["title"],
        category=row["category"],
        owner=row["owner"],
        effective_date=date.fromisoformat(row["effective_date"]),
        next_review_date=date.fromisoformat(row["next_review_date"]),
        status=row["status"],
        description=row["description"] or "",
        regulatory_ref=row["regulatory_ref"] or "",
        version=row["version"] or "1.0",
        last_updated=date.fromisoformat(row["last_updated"]) if row["last_updated"] else None,
    )


def insert_policy(p: Policy, db_path: Path = DB_PATH) -> None:
    with get_conn(db_path) as conn:
        conn.execute("""
            INSERT INTO policies
                (policy_id, title, category, owner, effective_date, next_review_date,
                 status, description, regulatory_ref, version, last_updated, created_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            p.policy_id, p.title, p.category, p.owner,
            p.effective_date.isoformat(), p.next_review_date.isoformat(),
            p.status, p.description, p.regulatory_ref, p.version,
            p.last_updated.isoformat() if p.last_updated else None,
            datetime.now().isoformat(),
        ))


def update_policy(p: Policy, db_path: Path = DB_PATH) -> None:
    with get_conn(db_path) as conn:
        conn.execute("""
            UPDATE policies SET
                title=?, category=?, owner=?, effective_date=?, next_review_date=?,
                status=?, description=?, regulatory_ref=?, version=?, last_updated=?
            WHERE policy_id=?
        """, (
            p.title, p.category, p.owner,
            p.effective_date.isoformat(), p.next_review_date.isoformat(),
            p.status, p.description, p.regulatory_ref, p.version,
            p.last_updated.isoformat() if p.last_updated else None,
            p.policy_id,
        ))


def delete_policy(policy_id: str, db_path: Path = DB_PATH) -> None:
    with get_conn(db_path) as conn:
        conn.execute("DELETE FROM policies WHERE policy_id=?", (policy_id,))
        conn.execute("DELETE FROM review_history WHERE policy_id=?", (policy_id,))


def get_all_policies(db_path: Path = DB_PATH) -> list[Policy]:
    with get_conn(db_path) as conn:
        rows = conn.execute("SELECT * FROM policies ORDER BY next_review_date ASC").fetchall()
    return [_row_to_policy(r) for r in rows]


def get_policy(policy_id: str, db_path: Path = DB_PATH) -> Optional[Policy]:
    with get_conn(db_path) as conn:
        row = conn.execute("SELECT * FROM policies WHERE policy_id=?", (policy_id,)).fetchone()
    return _row_to_policy(row) if row else None


def policy_id_exists(policy_id: str, db_path: Path = DB_PATH) -> bool:
    with get_conn(db_path) as conn:
        row = conn.execute("SELECT 1 FROM policies WHERE policy_id=?", (policy_id,)).fetchone()
    return row is not None


def add_review(policy_id: str, reviewed_by: str, outcome: str,
               notes: str = "", new_version: Optional[str] = None,
               db_path: Path = DB_PATH) -> None:
    today = date.today().isoformat()
    with get_conn(db_path) as conn:
        conn.execute("""
            INSERT INTO review_history (policy_id, reviewed_by, review_date, outcome, notes, new_version)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (policy_id, reviewed_by, today, outcome, notes, new_version))


def get_review_history(policy_id: str, db_path: Path = DB_PATH) -> list[dict]:
    with get_conn(db_path) as conn:
        rows = conn.execute(
            "SELECT * FROM review_history WHERE policy_id=? ORDER BY review_date DESC",
            (policy_id,)
        ).fetchall()
    return [dict(r) for r in rows]
