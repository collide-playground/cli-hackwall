"""Fake test runner output (pytest/jest style)."""

from __future__ import annotations

import random

from rich.text import Text

from cli_hackwall.data.file_paths import random_file_path
from cli_hackwall.generators.base import register

_TEST_NAMES = [
    "test_create_user", "test_delete_user", "test_login", "test_logout",
    "test_rate_limit", "test_pagination", "test_search", "test_webhook",
    "test_cache_invalidation", "test_retry_logic", "test_timeout",
    "test_concurrent_writes", "test_migration", "test_rollback",
    "test_permissions", "test_validation", "test_edge_case",
    "test_empty_input", "test_large_payload", "test_unicode",
    "test_error_handling", "test_health_check", "test_metrics",
    "test_connection_pool", "test_graceful_shutdown",
]


@register
class TestRunnerGenerator:
    """Emits fake pytest/jest output with dots, PASSED, FAILED."""

    def __init__(self) -> None:
        self._phase = "collecting"
        self._remaining = 0
        self._passed = 0
        self._failed = 0
        self._total = random.randint(30, 200)

    def next_line(self) -> Text:
        if self._remaining <= 0:
            self._advance()

        self._remaining -= 1

        if self._phase == "collecting":
            path = random_file_path()
            count = random.randint(3, 15)
            return Text(f"collected {count} items from {path}", style="dim")
        elif self._phase == "dots":
            return self._dot_line()
        elif self._phase == "result":
            return self._result_line()
        elif self._phase == "failure":
            return self._failure_line()
        else:
            return self._summary_line()

    def _dot_line(self) -> Text:
        chars = []
        for _ in range(random.randint(10, 40)):
            if random.random() < 0.92:
                chars.append((".", "green"))
                self._passed += 1
            else:
                chars.append(("F", "bold red"))
                self._failed += 1
        text = Text()
        for char, style in chars:
            text.append(char, style=style)
        pct = min(100, int((self._passed + self._failed) / self._total * 100))
        text.append(f" [{pct:>3}%]", style="dim")
        return text

    def _result_line(self) -> Text:
        path = random_file_path()
        test = random.choice(_TEST_NAMES)
        if random.random() < 0.9:
            return Text(f"  {path}::{test} PASSED", style="green")
        else:
            return Text(f"  {path}::{test} FAILED", style="bold red")

    def _failure_line(self) -> Text:
        test = random.choice(_TEST_NAMES)
        errors = [
            "AssertionError: expected 200 but got 500",
            "TimeoutError: operation timed out after 5000ms",
            "KeyError: 'user_id'",
            "ConnectionRefusedError: [Errno 61] Connection refused",
            "ValueError: invalid literal for int()",
        ]
        return Text(f"  FAILED {test} - {random.choice(errors)}", style="red")

    def _summary_line(self) -> Text:
        duration = random.uniform(1.5, 45.0)
        skipped = random.randint(0, 3)
        self._passed = 0
        self._failed = 0
        p = random.randint(30, 200)
        f = random.randint(0, 5)
        if f == 0:
            return Text(
                f"  ====== {p} passed, {skipped} skipped in {duration:.2f}s ======",
                style="bold green",
            )
        return Text(
            f"  ====== {p} passed, {f} failed, {skipped} skipped in {duration:.2f}s ======",
            style="bold red",
        )

    def _advance(self) -> None:
        phases = ["collecting", "dots", "result", "failure", "summary"]
        weights = [0.1, 0.3, 0.3, 0.1, 0.2]
        self._phase = random.choices(phases, weights=weights, k=1)[0]

        if self._phase == "collecting":
            self._remaining = random.randint(1, 3)
        elif self._phase == "dots":
            self._remaining = random.randint(2, 5)
        elif self._phase in ("result", "failure"):
            self._remaining = random.randint(2, 8)
        else:
            self._remaining = 1
