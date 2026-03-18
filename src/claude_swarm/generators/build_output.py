"""Fake build/compile output (cargo, webpack, tsc, etc.)."""

from __future__ import annotations

import random

from rich.text import Text

from claude_swarm.generators.base import register

_CRATES = [
    "serde", "tokio", "axum", "sqlx", "tracing", "hyper", "reqwest",
    "clap", "anyhow", "thiserror", "uuid", "chrono", "rand",
]

_NPM_PACKAGES = [
    "react", "next", "express", "prisma", "zod", "tailwindcss",
    "typescript", "esbuild", "vite", "turbo", "eslint", "jest",
]

_WARNINGS = [
    "unused variable `temp`",
    "unused import `std::fmt`",
    "field `metadata` is never read",
    "function `legacy_handler` is never used",
    "unreachable pattern",
    "this expression creates a reference which is immediately dereferenced",
    "variable does not need to be mutable",
]


@register
class BuildOutputGenerator:
    """Emits fake build/compile output from various build systems."""

    def __init__(self) -> None:
        self._build_type = random.choice(["cargo", "webpack", "tsc", "docker"])
        self._phase = "start"
        self._remaining = 0

    def next_line(self) -> Text:
        if self._remaining <= 0:
            self._advance()

        self._remaining -= 1

        if self._build_type == "cargo":
            return self._cargo_line()
        elif self._build_type == "webpack":
            return self._webpack_line()
        elif self._build_type == "tsc":
            return self._tsc_line()
        else:
            return self._docker_line()

    def _cargo_line(self) -> Text:
        if self._phase == "start":
            crate = random.choice(_CRATES)
            ver = f"{random.randint(0, 3)}.{random.randint(0, 15)}.{random.randint(0, 30)}"
            if random.random() < 0.3:
                return Text(f"  Downloading {crate} v{ver}", style="cyan")
            return Text(f"  Compiling {crate} v{ver}", style="green")
        elif self._phase == "warning":
            warn = random.choice(_WARNINGS)
            return Text(f"  warning[unused]: {warn}", style="yellow")
        elif self._phase == "location":
            line = random.randint(1, 500)
            col = random.randint(1, 80)
            return Text(f"    --> src/main.rs:{line}:{col}", style="dim cyan")
        else:
            secs = random.uniform(5, 120)
            return Text(
                f"  Finished release [optimized] target(s) in {secs:.2f}s",
                style="bold green",
            )

    def _webpack_line(self) -> Text:
        if self._phase == "start":
            asset = f"bundle.{random.randint(1000, 9999):x}.js"
            size = random.uniform(10, 500)
            return Text(f"  asset {asset}  {size:.1f} KiB [emitted]", style="cyan")
        elif self._phase == "warning":
            return Text(
                f"  WARNING: asset size limit exceeded ({random.randint(300, 800)} KiB)",
                style="yellow",
            )
        else:
            ms = random.randint(800, 15000)
            modules = random.randint(100, 2000)
            return Text(
                f"  webpack compiled in {ms}ms ({modules} modules)",
                style="bold green",
            )

    def _tsc_line(self) -> Text:
        if self._phase == "start":
            return Text("  Starting compilation in watch mode...", style="cyan")
        elif self._phase == "warning":
            line = random.randint(1, 200)
            errors = [
                "Property 'id' does not exist on type 'unknown'",
                "Type 'string' is not assignable to type 'number'",
                "Cannot find module './legacy'",
                "Argument of type 'null' is not assignable",
            ]
            err = random.choice(errors)
            return Text(f"  src/index.ts({line}): error TS2339: {err}", style="red")
        else:
            errs = random.randint(0, 3)
            if errs == 0:
                return Text("  Found 0 errors. Watching for file changes.", style="bold green")
            return Text(f"  Found {errs} error(s). Watching for file changes.", style="bold red")

    def _docker_line(self) -> Text:
        if self._phase == "start":
            step = random.randint(1, 12)
            total = random.randint(step, 15)
            cmds = [
                "FROM python:3.12-slim",
                "COPY requirements.txt .",
                "RUN pip install -r requirements.txt",
                "COPY . /app",
                "RUN python -m pytest",
                "EXPOSE 8080",
                "CMD [\"uvicorn\", \"app:main\"]",
            ]
            return Text(
                f"  Step {step}/{total} : {random.choice(cmds)}",
                style="white",
            )
        elif self._phase == "warning":
            return Text(f"  ---> Using cache {random.randint(0, 0xFFFF):04x}", style="dim")
        else:
            img_id = f"{random.randint(0, 0xFFFFFFFF):08x}"
            return Text(
                f"  Successfully built {img_id}",
                style="bold green",
            )

    def _advance(self) -> None:
        phases = ["start", "warning", "location", "finish"]
        weights = [0.5, 0.2, 0.1, 0.2]
        self._phase = random.choices(phases, weights=weights, k=1)[0]

        if self._phase == "start":
            self._remaining = random.randint(3, 10)
        elif self._phase in ("warning", "location"):
            self._remaining = random.randint(1, 3)
        else:
            self._remaining = 1
