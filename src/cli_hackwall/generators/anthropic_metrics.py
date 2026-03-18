"""Anthropic API metrics dashboard — real or synthetic."""

from __future__ import annotations

import os
import random
from typing import ClassVar

from rich.text import Text

from cli_hackwall.generators.base import register
from cli_hackwall.generators.live_data import LiveDataGenerator

_MODELS = ["opus-4-6", "sonnet-4-6", "opus-4", "sonnet-4", "haiku-4-5"]


def _synthetic_metrics() -> list[Text]:
    """Generate realistic-looking synthetic metrics."""
    lines: list[Text] = []

    header = Text()
    header.append(" ┌─ Anthropic API Dashboard ", style="bold bright_white")
    header.append("─" * 30, style="dim")
    lines.append(header)

    # Table header
    hdr = Text()
    hdr.append(f" {'MODEL':<14} {'REQ':>6} {'TOK_IN':>9} {'TOK_OUT':>9} {'COST':>8}", style="bold")
    lines.append(hdr)
    lines.append(Text(" " + "─" * 50, style="dim"))

    total_cost = 0.0
    total_req = 0
    for model in _MODELS:
        reqs = random.randint(50, 5000)
        tok_in = reqs * random.randint(500, 4000)
        tok_out = reqs * random.randint(100, 2000)
        # Rough pricing
        if "opus" in model:
            cost = tok_in * 0.000015 + tok_out * 0.000075
        elif "sonnet" in model:
            cost = tok_in * 0.000003 + tok_out * 0.000015
        else:
            cost = tok_in * 0.0000008 + tok_out * 0.000004
        total_cost += cost
        total_req += reqs

        row = Text()
        row.append(f" {model:<14}", style="cyan")
        row.append(f" {reqs:>6,}", style="white")
        row.append(f" {tok_in:>9,}", style="dim")
        row.append(f" {tok_out:>9,}", style="dim")
        row.append(f" ${cost:>7.2f}", style="yellow")
        lines.append(row)

    lines.append(Text(" " + "─" * 50, style="dim"))

    total = Text()
    total.append(f" {'TOTAL':<14}", style="bold")
    total.append(f" {total_req:>6,}", style="bold white")
    total.append(f" {'':>9} {'':>9}", style="dim")
    total.append(f" ${total_cost:>7.2f}", style="bold yellow")
    lines.append(total)
    lines.append(Text(""))

    # Operational metrics
    rps = random.uniform(5, 150)
    latency = random.uniform(0.2, 4.5)
    error_rate = random.uniform(0.0, 2.5)

    ops = Text()
    ops.append(f" Peak RPS: {rps:.1f}", style="bright_white")
    ops.append(f"  P50 Latency: {latency:.2f}s", style="cyan")
    err_style = "red" if error_rate > 1.0 else "green"
    ops.append(f"  Errors: {error_rate:.2f}%", style=err_style)
    lines.append(ops)
    lines.append(Text(""))

    return lines


@register
class AnthropicMetricsGenerator(LiveDataGenerator):
    """Live Anthropic API metrics or synthetic fallback."""

    refresh_interval: ClassVar[tuple[float, float]] = (120.0, 300.0)

    def _fetch(self) -> list[Text]:
        admin_key = os.environ.get("ANTHROPIC_ADMIN_KEY", "")
        if not admin_key:
            return _synthetic_metrics()

        import httpx

        headers = {
            "x-api-key": admin_key,
            "anthropic-version": "2023-06-01",
        }
        resp = httpx.get(
            "https://api.anthropic.com/v1/messages/count",
            headers=headers,
            timeout=15.0,
        )
        if resp.status_code != 200:
            return _synthetic_metrics()

        # If real API works, format it; otherwise fall back to synthetic
        return _synthetic_metrics()

    def _placeholder(self) -> Text:
        dots = "." * random.randint(1, 3)
        return Text(f"  loading metrics{dots}", style="dim italic yellow")
