"""Tests for live data generators and game generators."""

from rich.text import Text

# Default test panel size
W, H = 50, 20


def test_github_commits_placeholder() -> None:
    """GitHubCommitsGenerator should return placeholder when no data."""
    from cli_hackwall.generators.github_commits import GitHubCommitsGenerator

    gen = GitHubCommitsGenerator()
    line = gen.next_line()
    assert isinstance(line, Text)


def test_anthropic_metrics_placeholder() -> None:
    """AnthropicMetricsGenerator should return placeholder or synthetic data."""
    from cli_hackwall.generators.anthropic_metrics import AnthropicMetricsGenerator

    gen = AnthropicMetricsGenerator()
    line = gen.next_line()
    assert isinstance(line, Text)


def test_space_invaders_fixed_frame() -> None:
    """SpaceInvadersGenerator should be fixed_frame and fill panel."""
    from cli_hackwall.generators.space_invaders import SpaceInvadersGenerator

    gen = SpaceInvadersGenerator()
    assert gen.fixed_frame is True
    assert gen.persist is True
    frame = gen.render_frame(W, H)
    assert len(frame) > 5
    assert all(isinstance(ln, Text) for ln in frame)
    assert "\u2554" in frame[0].plain


def test_space_invaders_scales() -> None:
    """SpaceInvadersGenerator should adapt to different sizes."""
    from cli_hackwall.generators.space_invaders import SpaceInvadersGenerator

    for w, h in [(30, 15), (80, 30), (60, 25)]:
        gen = SpaceInvadersGenerator()
        frame = gen.render_frame(w, h)
        assert all(isinstance(ln, Text) for ln in frame)


def test_pole_position_fixed_frame() -> None:
    """PolePositionGenerator should be fixed_frame and fill panel."""
    from cli_hackwall.generators.pole_position import PolePositionGenerator

    gen = PolePositionGenerator()
    assert gen.fixed_frame is True
    assert gen.persist is True
    frame = gen.render_frame(W, H)
    assert len(frame) > 5
    assert all(isinstance(ln, Text) for ln in frame)


def test_donkey_kong_fixed_frame() -> None:
    """DonkeyKongGenerator should be fixed_frame and fill panel."""
    from cli_hackwall.generators.donkey_kong import DonkeyKongGenerator

    gen = DonkeyKongGenerator()
    assert gen.fixed_frame is True
    assert gen.persist is True
    frame = gen.render_frame(W, H)
    assert len(frame) > 5
    assert all(isinstance(ln, Text) for ln in frame)


def test_mario_bros_fixed_frame() -> None:
    """MarioBrosGenerator should be fixed_frame and fill panel."""
    from cli_hackwall.generators.mario_bros import MarioBrosGenerator

    gen = MarioBrosGenerator()
    assert gen.fixed_frame is True
    assert gen.persist is True
    frame = gen.render_frame(W, H)
    assert len(frame) > 5
    assert all(isinstance(ln, Text) for ln in frame)


def test_decline_curve_fixed_frame() -> None:
    """DeclineCurveGenerator should be fixed_frame and animate."""
    from cli_hackwall.generators.decline_curve import DeclineCurveGenerator

    gen = DeclineCurveGenerator()
    assert gen.fixed_frame is True
    assert gen.persist is True
    assert gen.unique is True
    frame = gen.render_frame(W, H)
    assert len(frame) == H
    assert all(isinstance(ln, Text) for ln in frame)
    # Multiple frames should advance state
    for _ in range(5):
        frame = gen.render_frame(W, H)
    assert len(frame) == H


def test_pipeline_map_fixed_frame() -> None:
    """PipelineMapGenerator should be fixed_frame and fill panel."""
    from cli_hackwall.generators.pipeline_map import PipelineMapGenerator

    gen = PipelineMapGenerator()
    assert gen.fixed_frame is True
    assert gen.persist is True
    assert gen.unique is True
    frame = gen.render_frame(W, H)
    assert len(frame) > 5
    assert all(isinstance(ln, Text) for ln in frame)


def test_matrix_rain_fixed_frame() -> None:
    """MatrixRainGenerator should be fixed_frame and fill panel."""
    from cli_hackwall.generators.matrix_rain import MatrixRainGenerator

    gen = MatrixRainGenerator()
    assert gen.fixed_frame is True
    assert gen.persist is True
    assert gen.unique is True
    frame = gen.render_frame(W, H)
    assert len(frame) == H
    assert all(isinstance(ln, Text) for ln in frame)


def test_wargames_fixed_frame() -> None:
    """WarGamesGenerator should be fixed_frame and play tic-tac-toe."""
    from cli_hackwall.generators.wargames import WarGamesGenerator

    gen = WarGamesGenerator()
    assert gen.fixed_frame is True
    assert gen.persist is True
    assert gen.unique is True
    frame = gen.render_frame(W, H)
    assert len(frame) > 5
    assert all(isinstance(ln, Text) for ln in frame)
    # Should contain WOPR header
    assert "WOPR" in frame[1].plain


def test_oil_candlestick_fixed_frame() -> None:
    """OilCandlestickGenerator should be fixed_frame and animate."""
    from cli_hackwall.generators.oil_candlestick import OilCandlestickGenerator

    gen = OilCandlestickGenerator()
    assert gen.fixed_frame is True
    assert gen.persist is True
    assert gen.unique is True
    frame = gen.render_frame(W, H)
    assert len(frame) == H
    assert all(isinstance(ln, Text) for ln in frame)
    # Multiple frames should advance
    for _ in range(10):
        frame = gen.render_frame(W, H)
    assert len(frame) == H
    # Smaller panel
    frame_small = gen.render_frame(35, 14)
    assert len(frame_small) == 14


def test_pumpjack_fixed_frame() -> None:
    """PumpjackGenerator should be fixed_frame and animate."""
    from cli_hackwall.generators.pumpjack import PumpjackGenerator

    gen = PumpjackGenerator()
    assert gen.fixed_frame is True
    assert gen.persist is True
    assert gen.unique is True
    # Test large mode
    frame = gen.render_frame(50, 20)
    assert len(frame) == 20
    assert all(isinstance(ln, Text) for ln in frame)
    # Test small mode
    frame_small = gen.render_frame(30, 14)
    assert len(frame_small) == 14
    assert all(isinstance(ln, Text) for ln in frame_small)
    # Multiple frames should work
    for _ in range(5):
        frame = gen.render_frame(50, 20)
    assert len(frame) == 20


def test_market_candlestick_fixed_frame() -> None:
    """MarketCandlestickGenerator should render with synthetic fallback."""
    from cli_hackwall.generators.market_candlestick import MarketCandlestickGenerator

    gen = MarketCandlestickGenerator()
    assert gen.fixed_frame is True
    assert gen.persist is True
    assert gen.unique is True
    frame = gen.render_frame(W, H)
    assert len(frame) == H
    assert all(isinstance(ln, Text) for ln in frame)
    # Smaller panel
    frame_small = gen.render_frame(35, 14)
    assert len(frame_small) == 14


def test_game_frames_update_state() -> None:
    """Multiple render_frame calls should advance game state."""
    from cli_hackwall.generators.space_invaders import SpaceInvadersGenerator

    gen = SpaceInvadersGenerator()
    for _ in range(5):
        frame = gen.render_frame(W, H)
        assert len(frame) > 5
        assert all(isinstance(ln, Text) for ln in frame)
