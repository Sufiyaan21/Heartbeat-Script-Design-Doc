from dataclasses import dataclass


@dataclass(frozen=True)
class Event:
    source: str
    external_id: str
    title: str
    owner: str
    event_ts: str
    account: str = ""
    payload_json: str = "{}"


@dataclass(frozen=True)
class DigestItem:
    section: str
    urgency_score: int
    urgency_bucket: str
    owner: str
    summary: str
    reason_codes: list[str]
    next_action: str
