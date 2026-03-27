import os

import requests
from dotenv import load_dotenv


def run() -> int:
    load_dotenv()

    token = os.getenv("SLACK_BOT_TOKEN", "").strip()
    channel_id = os.getenv("SLACK_CHANNEL_OR_USER_ID", "").strip()

    if not token:
        print("Missing SLACK_BOT_TOKEN in .env")
        return 1
    if not channel_id or channel_id.startswith("http"):
        print("SLACK_CHANNEL_OR_USER_ID must be a channel ID like C123... or G123...")
        return 1

    headers = {"Authorization": f"Bearer {token}"}

    auth = requests.get("https://slack.com/api/auth.test", headers=headers, timeout=15)
    auth_data = auth.json()
    if not auth_data.get("ok"):
        print(f"auth.test failed: {auth_data.get('error', 'unknown_error')}")
        return 1

    history = requests.get(
        "https://slack.com/api/conversations.history",
        headers=headers,
        params={"channel": channel_id, "limit": 1},
        timeout=15,
    )
    history_data = history.json()
    if not history_data.get("ok"):
        print(f"conversations.history failed: {history_data.get('error', 'unknown_error')}")
        return 1

    print("Slack connectivity check passed.")
    print(f"Team: {auth_data.get('team')} | User: {auth_data.get('user')} | Channel: {channel_id}")
    return 0


if __name__ == "__main__":
    raise SystemExit(run())
