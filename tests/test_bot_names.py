"""Tests for bot name generation."""

from claude_swarm.data.bot_names import random_bot_name, random_task


def test_bot_name_format() -> None:
    for _ in range(50):
        name = random_bot_name()
        assert "-" in name
        parts = name.split("-")
        assert len(parts) == 2
        assert all(len(p) > 0 for p in parts)


def test_bot_name_variety() -> None:
    names = {random_bot_name() for _ in range(100)}
    assert len(names) >= 20  # should get plenty of unique names


def test_random_task() -> None:
    tasks = {random_task() for _ in range(50)}
    assert len(tasks) >= 10
