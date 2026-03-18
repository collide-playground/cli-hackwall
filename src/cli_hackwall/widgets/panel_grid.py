"""Dynamic grid container for session panels."""

from __future__ import annotations

import logging
import math
import random

from textual.widget import Widget

from cli_hackwall.chaos import ChaosConfig
from cli_hackwall.data.bot_names import random_bot_name
from cli_hackwall.widgets.session_panel import SessionPanel

log = logging.getLogger("cli_hackwall")


class PanelGrid(Widget):
    """Manages a dynamically-resizing grid of SessionPanels."""

    DEFAULT_CSS = """
    PanelGrid {
        layout: grid;
        grid-gutter: 1;
        width: 100%;
        height: 100%;
    }
    """

    def __init__(self, chaos: ChaosConfig) -> None:
        super().__init__()
        self.chaos = chaos
        self._counter = 0

    @property
    def panels(self) -> list[SessionPanel]:
        return list(self.query(SessionPanel))

    def spawn_panel(self) -> None:
        self._counter += 1
        panel = SessionPanel(
            bot_name=random_bot_name(),
            session_id=self._counter,
            chaos=self.chaos,
        )
        self.mount(panel)
        log.debug("Spawned panel #%d (%d total)", self._counter, len(self.panels))
        self._recalc()

    def close_random_panel(self) -> None:
        panels = self.panels
        if len(panels) <= self.chaos.min_panels:
            return
        victim = random.choice(panels)
        victim.shutdown()
        victim.remove()
        log.debug("Closed panel #%d (%d remaining)", victim.session_id, len(self.panels))
        self._recalc()

    def rearrange(self) -> None:
        """Shuffle panel visual order WITHOUT removing/re-mounting.

        We use move_child to reorder in the DOM. This avoids triggering
        on_mount again, which would create duplicate timers.
        """
        panels = self.panels
        if len(panels) < 2:
            return
        random.shuffle(panels)
        for i, panel in enumerate(panels):
            self.move_child(panel, before=i)
        log.debug("Rearranged %d panels", len(panels))
        self._recalc()

    def _recalc(self) -> None:
        """Recalculate grid dimensions and assign random spans.

        The goal is a tight grid that fills the entire screen with no
        empty rows or columns.
        """
        panels = self.panels
        count = len(panels)
        if count == 0:
            return

        # Pick column count — aim for roughly square grid
        cols = max(1, math.ceil(math.sqrt(count)))
        if random.random() < self.chaos.grid_rearrange_probability * 0.2:
            cols = random.randint(max(1, cols - 1), min(count, cols + 2))

        rows = math.ceil(count / cols)
        total_slots = cols * rows

        # Reset all spans to 1x1 first
        for panel in panels:
            panel.styles.column_span = 1
            panel.styles.row_span = 1

        # Only assign spans if we have spare grid slots to absorb them.
        # Each span "consumes" extra slots — we can only hand out as many
        # extra slots as (total_slots - count).
        spare = total_slots - count
        if spare > 0 and count >= 4 and cols >= 2:
            span_prob = min(0.25, self.chaos.level * 0.025)
            shuffled = list(panels)
            random.shuffle(shuffled)
            for panel in shuffled:
                if spare <= 0:
                    break
                roll = random.random()
                if roll < span_prob * 0.2 and spare >= 3 and cols >= 2 and rows >= 2:
                    panel.styles.column_span = 2
                    panel.styles.row_span = 2
                    spare -= 3
                elif roll < span_prob and spare >= 1 and cols >= 2:
                    panel.styles.column_span = 2
                    panel.styles.row_span = 1
                    spare -= 1
                elif roll < span_prob * 1.5 and spare >= 1 and rows >= 2:
                    panel.styles.column_span = 1
                    panel.styles.row_span = 2
                    spare -= 1

        self.styles.grid_size_columns = cols
        self.styles.grid_size_rows = rows
