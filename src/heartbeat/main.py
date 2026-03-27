"""Starter entrypoint for HeartBeat MVP.

This is intentionally minimal to anchor the implementation phases.
"""

import json
import uuid

from .config import AppConfig
from .dedupe import build_dedupe_key
from .formatter import format_digest
from .notifications import notify_connector_failures
from .observability import log_run_event
from .pipeline import collect_events
from .scoring import ScoringConfig, score_events
from .sender_slack import send_to_slack
from .storage import (
    complete_run,
    connect_db,
    initialize_schema,
    insert_digest_items,
    insert_events,
    insert_run_audit,
    start_run,
    upsert_dedupe_keys,
)


def run_dry() -> None:
    config = AppConfig.from_env()
    run_id = str(uuid.uuid4())
    conn = connect_db(config.db_path)
    log_run_event(run_id, "run_started", {"interval_minutes": config.interval_minutes})

    try:
        initialize_schema(conn)
        start_run(conn, run_id)

        collection = collect_events(window_minutes=config.interval_minutes, config=config)
        failed_sources = [
            source_status["source"]
            for source_status in collection.source_statuses
            if not source_status.get("success", False)
        ]
        if failed_sources:
            log_run_event(run_id, "connector_failures", {"failed_sources": failed_sources})

        dedupe_keys = [build_dedupe_key(event) for event in collection.events]
        inserted_events = insert_events(conn, run_id, collection.events, dedupe_keys)
        upsert_dedupe_keys(conn, run_id, dedupe_keys)

        scoring_config = ScoringConfig(
            urgent_threshold=config.thresholds.urgent,
            watch_threshold=config.thresholds.watch,
            max_items=config.thresholds.max_items,
            max_urgent=config.thresholds.max_urgent,
        )
        digest_items = score_events(collection.events, scoring_config)
        inserted_digest_items = insert_digest_items(conn, run_id, digest_items)

        digest_text = format_digest(run_id, digest_items)
        if len(digest_text) > config.max_digest_chars:
            digest_text = digest_text[: config.max_digest_chars - 3] + "..."

        send_note = "send_skipped"
        if config.send_to_slack:
            sent, send_result = send_to_slack(digest_text)
            send_note = "sent" if sent else f"send_failed:{send_result}"

        alert_note = "alert_skipped"
        if config.send_to_slack and config.enable_failure_alerts and failed_sources:
            alert_sent, alert_result = notify_connector_failures(run_id, failed_sources)
            alert_note = "alert_sent" if alert_sent else f"alert_failed:{alert_result}"

        source_coverage = 0.0
        if collection.attempted_sources > 0:
            source_coverage = collection.successful_sources / collection.attempted_sources

        urgent_count = len([item for item in digest_items if item.urgency_bucket == "urgent"])
        insert_run_audit(
            conn,
            run_id=run_id,
            source_status_json=json.dumps(collection.source_statuses, ensure_ascii=True),
            urgent_count=urgent_count,
            digest_count=len(digest_items),
            delivery_status=f"{send_note}|{alert_note}",
        )

        log_run_event(
            run_id,
            "run_summary",
            {
                "events_inserted": inserted_events,
                "digest_items_inserted": inserted_digest_items,
                "source_coverage": source_coverage,
                "delivery": send_note,
                "alert": alert_note,
            },
        )

        complete_run(
            conn,
            run_id=run_id,
            status="success",
            source_coverage=source_coverage,
            notes=(
                "phase2 connector run successful; "
                f"events_inserted={inserted_events}; "
                f"digest_items_inserted={inserted_digest_items}; "
                f"sources={collection.successful_sources}/{collection.attempted_sources}; "
                f"delivery={send_note}; "
                f"alerts={alert_note}"
            ),
        )
    finally:
        conn.close()

    print(f"Heartbeat dry run completed. run_id={run_id}")


if __name__ == "__main__":
    run_dry()
