import argparse

from .config import AppConfig
from .storage import connect_db, initialize_schema, insert_digest_feedback


VALID_LABELS = {"false_positive", "false_negative", "actioned", "useful", "noise"}


def _parse_action_completed(value: str | None) -> int | None:
    if value is None:
        return None
    normalized = value.strip().lower()
    if normalized in {"1", "true", "yes", "y"}:
        return 1
    if normalized in {"0", "false", "no", "n"}:
        return 0
    raise ValueError("action_completed must be true/false")


def run() -> int:
    parser = argparse.ArgumentParser(description="Record founder feedback for digest tuning")
    parser.add_argument("--run-id", required=True, help="Run id associated with this feedback")
    parser.add_argument("--label", required=True, help="Feedback label")
    parser.add_argument("--digest-item-id", type=int, default=None, help="Optional digest item id")
    parser.add_argument("--action-completed", default=None, help="true or false")
    parser.add_argument("--note", default="", help="Optional feedback note")
    args = parser.parse_args()

    label = args.label.strip().lower()
    if label not in VALID_LABELS:
        print(f"Invalid label: {label}. Valid labels: {sorted(VALID_LABELS)}")
        return 1

    try:
        action_completed = _parse_action_completed(args.action_completed)
    except ValueError as exc:
        print(str(exc))
        return 1

    config = AppConfig.from_env()
    conn = connect_db(config.db_path)

    try:
        initialize_schema(conn)
        insert_digest_feedback(
            conn=conn,
            run_id=args.run_id,
            label=label,
            digest_item_id=args.digest_item_id,
            action_completed=action_completed,
            note=args.note.strip(),
        )
    finally:
        conn.close()

    print("feedback_saved")
    return 0


if __name__ == "__main__":
    raise SystemExit(run())
