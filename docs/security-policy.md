# Secret Handling Policy (MVP)

## Rules
- Keep all real credentials only in local `.env`.
- Keep placeholders only in `.env.example`.
- Never commit `.env` or tokens to git.
- Rotate tokens immediately if shared in chat, logs, or screenshots.
- Use least-privilege OAuth scopes for Slack and future integrations.

## Current protections
- `.env` is ignored in `.gitignore`.
- Logging excludes token values by design.
- Connector errors are recorded as generic labels (no secrets).

## Rotation checklist
1. Regenerate token in provider console.
2. Update local `.env`.
3. Re-run health checks.
4. Revoke old token.

## Access hygiene
- Use separate app tokens for dev vs production.
- Limit who can read deployment environment variables.
