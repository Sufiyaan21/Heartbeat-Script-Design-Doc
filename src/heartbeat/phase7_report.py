import argparse
from collections import Counter

from .config import AppConfig
from .storage import connect_db, fetch_recent_digest_items, initialize_schema


def run() -> int:
    parser = argparse.ArgumentParser(description="Phase 7 tuning report")
    parser.add_argument("--window-days", type=int, default=7)
    parser.add_argument("--recent-items", type=int, default=20)
    args = parser.parse_args()

    config = AppConfig.from_env()
    conn = connect_db(config.db_path)

    try:
        initialize_schema(conn)
        feedback_rows = conn.execute(
            """
            SELECT label, action_completed, note, created_at_utc
            FROM digest_feedback
            WHERE created_at_utc >= datetime('now', ?)
            ORDER BY id DESC
            """,
            (f"-{args.window_days} days",),
        ).fetchall()

        recent_items = fetch_recent_digest_items(conn, limit=args.recent_items)
        urgent_rows = conn.execute(
            """
            SELECT summary
            FROM digest_items
            WHERE urgency_bucket = 'urgent'
            ORDER BY id DESC
            LIMIT 200
            """
        ).fetchall()
    finally:
        conn.close()

    labels = Counter([row[0] for row in feedback_rows])
    total_feedback = len(feedback_rows)
    false_positive = labels.get("false_positive", 0)
    false_negative = labels.get("false_negative", 0)

    completion_rows = [row for row in feedback_rows if row[1] is not None]
    completed_count = sum(1 for row in completion_rows if row[1] == 1)
    completion_rate = (completed_count / len(completion_rows) * 100.0) if completion_rows else 0.0

    urgent_counter = Counter([row[0] for row in urgent_rows if row[0]])
    repeated_urgent = [(k, v) for k, v in urgent_counter.items() if v > 1][:5]

    print("Phase 7 Tuning Report")
    print(f"WindowDays: {args.window_days}")
    print(f"TotalFeedback: {total_feedback}")
    print(f"FalsePositive: {false_positive}")
    print(f"FalseNegative: {false_negative}")
    print(f"ActionCompletionRate: {completion_rate:.1f}%")
    print(f"RecentDigestItems: {len(recent_items)}")

    if repeated_urgent:
        print("RepeatedUrgentRoots:")
        for summary, count in repeated_urgent:
            print(f"- {count}x {summary}")
    else:
        print("RepeatedUrgentRoots: none")

    print("Recommendations:")
    if total_feedback == 0:
        print("- Collect at least 10 feedback records before changing thresholds")
    else:
        fp_rate = false_positive / total_feedback
        fn_rate = false_negative / total_feedback

        if fp_rate > 0.30:
            print(f"- Consider increasing URGENT_THRESHOLD from {config.thresholds.urgent} to {config.thresholds.urgent + 5}")
        if fn_rate > 0.20:
            print(f"- Consider lowering WATCH_THRESHOLD from {config.thresholds.watch} to {max(20, config.thresholds.watch - 5)}")
        if completion_rate < 40 and total_feedback >= 5:
            print("- Action completion is low; tighten low-signal filters and reduce digest length")
        if fp_rate <= 0.30 and fn_rate <= 0.20:
            print("- Keep thresholds unchanged for now")

    return 0


if __name__ == "__main__":
    raise SystemExit(run())
