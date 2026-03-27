import json
import os
import re
import time
from datetime import datetime, timezone

import requests

from .base import ConnectorFetchError, SourceConnector
from ..models import Event


def _is_digest_template_message(text: str) -> bool:
    normalized = text.strip().lower()
    return (
        normalized.startswith("heartbeat digest")
        or ("top actions" in normalized and "sections" in normalized)
    )


def _normalize_line(text: str) -> str:
    compact = " ".join(text.strip().split())
    # Remove common leading list markers like "1.", "-", "*".
    compact = re.sub(r"^(?:\d+\.|[-*])\s+", "", compact)
    return compact.strip()


def _split_message_chunks(text: str) -> list[str]:
    lines = [_normalize_line(line) for line in text.splitlines() if line.strip()]
    lines = [line for line in lines if line]
    if not lines:
        return []

    # If user sent a numbered/bulleted multi-line block, split into separate events.
    if len(lines) > 1:
        return lines

    return [lines[0]]


class SlackConnector(SourceConnector):
    name = "slack"

    def fetch_events(self, window_minutes: int) -> list[Event]:
        token = os.getenv("SLACK_BOT_TOKEN", "").strip()
        channel_id = os.getenv("SLACK_CHANNEL_OR_USER_ID", "").strip()

        if not token:
            raise ConnectorFetchError(self.name, "missing_token")
        if not channel_id:
            raise ConnectorFetchError(self.name, "missing_channel_id")
        if channel_id.startswith("http"):
            raise ConnectorFetchError(self.name, "invalid_channel_id_format")

        oldest = str(datetime.now(timezone.utc).timestamp() - (window_minutes * 60))
        headers = {"Authorization": f"Bearer {token}"}
        params = {"channel": channel_id, "limit": 100, "oldest": oldest}

        payload = None
        for attempt in range(2):
            try:
                response = requests.get(
                    "https://slack.com/api/conversations.history",
                    headers=headers,
                    params=params,
                    timeout=15,
                )
                response.raise_for_status()
                payload = response.json()
                break
            except requests.RequestException:
                if attempt == 1:
                    raise ConnectorFetchError(self.name, "network_request_failed")
                time.sleep(2**attempt)

        if not payload:
            raise ConnectorFetchError(self.name, "empty_response_payload")

        if not payload.get("ok"):
            reason = payload.get("error", "slack_api_error")
            raise ConnectorFetchError(self.name, f"api_error:{reason}")

        events: list[Event] = []
        for msg in payload.get("messages", []):
            # Skip system and bot-subtype messages to reduce digest noise.
            if msg.get("subtype"):
                continue

            # Skip bot/app-authored messages to avoid self-ingestion loops.
            if msg.get("bot_id") or msg.get("app_id"):
                continue

            ts = msg.get("ts")
            if not ts:
                continue

            text = (msg.get("text") or "").strip()
            if not text:
                continue

            # Skip previously posted digest content if it appears in channel history.
            if _is_digest_template_message(text):
                continue

            chunks = _split_message_chunks(text)
            if not chunks:
                continue

            user_id = msg.get("user", "unknown")
            try:
                ts_iso = datetime.fromtimestamp(float(ts), tz=timezone.utc).isoformat()
            except (TypeError, ValueError):
                ts_iso = datetime.now(timezone.utc).isoformat()

            for index, chunk in enumerate(chunks):
                chunk_external_id = f"{channel_id}:{ts}:{index}"
                events.append(
                    Event(
                        source=self.name,
                        external_id=chunk_external_id,
                        title=chunk[:180],
                        owner=user_id,
                        event_ts=ts_iso,
                        account="",
                        payload_json=json.dumps(
                            {
                                "channel": channel_id,
                                "thread_ts": msg.get("thread_ts"),
                                "reply_count": msg.get("reply_count", 0),
                                "reactions": msg.get("reactions", []),
                                "chunk_index": index,
                                "chunk_count": len(chunks),
                            }
                        ),
                    )
                )

        return events
