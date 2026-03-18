"""ChaosEngine: scales all randomness and timing by the --chaos level."""

from __future__ import annotations

import random
from dataclasses import dataclass


@dataclass(frozen=True)
class ChaosConfig:
    """All timing and probability derived from a single chaos level 1-10."""

    level: int

    # --- Panel management ---

    @property
    def initial_panel_count(self) -> int:
        return 2 + self.level  # 3 at 1, 12 at 10

    @property
    def max_panels(self) -> int:
        return 4 + self.level + (self.level // 2)  # 5 at 1, 19 at 10

    @property
    def min_panels(self) -> int:
        return max(2, self.level)

    @property
    def panel_spawn_interval(self) -> tuple[float, float]:
        """(min, max) seconds between spawn/close events."""
        high = 20.0 - self.level * 1.5
        low = max(1.0, 8.0 - self.level * 0.7)
        return (low, max(low + 0.1, high))

    @property
    def panel_close_probability(self) -> float:
        return 0.15 + self.level * 0.045  # 0.195 at 1, 0.6 at 10

    # --- Content ---

    @property
    def content_tick_interval(self) -> tuple[float, float]:
        """(min, max) seconds between content line emissions."""
        high = 2.0 - self.level * 0.15
        low = max(0.15, 0.6 - self.level * 0.04)
        return (max(0.15, low), max(0.2, high))

    @property
    def content_rotation_interval(self) -> tuple[float, float]:
        """(min, max) seconds before a panel switches content type."""
        high = 60.0 - self.level * 4.0
        low = max(8.0, 25.0 - self.level * 1.5)
        return (low, max(low + 1.0, high))

    @property
    def burst_probability(self) -> float:
        return 0.05 + self.level * 0.03

    @property
    def burst_line_count(self) -> tuple[int, int]:
        return (2, 4 + self.level * 2)  # (2,6) at 1, (2,24) at 10

    # --- Grid ---

    @property
    def grid_rearrange_probability(self) -> float:
        return self.level * 0.06

    def rand(self, interval: tuple[float, float]) -> float:
        """Random float in an interval range."""
        return random.uniform(interval[0], interval[1])

    def rand_int(self, interval: tuple[int, int]) -> int:
        """Random int in an interval range."""
        return random.randint(interval[0], interval[1])
