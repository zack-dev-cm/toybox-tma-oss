# Toybox Mini

Toybox Mini is a toddler-first Telegram Mini App with calm tap games, a parent area, anonymous score storage, and optional Telegram Login Widget support for browser sessions outside Telegram.

## Quick Start

Install the Python dependencies:

```bash
python -m pip install -r requirements-dev.txt
```

Run the local backend in development mode:

```bash
python -m server.server --host 127.0.0.1 --port 8140 --insecure-skip-initdata-check
```

The `--insecure-skip-initdata-check` flag is for local development only. Do not use it in production or public preview deployments.

Run the regression suite:

```bash
pytest -q
```

## Production Settings

Set these environment variables in the deployment environment:

- `TELEGRAM_BOT_TOKEN`: Telegram bot token used to validate Mini App `initData`.
- `TELEGRAM_BOT_USERNAME` or `TOYBOX_BOT_USERNAME`: bot username for the optional Login Widget.
- `TOYBOX_SESSION_SECRET`: secret used to sign browser login cookies.
- `TOYBOX_DB_PATH`: SQLite database path.
- `TOYBOX_MAX_AUTH_AGE_SEC`: maximum accepted Telegram auth age, default `86400`.

Production mode must provide a bot token and must not set `TOYBOX_INSECURE_SKIP_INITDATA_CHECK=1`.

## Security Model

- Mini App score writes require fresh, signed Telegram WebApp `initData` in production.
- Browser score writes outside Telegram require a signed Telegram Login Widget session cookie.
- Telegram user ids are HMAC-derived before storage, so the SQLite database does not store raw Telegram ids.
- Local client ids are accepted only when no bot token is configured or when explicit development bypass mode is enabled.

Report vulnerabilities through [SECURITY.md](SECURITY.md).

## Repository Map

- `miniapp/`: static Telegram Mini App client.
- `server/`: FastAPI backend, Telegram auth validation, sessions, and score storage.
- `bot/`: optional long-polling bot that opens the Mini App.
- `tests/`: backend and Telegram auth regression tests.
- `docs/codex/`: durable maintainer notes and release workflow.
