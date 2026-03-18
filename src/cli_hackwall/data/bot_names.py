"""Random Claude bot name generator."""

from __future__ import annotations

import random

ADJECTIVES = [
    "quantum", "hyper", "cosmic", "neural", "turbo", "ultra", "mega",
    "phantom", "stealth", "omega", "alpha", "prime", "shadow", "neon",
    "cyber", "astral", "blazing", "frozen", "silent", "swift", "atomic",
    "digital", "spectral", "rogue", "vivid", "lucid", "feral", "primal",
    "stellar", "orbital",
]

NOUNS = [
    "phoenix", "nexus", "cipher", "vertex", "matrix", "pulse", "forge",
    "titan", "oracle", "sentinel", "wraith", "vortex", "prism", "daemon",
    "cortex", "synapse", "helix", "quasar", "zenith", "axiom", "vector",
    "kernel", "flux", "shard", "spark", "beacon", "conduit", "pylon",
    "arbiter", "cascade",
]

TASKS = [
    "refactoring auth middleware",
    "optimizing SQL queries",
    "migrating to TypeScript",
    "fixing race condition in worker pool",
    "implementing WebSocket handler",
    "adding rate limiter",
    "reviewing PR #2847",
    "writing integration tests",
    "updating API schema",
    "debugging memory leak",
    "deploying to staging",
    "building CI pipeline",
    "parsing config files",
    "generating OpenAPI spec",
    "setting up Redis cache",
    "converting callbacks to async/await",
    "adding RBAC permissions",
    "patching CVE-2026-1337",
    "profiling hot path",
    "scaffolding microservice",
    "rewriting legacy endpoint",
    "adding telemetry hooks",
    "compressing static assets",
    "fixing flaky test suite",
    "implementing retry logic",
    "auditing dependency tree",
    "normalizing database schema",
    "writing migration script",
    "adding health check endpoint",
    "configuring load balancer",
]


def random_bot_name() -> str:
    adj = random.choice(ADJECTIVES)
    noun = random.choice(NOUNS)
    return f"{adj}-{noun}"


def random_task() -> str:
    return random.choice(TASKS)
