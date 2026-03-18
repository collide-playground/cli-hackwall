"""Donkey Kong arcade simulation — fixed-frame, fills panel."""

from __future__ import annotations

import random

from rich.text import Text

from cli_hackwall.generators.base import register
from cli_hackwall.generators.game_common import frame_border_bottom, frame_border_top, frame_row


@register
class DonkeyKongGenerator:
    """Fixed-frame Donkey Kong — fills available panel size."""

    fixed_frame: bool = True
    persist: bool = True
    unique: bool = True

    def __init__(self) -> None:
        self._score = 0
        self._level = 1
        self._mario_platform = 0
        self._mario_x = 3
        self._dk_throw_timer = 0
        self._barrels: list[tuple[int, int, int]] = []
        self._num_platforms = 4

    def next_line(self) -> Text:
        return Text("")

    def render_frame(self, width: int, height: int) -> list[Text]:
        """Render complete game frame sized to panel."""
        self._step(width)
        inner = width - 2
        plat_width = inner

        # Budget: top(1) + score(1) + DK(1) + platforms(N*rows_per) + bottom(1)
        # Each platform = surface + gap = 2 rows
        # Adjust platform count to fill height
        fixed_rows = 4  # top + score + DK + bottom
        rows_per_plat = 2
        self._num_platforms = max(2, (height - fixed_rows) // rows_per_plat)

        lines: list[Text] = []
        lines.append(frame_border_top(width))

        score_str = f" SCORE:{self._score:05d}  L:{self._level}"
        lines.append(frame_row(score_str, width, "bold cyan"))

        # DK at top
        dk_str = " " * min(5, inner // 4) + "DK>"
        dk_str += " " * 3 + ("O" if self._dk_throw_timer < 2 else " ")
        lines.append(frame_row(dk_str, width, "bold red"))

        # Platforms from top to bottom
        for plat_idx in range(self._num_platforms - 1, -1, -1):
            slant = (self._num_platforms - 1 - plat_idx) * 2 if plat_idx % 2 == 0 else 0
            surface = [" "] * plat_width

            start = min(slant, plat_width - 1)
            end = min(plat_width, slant + plat_width - 4)
            for i in range(start, end):
                surface[i] = "="

            ladder_x = min(
                plat_width - 1,
                inner // 6 + plat_idx * max(4, inner // self._num_platforms),
            )
            if plat_idx < self._num_platforms - 1 and 0 <= ladder_x < plat_width:
                surface[ladder_x] = "H"

            if plat_idx == self._mario_platform:
                mx = min(max(0, self._mario_x), plat_width - 1)
                surface[mx] = "M"

            for bp, bx, _bd in self._barrels:
                if bp == plat_idx and 0 <= bx < plat_width:
                    surface[bx] = "O"

            style = "yellow" if plat_idx == self._mario_platform else "bright_black"
            lines.append(frame_row("".join(surface), width, style))

            # Gap row with ladder
            gap = [" "] * plat_width
            if plat_idx < self._num_platforms - 1 and 0 <= ladder_x < plat_width:
                gap[ladder_x] = "H"
            lines.append(frame_row("".join(gap), width))

        # Fill any remaining rows
        current = len(lines) + 1  # +1 for bottom border
        while current < height:
            lines.append(frame_row("", width))
            current += 1

        lines.append(frame_border_bottom(width))
        return lines

    def _step(self, width: int) -> None:
        plat_width = width - 2

        self._dk_throw_timer += 1
        if self._dk_throw_timer >= 5:
            self._dk_throw_timer = 0
            self._barrels.append((self._num_platforms - 1, plat_width // 4, 1))

        new_barrels: list[tuple[int, int, int]] = []
        for bp, bx, bd in self._barrels:
            bx += bd * 2
            if bx < 0 or bx >= plat_width:
                if bp > 0:
                    new_barrels.append((bp - 1, max(0, min(bx, plat_width - 1)), -bd))
                else:
                    self._score += 5
            else:
                new_barrels.append((bp, bx, bd))
        self._barrels = new_barrels[-8:]

        if random.random() < 0.3:
            self._mario_x += random.choice([-1, 1, 1, 2])
            self._mario_x = max(0, min(plat_width - 1, self._mario_x))

        if random.random() < 0.15 and self._mario_platform < self._num_platforms - 1:
            self._mario_platform += 1
            self._score += 50

        if self._mario_platform >= self._num_platforms - 1 and random.random() < 0.3:
            self._mario_platform = 0
            self._mario_x = 3
            self._level += 1
            self._score += 200
            self._barrels.clear()
