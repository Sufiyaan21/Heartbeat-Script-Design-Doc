from datetime import datetime, timezone

from .base import SourceConnector
from ..models import Event


class CRMConnector(SourceConnector):
    name = "crm"

    def fetch_events(self, window_minutes: int) -> list[Event]:
        # Placeholder until CRM MCP/API is wired.
        now = datetime.now(timezone.utc).isoformat()
        return [
            Event(
                source=self.name,
                external_id="dry-crm-001",
                title="Renewal opportunity stalled for 3 days",
                owner="bd-lead",
                event_ts=now,
                account="sample-account",
            )
        ]
