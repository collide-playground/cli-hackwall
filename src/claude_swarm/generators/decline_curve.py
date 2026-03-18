"""Oil & gas decline curve chart — fixed-frame animated production plot."""

from __future__ import annotations

import math
import random

from rich.text import Text

from claude_swarm.data.pipeline_data import random_basin, random_operator, random_well
from claude_swarm.generators.base import register

_BLOCKS = " ▁▂▃▄▅▆▇█"

# Hyperbolic decline parameters
_DI_RANGE = (0.03, 0.12)  # initial decline rate per month
_B_RANGE = (0.5, 1.8)  # hyperbolic exponent
_QI_RANGE = (800, 3500)  # initial production rate (bbl/d or mcf/d)

_PRODUCT_TYPES = [
    ("OIL", "BOPD", "green"),
    ("GAS", "MCFD", "cyan"),
    ("CONDENSATE", "BOPD", "yellow"),
]


@register
class DeclineCurveGenerator:
    """Fixed-frame animated decline curve chart."""

    fixed_frame: bool = True
    persist: bool = True
    unique: bool = True

    def __init__(self) -> None:
        self._tick = 0
        self._month = 0
        self._history: list[float] = []
        self._qi = 0.0
        self._di = 0.0
        self._b = 0.0
        self._well_name = ""
        self._basin = ""
        self._operator = ""
        self._product = ""
        self._unit = ""
        self._color = ""
        self._eur = 0.0
        self._new_well()

    def next_line(self) -> Text:
        return Text("")

    def render_frame(self, width: int, height: int) -> list[Text]:
        self._tick += 1

        # Advance production every 2 ticks
        if self._tick % 2 == 0:
            self._month += 1
            q = self._calc_rate(self._month)
            self._history.append(q)
            self._eur += q * 30 / 1000  # rough cumulative in Mbbl

        # Chart area
        chart_w = max(10, width - 12)  # leave room for y-axis labels
        chart_h = max(4, height - 7)  # header + footer + axis

        # If curve has run its course, start a new well
        max_months = chart_w
        if self._month > max_months or (
            self._history and self._history[-1] < self._qi * 0.05
        ):
            self._new_well()

        return self._render(width, height, chart_w, chart_h)

    def _new_well(self) -> None:
        self._month = 0
        self._history.clear()
        self._qi = random.uniform(*_QI_RANGE)
        self._di = random.uniform(*_DI_RANGE)
        self._b = random.uniform(*_B_RANGE)
        self._well_name = random_well()
        self._basin = random_basin()
        self._operator = random_operator()
        prod = random.choice(_PRODUCT_TYPES)
        self._product = prod[0]
        self._unit = prod[1]
        self._color = prod[2]
        self._eur = 0.0
        # Seed first point
        self._history.append(self._qi)

    def _calc_rate(self, month: int) -> float:
        """Hyperbolic decline: q(t) = qi / (1 + b*di*t)^(1/b)."""
        if month <= 0:
            return self._qi
        denom = 1.0 + self._b * self._di * month
        if denom <= 0:
            return 0.0
        return self._qi / math.pow(denom, 1.0 / self._b)

    def _render(
        self, width: int, height: int, chart_w: int, chart_h: int,
    ) -> list[Text]:
        lines: list[Text] = []

        # Header
        header = Text()
        header.append(f" {self._well_name}", style="bold bright_white")
        header.append(f"  {self._basin}", style="dim white")
        lines.append(header)

        sub = Text()
        sub.append(f" {self._operator}", style="dim yellow")
        sub.append(f"  {self._product} DECLINE", style=f"bold {self._color}")
        lines.append(sub)

        # Stats line
        current = self._history[-1] if self._history else self._qi
        stats = Text()
        stats.append(f" Qi:{self._qi:.0f}", style="dim white")
        stats.append(f"  Qc:{current:.0f} {self._unit}", style=f"bold {self._color}")
        stats.append(f"  EUR:{self._eur:.0f}M", style="dim cyan")
        stats.append(f"  Mo:{self._month}", style="dim white")
        lines.append(stats)

        # Y-axis range
        y_max = self._qi * 1.1
        y_min = 0.0

        # Render chart rows (top = high value, bottom = low value)
        label_w = 6
        for row in range(chart_h):
            text = Text()
            # Y-axis label (only a few)
            y_val = y_max - (row / max(1, chart_h - 1)) * (y_max - y_min)
            if row == 0 or row == chart_h - 1 or row == chart_h // 2:
                lbl = f"{y_val:>5.0f}"
            else:
                lbl = "     "
            text.append(lbl + "│", style="dim white")

            # Plot area
            for col in range(chart_w):
                if col < len(self._history):
                    val = self._history[col]
                    # What fraction of chart_h does this value fill?
                    frac = (val - y_min) / max(1, y_max - y_min)
                    # The row from bottom that this value reaches
                    fill_row = chart_h - 1 - row
                    fill_target = frac * chart_h

                    if fill_row < fill_target - 1:
                        # Full block
                        text.append("█", style=self._color)
                    elif fill_row < fill_target:
                        # Partial block
                        idx = int((fill_target - fill_row) * (len(_BLOCKS) - 1))
                        idx = max(0, min(idx, len(_BLOCKS) - 1))
                        text.append(_BLOCKS[idx], style=self._color)
                    else:
                        text.append(" ")
                else:
                    # Future area — dim dots for projection
                    if col % 4 == 0:
                        proj = self._calc_rate(col)
                        frac = (proj - y_min) / max(1, y_max - y_min)
                        fill_row = chart_h - 1 - row
                        if abs(fill_row - (1 - frac) * chart_h) < 0.8:
                            text.append("·", style="dim white")
                        else:
                            text.append(" ")
                    else:
                        text.append(" ")

            lines.append(text)

        # X-axis
        axis = Text()
        axis.append(" " * label_w + "└", style="dim white")
        x_line = ""
        for col in range(chart_w):
            if col % 12 == 0 and col > 0:
                x_line += "┬"
            else:
                x_line += "─"
        axis.append(x_line, style="dim white")
        lines.append(axis)

        # X-axis labels
        x_labels = Text()
        x_labels.append(" " * (label_w + 1), style="")
        for col in range(chart_w):
            if col % 12 == 0 and col > 0:
                mo_str = str(col)
                x_labels.append(mo_str, style="dim white")
                # skip chars we just wrote
            elif col % 12 > 0 and col % 12 < 3:
                pass  # space consumed by label
            else:
                x_labels.append(" ")
        lines.append(x_labels)

        # Pad
        while len(lines) < height:
            lines.append(Text())

        return lines[:height]
