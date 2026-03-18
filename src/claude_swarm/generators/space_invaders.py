"""Space Invaders arcade simulation — fixed-frame, fills panel."""

from __future__ import annotations

import random

from rich.text import Text

from claude_swarm.generators.base import register
from claude_swarm.generators.game_common import frame_border_bottom, frame_border_top, frame_row

_ALIENS = [
    ("\u2554\u2557", "/\\"),   # squid  ╔╗
    ("\u251c\u2524", "\u255e\u2561"),   # crab  ├┤ ╞╡
    ("\u2229\u2229", "\u03a9\u03a9"),   # octopus ∩∩ ΩΩ
]


@register
class SpaceInvadersGenerator:
    """Fixed-frame Space Invaders — fills available panel size."""

    fixed_frame: bool = True
    persist: bool = True
    unique: bool = True

    def __init__(self) -> None:
        self._frame_tick = 0
        self._alien_x = 2
        self._alien_dir = 1
        self._player_x = 10
        self._bullet_y: int | None = None
        self._bullet_x: int | None = None
        self._score = 0
        self._wave = 1
        self._alien_rows = 5
        self._alien_cols = 8
        self._aliens: list[list[bool]] = []
        self._shields: list[int] = []
        self._shield_hp: list[int] = []
        self._sized = False

    def _init_for_size(self, width: int) -> None:
        inner = width - 2
        self._alien_cols = max(3, (inner - 4) // 3)
        self._player_x = inner // 2
        self._aliens = [[True] * self._alien_cols for _ in range(self._alien_rows)]
        self._shields = list(range(4, inner - 4, max(6, inner // 5)))
        self._shield_hp = [4] * len(self._shields)
        self._sized = True

    def next_line(self) -> Text:
        return Text("")

    def render_frame(self, width: int, height: int) -> list[Text]:
        """Render complete game frame sized to panel."""
        if not self._sized:
            self._init_for_size(width)

        self._step_simulation(width)
        self._frame_tick += 1
        frame_idx = self._frame_tick % 2
        inner = width - 2
        lines: list[Text] = []

        lines.append(frame_border_top(width))

        # Score bar
        score_str = f" SCORE:{self._score:05d}  WAVE:{self._wave}"
        lines.append(frame_row(score_str, width, "bold cyan"))
        lines.append(frame_row("", width))

        # Alien rows
        for row_idx in range(self._alien_rows):
            row_str = [" "] * inner
            alien_type = _ALIENS[row_idx % len(_ALIENS)]
            sprite = alien_type[frame_idx]
            for col in range(self._alien_cols):
                if self._aliens[row_idx][col]:
                    x = self._alien_x + col * 3
                    if 0 <= x < inner - 1:
                        row_str[x] = sprite[0]
                        row_str[x + 1] = sprite[1]
            style = ["green", "yellow", "red"][row_idx % 3]
            lines.append(frame_row("".join(row_str), width, style))

        # Gap fills remaining height between aliens and shields/player
        fixed_rows = 3 + self._alien_rows + 3  # borders+score+blank + aliens + shields+player
        gap_rows = max(1, height - fixed_rows)
        for gap_i in range(gap_rows):
            row_str = [" "] * inner
            if self._bullet_y is not None and self._bullet_x is not None:
                bullet_row = gap_rows - 1 - self._bullet_y
                if gap_i == bullet_row and 0 <= self._bullet_x < inner:
                    row_str[self._bullet_x] = "|"
            lines.append(frame_row("".join(row_str), width))

        # Shields
        shield_row = [" "] * inner
        shield_chars = [
            "\u2584\u2588\u2588\u2584", "\u2584\u2588\u2584 ",
            "\u2584\u2588  ", "\u2584   ",
        ]
        for i, sx in enumerate(self._shields):
            hp = max(0, min(3, self._shield_hp[i] - 1))
            sh = shield_chars[3 - hp] if self._shield_hp[i] > 0 else "    "
            for j, ch in enumerate(sh):
                if sx + j < inner:
                    shield_row[sx + j] = ch
        lines.append(frame_row("".join(shield_row), width, "bright_white"))

        # Player
        player_row = [" "] * inner
        px = self._player_x
        if 1 <= px < inner - 1:
            player_row[px - 1] = "\u2584"
            player_row[px] = "\u25b2"
            player_row[px + 1] = "\u2584"
        lines.append(frame_row("".join(player_row), width, "bright_green"))

        lines.append(frame_border_bottom(width))
        return lines

    def _step_simulation(self, width: int) -> None:
        inner = width - 2
        self._alien_x += self._alien_dir
        max_x = inner - 2 - self._alien_cols * 3
        if self._alien_x >= max_x or self._alien_x <= 1:
            self._alien_dir = -self._alien_dir

        # Auto-aim
        live_cols = []
        for col in range(self._alien_cols):
            if any(self._aliens[row][col] for row in range(self._alien_rows)):
                live_cols.append(self._alien_x + col * 3)
        if live_cols:
            target = random.choice(live_cols)
            if self._player_x < target:
                self._player_x = min(self._player_x + 2, inner - 3)
            elif self._player_x > target:
                self._player_x = max(self._player_x - 2, 2)

        if self._bullet_y is None and random.random() < 0.4:
            self._bullet_x = self._player_x
            self._bullet_y = 0

        if self._bullet_y is not None:
            self._bullet_y += 1
            if self._bullet_y > self._alien_rows + 8:
                self._bullet_y = None
                self._bullet_x = None
            else:
                self._check_hit()

        if random.random() < 0.05 and self._shields:
            idx = random.randint(0, len(self._shields) - 1)
            if self._shield_hp[idx] > 0:
                self._shield_hp[idx] -= 1

        if not any(
            self._aliens[r][c]
            for r in range(self._alien_rows)
            for c in range(self._alien_cols)
        ):
            self._wave += 1
            self._aliens = [[True] * self._alien_cols for _ in range(self._alien_rows)]
            self._alien_x = 2
            self._shield_hp = [4] * len(self._shields)

    def _check_hit(self) -> None:
        if self._bullet_y is None or self._bullet_x is None:
            return
        for row in range(self._alien_rows):
            for col in range(self._alien_cols):
                if not self._aliens[row][col]:
                    continue
                ax = self._alien_x + col * 3
                target_row = self._alien_rows - 1 - row
                if self._bullet_y == target_row and abs(self._bullet_x - ax) <= 1:
                    self._aliens[row][col] = False
                    self._score += (self._alien_rows - row) * 10
                    self._bullet_y = None
                    self._bullet_x = None
                    return
