"""Mario Brothers side-scrolling simulation — fixed-frame, fills panel."""

from __future__ import annotations

import random

from rich.text import Text

from cli_hackwall.generators.base import register
from cli_hackwall.generators.game_common import frame_border_bottom, frame_border_top, frame_row


@register
class MarioBrosGenerator:
    """Fixed-frame Mario Bros — fills available panel size."""

    fixed_frame: bool = True
    persist: bool = True
    unique: bool = True

    def __init__(self) -> None:
        self._world = 1
        self._stage = 1
        self._score = 0
        self._coins = 0
        self._mario_x = 5
        self._mario_y = 0  # 0=ground, 1=jumping
        self._scroll_x = 0
        self._level_data = self._generate_level()

    def next_line(self) -> Text:
        return Text("")

    def render_frame(self, width: int, height: int) -> list[Text]:
        """Render complete game frame sized to panel."""
        self._step()
        inner = width - 2

        lines: list[Text] = []
        lines.append(frame_border_top(width))

        # HUD
        hud = f" {self._world}-{self._stage}  SCORE:{self._score:05d}  ${self._coins:02d}"
        lines.append(frame_row(hud, width, "bold cyan"))

        # Fixed rows: top(1) + HUD(1) + brick_row(1) + ground(1) + subground(1) + bottom(1) = 6
        # Mid rows: 2 (pipe area + mario jump)
        # Sky fills the rest
        fixed_rows = 6 + 2  # borders + HUD + brick + mid*2 + ground + subground
        sky_rows = max(1, height - fixed_rows)

        # Sky
        for sky_y in range(sky_rows):
            row = [" "] * inner
            if sky_y == 0 and (self._scroll_x + 3) % 20 < 5:
                cx = min(inner - 10, max(0, 4 + ((self._scroll_x * 3) % max(1, inner - 10))))
                cloud = "~~(  )~~"
                for i, ch in enumerate(cloud):
                    if 0 <= cx + i < inner:
                        row[cx + i] = ch
            lines.append(frame_row("".join(row), width))

        # Brick/question block row
        row = [" "] * inner
        for obj in self._level_data:
            rx = int(obj["x"]) - self._scroll_x
            if obj["type"] == "brick" and 0 <= rx < inner - 2:
                for i, ch in enumerate("[B]"):
                    if 0 <= rx + i < inner:
                        row[rx + i] = ch
            elif obj["type"] == "question" and 0 <= rx < inner - 2:
                for i, ch in enumerate("[?]"):
                    if 0 <= rx + i < inner:
                        row[rx + i] = ch
            elif obj["type"] == "coin" and 0 <= rx < inner:
                row[rx] = "$"
        lines.append(frame_row("".join(row), width, "yellow"))

        # Mid-air rows — pipes + mario jumping
        for _ in range(2):
            row = [" "] * inner
            for obj in self._level_data:
                rx = int(obj["x"]) - self._scroll_x
                if obj["type"] == "pipe" and 0 <= rx < inner - 1:
                    row[rx] = "|"
                    if rx + 1 < inner:
                        row[rx + 1] = "|"
            if self._mario_y > 0:
                mx = self._mario_x - self._scroll_x
                if 0 <= mx < inner:
                    row[mx] = "M"
            lines.append(frame_row("".join(row), width))

        # Ground row
        row = list("=" * inner)
        for obj in self._level_data:
            rx = int(obj["x"]) - self._scroll_x
            if obj["type"] == "pipe" and 0 <= rx < inner - 1:
                row[rx] = "["
                if rx + 1 < inner:
                    row[rx + 1] = "]"
            elif obj["type"] == "goomba" and 0 <= rx < inner:
                row[rx] = "&"
            elif obj["type"] == "gap" and 0 <= rx < inner - 1:
                row[rx] = " "
                if rx + 1 < inner:
                    row[rx + 1] = " "
            elif obj["type"] == "flag" and 0 <= rx < inner:
                row[rx] = "P"
        if self._mario_y == 0:
            mx = self._mario_x - self._scroll_x
            if 0 <= mx < inner:
                row[mx] = "M"
        lines.append(frame_row("".join(row), width, "bright_green"))

        # Sub-ground
        lines.append(frame_row("=" * inner, width, "bright_black"))

        lines.append(frame_border_bottom(width))
        return lines

    def _generate_level(self) -> list[dict[str, str | int]]:
        objects: list[dict[str, str | int]] = []
        x = 15
        while x < 200:
            kind = random.choice(["pipe", "brick", "question", "goomba", "gap", "coin"])
            objects.append({"type": kind, "x": x})
            x += random.randint(5, 12)
        objects.append({"type": "flag", "x": x + 5})
        return objects

    def _step(self) -> None:
        self._mario_x += random.randint(1, 3)
        self._scroll_x = max(0, self._mario_x - 8)

        if self._mario_y > 0:
            self._mario_y = 0
        elif random.random() < 0.3:
            self._mario_y = 1
            self._score += 10

        for obj in self._level_data:
            ox = int(obj["x"])
            if abs(ox - self._mario_x) <= 1:
                if obj["type"] == "coin":
                    self._coins += 1
                    self._score += 100
                    obj["x"] = -100
                elif obj["type"] == "goomba":
                    self._score += 200
                    obj["x"] = -100
                elif obj["type"] == "flag":
                    self._score += 1000
                    self._world += 1 if self._stage == 4 else 0
                    self._stage = (self._stage % 4) + 1
                    self._mario_x = 5
                    self._scroll_x = 0
                    self._level_data = self._generate_level()
                    break
