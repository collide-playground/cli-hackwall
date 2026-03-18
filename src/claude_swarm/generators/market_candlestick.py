"""Real market data candlestick chart — fetches OHLC from Yahoo Finance."""

from __future__ import annotations

import logging
import math
import random
import threading
import time
from dataclasses import dataclass

from rich.text import Text

from claude_swarm.generators.base import register

log = logging.getLogger("claude_swarm")

_TICKERS: list[tuple[str, str, str]] = [
    ("CL=F", "WTI Crude Oil", "USD/bbl"),
    ("BZ=F", "Brent Crude", "USD/bbl"),
    ("NG=F", "Natural Gas", "USD/MMBtu"),
    ("XOM", "ExxonMobil", "USD"),
    ("CVX", "Chevron", "USD"),
    ("OXY", "Occidental Petroleum", "USD"),
    ("SLB", "Schlumberger", "USD"),
    ("EOG", "EOG Resources", "USD"),
]

_MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun",
           "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]

# Fallback starting prices when API unavailable
_FALLBACK_PRICES: dict[str, float] = {
    "CL=F": 72.0, "BZ=F": 76.0, "NG=F": 3.50,
    "XOM": 110.0, "CVX": 155.0, "OXY": 55.0,
    "SLB": 45.0, "EOG": 125.0,
}


@dataclass
class Candle:
    """One daily OHLC bar."""

    open: float
    high: float
    low: float
    close: float
    timestamp: int


def _fetch_candles(ticker: str) -> list[Candle] | None:
    """Fetch 6mo daily OHLC from Yahoo Finance. Returns None on failure."""
    import httpx

    url = (
        f"https://query1.finance.yahoo.com/v8/finance/chart/{ticker}"
        "?range=6mo&interval=1d"
    )
    try:
        resp = httpx.get(
            url,
            timeout=15,
            headers={"User-Agent": "Mozilla/5.0 claude-swarm/1.0"},
        )
        resp.raise_for_status()
        data = resp.json()
        result = data["chart"]["result"][0]
        timestamps = result["timestamp"]
        quote = result["indicators"]["quote"][0]
        candles: list[Candle] = []
        for i, ts in enumerate(timestamps):
            o = quote["open"][i]
            h = quote["high"][i]
            lo = quote["low"][i]
            c = quote["close"][i]
            if o is None or h is None or lo is None or c is None:
                continue
            candles.append(Candle(
                open=round(o, 2), high=round(h, 2),
                low=round(lo, 2), close=round(c, 2),
                timestamp=ts,
            ))
        return candles if candles else None
    except Exception:
        log.debug("Yahoo Finance fetch failed for %s", ticker, exc_info=True)
        return None


def _generate_synthetic(count: int, start_price: float) -> list[Candle]:
    """Fallback synthetic candles if API unavailable."""
    candles: list[Candle] = []
    price = start_price
    volatility = start_price * random.uniform(0.012, 0.025)
    drift = random.uniform(-0.03, 0.03)
    ts = int(time.time()) - count * 86400
    for i in range(count):
        gap = random.gauss(0, volatility * 0.2)
        o = price + gap
        p = o
        hi = o
        lo = o
        steps = 20
        step_vol = volatility / math.sqrt(steps)
        for _ in range(steps):
            p += random.gauss(drift / steps, step_vol)
            p = max(p, 0.5)
            hi = max(hi, p)
            lo = min(lo, p)
        candles.append(Candle(
            open=round(o, 2), high=round(hi, 2),
            low=round(lo, 2), close=round(p, 2),
            timestamp=ts + i * 86400,
        ))
        price = p
    return candles


