import json
from pathlib import Path

from .time_utils import utc_now_iso


def log_run_event(run_id: str, event: str, payload: dict) -> None:
    log_path = Path("logs/heartbeat.log")
    log_path.parent.mkdir(parents=True, exist_ok=True)

    record = {
        "ts": utc_now_iso(),
        "run_id": run_id,
        "event": event,
        "payload": payload,
    }

    with log_path.open("a", encoding="utf-8") as f:
        f.write(json.dumps(record, ensure_ascii=True) + "\n")
