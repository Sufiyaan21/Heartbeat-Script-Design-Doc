# Phase 5 - Scheduler and Active Guard (Windows)

## What this phase adds
- Runs heartbeat every 30 minutes.
- Skips run when user is idle beyond threshold.
- Uses scheduler entrypoint: `python -m src.heartbeat.run_scheduled`.

## .env settings
- `ENABLE_ACTIVE_GUARD=true`
- `IDLE_THRESHOLD_MINUTES=30`
- `ENABLE_SLACK_SEND=true` (if you want actual Slack posting)

## Manual dry test
```powershell
cd C:\HeartBeat
.\venv\Scripts\python.exe -m src.heartbeat.run_scheduled
```

## Create Windows Task Scheduler job (PowerShell)
```powershell
$action = New-ScheduledTaskAction -Execute "C:\HeartBeat\venv\Scripts\python.exe" -Argument "-m src.heartbeat.run_scheduled" -WorkingDirectory "C:\HeartBeat"
$trigger = New-ScheduledTaskTrigger -Once -At (Get-Date).Date -RepetitionInterval (New-TimeSpan -Minutes 30) -RepetitionDuration ([TimeSpan]::MaxValue)
$settings = New-ScheduledTaskSettingsSet -AllowStartIfOnBatteries -DontStopIfGoingOnBatteries -StartWhenAvailable
Register-ScheduledTask -TaskName "HeartBeatDigest" -Action $action -Trigger $trigger -Settings $settings -Description "Founder heartbeat every 30 minutes with active-user guard"
```

## Run task immediately
```powershell
Start-ScheduledTask -TaskName "HeartBeatDigest"
```

## Check recent task result
```powershell
Get-ScheduledTaskInfo -TaskName "HeartBeatDigest"
```

## One-command health report
```powershell
cd C:\HeartBeat
.\venv\Scripts\python.exe -m src.heartbeat.phase5_health
```

## Remove task (if needed)
```powershell
Unregister-ScheduledTask -TaskName "HeartBeatDigest" -Confirm:$false
```

## Notes
- If user is idle for longer than threshold, task exits with a skip message.
- Keep running from `C:\HeartBeat` so `.env` resolves correctly.
