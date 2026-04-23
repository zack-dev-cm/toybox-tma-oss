# Architecture

- `miniapp/` is the browser client. It reads `Telegram.WebApp.initData` when running inside Telegram and posts it only in JSON request bodies.
- `server/telegram_initdata.py` validates signed Mini App payloads and freshness.
- `server/telegram_login_widget.py` validates browser login callbacks.
- `server/server.py` owns score writes, session cookies, and the static app mount.
- `bot/` opens the Mini App from Telegram.
