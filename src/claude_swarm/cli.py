"""CLI entry point for claude-swarm."""

from __future__ import annotations

import argparse
import logging


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        prog="claude-swarm",
        description="Hollywood hacker screen: fake Claude Code sessions everywhere",
    )
    parser.add_argument(
        "--chaos",
        type=int,
        default=5,
        choices=range(1, 11),
        metavar="1-10",
        help="Chaos intensity (1=calm, 10=unhinged). Default: 5",
    )
    parser.add_argument(
        "--panels",
        type=int,
        default=0,
        help="Initial panel count (0=auto). Default: 0",
    )
    parser.add_argument(
        "--log",
        type=str,
        default=None,
        metavar="FILE",
        help="Write debug logs to FILE (e.g. --log swarm.log)",
    )
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> None:
    args = parse_args(argv)

    if args.log:
        logging.basicConfig(
            filename=args.log,
            level=logging.DEBUG,
            format="%(asctime)s %(name)s %(levelname)s %(message)s",
        )

    from claude_swarm.app import ClaudeSwarmApp

    app = ClaudeSwarmApp(
        chaos_level=args.chaos,
        initial_panels=args.panels,
    )
    app.run()


if __name__ == "__main__":
    main()
