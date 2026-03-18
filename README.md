# cli-hackwall

A Hollywood hacker screen that fills your terminal with fake Claude Code sessions.

![cli-hackwall demo](demo.gif) Every panel scrolls realistic content — conversations, code diffs, test output, build logs, system monitors, ASCII charts — all themed in Claude's purple aesthetic. Anyone walking by will think you've gone full ham.

## Install

Requires Python 3.12+ and [uv](https://docs.astral.sh/uv/).

```bash
git clone <repo-url>
cd dummy-claude-screen
uv sync
```

## Usage

```bash
uv run cli-hackwall                # default (chaos=5, auto panel count)
uv run cli-hackwall --chaos 10     # maximum frenzy
uv run cli-hackwall --chaos 1      # calm, few panels
uv run cli-hackwall --panels 16    # start with exactly 16 panels
uv run cli-hackwall --log debug.log  # write debug logs to file
```

## Keyboard Controls

| Key | Action |
|-----|--------|
| `q` | Quit |
| `=` | Add a panel |
| `-` | Remove a random panel |
| `r` | Shuffle layout (re-roll grid, spans, panel order) |
| `↑` | Increase chaos level |
| `↓` | Decrease chaos level |

Panels are stable once spawned — they stay put and keep scrolling. You control when the layout changes.

## What's in each panel

Each panel picks a random content generator and rotates to a new one periodically:

- **Claude conversations** — fake prompts, thinking indicators, tool calls (`⏺ Read(...)`, `⏺ Bash(...)`)
- **Code scrolling** — syntax-highlighted Python, TypeScript, and Rust with occasional diff lines
- **System monitor** — htop-style process table with fluctuating CPU/memory, color-coded by load
- **ASCII charts** — sparklines, bar charts, and metric readouts with random-walk data
- **Git activity** — commits, diffs, merge messages, file change stats
- **Test runner** — pytest-style dots, PASSED/FAILED results, summary lines
- **Build output** — cargo, webpack, tsc, and docker build logs

Each panel also has:
- An animated spinner in the title bar
- A random bot name (e.g., `quantum-phoenix`, `stealth-daemon`)
- Ticking token counters, model badge, and fake cost in the status bar

## The `--chaos` flag

The chaos level (1-10) controls the speed and intensity of everything:

| Level | Panels | Content speed | Feel |
|-------|--------|--------------|------|
| 1-3 | 3-5 | Slow, readable | Chill multitasking |
| 4-6 | 6-9 | Moderate | Busy developer |
| 7-9 | 9-13 | Fast, bursty | Cracked out |
| 10 | 12+ | Blazing | Unhinged |

Chaos also affects burst probability (occasional rapid-fire line dumps), content rotation frequency, and how wild the grid layout gets when you press `r`.

## Development

```bash
uv run ruff check src/ tests/              # lint
uv run mypy src/ --ignore-missing-imports  # type check
uv run pytest tests/ -v                    # run tests
```

## Project Structure

```
src/cli_hackwall/
├── cli.py              # CLI entry point (--chaos, --panels, --log)
├── app.py              # Main Textual app
├── chaos.py            # ChaosConfig — derives all timing from one level param
├── styles/swarm.tcss   # Purple/magenta Claude Code theme
├── widgets/
│   ├── panel_grid.py   # Dynamic CSS grid container
│   └── session_panel.py  # Individual session panel (3 timers)
├── generators/         # Content generators (registry pattern)
│   ├── base.py         # Protocol + @register decorator
│   ├── conversation.py # Claude Code conversations
│   ├── code_scroll.py  # Syntax-highlighted code
│   ├── sysmonitor.py   # Fake htop/top
│   ├── ascii_chart.py  # Sparklines and bar charts
│   ├── git_activity.py # Git log/diff output
│   ├── test_runner.py  # pytest output
│   └── build_output.py # Build system logs
└── data/               # Word lists, code snippets, name pools
    ├── bot_names.py
    ├── code_snippets.py
    ├── file_paths.py
    └── words.py
```

## Adding a new content generator

1. Create a new file in `src/cli_hackwall/generators/`
2. Decorate your class with `@register` (from `base.py`)
3. Implement `next_line(self) -> rich.text.Text`
4. Add the import to `create_random_generator()` in `base.py`

The generator will automatically appear in random panel rotations.

## Built with

- [Textual](https://textual.textualize.io/) — TUI framework
- [Rich](https://rich.readthedocs.io/) — terminal rendering
- [uv](https://docs.astral.sh/uv/) — Python package management
