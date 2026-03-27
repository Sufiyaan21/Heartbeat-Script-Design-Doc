# Slack Next Steps

## 1) Update local .env
- Set SLACK_BOT_TOKEN to your rotated xoxb token.
- Set SLACK_CHANNEL_OR_USER_ID to channel ID only (C... or G...).
- Set ENABLE_SLACK_SEND=true to allow posting digest messages.
- Optional: set MAX_DIGEST_CHARS=3000 (or lower).

## 2) Invite bot to channel
- In Slack channel, run: /invite @YourBotName

## 3) Validate connectivity
- Run:
  - .\\venv\\Scripts\\python.exe -m src.heartbeat.slack_health

## 4) Run heartbeat pipeline
- Run:
  - .\\venv\\Scripts\\python.exe -m src.heartbeat.main

## 5) Verify persisted events
- Run:
  - .\\venv\\Scripts\\python.exe -c "import sqlite3; conn=sqlite3.connect('state/heartbeat.db'); c=conn.cursor(); c.execute('select source, external_id, title from events order by id desc limit 5'); print(c.fetchall()); conn.close()"

## 6) Verify Phase 3 scoring output
- Run:
  - .\\venv\\Scripts\\python.exe -c "import sqlite3; conn=sqlite3.connect('state/heartbeat.db'); c=conn.cursor(); c.execute('select section, urgency_score, urgency_bucket, summary, reason_codes from digest_items order by id desc limit 5'); print(c.fetchall()); conn.close()"

Note: If this returns empty, there were no new Slack messages in the configured 30-minute fetch window.
