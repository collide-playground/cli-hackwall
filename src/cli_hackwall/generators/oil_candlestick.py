"""Oil price candlestick chart — fixed-frame animated daily OHLC."""

from __future__ import annotations

import math
import random
from dataclasses import dataclass

from rich.text import Text

from cli_hackwall.generators.base import register

_CONTRACTS = [
    ("WTI CRUDE", "NYMEX CL", "USD/bbl"),
    ("BRENT CRUDE", "ICE BRN", "USD/bbl"),
    ("WTI MIDLAND", "NYMEX WTM", "USD/bbl"),
    ("MARS BLEND", "NYMEX MRS", "USD/bbl"),
    ("WCS HEAVY", "NYMEX WCS", "CAD/bbl"),
]

# Realistic starting price ranges per contract
_PRICE_RANGES: dict[str, tuple[float, float]] = {
    "WTI CRUDE": (62.0, 88.0),
    "BRENT CRUDE": (65.0, 92.0),
    "WTI MIDLAND": (63.0, 89.0),
    "MARS BLEND": (58.0, 84.0),
    "WCS HEAVY": (42.0, 68.0),
}

_MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun",
           "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]


@dataclass
class Candle:
    """One daily OHLC bar."""

    open: float
    high: float
    low: float
    close: float
    day: int


def _generate_candle(prev_close: float, volatility: float, drift: float) -> Candle:
    """Generate a realistic daily OHLC candle from the previous close."""
    # Gap open (small random deviation from previous close)
    gap = random.gauss(0, volatility * 0.2)
    o = prev_close + gap

    # Intraday random walk to build high/low/close
    price = o
    hi = o
    lo = o
    steps = 20
    step_vol = volatility / math.sqrt(steps)
    for _ in range(steps):
        price += random.gauss(drift / steps, step_vol)
        price = max(price, 1.0)  # oil can't go negative (well...)
        hi = max(hi, price)
        lo = min(lo, price)
    c = price

    return Candle(open=round(o, 2), high=round(hi, 2), low=round(lo, 2), close=round(c, 2), day=0)


