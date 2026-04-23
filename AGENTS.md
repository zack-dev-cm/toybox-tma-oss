# AGENTS.md

Toybox Mini is a small Telegram Mini App plus FastAPI backend. Keep this file as an index and put durable detail in `docs/codex/`.

## Operating Rules

- Preserve the split between `miniapp/`, `server/`, `bot/`, and `tests/`.
- Treat Telegram auth, session cookies, score writes, and public docs as release-sensitive surfaces.
- Do not publish local paths, private URLs, real tokens, signed payloads, cookies, screenshots of private sessions, or generated runtime artifacts.
- Keep verification part of the default loop.

## Repo Map

- [Overview](docs/codex/overview.md)
- [Architecture](docs/codex/architecture.md)
- [Workflow](docs/codex/workflow.md)
- [Evals](docs/codex/evals.md)
- [Cleanup](docs/codex/cleanup.md)

## Default Verification

1. Run `pytest -q`.
2. Run the repository public-surface scan in CI.
3. If Mini App UI behavior changed, run the smallest relevant browser smoke test.

## Project-Scoped Custom Agents

- `.codex/agents/architect.toml`
- `.codex/agents/implementer.toml`
- `.codex/agents/reviewer.toml`
- `.codex/agents/evolver.toml`
- `.codex/agents/cleanup.toml`
