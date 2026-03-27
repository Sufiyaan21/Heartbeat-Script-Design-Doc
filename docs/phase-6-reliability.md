# Phase 6 - Reliability, Security, and Audit

## Implemented
- Structured JSON line logging at `logs/heartbeat.log` with correlation `run_id`.
- Per-source status telemetry (`success`, `event_count`, `error`, `malformed_count`).
- Run audit persistence in SQLite table `run_audit`.
- Connector outage alerting to Slack (config-gated).
- Dead-letter capture for malformed connector payloads at `logs/dead_letters.jsonl`.

## Runtime behaviors
- Every run writes `run_started` and `run_summary` structured records.
- Every run stores source-status JSON and delivery status in `run_audit`.
- If connector failures occur and alerts are enabled, an alert message is posted.
- Slack connector treats auth/network/API/config errors as hard failures with explicit reasons.

## .env controls
- `ENABLE_FAILURE_ALERTS=true|false`
- `ENABLE_SLACK_SEND=true|false`
- `ENABLE_ACTIVE_GUARD=true|false`
- `IDLE_THRESHOLD_MINUTES=30`

## Validate quickly
```powershell
cd C:\HeartBeat
.\venv\Scripts\python.exe -m src.heartbeat.run_scheduled
Get-Content .\logs\heartbeat.log -Tail 10
.\venv\Scripts\python.exe -c "import sqlite3; conn=sqlite3.connect('state/heartbeat.db'); c=conn.cursor(); c.execute('select run_id,urgent_count,digest_count,delivery_status from run_audit order by id desc limit 5'); print(c.fetchall()); conn.close()"
```

## Simulate a failure (safe local test)
```powershell
$env:SLACK_CHANNEL_OR_USER_ID='http://bad'
.\venv\Scripts\python.exe -m src.heartbeat.run_scheduled
Remove-Item Env:SLACK_CHANNEL_OR_USER_ID
```

Expected: latest `run_audit` row shows `success=false` and `error=invalid_channel_id_format` for source `slack`.
