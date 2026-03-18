"""Main Textual application for claude-swarm."""

from __future__ import annotations

from pathlib import Path

from textual.app import App, ComposeResult
from textual.binding import Binding

from claude_swarm.chaos import ChaosConfig
from claude_swarm.widgets.panel_grid import PanelGrid


class ClaudeSwarmApp(App[None]):
    """Hollywood hacker screen: dozens of fake Claude Code sessions."""

    CSS_PATH = Path(__file__).parent / "styles" / "swarm.tcss"
    TITLE = "claude-swarm"

    BINDINGS = [
        Binding("q", "quit", "Quit", show=True),
        Binding("equal", "spawn", "+Panel", show=True),
        Binding("minus", "kill", "-Panel", show=True),
        Binding("r", "rearrange", "Shuffle", show=True),
        Binding("up", "chaos_up", "Chaos+", show=True),
        Binding("down", "chaos_down", "Chaos-", show=True),
    ]

    def __init__(
        self,
        chaos_level: int = 5,
        initial_panels: int = 0,
    ) -> None:
        super().__init__()
        self._chaos_level = chaos_level
        self.chaos = ChaosConfig(level=chaos_level)
        self._initial_panels = initial_panels
        self._grid: PanelGrid | None = None

    def compose(self) -> ComposeResult:
        self._grid = PanelGrid(chaos=self.chaos)
        yield self._grid

    def on_mount(self) -> None:
        count = self._initial_panels or self.chaos.initial_panel_count
        if self._grid is not None:
            for _ in range(count):
                self._grid.spawn_panel()

    def action_spawn(self) -> None:
        if self._grid:
            self._grid.spawn_panel()

    def action_kill(self) -> None:
        if self._grid:
            self._grid.close_random_panel()

    def action_rearrange(self) -> None:
        if self._grid:
            self._grid.rearrange()

    def action_chaos_up(self) -> None:
        if self._chaos_level < 10:
            self._chaos_level += 1
            self._update_chaos()

    def action_chaos_down(self) -> None:
        if self._chaos_level > 1:
            self._chaos_level -= 1
            self._update_chaos()

    def _update_chaos(self) -> None:
        self.chaos = ChaosConfig(level=self._chaos_level)
        if self._grid:
            self._grid.chaos = self.chaos
        self.sub_title = f"chaos={self._chaos_level}"
