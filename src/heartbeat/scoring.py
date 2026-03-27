import json
from dataclasses import dataclass
from datetime import datetime, timezone

from .models import DigestItem, Event


@dataclass(frozen=True)
class ScoringConfig:
    urgent_threshold: int
    watch_threshold: int
    max_items: int
    max_urgent: int


HIGH_IMPACT_TERMS = {
    "client",
    "contract",
    "renewal",
    "invoice",
    "escalation",
    "sla",
    "stripe",
    "checkout",
    "payment",
    "privacy",
    "legal",
    "deployment",
    "pull request",
    "pr #",
    "code review",
}
TIME_CRITICAL_TERMS = {
    "urgent",
    "asap",
    "today",
    "tomorrow",
    "eod",
    "deadline",
    "blocker",
    "delayed",
    "expired",
    "paused",
    "broken",
    "stale",
    "needs-review",
}
NEGATIVE_SIGNAL_TERMS = {
    "blocked",
    "delay",
    "risk",
    "issue",
    "stuck",
    "frustrated",
    "failed",
    "broken",
    "expired",
    "outage",
    "downtime",
    "paused",
    "concern",
    "blocked",
    "stale",
    "review risk",
}
LOW_SIGNAL_EXACT = {
    "hi",
    "hello",
    "hey",
    "ok",
    "okay",
    "thanks",
    "thank you",
    "gm",
    "gn",
}
LOW_SIGNAL_CONTAINS = {
    "how are you",
    "how is your health",
    "good morning",
    "good night",
}


def score_events(events: list[Event], config: ScoringConfig) -> list[DigestItem]:
    digest_items: list[DigestItem] = []

    for event in events:
        if _is_low_signal_text(event.title):
            continue
        digest_items.append(_score_single_event(event, config))

    digest_items.sort(key=lambda x: x.urgency_score, reverse=True)

    urgent_items = [item for item in digest_items if item.urgency_bucket == "urgent"][: config.max_urgent]
    non_urgent_items = [item for item in digest_items if item.urgency_bucket != "urgent"]

    final_items = urgent_items + non_urgent_items
    return final_items[: config.max_items]


def _score_single_event(event: Event, config: ScoringConfig) -> DigestItem:
    text = event.title.lower()
    reason_codes: list[str] = []

    impact = 3
    if any(term in text for term in HIGH_IMPACT_TERMS):
        impact = 8
        reason_codes.append("HIGH_IMPACT_CONTEXT")

    time_sensitivity = 3
    if any(term in text for term in TIME_CRITICAL_TERMS):
        time_sensitivity = 8
        reason_codes.append("TIME_CRITICAL_LANGUAGE")

    age_minutes = _minutes_since(event.event_ts)
    if age_minutes >= 120:
        time_sensitivity = min(10, time_sensitivity + 1)
        reason_codes.append("AGING_SIGNAL")

    confidence = 4 if event.source == "slack" else 6
    payload = _safe_json_loads(event.payload_json)
    if payload.get("reply_count", 0) > 0:
        confidence = min(10, confidence + 1)
        reason_codes.append("THREAD_ACTIVITY")

    if any(term in text for term in NEGATIVE_SIGNAL_TERMS):
        confidence = min(10, confidence + 1)
        reason_codes.append("NEGATIVE_SIGNAL")

    # Weighted score keeps low-signal updates low while allowing critical language
    # to cross urgent thresholds in a single run window.
    score = int((impact * 0.40 + time_sensitivity * 0.35 + confidence * 0.25) * 10)
    if (
        "HIGH_IMPACT_CONTEXT" in reason_codes
        and "TIME_CRITICAL_LANGUAGE" in reason_codes
        and "NEGATIVE_SIGNAL" in reason_codes
    ):
        score = min(100, score + 10)

    bucket = _bucket_for_score(score, config)

    if not reason_codes:
        reason_codes.append("GENERAL_UPDATE")

    return DigestItem(
        section=_section_for_text(text),
        urgency_score=score,
        urgency_bucket=bucket,
        owner=event.owner,
        summary=event.title,
        reason_codes=reason_codes,
        next_action=_next_action_for_bucket(bucket, event.source),
    )


def _safe_json_loads(raw: str) -> dict:
    try:
        data = json.loads(raw)
        if isinstance(data, dict):
            return data
    except json.JSONDecodeError:
        return {}
    return {}


def _bucket_for_score(score: int, config: ScoringConfig) -> str:
    if score >= config.urgent_threshold:
        return "urgent"
    if score >= config.watch_threshold:
        return "watch"
    return "info"


def _section_for_text(text: str) -> str:
    if any(
        term in text
        for term in {
            "timeline",
            "milestone",
            "delivery",
            "release",
            "deadline",
            "pull request",
            "code review",
            "stale",
            "blocked",
        }
    ):
        return "delivery-risk"
    if any(term in text for term in {"frustrated", "blocked", "escalation", "urgent"}):
        return "conversation-signals"
    if any(term in text for term in {"renewal", "invoice", "deal", "proposal"}):
        return "business-pulse"
    return "client-risk"


def _next_action_for_bucket(bucket: str, source: str) -> str:
    if bucket == "urgent":
        if source == "slack":
            return "Reply in-thread and assign owner within 30 minutes"
        return "Acknowledge and assign owner within 30 minutes"
    if bucket == "watch":
        return "Monitor next run and set owner if unresolved"
    return "Track trend only"


def _minutes_since(ts_iso: str) -> int:
    try:
        dt = datetime.fromisoformat(ts_iso)
    except ValueError:
        return 0

    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=timezone.utc)

    delta = datetime.now(timezone.utc) - dt.astimezone(timezone.utc)
    return max(0, int(delta.total_seconds() // 60))


def _is_low_signal_text(text: str) -> bool:
    normalized = " ".join(text.lower().split())
    if not normalized:
        return True

    if normalized in LOW_SIGNAL_EXACT:
        return True

    if any(term in normalized for term in LOW_SIGNAL_CONTAINS):
        return True

    # Short informal messages are usually low-value for founder digest.
    if len(normalized) <= 12 and all(ch.isalnum() or ch.isspace() for ch in normalized):
        return True

    return False
