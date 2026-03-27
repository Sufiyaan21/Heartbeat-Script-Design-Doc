# HeartBeat Digest

A founder-facing heartbeat digest that runs every 30 minutes while the user is active and sends a short cross-project update.

## MVP Decisions (explicit)
- Database: SQLite (local file), not PostgreSQL.
- Containerization: none for MVP, not using Docker.
- Runtime: Python 3.12.
- Dev OS: Windows supported.
- Target user device: MacBook supported (launchd + macOS idle detection in production).

## Project Goals
- 1 minute readable digest.
- Separate urgent vs informational clearly.
- Explain why an item is urgent.
- Avoid duplicate alerts across runs.

## Folder Structure
- `docs/implementation-plan.md`: phase-wise execution plan.
- `docs/design-doc-200w.md`: submit-ready 200-word design doc.
- `src/heartbeat/main.py`: entrypoint placeholder.
- `src/heartbeat/config.py`: configuration and thresholds.
- `.env.example`: environment variables template.

## Start Here
1. Read `docs/implementation-plan.md`.
2. Fill `.env.example` and save as `.env`.
3. Implement Phase 1 checklist before adding integrations.

## Source Integrations
- Slack source is enabled by default.
- GitHub source is available and can be enabled with:
	- `ENABLE_GITHUB_SOURCE=true`
	- `GITHUB_TOKEN=...`
	- `GITHUB_REPO=owner/repo`

Run once to test full pipeline:
- `python -m src.heartbeat.run_scheduled`

See MCP rollout guidance in `docs/mcp-integration-plan.md`.
