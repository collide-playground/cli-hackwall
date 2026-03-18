"""Fake git activity: commits, diffs, merges."""

from __future__ import annotations

import random

from rich.text import Text

from claude_swarm.data.bot_names import random_bot_name
from claude_swarm.data.file_paths import random_file_path
from claude_swarm.data.words import random_commit_message
from claude_swarm.generators.base import register

_BRANCHES = ["main", "develop", "feature/auth", "fix/memory-leak", "refactor/api", "release/v2.1"]


@register
class GitActivityGenerator:
    """Emits fake git log, diffs, and merge output."""

    def __init__(self) -> None:
        self._phase = "commit_header"
        self._remaining = 0

    def next_line(self) -> Text:
        if self._remaining <= 0:
            self._advance()

        self._remaining -= 1

        if self._phase == "commit_header":
            sha = f"{random.randint(0, 0xFFFFFF):06x}{random.randint(0, 0xFFFF):04x}"
            branch = random.choice(_BRANCHES)
            return Text(f"commit {sha} (HEAD -> {branch})", style="bold yellow")
        elif self._phase == "commit_meta":
            name = random_bot_name()
            return Text(f"Author: {name} <{name}@anthropic.com>", style="dim")
        elif self._phase == "commit_msg":
            return Text(f"    {random_commit_message()}", style="white")
        elif self._phase == "diff_stat":
            path = random_file_path()
            adds = random.randint(1, 80)
            dels = random.randint(0, 40)
            plus = "+" * min(adds, 20)
            minus = "-" * min(dels, 10)
            return Text(f" {path:<40} | {adds + dels:>4} {plus}{minus}", style="cyan")
        elif self._phase == "diff_line":
            if random.random() < 0.5:
                return Text(f"+    {_fake_code_line()}", style="green")
            else:
                return Text(f"-    {_fake_code_line()}", style="red")
        else:
            return Text(f"Merge branch '{random.choice(_BRANCHES)}' into main", style="bold cyan")

    def _advance(self) -> None:
        phases = [
            "commit_header", "commit_meta", "commit_msg",
            "diff_stat", "diff_line", "merge",
        ]
        self._phase = random.choice(phases)

        if self._phase in ("commit_header", "commit_meta", "merge"):
            self._remaining = 1
        elif self._phase == "commit_msg":
            self._remaining = random.randint(1, 2)
        elif self._phase == "diff_stat":
            self._remaining = random.randint(2, 6)
        else:
            self._remaining = random.randint(3, 10)


def _fake_code_line() -> str:
    lines = [
        "let result = await handler.process(request);",
        "self.cache.invalidate(key)",
        "if err != nil { return fmt.Errorf(\"failed: %w\", err) }",
        "const data = response.json();",
        "logger.info(f\"Processing {item.id}\")",
        "assert response.status_code == 200",
        "conn.execute(query, params).await?;",
        "return new Response(JSON.stringify(body), { status: 200 });",
    ]
    return random.choice(lines)
