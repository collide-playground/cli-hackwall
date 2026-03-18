"""Live ASCII charts and sparklines."""

from __future__ import annotations

import random

from rich.text import Text

from claude_swarm.generators.base import register

_BLOCKS = "▁▂▃▄▅▆▇█"

_LABELS = [
    "CPU", "Memory", "Tokens/s", "Latency", "Requests",
    "Cache Hit%", "Queue", "Throughput", "GPU Util", "IOPS",
    "Bandwidth", "Errors/m",
]


@register
class AsciiChartGenerator:
    """Emits sparklines, bar charts, and metric readouts."""

    def __init__(self) -> None:
        self._data: list[float] = [random.uniform(10, 90) for _ in range(40)]
        self._label = random.choice(_LABELS)
        self._mode_cycle = 0

    def next_line(self) -> Text:
        # Random-walk the data
        last = self._data[-1]
        new_val = max(0.0, min(100.0, last + random.uniform(-8, 8)))
        self._data.append(new_val)
        if len(self._data) > 60:
            self._data = self._data[-60:]

        self._mode_cycle += 1
        mode = self._mode_cycle % 3

        if mode == 0:
            return self._sparkline()
        elif mode == 1:
            return self._bar()
        else:
            return self._value_line()

    def _sparkline(self) -> Text:
        chars = []
        for val in self._data[-35:]:
            idx = int(val / 100 * (len(_BLOCKS) - 1))
            chars.append(_BLOCKS[idx])
        spark = "".join(chars)
        val = self._data[-1]
        return Text(f" {self._label:>11}: {spark} {val:.1f}", style="magenta")

    def _bar(self) -> Text:
        val = self._data[-1]
        width = int(val / 100 * 25)
        bar = "█" * width + "░" * (25 - width)
        if val < 60:
            style = "green"
        elif val < 80:
            style = "yellow"
        else:
            style = "red"
        return Text(f" {self._label:>11} [{bar}] {val:.1f}%", style=style)

    def _value_line(self) -> Text:
        val = self._data[-1]
        prev = self._data[-2] if len(self._data) > 1 else val
        arrow = "▲" if val > prev else "▼"
        style = "green" if val > prev else "red"
        return Text(f" {self._label:>11}: {val:>8.2f} {arrow}", style=style)
