from __future__ import annotations

import datetime as dt
import hashlib
import hmac
from typing import Any, Dict, Mapping, Optional


UTC = dt.timezone.utc


def _to_int(v: Any, default: int = 0) -> int:
    try:
        if v is None:
            return default
        return int(v)
    except Exception:
        return default


def _stringify(v: Any) -> str:
    if v is None:
        return ""
    if isinstance(v, (int, float)):
        return str(int(v))
    return str(v)


def _secret_key(bot_token: str) -> bytes:
    # Telegram Login Widget secret key is SHA256(bot_token) (binary digest).
    return hashlib.sha256(str(bot_token or "").encode("utf-8")).digest()


def _data_check_string(data: Mapping[str, Any]) -> str:
    # Sort keys, exclude "hash", use "key=value" lines separated by \n.
    items = []
    for k in sorted(data.keys()):
        if k == "hash":
            continue
        items.append(f"{k}={_stringify(data.get(k))}")
    return "\n".join(items)


def _hmac_hex(secret: bytes, msg: str) -> str:
    return hmac.new(secret, msg.encode("utf-8"), hashlib.sha256).hexdigest()


def validate_login_widget_data(
    *,
    params: Mapping[str, Any],
    bot_token: str,
    max_age_sec: int = 86400,
    now_utc: Optional[dt.datetime] = None,
) -> Dict[str, Any]:
    """Validate Telegram Login Widget auth payload (https://core.telegram.org/widgets/login).

    Returns a sanitized user dict with fields:
    - id (int)
    - username (str)
    - first_name (str)
    - last_name (str)
    - photo_url (str)
    - auth_date (int)

    Raises ValueError on invalid payload.
    """
    if not bot_token:
        raise ValueError("bot_token_required")

    data: Dict[str, Any] = {str(k): params.get(k) for k in params.keys()}
    received_hash = str(data.get("hash") or "").strip()
    if not received_hash:
        raise ValueError("hash_missing")

    # Validate auth_date freshness.
    auth_date = _to_int(data.get("auth_date"), 0)
    if auth_date <= 0:
        raise ValueError("auth_date_missing")

    if now_utc is None:
        now_utc = dt.datetime.now(tz=UTC)
    now_ts = int(now_utc.timestamp())
    age = now_ts - int(auth_date)
    if age < -60:
        raise ValueError("auth_date_in_future")
    if int(max_age_sec or 0) > 0 and age > int(max_age_sec):
        raise ValueError("auth_date_too_old")

    # Verify hash.
    check_str = _data_check_string(data)
    expected_hash = _hmac_hex(_secret_key(bot_token), check_str)
    if not hmac.compare_digest(expected_hash, received_hash):
        raise ValueError("hash_invalid")

    # Sanitize user payload.
    user_id = _to_int(data.get("id"), 0)
    if user_id <= 0:
        raise ValueError("id_missing")

    out = {
        "id": int(user_id),
        "username": str(data.get("username") or "").strip()[:64],
        "first_name": str(data.get("first_name") or "").strip()[:64],
        "last_name": str(data.get("last_name") or "").strip()[:64],
        "photo_url": str(data.get("photo_url") or "").strip()[:256],
        "auth_date": int(auth_date),
    }
    return out
