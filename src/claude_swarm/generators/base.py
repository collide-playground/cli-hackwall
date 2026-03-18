"""Content generator protocol and registry."""

from __future__ import annotations

import random
from typing import Protocol, runtime_checkable

from rich.text import Text


@runtime_checkable
class ContentGenerator(Protocol):
    """Protocol for content generators that feed panel displays."""

    def next_line(self) -> Text:
        """Return the next line of content to display."""
        ...


# Registry of generator classes
_REGISTRY: list[type] = []

# Tracks unique generator classes that have been claimed (e.g. games)
_CLAIMED_UNIQUE: set[type] = set()


def register(cls: type) -> type:
    """Decorator to register a generator class."""
    _REGISTRY.append(cls)
    return cls


def _ensure_imports() -> None:
    """Import all generator modules to trigger registration."""
    from claude_swarm.generators import (  # noqa: F401
        anthropic_metrics,
        ascii_chart,
        build_output,
        code_scroll,
        conversation,
        decline_curve,
        donkey_kong,
        git_activity,
        github_commits,
        mario_bros,
        market_candlestick,
        matrix_rain,
        oil_candlestick,
        pipeline_map,
        pole_position,
        pumpjack,
        space_invaders,
        sysmonitor,
        test_runner,
        wargames,
    )


def create_random_generator() -> ContentGenerator:
    """Create a random content generator instance.

    Generators with ``unique = True`` (games) are only handed out once.
    Call ``release_generator`` when a unique generator is no longer in use.
    """
    _ensure_imports()
    available = [c for c in _REGISTRY if c not in _CLAIMED_UNIQUE]
    if not available:
        # All unique ones claimed; fall back to non-unique pool
        available = [
            c for c in _REGISTRY if not getattr(c, "unique", False)
        ]
    cls = random.choice(available)
    if getattr(cls, "unique", False):
        _CLAIMED_UNIQUE.add(cls)
    gen: ContentGenerator = cls()
    return gen


def release_generator(gen: ContentGenerator) -> None:
    """Release a unique generator so it can be picked again."""
    cls = type(gen)
    _CLAIMED_UNIQUE.discard(cls)
