"""Live GitHub org commits feed."""

from __future__ import annotations

import os
import random
from typing import ClassVar

from rich.text import Text

from claude_swarm.generators.base import register
from claude_swarm.generators.live_data import LiveDataGenerator


@register
class GitHubCommitsGenerator(LiveDataGenerator):
    """Live feed of recent commits across all repos in collide-ai org."""

    refresh_interval: ClassVar[tuple[float, float]] = (60.0, 300.0)

    def _fetch(self) -> list[Text]:
        import httpx

        token = os.environ.get("GITHUB_TOKEN", "")
        headers: dict[str, str] = {"Accept": "application/vnd.github+json"}
        if token:
            headers["Authorization"] = f"Bearer {token}"

        resp = httpx.get(
            "https://api.github.com/orgs/collide-ai/events",
            headers=headers,
            timeout=15.0,
        )
        resp.raise_for_status()
        events: list[dict[str, object]] = resp.json()

        lines: list[Text] = []
        for event in events:
            if event.get("type") != "PushEvent":
                continue
            repo_data = event.get("repo", {})
            assert isinstance(repo_data, dict)
            repo = str(repo_data.get("name", "unknown"))
            repo = repo.split("/")[-1]

            actor_data = event.get("actor", {})
            assert isinstance(actor_data, dict)
            actor = str(actor_data.get("login", "unknown"))

            payload = event.get("payload", {})
            assert isinstance(payload, dict)
            commits_list = payload.get("commits", [])
            assert isinstance(commits_list, list)

            for commit in commits_list:
                assert isinstance(commit, dict)
                sha = str(commit.get("sha", ""))[:7]
                msg = str(commit.get("message", "")).split("\n")[0][:50]

                text = Text()
                text.append(f" {repo:<18}", style="bold cyan")
                text.append(f" {sha}", style="yellow")
                text.append(f"  {msg:<40}", style="white")
                text.append(f"  ({actor})", style="dim")
                lines.append(text)

        if not lines:
            lines.append(Text("  no recent push events", style="dim"))

        return lines

    def _placeholder(self) -> Text:
        dots = "." * random.randint(1, 3)
        return Text(f"  connecting to github{dots}", style="dim italic cyan")
