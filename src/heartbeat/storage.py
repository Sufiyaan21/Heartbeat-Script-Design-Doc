import sqlite3
from pathlib import Path

from .models import DigestItem, Event
from .time_utils import utc_now_iso


SCHEMA_SQL = """
CREATE TABLE IF NOT EXISTS runs (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    run_id TEXT NOT NULL UNIQUE,
    started_at_utc TEXT NOT NULL,
    completed_at_utc TEXT,
    status TEXT NOT NULL,
    source_coverage REAL NOT NULL DEFAULT 0.0,
    notes TEXT NOT NULL DEFAULT ''
);

CREATE TABLE IF NOT EXISTS events (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    run_id TEXT NOT NULL,
    source TEXT NOT NULL,
    external_id TEXT NOT NULL,
    owner TEXT NOT NULL DEFAULT '',
    title TEXT NOT NULL,
    account TEXT NOT NULL DEFAULT '',
    event_ts TEXT NOT NULL,
    dedupe_key TEXT NOT NULL,
    payload_json TEXT NOT NULL DEFAULT '{}',
    created_at_utc TEXT NOT NULL,
    UNIQUE(source, external_id, event_ts)
);

CREATE TABLE IF NOT EXISTS digest_items (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    run_id TEXT NOT NULL,
    section TEXT NOT NULL,
    urgency_score INTEGER NOT NULL DEFAULT 0,
    urgency_bucket TEXT NOT NULL,
    owner TEXT NOT NULL DEFAULT '',
    summary TEXT NOT NULL,
    reason_codes TEXT NOT NULL DEFAULT '',
    next_action TEXT NOT NULL DEFAULT '',
    created_at_utc TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS dedupe_keys (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    dedupe_key TEXT NOT NULL UNIQUE,
    first_seen_run_id TEXT NOT NULL,
    last_seen_run_id TEXT NOT NULL,
    first_seen_utc TEXT NOT NULL,
    last_seen_utc TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS run_audit (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    run_id TEXT NOT NULL,
    source_status_json TEXT NOT NULL,
    urgent_count INTEGER NOT NULL DEFAULT 0,
    digest_count INTEGER NOT NULL DEFAULT 0,
    delivery_status TEXT NOT NULL DEFAULT '',
    created_at_utc TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS digest_feedback (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    run_id TEXT NOT NULL,
    digest_item_id INTEGER,
    label TEXT NOT NULL,
    action_completed INTEGER,
    note TEXT NOT NULL DEFAULT '',
    created_at_utc TEXT NOT NULL
);
"""


def connect_db(db_path: str) -> sqlite3.Connection:
    path = Path(db_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(path)
    conn.row_factory = sqlite3.Row
    return conn


def initialize_schema(conn: sqlite3.Connection) -> None:
    conn.executescript(SCHEMA_SQL)
    conn.commit()


def start_run(conn: sqlite3.Connection, run_id: str) -> None:
    conn.execute(
        """
        INSERT INTO runs (run_id, started_at_utc, status, source_coverage, notes)
        VALUES (?, ?, ?, ?, ?)
        """,
        (run_id, utc_now_iso(), "running", 0.0, "dry-run bootstrap"),
    )
    conn.commit()


def complete_run(
    conn: sqlite3.Connection,
    run_id: str,
    status: str,
    source_coverage: float,
    notes: str,
) -> None:
    conn.execute(
        """
        UPDATE runs
        SET completed_at_utc = ?, status = ?, source_coverage = ?, notes = ?
        WHERE run_id = ?
        """,
        (utc_now_iso(), status, source_coverage, notes, run_id),
    )
    conn.commit()


def insert_events(
    conn: sqlite3.Connection,
    run_id: str,
    events: list[Event],
    dedupe_keys: list[str],
) -> int:
    inserted = 0
    now = utc_now_iso()

    for event, dedupe_key in zip(events, dedupe_keys):
        cursor = conn.execute(
            """
            INSERT OR IGNORE INTO events (
                run_id, source, external_id, owner, title, account,
                event_ts, dedupe_key, payload_json, created_at_utc
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                run_id,
                event.source,
                event.external_id,
                event.owner,
                event.title,
                event.account,
                event.event_ts,
                dedupe_key,
                event.payload_json,
                now,
            ),
        )
        if cursor.rowcount > 0:
            inserted += 1

    conn.commit()
    return inserted


def upsert_dedupe_keys(
    conn: sqlite3.Connection,
    run_id: str,
    dedupe_keys: list[str],
) -> None:
    now = utc_now_iso()

    for key in dedupe_keys:
        conn.execute(
            """
            INSERT INTO dedupe_keys (
                dedupe_key, first_seen_run_id, last_seen_run_id, first_seen_utc, last_seen_utc
            )
            VALUES (?, ?, ?, ?, ?)
            ON CONFLICT(dedupe_key) DO UPDATE SET
                last_seen_run_id = excluded.last_seen_run_id,
                last_seen_utc = excluded.last_seen_utc
            """,
            (key, run_id, run_id, now, now),
        )

    conn.commit()


def insert_digest_items(
    conn: sqlite3.Connection,
    run_id: str,
    digest_items: list[DigestItem],
) -> int:
    inserted = 0
    now = utc_now_iso()

    for item in digest_items:
        cursor = conn.execute(
            """
            INSERT INTO digest_items (
                run_id, section, urgency_score, urgency_bucket, owner,
                summary, reason_codes, next_action, created_at_utc
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                run_id,
                item.section,
                item.urgency_score,
                item.urgency_bucket,
                item.owner,
                item.summary,
                ",".join(item.reason_codes),
                item.next_action,
                now,
            ),
        )
        if cursor.rowcount > 0:
            inserted += 1

    conn.commit()
    return inserted


def insert_run_audit(
    conn: sqlite3.Connection,
    run_id: str,
    source_status_json: str,
    urgent_count: int,
    digest_count: int,
    delivery_status: str,
) -> None:
    conn.execute(
        """
        INSERT INTO run_audit (
            run_id, source_status_json, urgent_count, digest_count, delivery_status, created_at_utc
        )
        VALUES (?, ?, ?, ?, ?, ?)
        """,
        (run_id, source_status_json, urgent_count, digest_count, delivery_status, utc_now_iso()),
    )
    conn.commit()


def insert_digest_feedback(
    conn: sqlite3.Connection,
    run_id: str,
    label: str,
    digest_item_id: int | None,
    action_completed: int | None,
    note: str,
) -> None:
    conn.execute(
        """
        INSERT INTO digest_feedback (
            run_id, digest_item_id, label, action_completed, note, created_at_utc
        )
        VALUES (?, ?, ?, ?, ?, ?)
        """,
        (run_id, digest_item_id, label, action_completed, note, utc_now_iso()),
    )
    conn.commit()


def fetch_recent_digest_items(conn: sqlite3.Connection, limit: int = 20) -> list[sqlite3.Row]:
    cursor = conn.execute(
        """
        SELECT id, run_id, urgency_bucket, urgency_score, summary, created_at_utc
        FROM digest_items
        ORDER BY id DESC
        LIMIT ?
        """,
        (limit,),
    )
    return cursor.fetchall()
