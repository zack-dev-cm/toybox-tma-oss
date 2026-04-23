# Evals

Required checks:

- Telegram Mini App `initData` validates hash, required `auth_date`, freshness, and user id.
- Telegram Login Widget validates hash, required `auth_date`, freshness, and user id.
- Development score writes work only through explicit local bypass mode.
- Production score writes reject missing Telegram auth.
- The CI public-surface scan stays clean.
