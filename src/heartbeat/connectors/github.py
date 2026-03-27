import os
import json
from datetime import datetime, timedelta, timezone

import requests

from .base import ConnectorFetchError, SourceConnector
from ..models import Event


class GitHubConnector(SourceConnector):
    name = "github"

    def fetch_events(self, window_minutes: int) -> list[Event]:
        token = os.getenv("GITHUB_TOKEN", "").strip()
        repo = os.getenv("GITHUB_REPO", "").strip()

        if not token:
            raise ConnectorFetchError(self.name, "missing_token")
        if not repo or "/" not in repo:
            raise ConnectorFetchError(self.name, "missing_or_invalid_repo")

        headers = {
            "Authorization": f"Bearer {token}",
            "Accept": "application/vnd.github+json",
            "X-GitHub-Api-Version": "2022-11-28",
        }

        try:
            response = requests.get(
                f"https://api.github.com/repos/{repo}/pulls",
                headers=headers,
                params={"state": "open", "per_page": 100},
                timeout=20,
            )
            response.raise_for_status()
            pulls = response.json()
        except requests.RequestException:
            raise ConnectorFetchError(self.name, "network_request_failed")

        if not isinstance(pulls, list):
            raise ConnectorFetchError(self.name, "api_error:unexpected_payload")

        now_utc = datetime.now(timezone.utc)
        stale_cutoff = now_utc - timedelta(hours=24)
        event_window_cutoff = now_utc - timedelta(minutes=window_minutes)

        events: list[Event] = []

        for pr in pulls:
            pr_number = pr.get("number")
            title = (pr.get("title") or "").strip()
            html_url = pr.get("html_url") or ""
            updated_at = pr.get("updated_at") or ""
            labels = [label.get("name", "") for label in pr.get("labels", []) if isinstance(label, dict)]
            label_text = " ".join(labels).lower()

            if not pr_number or not title or not updated_at:
                continue

            try:
                updated_dt = datetime.fromisoformat(updated_at.replace("Z", "+00:00"))
            except ValueError:
                continue

            is_stale = updated_dt < stale_cutoff
            is_blocked = any(term in label_text for term in {"blocked", "urgent", "needs-review"})
            is_recent = updated_dt >= event_window_cutoff

            # Include high-signal PRs: blocked/urgent labels or stale PRs.
            if not (is_blocked or is_stale):
                continue

            # Avoid spamming with very old unchanged PRs unless they are stale.
            if not is_recent and not is_stale:
                continue

            signal = "blocked" if is_blocked else "stale"
            summary = (
                f"PR #{pr_number} {signal}: {title}. "
                f"Open code review risk for delivery timeline."
            )

            events.append(
                Event(
                    source=self.name,
                    external_id=f"{repo}:pr:{pr_number}",
                    title=summary[:180],
                    owner=(pr.get("user") or {}).get("login", "unknown"),
                    event_ts=updated_dt.astimezone(timezone.utc).isoformat(),
                    account=repo,
                    payload_json=json.dumps(
                        {
                            "repo": repo,
                            "url": html_url,
                            "signal": signal,
                            "labels": labels,
                        }
                    ),
                )
            )

        return events
