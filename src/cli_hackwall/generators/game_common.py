"""Shared utilities for game/visual generators."""

from __future__ import annotations

from rich.text import Text


def pad_center(content: str, width: int, fill: str = " ") -> str:
    """Center content in a field of given width."""
    if len(content) >= width:
        return content[:width]
    pad = width - len(content)
    left = pad // 2
    right = pad - left
    return fill * left + content + fill * right


def styled_line(content: str, style: str = "", width: int = 0) -> Text:
    """Create a Text line, optionally padded to width."""
    if width and len(content) < width:
        content = content + " " * (width - len(content))
    return Text(content, style=style)


def frame_border_top(width: int) -> Text:
    """Top border of a game frame."""
    return Text("╔" + "═" * (width - 2) + "╗", style="bright_white")


def frame_border_bottom(width: int) -> Text:
    """Bottom border of a game frame."""
    return Text("╚" + "═" * (width - 2) + "╝", style="bright_white")


def frame_row(content: str, width: int, style: str = "") -> Text:
    """A row with side borders."""
    inner = width - 2
    if len(content) > inner:
        content = content[:inner]
    padded = content + " " * (inner - len(content))
    text = Text()
    text.append("║", style="bright_white")
    text.append(padded, style=style)
    text.append("║", style="bright_white")
    return text
