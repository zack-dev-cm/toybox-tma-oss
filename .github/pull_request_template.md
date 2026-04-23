## Summary

## Validation

- [ ] `pytest -q`
- [ ] Optional release gate: `python -m codex_harness audit . --strict --min-score 90`

## Security / Leak Review

- [ ] No tokens, cookies, signed Telegram payloads, private URLs, or local paths are included.
- [ ] Telegram `initData`, Login Widget sessions, cookies, and storage behavior were reviewed.
- [ ] Public docs do not recommend insecure production settings.
