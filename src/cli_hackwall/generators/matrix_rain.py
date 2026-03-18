"""The Matrix digital rain — green falling characters."""

from __future__ import annotations

import random

from rich.text import Text

from cli_hackwall.generators.base import register

# Half-width katakana + digits + latin for that authentic Matrix look
_GLYPHS = (
    "abcdefghijklmnopqrstuvwxyz"
    "0123456789"
    "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
    "(){}[]<>+=*/:;!?@#$%^&~"
    "\uff66\uff67\uff68\uff69\uff6a\uff6b\uff6c\uff6d\uff6e\uff6f"
    "\uff70\uff71\uff72\uff73\uff74\uff75\uff76\uff77\uff78\uff79"
    "\uff7a\uff7b\uff7c\uff7d\uff7e\uff7f\uff80\uff81\uff82\uff83"
)


@register
class MatrixRainGenerator:
    """Fixed-frame Matrix digital rain effect."""

    fixed_frame: bool = True
    persist: bool = True
    unique: bool = True

    def __init__(self) -> None:
        self._tick = 0
        self._streams: list[_Stream] = []
        self._last_w = 0
        self._last_h = 0
        self._grid: list[list[str]] = []
        self._ages: list[list[int]] = []

    def next_line(self) -> Text:
        return Text("")

    def render_frame(self, width: int, height: int) -> list[Text]:
        if width != self._last_w or height != self._last_h:
            self._last_w = width
            self._last_h = height
            self._init_grid(width, height)

        self._tick += 1
        self._step(width, height)
        return self._render(width, height)

    def _init_grid(self, w: int, h: int) -> None:
        self._grid = [[" "] * w for _ in range(h)]
        self._ages = [[-1] * w for _ in range(h)]
        self._streams = []
        # Seed initial streams
        for col in range(w):
            if random.random() < 0.4:
                self._streams.append(_Stream(col, random.randint(-h, 0)))

    def _step(self, w: int, h: int) -> None:
        # Age all cells
        for r in range(h):
            for c in range(w):
                if self._ages[r][c] >= 0:
                    self._ages[r][c] += 1
                    # Random mutation of old chars
                    if self._ages[r][c] > 3 and random.random() < 0.03:
                        self._grid[r][c] = random.choice(_GLYPHS)
                    # Fade out old chars
                    if self._ages[r][c] > 20:
                        self._grid[r][c] = " "
                        self._ages[r][c] = -1

        # Advance streams
        new_streams: list[_Stream] = []
        for s in self._streams:
            s.y += 1
            if 0 <= s.y < h:
                self._grid[s.y][s.col] = random.choice(_GLYPHS)
                self._ages[s.y][s.col] = 0
            s.remaining -= 1
            if s.remaining > 0:
                new_streams.append(s)

        self._streams = new_streams

        # Spawn new streams
        for col in range(w):
            if random.random() < 0.04:
                length = random.randint(4, max(5, h // 2))
                self._streams.append(_Stream(col, -1, length))

    def _render(self, w: int, h: int) -> list[Text]:
        lines: list[Text] = []
        for r in range(h):
            text = Text()
            for c in range(w):
                ch = self._grid[r][c]
                age = self._ages[r][c]
                if age < 0 or ch == " ":
                    text.append(" ")
                elif age == 0:
                    # Head of stream — bright white
                    text.append(ch, style="bold bright_white")
                elif age < 3:
                    text.append(ch, style="bold bright_green")
                elif age < 8:
                    text.append(ch, style="green")
                elif age < 14:
                    text.append(ch, style="dim green")
                else:
                    text.append(ch, style="bright_black")
            lines.append(text)
        return lines


class _Stream:
    __slots__ = ("col", "y", "remaining")

    def __init__(self, col: int, y: int, remaining: int = 0) -> None:
        self.col = col
        self.y = y
        self.remaining = remaining if remaining else random.randint(5, 20)
