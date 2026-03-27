# HeartBeat Phase-Wise Implementation Plan (Start to End)

## Phase 0 - Alignment and Constraints (Day 0)
Goal: lock scope before coding.

Deliverables:
- Success metrics: digest under 1 minute to read, false-urgent rate target, on-time delivery rate.
- Source list: Slack, CRM, PM tool, email/calendar.
- MVP constraints: no PostgreSQL, no Docker, SQLite only.

Checklist:
- Confirm founder's priority order of digest sections.
- Confirm urgent scoring thresholds and owner tagging rules.
- Confirm channels: Slack DM primary, email fallback.

## Phase 1 - Local Foundation (Day 1-2)
Goal: project skeleton, config, and run state.

Deliverables:
- Python project scaffold.
- Environment config with secrets template.
- Local SQLite state schema:
  - runs
  - events
  - digest_items
  - dedupe_keys

Checklist:
- Define canonical event schema.
- Add deterministic dedupe key function.
- Add timezone-safe timestamps.

Exit criteria:
- Script can perform a dry run and write run metadata.

## Phase 2 - Data Connectors (Day 3-5)
Goal: pull and normalize signals from two core sources first.

Priority order:
1. Slack MCP
2. CRM MCP
3. PM MCP
4. Mail/Calendar MCP

Deliverables:
- Connector interfaces with time-window fetch.
- Normalizers mapping all inputs to a shared event model.
- Source reliability policy (timeout + retry + partial success).

Checklist:
- Add per-source timeout budget.
- Log source coverage percentage each run.
- Persist raw IDs for traceability.

Exit criteria:
- At least Slack + CRM produce normalized events consistently.

## Phase 3 - Urgency Engine (Day 6-7)
Goal: classify urgent vs informational with explainability.

Scoring:
- Urgency = Impact x Time Sensitivity x Confidence
- Urgent: >= 70
- Watchlist: 40-69
- Informational: < 40

Deliverables:
- Rule set for each factor.
- Reason codes (why this was urgent).
- Anti-noise logic (do not repeat unchanged alerts).

Checklist:
- Add account-tier weight.
- Add deadline proximity weight.
- Add cross-source corroboration boost.

Exit criteria:
- Every urgent item includes reason, owner, and next action.

## Phase 4 - Digest Generation (Day 8-9)
Goal: generate concise founder-friendly output.

Deliverables:
- Structured digest template:
  - Top 3 urgent actions
  - Client risk
  - Delivery risk
  - Conversation signals
  - Business pulse
- LLM summarization with strict output schema and length cap.

Checklist:
- Cap digest to 8 items max.
- Keep plain language, no technical noise.
- Include direct links to source systems where possible.

Exit criteria:
- Digest consistently readable in under 1 minute.

## Phase 5 - Delivery and Scheduling (Day 10)
Goal: automated runs every 30 minutes while active.

Windows (dev):
- Task Scheduler trigger every 30 minutes.
- Idle guard using GetLastInputInfo before each run.

Mac (founder target):
- launchd schedule every 30 minutes.
- Idle guard using Quartz APIs.

Deliverables:
- Slack sender and email fallback sender.
- Run lock to avoid overlapping executions.

Exit criteria:
- Runs skip when inactive and send when active.

## Phase 6 - Reliability, Security, and Audit (Day 11-12)
Goal: safe operation in production.

Deliverables:
- Secret handling policy (least privilege).
- Structured logs with correlation ID per run.
- Audit record for urgency decisions.
- Failure notifications for connector outages.

Checklist:
- Add exponential backoff.
- Add dead-letter capture for malformed events.
- Add daily health summary.

Exit criteria:
- Recoverable failure behavior proven in test scenarios.

## Phase 7 - Pilot and Tuning (Week 3)
Goal: improve trust and usefulness with real feedback.

Deliverables:
- Weekly tuning of thresholds.
- False-positive and false-negative review.
- Section ordering adjusted to founder preference.

Checklist:
- Track action completion rate from digest items.
- Track repeated urgent items and root cause.
- Tune confidence weights from observed noise.

Exit criteria:
- Founder confirms digest is actionable and non-noisy.

## Phase 8 - Scale Upgrade Path (Optional)
Only after MVP proves value.

Upgrade options:
- PostgreSQL for multi-user analytics and long retention.
- Docker for standardized deployment.
- Webhook/event-stream ingestion for near-real-time updates.
- Feedback-learning loop for automatic threshold tuning.

## Definition of Done
- 30-minute active-only heartbeat works.
- Urgency is explainable and auditable.
- Digest is concise, stable, and trusted.
- No Docker/PostgreSQL dependency for MVP.
