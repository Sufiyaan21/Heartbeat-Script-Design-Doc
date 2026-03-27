from collections import defaultdict

from .models import DigestItem


SECTION_LABELS = {
    "client-risk": "Client Risk",
    "delivery-risk": "Delivery Risk",
    "conversation-signals": "Conversation Signals",
    "business-pulse": "Business Pulse",
}


def format_digest(run_id: str, digest_items: list[DigestItem]) -> str:
    if not digest_items:
        return (
            "Heartbeat Digest\n"
            f"Run: {run_id}\n\n"
            "No new high-signal updates in this cycle."
        )

    urgent = [item for item in digest_items if item.urgency_bucket == "urgent"][:3]
    grouped: dict[str, list[DigestItem]] = defaultdict(list)
    for item in digest_items:
        grouped[item.section].append(item)

    lines = ["Heartbeat Digest", f"Run: {run_id}", ""]

    lines.append("Top Actions")
    if urgent:
        for idx, item in enumerate(urgent, start=1):
            lines.append(
                f"{idx}. [{item.urgency_bucket.upper()} {item.urgency_score}] {item.summary} "
                f"(owner: {item.owner or 'unassigned'})"
            )
            lines.append(f"   Next: {item.next_action}")
    else:
        lines.append("1. No urgent actions in this cycle")

    lines.append("")
    lines.append("Sections")

    for section_key in [
        "client-risk",
        "delivery-risk",
        "conversation-signals",
        "business-pulse",
    ]:
        section_items = grouped.get(section_key, [])
        lines.append(f"- {SECTION_LABELS[section_key]}")
        if not section_items:
            lines.append("  - No updates")
            continue

        for item in section_items[:3]:
            lines.append(
                f"  - [{item.urgency_bucket}:{item.urgency_score}] {item.summary} "
                f"({','.join(item.reason_codes)})"
            )

    return "\n".join(lines)
