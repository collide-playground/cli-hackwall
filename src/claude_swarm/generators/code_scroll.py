"""Fake code scrolling with syntax highlighting and diffs."""

from __future__ import annotations

import random

from rich.text import Text

from claude_swarm.data.code_snippets import (
    random_python_snippet,
    random_rust_snippet,
    random_typescript_snippet,
)
from claude_swarm.generators.base import register

_LANGUAGES = [
    ("python", random_python_snippet),
    ("typescript", random_typescript_snippet),
    ("rust", random_rust_snippet),
]


@register
class CodeScrollGenerator:
    """Emits code lines, sometimes as diff additions/deletions."""

    def __init__(self) -> None:
        self._lang_name, self._snippet_fn = random.choice(_LANGUAGES)
        self._lines: list[str] = []
        self._idx = 0
        self._reset()

    def _reset(self) -> None:
        self._lines = self._snippet_fn().splitlines()
        self._idx = 0

    def next_line(self) -> Text:
        if self._idx >= len(self._lines):
            self._lang_name, self._snippet_fn = random.choice(_LANGUAGES)
            self._reset()

        line = self._lines[self._idx]
        self._idx += 1

        # Occasionally show as a diff line
        if random.random() < 0.12:
            prefix = random.choice(["+", "-"])
            color = "green" if prefix == "+" else "red"
            return Text(f"{prefix} {line}", style=color)

        # Color code based on content
        stripped = line.strip()
        if stripped.startswith(("#", "//", "/*", "*")):
            style = "dim green italic"
        elif any(kw in stripped for kw in ["def ", "fn ", "async ", "pub ", "class ", "impl "]):
            style = "bold cyan"
        elif any(kw in stripped for kw in ["return ", "raise ", "throw ", "panic!"]):
            style = "bold yellow"
        elif any(kw in stripped for kw in ["import ", "from ", "use ", "require"]):
            style = "magenta"
        else:
            style = "#c4b5fd"

        return Text(line, style=style)
