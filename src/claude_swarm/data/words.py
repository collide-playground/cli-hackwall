"""Random sentence and text generators."""

from __future__ import annotations

import random

_THINKING = [
    "Analyzing the codebase structure...",
    "Let me examine the implementation details...",
    "I need to understand how this connects to the rest of the system...",
    "Looking at the error trace to find the root cause...",
    "Checking test coverage for this module...",
    "Reviewing the dependency graph...",
    "This pattern looks like it could be simplified...",
    "I see a potential race condition here...",
    "Let me trace the data flow through this function...",
    "Comparing this with the interface contract...",
    "The type signatures suggest this needs refactoring...",
    "I'll need to check if this is used elsewhere...",
    "This function has too many responsibilities...",
    "Looking at the git blame to understand the history...",
    "Checking for any breaking changes in the API...",
    "The error boundary should catch this case...",
    "Let me verify the invariants hold after this change...",
    "This looks like a classic N+1 query problem...",
    "The mutex scope needs to be narrower here...",
    "I should verify backward compatibility...",
]

_RESPONSES = [
    "I've updated the function to handle the edge case.",
    "The fix addresses the root cause by adding proper validation.",
    "I've refactored this into smaller, more testable units.",
    "The migration script is ready. Let me run the tests.",
    "Here's the implementation with proper error handling.",
    "I've added the missing type annotations.",
    "The race condition is fixed by using a proper lock.",
    "I've optimized the query to use a single JOIN.",
    "The test suite now covers the new behavior.",
    "I've extracted this into a reusable utility function.",
    "The config has been updated for the new environment.",
    "I've added retry logic with exponential backoff.",
    "The schema migration is backward compatible.",
    "All existing tests pass with the refactored code.",
    "I've added comprehensive error messages for debugging.",
    "The performance bottleneck was in the serialization step.",
    "I've replaced the deprecated API with the new one.",
    "The health check endpoint is now returning proper status codes.",
    "I've set up the caching layer with a 5-minute TTL.",
    "The WebSocket handler now properly cleans up on disconnect.",
]

_PROMPTS = [
    "Can you fix the failing test in auth.test.ts?",
    "Refactor the database connection pool",
    "Add pagination to the /users endpoint",
    "Why is the CI pipeline failing?",
    "Optimize the image processing pipeline",
    "Add rate limiting to the API",
    "Implement the search feature for products",
    "Set up monitoring and alerting",
    "Fix the memory leak in the worker process",
    "Update the OpenAPI spec for v2",
    "Add WebSocket support for real-time updates",
    "Migrate from Express to Fastify",
    "Implement RBAC for the admin panel",
    "Debug the intermittent 502 errors",
    "Add a caching layer to reduce DB load",
    "Write integration tests for the payment flow",
    "Configure the CDN for static assets",
    "Fix the race condition in the queue consumer",
    "Set up database replication",
    "Add structured logging with correlation IDs",
]

_COMMIT_MESSAGES = [
    "fix: resolve race condition in worker pool",
    "feat: add WebSocket support for real-time updates",
    "refactor: extract auth middleware into separate module",
    "fix: handle null pointer in config parser",
    "feat: implement rate limiting with sliding window",
    "chore: update dependencies to latest versions",
    "fix: correct SQL injection vulnerability in search",
    "feat: add health check endpoint",
    "refactor: migrate from callbacks to async/await",
    "fix: resolve memory leak in event listener",
    "feat: add RBAC permission system",
    "perf: optimize database queries with proper indexing",
    "fix: handle edge case in date parsing",
    "feat: implement retry logic with exponential backoff",
    "chore: configure CI/CD pipeline",
    "fix: resolve deadlock in connection pool",
    "feat: add structured logging",
    "refactor: simplify error handling chain",
    "fix: correct off-by-one in pagination",
    "feat: add cache invalidation on write",
]


def random_thinking() -> str:
    return random.choice(_THINKING)


def random_response() -> str:
    return random.choice(_RESPONSES)


def random_prompt() -> str:
    return random.choice(_PROMPTS)


def random_commit_message() -> str:
    return random.choice(_COMMIT_MESSAGES)