@register
class MarketCandlestickGenerator:
    """Fixed-frame candlestick chart with real market data from Yahoo Finance."""

    fixed_frame: bool = True
    persist: bool = True
    unique: bool = True

    def __init__(self) -> None:
        self._candles: list[Candle] = []
        self._symbol = ""
        self._ticker_name = ""
        self._unit = ""
        self._data_live = False
        self._fetch_count = 0
        self._pick_ticker()
        # Seed with synthetic data immediately so render never shows blank
        self._candles = _generate_synthetic(120, _FALLBACK_PRICES.get(self._symbol, 70.0))
        self._thread = threading.Thread(target=self._fetch_loop, daemon=True)
        self._thread.start()

    def _pick_ticker(self) -> None:
        symbol, name, unit = random.choice(_TICKERS)
        self._symbol = symbol
        self._ticker_name = name
        self._unit = unit

    def _fetch_loop(self) -> None:
        while True:
            candles = _fetch_candles(self._symbol)
            if candles:
                self._candles = candles
                self._data_live = True
            elif not self._candles:
                self._candles = _generate_synthetic(
                    120, _FALLBACK_PRICES.get(self._symbol, 70.0)
                )
                self._data_live = False
            self._fetch_count += 1
            time.sleep(300)
            # Rotate ticker every other fetch (~600s)
            if self._fetch_count % 2 == 0:
                self._pick_ticker()
                self._data_live = False

    def next_line(self) -> Text:
        return Text("")

    def render_frame(self, width: int, height: int) -> list[Text]:
        return self._render(width, height)

    def _render(self, width: int, height: int) -> list[Text]:
        lines: list[Text] = []
        candles = self._candles
        if not candles:
            return [Text(" ") for _ in range(height)]

        last = candles[-1]
        prev = candles[-2] if len(candles) > 1 else last
        change = last.close - prev.close
        pct = (change / prev.close * 100) if prev.close else 0.0

        # Header
        header = Text()
        header.append(f" {self._ticker_name}", style="bold bright_white")
        chg_style = "bold green" if change >= 0 else "bold red"
        arrow = "\u25b2" if change >= 0 else "\u25bc"
        header.append(f"  ${last.close:.2f}", style=chg_style)
        header.append(f"  {arrow}{abs(change):.2f} ({pct:+.1f}%)", style=chg_style)
        tag = " [LIVE]" if self._data_live else " [SIM]"
        tag_style = "bold green" if self._data_live else "dim yellow"
        header.append(tag, style=tag_style)
        lines.append(header)

        sub = Text()
        sub.append(f" {self._symbol}", style="dim cyan")
        sub.append(f"  {self._unit}", style="dim white")
        sub.append(f"  H:{last.high:.2f}", style="dim green")
        sub.append(f"  L:{last.low:.2f}", style="dim red")
        sub.append(f"  O:{last.open:.2f}", style="dim white")
        lines.append(sub)

        # Chart dimensions
        label_w = 7
        chart_h = max(4, height - 5)
        chart_w = max(5, width - label_w - 1)

        candle_spacing = 2
        visible = min(len(candles), chart_w // candle_spacing)
        display = candles[-visible:]

        # Price range
        all_highs = [c.high for c in display]
        all_lows = [c.low for c in display]
        p_max = max(all_highs)
        p_min = min(all_lows)
        margin = max(0.5, (p_max - p_min) * 0.08)
        p_max += margin
        p_min -= margin
        p_range = p_max - p_min
        if p_range < 0.01:
            p_range = 1.0

        # Build chart rows
        for row in range(chart_h):
            text = Text()
            y_price = p_max - (row / max(1, chart_h - 1)) * p_range

            if row == 0 or row == chart_h - 1 or row == chart_h // 2:
                lbl = f"{y_price:>6.1f}"
            else:
                lbl = "      "
            text.append(lbl + "\u2502", style="dim white")

            for ci, candle in enumerate(display):
                body_top = max(candle.open, candle.close)
                body_bot = min(candle.open, candle.close)
                is_bull = candle.close >= candle.open
                color = "green" if is_bull else "red"

                def price_to_row(p: float) -> float:
                    return (p_max - p) / p_range * (chart_h - 1)

                high_row = price_to_row(candle.high)
                low_row = price_to_row(candle.low)
                top_row = price_to_row(body_top)
                bot_row = price_to_row(body_bot)

                row_f = float(row)

                if top_row <= row_f + 0.5 <= bot_row and (bot_row - top_row) >= 0.3:
                    text.append("\u2588", style=color)
                elif high_row <= row_f + 0.5 <= low_row:
                    text.append("\u2502", style=color)
                elif abs(row_f - top_row) < 0.8 and abs(top_row - bot_row) < 0.3:
                    text.append("\u2500", style=color)
                else:
                    text.append(" ")

                if ci < len(display) - 1:
                    text.append(" ")

            used = label_w + len(display) * candle_spacing
            remaining = width - used
            if remaining > 0:
                text.append(" " * remaining)

            lines.append(text)

        # X-axis
        axis = Text()
        axis.append(" " * label_w + "\u2514", style="dim white")
        axis_len = min(chart_w, len(display) * candle_spacing)
        axis.append("\u2500" * axis_len, style="dim white")
        lines.append(axis)

        # Date labels from timestamps
        dates = Text()
        dates.append(" " * (label_w + 1))
        last_month_shown = -1
        for ci, candle in enumerate(display):
            import datetime

            dt = datetime.datetime.fromtimestamp(candle.timestamp, tz=datetime.UTC)
            m = dt.month - 1
            if m != last_month_shown and ci % 10 < 2:
                last_month_shown = m
                dates.append(_MONTHS[m], style="dim white")
            else:
                dates.append(" " * candle_spacing)
        lines.append(dates)

        # Pad to height
        while len(lines) < height:
            lines.append(Text())

        return lines[:height]
