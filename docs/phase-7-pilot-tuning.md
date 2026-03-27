# Phase 7 - Pilot and Tuning

## What is implemented
- Feedback capture command.
- Recent digest item listing command (for choosing item IDs).
- Weekly tuning report with threshold recommendations.

## Commands

### 1) List recent digest items
```powershell
cd C:\HeartBeat
.\venv\Scripts\python.exe -m src.heartbeat.phase7_list_items
```

### 2) Save feedback
Labels supported:
- `false_positive`
- `false_negative`
- `actioned`
- `useful`
- `noise`

Example:
```powershell
cd C:\HeartBeat
.\venv\Scripts\python.exe -m src.heartbeat.phase7_feedback --run-id 7002550e-93d0-4c26-8749-85899a5839a0 --digest-item-id 11 --label false_positive --action-completed false --note "Greeting noise"
```

### 3) Generate weekly report
```powershell
cd C:\HeartBeat
.\venv\Scripts\python.exe -m src.heartbeat.phase7_report --window-days 7
```

## Tuning workflow (weekly)
1. Collect at least 10 feedback records.
2. Review false-positive and false-negative rates.
3. Apply threshold changes in `.env`.
4. Run for a week and compare report again.

## Current baseline recommendation
- Collect feedback first before changing thresholds.
