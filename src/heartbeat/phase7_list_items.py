from .config import AppConfig
from .storage import connect_db, fetch_recent_digest_items, initialize_schema


def run() -> int:
    config = AppConfig.from_env()
    conn = connect_db(config.db_path)

    try:
        initialize_schema(conn)
        rows = fetch_recent_digest_items(conn, limit=20)
    finally:
        conn.close()

    print("Recent Digest Items")
    for row in rows:
        print(
            f"id={row['id']} run_id={row['run_id']} bucket={row['urgency_bucket']} "
            f"score={row['urgency_score']} summary={row['summary']}"
        )

    return 0


if __name__ == "__main__":
    raise SystemExit(run())
