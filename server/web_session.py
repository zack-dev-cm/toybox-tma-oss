from __future__ import annotations

import base64
import hashlib
import hmac
import json
import time
from typing import Any, Dict, Optional


def _b64url_encode(raw: bytes) -> str:
    return base64.urlsafe_b64encode(raw).decode("ascii").rstrip("=")


def _b64url_decode(text: str) -> bytes:
    t = str(text or "").strip()
    pad = "=" * ((4 - (len(t) % 4)) % 4)
    return base64.urlsafe_b64decode((t + pad).encode("ascii"))


def _hmac_hex(secret: bytes, msg: bytes) -> str:
    return hmac.new(secret, msg, hashlib.sha256).hexdigest()


def derive_session_secret(*, base: str) -> bytes:
    """Derive a stable secret from a base string (e.g. bot token or env secret)."""
    return hashlib.sha256(("toybox_session:" + str(base or "")).encode("utf-8")).digest()


def mint_session_cookie(
    *,
    user: Dict[str, Any],
    secret: bytes,
    ttl_sec: int = 30 * 86400,
    now_ts: Optional[int] = None,
) -> str:
    now = int(time.time()) if now_ts is None else int(now_ts)
    exp = now + max(60, int(ttl_sec or 0))

    payload = {
        "v": 1,
        "iat": now,
        "exp": exp,
        "id": int(user.get("id") or 0),
        "username": str(user.get("username") or ""),
        "first_name": str(user.get("first_name") or ""),
        "last_name": str(user.get("last_name") or ""),
    }
    raw = json.dumps(payload, separators=(",", ":"), ensure_ascii=True).encode("utf-8")
    b64 = _b64url_encode(raw)
    sig = _hmac_hex(secret, b64.encode("utf-8"))
    return f"{b64}.{sig}"


def parse_session_cookie(*, cookie_value: str, secret: bytes, now_ts: Optional[int] = None) -> Optional[Dict[str, Any]]:
    value = str(cookie_value or "").strip()
    if not value or "." not in value:
        return None

    b64, sig = value.rsplit(".", 1)
    if not b64 or not sig:
        return None
    expected = _hmac_hex(secret, b64.encode("utf-8"))
    if not hmac.compare_digest(expected, sig):
        return None

    try:
        raw = _b64url_decode(b64)
        payload = json.loads(raw.decode("utf-8"))
    except Exception:
        return None

    if not isinstance(payload, dict):
        return None

    now = int(time.time()) if now_ts is None else int(now_ts)
    exp = int(payload.get("exp") or 0)
    if exp <= 0 or now > exp:
        return None

    uid = int(payload.get("id") or 0)
    if uid <= 0:
        return None

    return {
        "id": uid,
        "username": str(payload.get("username") or ""),
        "first_name": str(payload.get("first_name") or ""),
        "last_name": str(payload.get("last_name") or ""),
    }
