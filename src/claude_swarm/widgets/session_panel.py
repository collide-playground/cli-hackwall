"""A single fake Claude Code session panel."""

from __future__ import annotations

import logging
import random

from rich.text import Text
from textual.app import ComposeResult
from textual.timer import Timer
from textual.widget import Widget
from textual.widgets import RichLog, Static

from claude_swarm.chaos import ChaosConfig
from claude_swarm.generators.base import (
    ContentGenerator,
    create_random_generator,
    release_generator,
)

log = logging.getLogger("claude_swarm")

SPINNERS = ["⠋", "⠙", "⠹", "⠸", "⠼", "⠴", "⠦", "⠧", "⠇", "⠏"]

STATUSES = [
    "thinking", "writing", "reading", "executing",
    "analyzing", "refactoring", "searching", "planning",
]

MODELS = ["opus-4-6", "sonnet-4-6", "opus-4", "sonnet-4", "haiku-4-5"]


class PanelTitleBar(Static):
    """Title bar showing bot name, session ID, and status."""

    pass


class PanelStatusBar(Static):
    """Status bar with fake token count, model, cost."""

    pass


class SessionPanel(Widget):
    """A single fake Claude Code session panel."""

    def __init__(
        self,
        bot_name: str,
        session_id: int,
        chaos: ChaosConfig,
    ) -> None:
        super().__init__()
        self.bot_name = bot_name
        self.session_id = session_id
        self.chaos = chaos
        self._generator: ContentGenerator | None = None
        self._spinner_idx = 0
        self._tokens_in = random.randint(100, 8000)
        self._tokens_out = random.randint(50, 3000)
        self._model = random.choice(MODELS)
        self._status = random.choice(STATUSES)
        self._content_timer: Timer | None = None
        self._rotation_timer: Timer | None = None
        self._spinner_timer: Timer | None = None
        self._started = False

    def compose(self) -> ComposeResult:
        yield PanelTitleBar(self._render_title())
        yield RichLog(
            highlight=True,
            markup=True,
            wrap=True,
            max_lines=150,
            auto_scroll=True,
            classes="content-log",
        )
        yield PanelStatusBar(self._render_status())

    def on_mount(self) -> None:
        # Guard: only start timers once. If we get re-mounted (e.g. by
        # a buggy rearrange), don't create duplicate timers.
        if self._started:
            log.warning("Panel #%d re-mounted — skipping timers", self.session_id)
            return
        self._started = True
        self._generator = create_random_generator()
        self._schedule_content()
        self._schedule_rotation()
        # Spinner at 0.25s — fast enough to look animated, slow enough to not flood
        self._spinner_timer = self.set_interval(0.25, self._tick_spinner)
        log.debug("Panel #%d started (3 timers)", self.session_id)

    def _render_title(self) -> Text:
        spin = SPINNERS[self._spinner_idx % len(SPINNERS)]
        text = Text()
        text.append(f" {spin} ", style="bold")
        text.append(self.bot_name, style="bold")
        text.append(f" [#{self.session_id:04d}]", style="dim")
        text.append(f" — {self._status}", style="italic")
        return text

    def _render_status(self) -> Text:
        cost = (self._tokens_in * 0.000015) + (self._tokens_out * 0.000075)
        ctx_pct = random.randint(20, 95)
        text = Text()
        text.append(f" {self._model}", style="bold")
        text.append(f" | ↑{self._tokens_in:,} ↓{self._tokens_out:,}", style="dim")
        text.append(f" | ${cost:.4f}", style="dim")
        text.append(f" | ctx:{ctx_pct}%", style="dim")
        return text

    def _tick_spinner(self) -> None:
        if not self.is_mounted:
            return
        self._spinner_idx += 1
        self._tokens_in += random.randint(0, 80)
        self._tokens_out += random.randint(0, 40)
        if random.random() < 0.03:
            self._status = random.choice(STATUSES)
        try:
            self.query_one(PanelTitleBar).update(self._render_title())
            self.query_one(PanelStatusBar).update(self._render_status())
        except Exception:
            pass

    def _schedule_content(self) -> None:
        interval = self.chaos.rand(self.chaos.content_tick_interval)
        self._content_timer = self.set_timer(interval, self._emit_content)

    def _emit_content(self) -> None:
        if not self.is_mounted or self._generator is None:
            return
        try:
            log_widget = self.query_one(RichLog)
        except Exception:
            return

        render_frame = getattr(self._generator, "render_frame", None)
        if render_frame is not None:
            w = log_widget.size.width - 2  # subtract padding
            h = log_widget.size.height
            if w > 10 and h > 5:
                log_widget.clear()
                for line in render_frame(w, h):
                    log_widget.write(line)
        elif random.random() < self.chaos.burst_probability:
            count = self.chaos.rand_int(self.chaos.burst_line_count)
            for _ in range(count):
                log_widget.write(self._generator.next_line())
        else:
            log_widget.write(self._generator.next_line())

        self._schedule_content()

    def _schedule_rotation(self) -> None:
        interval = self.chaos.rand(self.chaos.content_rotation_interval)
        self._rotation_timer = self.set_timer(interval, self._rotate)

    def _rotate(self) -> None:
        if not self.is_mounted:
            return
        if getattr(self._generator, "persist", False):
            self._schedule_rotation()
            return
        if self._generator is not None:
            release_generator(self._generator)
        try:
            log_widget = self.query_one(RichLog)
            log_widget.clear()
        except Exception:
            pass
        self._generator = create_random_generator()
        self._status = random.choice(STATUSES)
        self._schedule_rotation()

    def shutdown(self) -> None:
        """Cancel all timers before removal."""
        for timer in (self._content_timer, self._rotation_timer, self._spinner_timer):
            if timer is not None:
                timer.stop()
        if self._generator is not None:
            release_generator(self._generator)
        log.debug("Panel #%d shut down", self.session_id)
