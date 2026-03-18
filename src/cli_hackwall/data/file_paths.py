"""Realistic file path generator."""

from __future__ import annotations

import random

_PREFIXES = [
    "src", "src/api", "src/auth", "src/core", "src/db", "src/handlers",
    "src/middleware", "src/models", "src/services", "src/utils", "src/config",
    "lib", "lib/cache", "lib/queue", "lib/crypto",
    "tests", "tests/unit", "tests/integration", "tests/e2e",
    "internal/worker", "internal/scheduler", "cmd/server",
    "packages/core/src", "packages/ui/src", "apps/web/src",
]

_NAMES = [
    "auth", "handler", "middleware", "service", "controller", "router",
    "model", "schema", "validator", "parser", "client", "server",
    "config", "utils", "helpers", "types", "constants", "errors",
    "database", "cache", "queue", "worker", "scheduler", "logger",
    "session", "token", "user", "admin", "api", "webhook",
    "migration", "seed", "factory", "fixture", "mock", "stub",
    "index", "main", "app", "setup", "init", "health",
]

_EXTENSIONS = [
    ".py", ".ts", ".tsx", ".rs", ".go", ".js", ".jsx",
]


def random_file_path() -> str:
    prefix = random.choice(_PREFIXES)
    name = random.choice(_NAMES)
    ext = random.choice(_EXTENSIONS)
    return f"{prefix}/{name}{ext}"


def random_file_path_for_tool() -> str:
    """Return a path formatted for tool call display."""
    return f'file_path="{random_file_path()}"'
