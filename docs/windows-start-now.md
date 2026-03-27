# Windows Start-Now Checklist (Phase 1)

## 1) Create virtual environment
- Open PowerShell in project root.
- Run:
  - `py -3.12 -m venv .venv`
  - `.\.venv\Scripts\Activate.ps1`
  - `pip install -r requirements.txt`

## 2) Configure environment
- Copy `.env.example` to `.env`.
- Fill tokens for sources you will use first (start with Slack + CRM).

## 3) Validate starter run
- Run:
  - `python -m src.heartbeat.main`
- Expected output: dry run timestamp.

## 4) Build state store (SQLite)
- Create `state/heartbeat.db`.
- Add tables: `runs`, `events`, `digest_items`, `dedupe_keys`.

## 5) Implement first connector pair
- Implement Slack connector + normalizer.
- Implement CRM connector + normalizer.
- Store normalized events with source IDs and event timestamps.

## 6) Add urgency engine
- Implement score factors: impact, time sensitivity, confidence.
- Save reason codes for each urgent classification.

## 7) Add digest formatter + sender
- Template with top 3 urgent actions and 4 sections.
- Send to Slack user/channel, email fallback on send failure.

## 8) Schedule every 30 minutes with idle guard
- Create a Task Scheduler task:
  - Trigger: repeat every 30 minutes.
  - Action: run Python script.
- Add pre-run idle check via `GetLastInputInfo`; skip if inactive.

## 9) Reliability hardening
- Per-source timeout + retry.
- Deduplicate unchanged alerts across runs.
- Log run ID and source coverage.

## 10) Pilot tuning
- Review digest with founder twice daily.
- Adjust thresholds to reduce false urgents.
