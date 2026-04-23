from __future__ import annotations

import datetime as dt
import hashlib
import hmac
import json
from typing import Any, Dict
from urllib.parse import parse_qsl


UTC = dt.timezone.utc


def parse_init_data(init_data: str) -> Dict[str, str]:
    pairs = parse_qsl(init_data or "", keep_blank_values=True)
    out: Dict[str, str] = {}
    for k, v in pairs:
        out[str(k)] = str(v)
    return out


def validate_init_data(
    init_data: str,
    *,
    bot_token: str,
    max_age_sec: int,
) -> Dict[str, Any]:
    """Validate Telegram.WebApp.initData per Telegram algorithm.

    Returns parsed fields (with `user` JSON-decoded if present) if valid.
    Raises ValueError otherwise.
    """

    if not init_data:
        raise ValueError("initData is empty")

    data = parse_init_data(init_data)
    received_hash = (data.get("hash") or "").strip()
    if not received_hash:
        raise ValueError("initData missing hash")

    check_pairs = [(k, v) for k, v in data.items() if k != "hash"]
    check_pairs.sort(key=lambda x: x[0])
    data_check_string = "\n".join([f"{k}={v}" for k, v in check_pairs])

    secret_key = hmac.new(b"WebAppData", bot_token.encode("utf-8"), hashlib.sha256).digest()
    computed_hash = hmac.new(secret_key, data_check_string.encode("utf-8"), hashlib.sha256).hexdigest()
    if not hmac.compare_digest(computed_hash, received_hash):
        raise ValueError("initData hash mismatch")

    auth_date_raw = (data.get("auth_date") or "").strip()
    if not auth_date_raw.isdigit():
        raise ValueError("initData missing auth_date")
    auth_dt = dt.datetime.fromtimestamp(int(auth_date_raw), tz=UTC)
    age_sec = (dt.datetime.now(UTC) - auth_dt).total_seconds()
    if age_sec < -60:
        raise ValueError("initData auth_date is in the future")
    if int(max_age_sec or 0) > 0 and age_sec > float(max_age_sec):
        raise ValueError("initData auth_date too old")

    out: Dict[str, Any] = dict(data)
    if "user" in out:
        try:
            out["user"] = json.loads(out["user"])
        except Exception:
            pass
    return out
