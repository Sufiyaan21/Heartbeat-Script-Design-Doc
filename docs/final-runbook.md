# Final Runbook (Assessment)

## 1) Run one heartbeat cycle
```powershell
cd C:\HeartBeat
.\venv\Scripts\python.exe -m src.heartbeat.run_scheduled
```

## 2) One-command project health
```powershell
cd C:\HeartBeat
.\venv\Scripts\python.exe -m src.heartbeat.final_health
```

## 3) Verify scheduler
```powershell
cd C:\HeartBeat
.\venv\Scripts\python.exe -m src.heartbeat.phase5_health
```

## 4) Verify tuning report
```powershell
cd C:\HeartBeat
.\venv\Scripts\python.exe -m src.heartbeat.phase7_report --window-days 7
```

## 5) Core output locations
- Founder digest: Slack channel configured by `SLACK_CHANNEL_OR_USER_ID`.
- Run + audit data: `state/heartbeat.db`.
- Structured logs: `logs/heartbeat.log`.
- Dead letters: `logs/dead_letters.jsonl`.

## 6) Submission files
- `docs/design-doc-200w.md`
- `docs/execution-status.md`
- `docs/phase-5-scheduler.md`
- `docs/phase-6-reliability.md`
- `docs/phase-7-pilot-tuning.md`
- `docs/mcp-integration-plan.md`
