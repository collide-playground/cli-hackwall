"""Fake htop/top system monitor output."""

from __future__ import annotations

import random

from rich.text import Text

from claude_swarm.generators.base import register

_PROCESSES = [
    "claude-opus", "claude-sonnet", "node", "python3", "rustc", "cargo",
    "esbuild", "webpack", "pytest", "mypy", "ruff", "git", "ssh",
    "docker", "postgres", "redis-server", "nginx", "uvicorn", "gunicorn",
    "tsc", "eslint", "terraform", "kubectl", "go", "java",
]


@register
class SysMonitorGenerator:
    """Emits fake top/htop process rows with fluctuating values."""

    def __init__(self) -> None:
        self._header_countdown = 0

    def next_line(self) -> Text:
        if self._header_countdown <= 0:
            self._header_countdown = random.randint(8, 20)
            return Text(
                f"{'PID':>7} {'USER':<9} {'PR':>3} {'NI':>3} "
                f"{'VIRT':>7} {'RES':>7} {'%CPU':>6} {'%MEM':>6}  {'CMD':<12}",
                style="bold reverse",
            )

        self._header_countdown -= 1
        pid = random.randint(1000, 65535)
        cpu = random.uniform(0, 150)
        mem = random.uniform(0.1, 25)
        virt = f"{random.randint(100, 9999)}M"
        res = f"{random.randint(10, 2048)}M"
        proc = random.choice(_PROCESSES)

        if cpu > 80:
            style = "red bold"
        elif cpu > 40:
            style = "yellow"
        else:
            style = "green"

        return Text(
            f"{pid:>7} {'samtexas':<9} {'20':>3} {'0':>3} "
            f"{virt:>7} {res:>7} {cpu:>6.1f} {mem:>6.1f}  {proc:<12}",
            style=style,
        )
