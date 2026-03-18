"""Tests for content generators."""

from rich.text import Text

from claude_swarm.generators.base import create_random_generator


def test_all_generators_produce_text() -> None:
    """Each generator should produce Text objects."""
    # Run multiple times to hit all generator types probabilistically
    seen_types: set[str] = set()
    for _ in range(200):
        gen = create_random_generator()
        seen_types.add(type(gen).__name__)
        line = gen.next_line()
        assert isinstance(line, Text), f"{type(gen).__name__} produced {type(line)}"

    # Should have hit at least 8 of the 14 generator types
    assert len(seen_types) >= 8, f"Only saw: {seen_types}"


def test_generators_produce_multiple_lines() -> None:
    """Generators should not crash when producing many lines."""
    for _ in range(30):
        gen = create_random_generator()
        for _ in range(50):
            line = gen.next_line()
            assert isinstance(line, Text)


def test_persist_flag() -> None:
    """PolePositionGenerator should have persist=True, others should not."""
    from claude_swarm.generators.pole_position import PolePositionGenerator

    gen = PolePositionGenerator()
    assert getattr(gen, "persist", False) is True

    # 10 of 14 generators don't persist — majority should not
    non_persist = 0
    for _ in range(100):
        g = create_random_generator()
        if not getattr(g, "persist", False):
            non_persist += 1
    assert non_persist > 50
