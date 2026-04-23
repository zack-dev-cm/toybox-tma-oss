# Workflow

Use the app directory as the release root.

1. Install with `python -m pip install -r requirements-dev.txt`.
2. Run `pytest -q`.
3. Run the CI public-surface scan.
4. Review public docs for local paths, insecure flags, tokens, cookies, and signed Telegram payloads.
