import os

import requests


def send_to_slack(message: str) -> tuple[bool, str]:
    token = os.getenv("SLACK_BOT_TOKEN", "").strip()
    channel_id = os.getenv("SLACK_CHANNEL_OR_USER_ID", "").strip()

    if not token:
        return False, "missing SLACK_BOT_TOKEN"
    if not channel_id or channel_id.startswith("http"):
        return False, "invalid SLACK_CHANNEL_OR_USER_ID"

    headers = {
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json; charset=utf-8",
    }
    payload = {"channel": channel_id, "text": message}

    try:
        resp = requests.post(
            "https://slack.com/api/chat.postMessage",
            headers=headers,
            json=payload,
            timeout=15,
        )
        resp.raise_for_status()
        data = resp.json()
    except requests.RequestException as exc:
        return False, f"network_error:{exc}"

    if not data.get("ok"):
        return False, f"slack_error:{data.get('error', 'unknown')}"

    return True, "sent"
