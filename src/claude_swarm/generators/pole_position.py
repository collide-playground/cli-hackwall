"""Pole Position first-person racing — fixed-frame, fills panel."""

from __future__ import annotations

import math
import random

from rich.text import Text

from claude_swarm.generators.base import register
from claude_swarm.generators.game_common import frame_border_bottom, frame_border_top


@register
class PolePositionGenerator:
    """Fixed-frame first-person racing — road perspective fills panel."""

    fixed_frame: bool = True
    persist: bool = True
    unique: bool = True

    def __init__(self) -> None:
        self._tick = 0
        self._curve_phase = random.uniform(0, math.tau)
        self._speed = random.randint(120, 220)
        self._lap = 1
        self._position = random.randint(1, 8)
        self._other_cars: list[tuple[int, float]] = []

    def next_line(self) -> Text:
        return Text("")

    def render_frame(self, width: int, height: int) -> list[Text]:
        """Render complete racing perspective frame sized to panel."""
        self._tick += 1
        self._update_state()

        inner = width - 2
        # Budget: top border(1) + HUD(1) + sky(1) + road(N) + bottom(1) = height
        road_lines = max(4, height - 4)

        lines: list[Text] = []
        lines.append(frame_border_top(width))

        # HUD
        hud = Text()
        hud.append("\u2551", style="bright_white")
        hud_content = f" SPD:{self._speed}km/h  LAP:{self._lap}/5  POS:{self._position}/8"
        if len(hud_content) < inner:
            hud_content += " " * (inner - len(hud_content))
        hud.append(hud_content[:inner], style="bold bright_white")
        hud.append("\u2551", style="bright_white")
        lines.append(hud)

        # Sky / horizon
        sky = Text()
        sky.append("\u2551", style="bright_white")
        horizon_label = "~~~horizon~~~"
        pad = (inner - len(horizon_label)) // 2
        sky_content = " " * max(0, pad) + horizon_label
        if len(sky_content) < inner:
            sky_content += " " * (inner - len(sky_content))
        sky.append(sky_content[:inner], style="dim blue")
        sky.append("\u2551", style="bright_white")
        lines.append(sky)

        # Road rows from far (top, narrow) to near (bottom, wide)
        for row_idx in range(road_lines):
            depth = row_idx / max(1, road_lines - 1)
            half_width = int(2 + depth * (inner // 2 - 3))
            curve = int((inner // 6) * (1 - depth) * math.sin(
                self._curve_phase + self._tick * 0.1
            ))
            center = inner // 2 + curve

            left = max(0, center - half_width)
            right = min(inner - 1, center + half_width)

            stripe = (self._tick + row_idx) % 4 < 2
            road_char = "\u2591" if stripe else "\u2592"
            edge_char = "\u258c" if (self._tick + row_idx) % 2 == 0 else "\u2590"
            grass_char = "\u00b7" if (self._tick + row_idx) % 2 == 0 else ","
            center_ch = "\u2502" if stripe else " "

            chars: list[str] = []
            styles: list[str] = []
            for i in range(inner):
                if i < left or i > right:
                    chars.append(grass_char)
                    styles.append("green")
                elif i in (left, right):
                    chars.append(edge_char)
                    styles.append(
                        "bold red" if (self._tick + row_idx) % 4 < 2 else "bold white"
                    )
                elif i == center and depth < 0.85:
                    chars.append(center_ch)
                    styles.append("bold yellow")
                else:
                    chars.append(road_char)
                    styles.append("bright_black")

            # Other cars
            for car_x, car_depth in self._other_cars:
                car_row = int(car_depth * road_lines)
                if car_row == row_idx:
                    cx = center + car_x
                    if 1 <= cx < inner - 2:
                        chars[cx - 1] = "\u2584"
                        chars[cx] = "\u2588"
                        chars[cx + 1] = "\u2584"
                        styles[cx - 1] = "bold bright_red"
                        styles[cx] = "bold bright_red"
                        styles[cx + 1] = "bold bright_red"

            text = Text()
            text.append("\u2551", style="bright_white")
            for ch, st in zip(chars, styles, strict=True):
                text.append(ch, style=st)
            text.append("\u2551", style="bright_white")
            lines.append(text)

        lines.append(frame_border_bottom(width))
        return lines

    def _update_state(self) -> None:
        self._speed += random.randint(-10, 10)
        self._speed = max(80, min(280, self._speed))

        if random.random() < 0.05:
            self._lap += 1
            self._position = max(1, min(8, self._position + random.choice([-1, 0, 1])))

        if random.random() < 0.2:
            self._curve_phase += random.uniform(-0.5, 0.5)

        if random.random() < 0.15 and len(self._other_cars) < 3:
            self._other_cars.append((random.randint(-8, 8), random.uniform(0.2, 0.8)))

        new_cars: list[tuple[int, float]] = []
        for cx, cd in self._other_cars:
            new_cd = cd + random.uniform(0.05, 0.15)
            if new_cd < 1.0:
                new_cars.append((cx + random.choice([-1, 0, 0, 1]), new_cd))
        self._other_cars = new_cars