@register
class OilCandlestickGenerator:
    """Fixed-frame animated oil price candlestick chart."""

    fixed_frame: bool = True
    persist: bool = True
    unique: bool = True

    def __init__(self) -> None:
        self._tick = 0
        self._candles: list[Candle] = []
        self._contract_name = ""
        self._contract_code = ""
        self._unit = ""
        self._volatility = 0.0
        self._drift = 0.0
        self._day_counter = 0
        self._month = 0
        self._year = 2026
        self._new_contract()

    def _new_contract(self) -> None:
        name, code, unit = random.choice(_CONTRACTS)
        self._contract_name = name
        self._contract_code = code
        self._unit = unit
        lo, hi = _PRICE_RANGES.get(name, (60.0, 85.0))
        start_price = random.uniform(lo, hi)
        self._volatility = start_price * random.uniform(0.012, 0.025)
        self._drift = random.uniform(-0.03, 0.03)
        self._candles.clear()
        self._day_counter = random.randint(1, 28)
        self._month = random.randint(0, 11)
        self._year = random.choice([2025, 2026])

        # Seed with initial candles
        price = start_price
        for i in range(30):
            candle = _generate_candle(price, self._volatility, self._drift)
            candle.day = i
            self._candles.append(candle)
            price = candle.close

    def next_line(self) -> Text:
        return Text("")

    def render_frame(self, width: int, height: int) -> list[Text]:
        self._tick += 1

        # Add a new candle every 4 ticks
        if self._tick % 4 == 0 and self._candles:
            prev = self._candles[-1].close
            # Slowly shift drift for regime changes
            self._drift += random.gauss(0, 0.005)
            self._drift = max(-0.15, min(0.15, self._drift))
            candle = _generate_candle(prev, self._volatility, self._drift)
            self._day_counter += 1
            if self._day_counter > 28:
                self._day_counter = 1
                self._month = (self._month + 1) % 12
                if self._month == 0:
                    self._year += 1
            candle.day = len(self._candles)
            self._candles.append(candle)

            # Keep bounded
            if len(self._candles) > 200:
                self._candles = self._candles[-200:]

        return self._render(width, height)

    def _render(self, width: int, height: int) -> list[Text]:
        lines: list[Text] = []
        if not self._candles:
            return [Text(" ") for _ in range(height)]

        last = self._candles[-1]
        prev = self._candles[-2] if len(self._candles) > 1 else last
        change = last.close - prev.close
        pct = (change / prev.close * 100) if prev.close else 0.0

        # Header
        header = Text()
        header.append(f" {self._contract_name}", style="bold bright_white")
        chg_style = "bold green" if change >= 0 else "bold red"
        arrow = "▲" if change >= 0 else "▼"
        header.append(f"  ${last.close:.2f}", style=chg_style)
        header.append(f"  {arrow}{abs(change):.2f} ({pct:+.1f}%)", style=chg_style)
        lines.append(header)

        sub = Text()
        sub.append(f" {self._contract_code}", style="dim cyan")
        sub.append(f"  {self._unit}", style="dim white")
        sub.append(f"  H:{last.high:.2f}", style="dim green")
        sub.append(f"  L:{last.low:.2f}", style="dim red")
        sub.append(f"  O:{last.open:.2f}", style="dim white")
        lines.append(sub)

        # Chart dimensions
        label_w = 7  # "$XX.XX│"
        chart_h = max(4, height - 5)  # header(2) + axis(1) + date(1) + pad(1)
        chart_w = max(5, width - label_w - 1)

        # Each candle = 2 chars wide (1 body + 1 space). Visible candle count:
        candle_spacing = 2
        visible = min(len(self._candles), chart_w // candle_spacing)
        display = self._candles[-visible:]

        # Price range across visible candles
        all_highs = [c.high for c in display]
        all_lows = [c.low for c in display]
        p_max = max(all_highs)
        p_min = min(all_lows)
        # Add a little padding
        margin = max(0.5, (p_max - p_min) * 0.08)
        p_max += margin
        p_min -= margin
        p_range = p_max - p_min
        if p_range < 0.01:
            p_range = 1.0

        # Build chart rows (row 0 = highest price, row chart_h-1 = lowest)
        for row in range(chart_h):
            text = Text()
            y_price = p_max - (row / max(1, chart_h - 1)) * p_range

            # Y-axis label
            if row == 0 or row == chart_h - 1 or row == chart_h // 2:
                lbl = f"{y_price:>6.1f}"
            else:
                lbl = "      "
            text.append(lbl + "│", style="dim white")

            # Plot each candle
            for ci, candle in enumerate(display):
                body_top = max(candle.open, candle.close)
                body_bot = min(candle.open, candle.close)
                is_bull = candle.close >= candle.open
                color = "green" if is_bull else "red"

                # Map prices to row positions (fractional)
                def price_to_row(p: float) -> float:
                    return (p_max - p) / p_range * (chart_h - 1)

                high_row = price_to_row(candle.high)
                low_row = price_to_row(candle.low)
                top_row = price_to_row(body_top)
                bot_row = price_to_row(body_bot)

                # What to draw at this row for this candle
                row_f = float(row)

                if top_row <= row_f + 0.5 <= bot_row and (bot_row - top_row) >= 0.3:
                    # Inside body
                    text.append("█", style=color)
                elif high_row <= row_f + 0.5 <= low_row:
                    # Inside wick
                    text.append("│", style=color)
                elif abs(row_f - top_row) < 0.8 and abs(top_row - bot_row) < 0.3:
                    # Doji — very thin body
                    text.append("─", style=color)
                else:
                    text.append(" ")

                # Spacing between candles
                if ci < len(display) - 1:
                    text.append(" ")

            # Fill remaining width
            used = label_w + len(display) * candle_spacing
            remaining = width - used
            if remaining > 0:
                text.append(" " * remaining)

            lines.append(text)

        # X-axis
        axis = Text()
        axis.append(" " * label_w + "└", style="dim white")
        axis_len = min(chart_w, len(display) * candle_spacing)
        axis.append("─" * axis_len, style="dim white")
        lines.append(axis)

        # Date labels
        dates = Text()
        dates.append(" " * (label_w + 1))
        month_shown = -1
        for ci, _candle in enumerate(display):
            # Approximate month from candle index
            approx_month = (self._month - (len(display) - 1 - ci) // 22) % 12
            if approx_month != month_shown and ci % 10 < 2:
                month_shown = approx_month
                dates.append(_MONTHS[approx_month], style="dim white")
                # Consumed 3 chars of the candle's space, skip ahead
                skip = max(0, 3 - candle_spacing)
                for _ in range(skip):
                    pass
            else:
                dates.append(" " * candle_spacing)
        lines.append(dates)

        # Pad to height
        while len(lines) < height:
            lines.append(Text())

        return lines[:height]
