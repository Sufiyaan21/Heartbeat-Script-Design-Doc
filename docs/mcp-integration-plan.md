# MCP Integration Plan (Production Path)

## Current implementation
- Active source: Slack connector (implemented).
- New source: GitHub connector (implemented via API token) for delivery-risk signals.

## Source toggles (.env)
- ENABLE_SLACK_SOURCE=true|false
- ENABLE_GITHUB_SOURCE=true|false
- GITHUB_TOKEN=<token>
- GITHUB_REPO=owner/repo

## Why this maps to MCP architecture
- Each source is implemented behind a common connector interface.
- Replacing API-backed connectors with MCP-backed connectors keeps the same normalized event model.
- The scoring, digest formatting, and audit layers remain unchanged.

## Planned MCP server swaps
1. Slack MCP -> replace Slack API fetch in connector.
2. GitHub MCP -> replace GitHub API fetch in connector.
3. CRM MCP -> add account-tier impact signals.
4. PM MCP -> add milestone and owner-risk signals.
5. Calendar/Email MCP -> add commitment-window pressure.

## Founder-facing output impact
- Slack: conversation risk.
- GitHub: blocked/stale PR delivery risk.
- CRM/PM/Calendar later: higher confidence and better urgency ranking.
