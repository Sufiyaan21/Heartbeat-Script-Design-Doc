from .sender_slack import send_to_slack


def notify_connector_failures(run_id: str, failures: list[str]) -> tuple[bool, str]:
    if not failures:
        return True, "no_failures"

    lines = [
        "Heartbeat Connector Alert",
        f"Run: {run_id}",
        "Failed sources:",
    ]
    lines.extend([f"- {source}" for source in failures])
    lines.append("Action: check tokens/scopes/network for failed connectors")

    message = "\n".join(lines)
    return send_to_slack(message)
