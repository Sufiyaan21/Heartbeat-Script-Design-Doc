import hashlib

from .models import Event


def build_dedupe_key(event: Event) -> str:
    """Build a deterministic event key used to suppress unchanged duplicates."""
    raw = "|".join(
        [
            event.source.strip().lower(),
            event.external_id.strip().lower(),
            event.title.strip().lower(),
            event.event_ts.strip(),
        ]
    )
    return hashlib.sha256(raw.encode("utf-8")).hexdigest()
