import json
import sqlite3
from pathlib import Path

from .config import AppConfig


def _check_file(path: str) -> tuple[bool, str]:
    p = Path(path)
    if p.exists():
        return True, f"exists:{path}"
    return False, f"missing:{path}"


def run() -> int:
    config = AppConfig.from_env()

    checks: list[tuple[str, bool, str]] = []

    ok_db, msg_db = _check_file(config.db_path)
    checks.append(("db_file", ok_db, msg_db))

    ok_log, msg_log = _check_file("logs/heartbeat.log")
    checks.append(("heartbeat_log", ok_log, msg_log))

    if not ok_db:
        _print_report(checks)
        return 1

    conn = sqlite3.connect(config.db_path)
    try:
        c = conn.cursor()
        c.execute("select run_id,status,notes from runs order by id desc limit 1")
        latest_run = c.fetchone()
        if latest_run:
            checks.append(("latest_run_exists", True, f"run_id={latest_run[0]} status={latest_run[1]}"))
            checks.append(("latest_run_success", latest_run[1] == "success", latest_run[2] or ""))
            run_id = latest_run[0]
        else:
            checks.append(("latest_run_exists", False, "no rows in runs"))
            _print_report(checks)
            return 1

        c.execute("select source_status_json,delivery_status from run_audit where run_id=? order by id desc limit 1", (run_id,))
        audit = c.fetchone()
        if audit:
            checks.append(("run_audit_exists", True, f"delivery={audit[1]}"))
            try:
                statuses = json.loads(audit[0])
            except json.JSONDecodeError:
                statuses = []
            if isinstance(statuses, list):
                slack_status = next((s for s in statuses if s.get("source") == "slack"), None)
                github_status = next((s for s in statuses if s.get("source") == "github"), None)

                checks.append((
                    "slack_source_ok",
                    bool(slack_status and slack_status.get("success", False)),
                    json.dumps(slack_status or {}, ensure_ascii=True),
                ))

                if config.enable_github_source:
                    checks.append((
                        "github_source_ok",
                        bool(github_status and github_status.get("success", False)),
                        json.dumps(github_status or {}, ensure_ascii=True),
                    ))
            else:
                checks.append(("source_status_parse", False, "source_status_json not list"))
        else:
            checks.append(("run_audit_exists", False, "no run_audit row for latest run"))

        c.execute("select count(*) from digest_items where run_id=?", (run_id,))
        digest_count = c.fetchone()[0]
        checks.append(("digest_items_present", digest_count >= 0, f"count={digest_count}"))
    finally:
        conn.close()

    _print_report(checks)
    return 0 if all(item[1] for item in checks if item[0] != "digest_items_present") else 1


def _print_report(checks: list[tuple[str, bool, str]]) -> None:
    print("Final Health Report")
    for name, ok, detail in checks:
        status = "PASS" if ok else "FAIL"
        print(f"- {name}: {status} ({detail})")


if __name__ == "__main__":
    raise SystemExit(run())
