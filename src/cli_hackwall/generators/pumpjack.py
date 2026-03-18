"""Animated oil pumpjack — fixed-frame keyframe animation."""

from __future__ import annotations

import random

from rich.text import Text

from cli_hackwall.generators.base import register

# Crank wheel symbols rotating through the cycle
_CRANK = ["◯", "◑", "●", "◐"]

# ---------------------------------------------------------------------------
# Large frames (~20 rows).  6 keyframes for a full rocking cycle.
#
# Anatomy (matching reference silhouette):
#   - Horse head: curved piece at top-left, cable hangs from its nose
#   - Walking beam: long horizontal bar from horse head rightward
#   - Samson post: A-frame with ladder rungs, supports beam in centre
#   - Pitman arm: diagonal from beam end down to crank
#   - Crank/counterweight: rotating wheel, lower-right
#   - Platform: rectangular railing base under crank
#   - Wellhead: small valve at ground level beneath cable
#
# '@' is replaced by a rotating crank symbol at render time.
# '#' marks the pitman arm (colored separately).
# ---------------------------------------------------------------------------

_FRAMES_LARGE: list[list[str]] = [
    [  # Frame 0 — horse head fully UP
        "                                            ",
        "      ▄▀▀▀▀▀▄                               ",
        "     █▀      ▀████████████████████████▄      ",
        "    ▐█  ▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄█▀     ",
        "     ▀  │            ╱╲             #        ",
        "     │  │           ╱  ╲           #         ",
        "     │  │          ╱╱══╲╲         #          ",
        "     │  │         ╱╱════╲╲       @           ",
        "     │  │        ╱╱══════╲╲   ┌──────┐       ",
        "     │  │       ╱╱════════╲╲  │ ████ │       ",
        "     │  │      ╱╱══════════╲╲ │ ████ │       ",
        "     │  │     ╱╱════════════╲╲│      │       ",
        "    ┌┴┐ └────╱╱══════════════╲└──────┘       ",
        "    │█│     ▀▀                ▀▀             ",
        "    └╥┘                                      ",
        " ════╩═══════════════════════════════════    ",
        "  ░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░    ",
        "  ░░▒░░░░░▒░░░░░░░░░░░░░░░▒░░░░▒░░░░░░░    ",
    ],
    [  # Frame 1 — descending
        "                                            ",
        "                                            ",
        "      ▄▀▀▀▀▀▄                               ",
        "     █▀      ▀██████████████████████████▄    ",
        "    ▐█  ▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄█▌   ",
        "     ▀  │            ╱╲              #  ▀    ",
        "     │  │           ╱  ╲            #        ",
        "     │  │          ╱╱══╲╲         @          ",
        "     │  │         ╱╱════╲╲     ┌──────┐      ",
        "     │  │        ╱╱══════╲╲    │ ████ │      ",
        "     │  │       ╱╱════════╲╲   │ ████ │      ",
        "     │  │      ╱╱══════════╲╲  │      │      ",
        "    ┌┴┐ └────╱╱══════════════╲─└──────┘      ",
        "    │█│     ▀▀                ▀▀             ",
        "    └╥┘                                      ",
        " ════╩═══════════════════════════════════    ",
        "  ░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░    ",
        "  ░░▒░░░░░▒░░░░░░░░░░░░░░░▒░░░░▒░░░░░░░    ",
    ],
    [  # Frame 2 — descending more
        "                                            ",
        "                                            ",
        "                                            ",
        "      ▄▀▀▀▀▀▄                               ",
        "     █▀      ▀████████████████████████████▄  ",
        "    ▐█  ▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄█▌ ",
        "     ▀  │            ╱╲               #  ▀  ",
        "     │  │           ╱  ╲             @      ",
        "     │  │          ╱╱══╲╲         ┌──────┐  ",
        "     │  │         ╱╱════╲╲        │ ████ │  ",
        "     │  │        ╱╱══════╲╲       │ ████ │  ",
        "     │  │       ╱╱════════╲╲      │      │  ",
        "    ┌┴┐ └────╱╱══════════════╲────└──────┘  ",
        "    │█│     ▀▀                ▀▀            ",
        "    └╥┘                                     ",
        " ════╩═══════════════════════════════════    ",
        "  ░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░    ",
        "  ░░▒░░░░░▒░░░░░░░░░░░░░░░▒░░░░▒░░░░░░░    ",
    ],
    [  # Frame 3 — horse head fully DOWN
        "                                            ",
        "                                            ",
        "                                            ",
        "                                            ",
        "      ▄▀▀▀▀▀▄                               ",
        "     █▀      ▀██████████████████████████████▄",
        "    ▐█  ▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄█",
        "     ▀  │            ╱╲              @   ▀  ",
        "     │  │           ╱  ╲          ┌──────┐  ",
        "     │  │          ╱╱══╲╲         │ ████ │  ",
        "     │  │         ╱╱════╲╲        │ ████ │  ",
        "     │  │        ╱╱══════╲╲       │      │  ",
        "    ┌┴┐ └────╱╱════════════╲╲─────└──────┘  ",
        "    │█│     ▀▀                ▀▀            ",
        "    └╥┘                                     ",
        " ════╩═══════════════════════════════════    ",
        "  ░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░    ",
        "  ░░▒░░░░░▒░░░░░░░░░░░░░░░▒░░░░▒░░░░░░░    ",
    ],
    [  # Frame 4 — rising (same as frame 2 mirrored in time)
        "                                            ",
        "                                            ",
        "                                            ",
        "      ▄▀▀▀▀▀▄                               ",
        "     █▀      ▀████████████████████████████▄  ",
        "    ▐█  ▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄█▌ ",
        "     ▀  │            ╱╲               #  ▀  ",
        "     │  │           ╱  ╲             @      ",
        "     │  │          ╱╱══╲╲         ┌──────┐  ",
        "     │  │         ╱╱════╲╲        │ ████ │  ",
        "     │  │        ╱╱══════╲╲       │ ████ │  ",
        "     │  │       ╱╱════════╲╲      │      │  ",
        "    ┌┴┐ └────╱╱══════════════╲────└──────┘  ",
        "    │█│     ▀▀                ▀▀            ",
        "    └╥┘                                     ",
        " ════╩═══════════════════════════════════    ",
        "  ░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░    ",
        "  ░░▒░░░░░▒░░░░░░░░░░░░░░░▒░░░░▒░░░░░░░    ",
    ],
    [  # Frame 5 — rising more (same as frame 1 mirrored in time)
        "                                            ",
        "                                            ",
        "      ▄▀▀▀▀▀▄                               ",
        "     █▀      ▀██████████████████████████▄    ",
        "    ▐█  ▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄█▌   ",
        "     ▀  │            ╱╲              #  ▀    ",
        "     │  │           ╱  ╲            #        ",
        "     │  │          ╱╱══╲╲         @          ",
        "     │  │         ╱╱════╲╲     ┌──────┐      ",
        "     │  │        ╱╱══════╲╲    │ ████ │      ",
        "     │  │       ╱╱════════╲╲   │ ████ │      ",
        "     │  │      ╱╱══════════╲╲  │      │      ",
        "    ┌┴┐ └────╱╱══════════════╲─└──────┘      ",
        "    │█│     ▀▀                ▀▀             ",
        "    └╥┘                                      ",
        " ════╩═══════════════════════════════════    ",
        "  ░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░    ",
        "  ░░▒░░░░░▒░░░░░░░░░░░░░░░▒░░░░▒░░░░░░░    ",
    ],
]

