"""Abstract base for generators that fetch real data in a background thread."""

from __future__ import annotations

import logging
import threading
import time
from collections import deque
from typing import ClassVar

from rich.text import Text

log = logging.getLogger("claude_swarm")


class LiveDataGenerator:
    """Base class for generators backed by a daemon fetch thread.

    Subclasses implement:
        _fetch() -> list[Text]   — called periodically in background thread
        _placeholder() -> Text   — shown when no data available yet
        refresh_interval: tuple[float, float] — (min, max) seconds between fetches
    """

    refresh_interval: ClassVar[tuple[float, float]] = (60.0, 300.0)

    def __init__(self) -> None:
        self._buffer: deque[Text] = deque(maxlen=500)
        self._thread = threading.Thread(target=self._run, daemon=True)
        self._thread.start()

    def _run(self) -> None:
        import random

        while True:
            try:
                lines = self._fetch()
                for line in lines:
                    self._buffer.append(line)
            except Exception:
                log.debug("LiveData fetch error in %s", type(self).__name__, exc_info=True)
                self._buffer.append(
                    Text("  [fetch error — retrying]", style="dim red")
                )
            interval = random.uniform(self.refresh_interval[0], self.refresh_interval[1])
            time.sleep(interval)

    def _fetch(self) -> list[Text]:
        raise NotImplementedError

    def _placeholder(self) -> Text:
        return Text("  connecting...", style="dim italic")

    def next_line(self) -> Text:
        if self._buffer:
            return self._buffer.popleft()
        return self._placeholder()
