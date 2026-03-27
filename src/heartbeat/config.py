import os

from dotenv import load_dotenv
from pydantic import BaseModel


class Thresholds(BaseModel):
    urgent: int = 70
    watch: int = 40
    max_items: int = 8
    max_urgent: int = 3


class AppConfig(BaseModel):
    interval_minutes: int = 30
    timezone: str = "Asia/Kolkata"
    db_path: str = "state/heartbeat.db"
    send_to_slack: bool = False
    max_digest_chars: int = 3000
    enable_active_guard: bool = True
    idle_threshold_minutes: int = 30
    enable_failure_alerts: bool = True
    enable_slack_source: bool = True
    enable_github_source: bool = False
    github_repo: str = ""
    thresholds: Thresholds = Thresholds()

    @classmethod
    def from_env(cls) -> "AppConfig":
        load_dotenv()
        return cls(
            interval_minutes=int(os.getenv("RUN_INTERVAL_MINUTES", "30")),
            timezone=os.getenv("TIMEZONE", "Asia/Kolkata"),
            db_path=os.getenv("DB_PATH", "state/heartbeat.db"),
            send_to_slack=os.getenv("ENABLE_SLACK_SEND", "false").strip().lower()
            in {"1", "true", "yes", "on"},
            max_digest_chars=int(os.getenv("MAX_DIGEST_CHARS", "3000")),
            enable_active_guard=os.getenv("ENABLE_ACTIVE_GUARD", "true").strip().lower()
            in {"1", "true", "yes", "on"},
            idle_threshold_minutes=int(os.getenv("IDLE_THRESHOLD_MINUTES", "30")),
            enable_failure_alerts=os.getenv("ENABLE_FAILURE_ALERTS", "true")
            .strip()
            .lower()
            in {"1", "true", "yes", "on"},
            enable_slack_source=os.getenv("ENABLE_SLACK_SOURCE", "true").strip().lower()
            in {"1", "true", "yes", "on"},
            enable_github_source=os.getenv("ENABLE_GITHUB_SOURCE", "false").strip().lower()
            in {"1", "true", "yes", "on"},
            github_repo=os.getenv("GITHUB_REPO", "").strip(),
            thresholds=Thresholds(
                urgent=int(os.getenv("URGENT_THRESHOLD", "70")),
                watch=int(os.getenv("WATCH_THRESHOLD", "40")),
                max_items=int(os.getenv("MAX_DIGEST_ITEMS", "8")),
                max_urgent=int(os.getenv("MAX_URGENT_ITEMS", "3")),
            ),
        )