# ---------------------------------------------------------------------------
# Small frames (~15 rows) — compact version for narrow/short panels
# ---------------------------------------------------------------------------
_FRAMES_SMALL: list[list[str]] = [
    [  # Frame 0 — horse head UP
        "    ▄▀▀▀▄                        ",
        "   █▀    ▀███████████████▄        ",
        "  ▐█ ▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄█▀       ",
        "   ▀ │        ╱╲       #          ",
        "   │ │       ╱══╲     @           ",
        "   │ │      ╱╱══╲╲ ┌──────┐       ",
        "   │ │     ╱╱════╲╲│ ████ │       ",
        "   │ │    ╱╱══════╲╲│ ████ │      ",
        "  ┌┴┐└──╱╱════════╲╲└──────┘      ",
        "  │█│  ▀▀           ▀▀            ",
        "  └╥┘                             ",
        " ══╩══════════════════════════    ",
        "  ░░░░░░░░░░░░░░░░░░░░░░░░░░░    ",
    ],
    [  # Frame 1 — descending
        "                                  ",
        "    ▄▀▀▀▄                         ",
        "   █▀    ▀█████████████████▄      ",
        "  ▐█ ▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄█▌     ",
        "   ▀ │        ╱╲       @  ▀      ",
        "   │ │       ╱══╲   ┌──────┐     ",
        "   │ │      ╱╱══╲╲  │ ████ │     ",
        "   │ │     ╱╱════╲╲ │ ████ │     ",
        "  ┌┴┐└──╱╱══════════╲└──────┘     ",
        "  │█│  ▀▀            ▀▀           ",
        "  └╥┘                             ",
        " ══╩══════════════════════════    ",
        "  ░░░░░░░░░░░░░░░░░░░░░░░░░░░    ",
    ],
    [  # Frame 2 — descending more
        "                                  ",
        "                                  ",
        "    ▄▀▀▀▄                         ",
        "   █▀    ▀███████████████████▄    ",
        "  ▐█ ▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄█▌   ",
        "   ▀ │        ╱╲        @  ▀     ",
        "   │ │       ╱══╲    ┌──────┐    ",
        "   │ │      ╱╱══╲╲   │ ████ │    ",
        "  ┌┴┐└──╱╱════════╲╲─└──────┘    ",
        "  │█│  ▀▀            ▀▀          ",
        "  └╥┘                            ",
        " ══╩══════════════════════════    ",
        "  ░░░░░░░░░░░░░░░░░░░░░░░░░░░    ",
    ],
    [  # Frame 3 — horse head DOWN
        "                                  ",
        "                                  ",
        "                                  ",
        "    ▄▀▀▀▄                         ",
        "   █▀    ▀█████████████████████▄  ",
        "  ▐█ ▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄█▌ ",
        "   ▀ │        ╱╲       @    ▀    ",
        "   │ │       ╱══╲   ┌──────┐     ",
        "  ┌┴┐└──╱╱══════╲╲─└──────┘      ",
        "  │█│  ▀▀          ▀▀             ",
        "  └╥┘                             ",
        " ══╩══════════════════════════    ",
        "  ░░░░░░░░░░░░░░░░░░░░░░░░░░░    ",
    ],
    [  # Frame 4 — rising
        "                                  ",
        "                                  ",
        "    ▄▀▀▀▄                         ",
        "   █▀    ▀███████████████████▄    ",
        "  ▐█ ▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄█▌   ",
        "   ▀ │        ╱╲        @  ▀     ",
        "   │ │       ╱══╲    ┌──────┐    ",
        "   │ │      ╱╱══╲╲   │ ████ │    ",
        "  ┌┴┐└──╱╱════════╲╲─└──────┘    ",
        "  │█│  ▀▀            ▀▀          ",
        "  └╥┘                            ",
        " ══╩══════════════════════════    ",
        "  ░░░░░░░░░░░░░░░░░░░░░░░░░░░    ",
    ],
    [  # Frame 5 — rising more
        "                                  ",
        "    ▄▀▀▀▄                         ",
        "   █▀    ▀█████████████████▄      ",
        "  ▐█ ▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄█▌     ",
        "   ▀ │        ╱╲       @  ▀      ",
        "   │ │       ╱══╲   ┌──────┐     ",
        "   │ │      ╱╱══╲╲  │ ████ │     ",
        "   │ │     ╱╱════╲╲ │ ████ │     ",
        "  ┌┴┐└──╱╱══════════╲└──────┘     ",
        "  │█│  ▀▀            ▀▀           ",
        "  └╥┘                             ",
        " ══╩══════════════════════════    ",
        "  ░░░░░░░░░░░░░░░░░░░░░░░░░░░    ",
    ],
]

