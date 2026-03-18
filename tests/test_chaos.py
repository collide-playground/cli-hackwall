"""Tests for ChaosConfig."""

from claude_swarm.chaos import ChaosConfig


def test_chaos_level_bounds() -> None:
    for level in range(1, 11):
        c = ChaosConfig(level=level)
        assert c.min_panels >= 1
        assert c.min_panels <= c.initial_panel_count
        assert c.initial_panel_count <= c.max_panels

        lo, hi = c.panel_spawn_interval
        assert 0 < lo < hi

        lo, hi = c.content_tick_interval
        assert 0 < lo < hi

        lo, hi = c.content_rotation_interval
        assert 0 < lo < hi

        assert 0 <= c.panel_close_probability <= 1
        assert 0 <= c.burst_probability <= 1
        assert 0 <= c.grid_rearrange_probability <= 1


def test_chaos_scaling() -> None:
    low = ChaosConfig(level=1)
    high = ChaosConfig(level=10)

    assert high.initial_panel_count > low.initial_panel_count
    assert high.max_panels > low.max_panels
    assert high.burst_probability > low.burst_probability

    # Higher chaos = faster content ticks (lower intervals)
    assert high.content_tick_interval[1] < low.content_tick_interval[1]


def test_rand_in_range() -> None:
    c = ChaosConfig(level=5)
    for _ in range(100):
        val = c.rand(c.panel_spawn_interval)
        lo, hi = c.panel_spawn_interval
        assert lo <= val <= hi
