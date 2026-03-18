# Claude-Swarm

A fake "Hollywood hacker screen" TUI that fills the terminal with animated Claude Code sessions.

## Build & Run

```bash
uv sync                          # install deps
uv run claude-swarm              # default chaos=5
uv run claude-swarm --chaos 10   # max chaos
uv run claude-swarm --panels 12  # explicit panel count
uv run claude-swarm --log x.log  # debug logging to file
```

## Quality Checks

```bash
uv run ruff check src/ tests/              # lint
uv run mypy src/ --ignore-missing-imports  # type check (strict mode)
uv run pytest tests/ -v                    # tests
```

IMPORTANT: Run all three before considering any change complete.

## Code Style

- Python 3.12+, managed with `uv` (not pip)
- `from __future__ import annotations` in every module
- Ruff for linting (line-length=100, see pyproject.toml for rule selection)
- mypy strict mode — all public functions need type annotations
- Use `rich.text.Text` as the return type for all generator `next_line()` methods

## Architecture

- **`app.py`** — Textual `App` subclass. No auto-lifecycle timer; panels are stable once spawned. User controls layout via hotkeys.
- **`chaos.py`** — Frozen `ChaosConfig` dataclass. Single `level` param (1-10) derives ALL timing/probability via computed properties. Never hardcode timing values elsewhere.
- **`widgets/panel_grid.py`** — CSS grid container. `_recalc()` computes tight cols x rows to fill the screen. Uses `move_child()` for rearrange — NEVER `remove()`/`mount()` which would re-trigger `on_mount` and duplicate timers.
- **`widgets/session_panel.py`** — Each panel runs 3 timers (content, rotation, spinner). The `_started` guard in `on_mount` prevents duplicate timer creation. Always call `shutdown()` before `remove()`.
- **`generators/`** — Registry pattern via `@register` decorator. All generators implement `ContentGenerator` protocol. Add new generators by creating a file, decorating the class, and importing it in `base.py`'s `create_random_generator`.
- **`data/`** — Static word lists and snippet pools. No external data files; everything is inline Python lists.

## Known Gotchas

- Timer explosion: if a panel's `on_mount` fires twice, timers double every call. The `_started` flag prevents this. Never bypass it.
- `move_child()` does NOT trigger `on_mount`. `remove()`+`mount()` DOES. This distinction is critical for `rearrange()`.
- Grid spans must consume exactly `(cols * rows) - panel_count` spare slots. Over-allocating creates empty rows; under-allocating wastes the screen.
- Textual's `set_timer` returns a `Timer` object that must be stored and `.stop()`'d on shutdown. Fire-and-forget timers leak.

## Adding a New Generator

1. Create `src/claude_swarm/generators/my_thing.py`
2. Import `register` from `base`, decorate your class with `@register`
3. Implement `next_line(self) -> Text`
4. Add the import to `create_random_generator()` in `base.py`
5. Run all three quality checks
