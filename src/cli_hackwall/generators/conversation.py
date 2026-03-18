"""Claude Code conversation generator — the hero generator."""

from __future__ import annotations

import random

from rich.text import Text

from cli_hackwall.data.file_paths import random_file_path
from cli_hackwall.data.words import random_prompt, random_response, random_thinking
from cli_hackwall.generators.base import register

_TOOLS = ["Read", "Edit", "Write", "Bash", "Glob", "Grep", "WebSearch", "Agent"]


@register
class ConversationGenerator:
    """Emits lines that look like a Claude Code conversation."""

    def __init__(self) -> None:
        self._phase = "prompt"
        self._remaining = 1

    def next_line(self) -> Text:
        if self._remaining <= 0:
            self._advance()

        self._remaining -= 1

        if self._phase == "prompt":
            return Text(f"❯ {random_prompt()}", style="bold white")
        elif self._phase == "thinking":
            return Text(f"  {random_thinking()}", style="dim italic")
        elif self._phase == "tool_call":
            return self._make_tool_call()
        else:
            return Text(f"  {random_response()}", style="white")

    def _make_tool_call(self) -> Text:
        tool = random.choice(_TOOLS)
        path = random_file_path()
        if tool in ("Read", "Edit", "Write"):
            arg = f'file_path="{path}"'
        elif tool == "Bash":
            cmds = [
                "npm test", "cargo build --release", "pytest -x",
                "git status", "ruff check .", "docker compose up -d",
            ]
            arg = f'command="{random.choice(cmds)}"'
        elif tool in ("Glob", "Grep"):
            patterns = ["**/*.ts", "**/*.py", "src/**/*.rs", "tests/**/*"]
            arg = f'pattern="{random.choice(patterns)}"'
        else:
            arg = f'query="{path}"'
        return Text(f"  ⏺ {tool}({arg})", style="bold magenta")

    def _advance(self) -> None:
        phases = ["prompt", "thinking", "tool_call", "response"]
        idx = phases.index(self._phase)
        self._phase = phases[(idx + 1) % len(phases)]

        if self._phase == "prompt":
            self._remaining = 1
        elif self._phase == "thinking":
            self._remaining = random.randint(2, 5)
        elif self._phase == "tool_call":
            self._remaining = random.randint(1, 4)
        else:
            self._remaining = random.randint(3, 8)
