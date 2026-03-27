import json
from dataclasses import dataclass
from pathlib import Path

from .config import AppConfig
from .time_utils import utc_now_iso

from .connectors.base import ConnectorFetchError
from .connectors.github import GitHubConnector
from .connectors.slack import SlackConnector
from .models import Event


@dataclass
class CollectionResult:
    events: list[Event]
    attempted_sources: int
    successful_sources: int
    source_statuses: list[dict]


def collect_events(window_minutes: int, config: AppConfig | None = None) -> CollectionResult:
    config = config or AppConfig.from_env()

    connectors = []
    if config.enable_slack_source:
        connectors.append(SlackConnector())
    if config.enable_github_source:
        connectors.append(GitHubConnector())

    events: list[Event] = []
    successful_sources = 0
    source_statuses: list[dict] = []

    for connector in connectors:
        try:
            raw_events = connector.fetch_events(window_minutes)
            source_events = [event for event in raw_events if isinstance(event, Event)]
            malformed_count = len(raw_events) - len(source_events)
            if malformed_count > 0:
                _append_dead_letter(
                    {
                        "ts": utc_now_iso(),
                        "source": connector.name,
                        "reason": "malformed_event_type",
                        "count": malformed_count,
                    }
                )

            successful_sources += 1
            source_statuses.append(
                {
                    "source": connector.name,
                    "success": True,
                    "error": "",
                    "event_count": len(source_events),
                    "malformed_count": malformed_count,
                }
            )
        except ConnectorFetchError as exc:
            source_events = []
            source_statuses.append(
                {
                    "source": connector.name,
                    "success": False,
                    "error": exc.reason,
                    "event_count": 0,
                    "malformed_count": 0,
                }
            )
        except Exception:
            source_events = []
            source_statuses.append(
                {
                    "source": connector.name,
                    "success": False,
                    "error": "unexpected_exception",
                    "event_count": 0,
                    "malformed_count": 0,
                }
            )
        events.extend(source_events)

    return CollectionResult(
        events=events,
        attempted_sources=len(connectors),
        successful_sources=successful_sources,
        source_statuses=source_statuses,
    )


def _append_dead_letter(record: dict) -> None:
    path = Path("logs/dead_letters.jsonl")
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a", encoding="utf-8") as f:
        f.write(json.dumps(record, ensure_ascii=True) + "\n")