# Character → style mapping
_STYLE_MAP: dict[str, str] = {
    # Horse head / solid structure
    "█": "bright_white",
    "▄": "bright_white",
    "▀": "bright_white",
    "▐": "bright_white",
    "▌": "bright_white",
    # Samson post rungs
    "═": "rgb(160,140,100)",
    # Structural metal
    "▓": "bright_black",
    "│": "white",
    "┌": "white",
    "┐": "white",
    "└": "white",
    "┘": "white",
    "┤": "white",
    "─": "white",
    "┴": "white",
    "╥": "white",
    "╩": "white",
    # A-frame legs
    "╱": "white",
    "╲": "white",
    # Ground rail
    "════": "dim white",
    # Wellhead
    "▕": "dim white",
    "▏": "dim white",
    # Ground
    "░": "rgb(120,90,40)",
    "▒": "rgb(100,70,30)",
    # Pitman arm
    "#": "rgb(180,140,80)",
    # Crank — handled specially
    "@": "bold bright_white",
}


def _colorize_line(raw: str, width: int, frame_idx: int, row: int, total: int) -> Text:
    """Convert a raw art string to a colored Text, centered in *width*."""
    text = Text()
    art_w = len(raw)
    pad_left = max(0, (width - art_w) // 2)
    pad_right = max(0, width - art_w - pad_left)

    is_ground = row >= total - 2

    if is_ground:
        fill_style = "rgb(120,90,40)"
        fill_char = "░"
    else:
        fill_style = ""
        fill_char = " "

    if pad_left > 0:
        text.append(fill_char * pad_left, style=fill_style)

    crank_sym = _CRANK[frame_idx % len(_CRANK)]
    for ch in raw:
        if ch == "@":
            text.append(crank_sym, style="bold bright_white")
        elif ch == "#":
            text.append("╲", style="rgb(180,140,80)")
        elif ch in _STYLE_MAP:
            text.append(ch, style=_STYLE_MAP[ch])
        elif ch == " ":
            if is_ground:
                text.append("░", style=fill_style)
            else:
                text.append(" ")
        else:
            text.append(ch, style="dim white")

    if pad_right > 0:
        text.append(fill_char * pad_right, style=fill_style)

    return text


@register
class PumpjackGenerator:
    """Fixed-frame animated oil pumpjack."""

    fixed_frame: bool = True
    persist: bool = True
    unique: bool = True

    def __init__(self) -> None:
        self._tick = 0
        self._rng = random.Random()

    def next_line(self) -> Text:
        return Text("")

    def render_frame(self, width: int, height: int) -> list[Text]:
        self._tick += 1

        frames = _FRAMES_LARGE if height >= 18 else _FRAMES_SMALL
        frame_idx = (self._tick // 3) % len(frames)
        art = frames[frame_idx]
        art_rows = len(art)

        lines: list[Text] = []

        sky_extra = max(0, height - art_rows)
        sky_above = sky_extra // 2
        ground_below = sky_extra - sky_above

        for _r in range(sky_above):
            line = Text()
            line.append(" " * width)
            lines.append(line)

        total = art_rows
        for row_i, raw in enumerate(art):
            lines.append(_colorize_line(raw, width, frame_idx, row_i, total))

        for _r in range(ground_below):
            line = Text()
            ground = ""
            for _ in range(width):
                c = self._rng.choice("░░░░░▒▒░░░")
                ground += c
            line.append(ground, style="rgb(120,90,40)")
            lines.append(line)

        return lines[:height]
