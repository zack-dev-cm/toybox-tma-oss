from __future__ import annotations

import datetime as dt
import hashlib
import hmac
import json
import time
from urllib.parse import urlencode

from server.telegram_initdata import validate_init_data


UTC = dt.timezone.utc


def build_init_data(*, bot_token: str, fields: dict) -> str:
    data = dict(fields)
    check_pairs = [(k, str(v)) for k, v in data.items() if k != "hash"]
    check_pairs.sort(key=lambda x: x[0])
    data_check_string = "\n".join([f"{k}={v}" for k, v in check_pairs])

    secret_key = hmac.new(b"WebAppData", bot_token.encode("utf-8"), hashlib.sha256).digest()
    computed_hash = hmac.new(secret_key, data_check_string.encode("utf-8"), hashlib.sha256).hexdigest()
    data["hash"] = computed_hash
    return urlencode(data)


def test_validate_init_data_roundtrip() -> None:
    bot_token = "test-bot-token"
    now = int(time.time())
    user = {"id": 12345, "language_code": "en"}
    init_data = build_init_data(
        bot_token=bot_token,
        fields={
            "auth_date": str(now),
            "query_id": "AAE2TestQuery",
            "user": json.dumps(user, separators=(",", ":"), ensure_ascii=True),
        },
    )

    parsed = validate_init_data(init_data, bot_token=bot_token, max_age_sec=86400)
    assert str(parsed.get("auth_date")) == str(now)
    assert parsed.get("query_id") == "AAE2TestQuery"
    assert isinstance(parsed.get("user"), dict)
    assert int(parsed["user"]["id"]) == 12345


def test_validate_init_data_hash_mismatch() -> None:
    bot_token = "test-bot-token"
    init_data = build_init_data(
        bot_token=bot_token,
        fields={
            "auth_date": str(int(time.time())),
            "query_id": "AAE2TestQuery",
            "user": json.dumps({"id": 1}, separators=(",", ":"), ensure_ascii=True),
        },
    )
    bad = init_data[:-1] + ("0" if init_data[-1] != "0" else "1")
    try:
        validate_init_data(bad, bot_token=bot_token, max_age_sec=86400)
    except ValueError:
        return
    raise AssertionError("Expected ValueError")


def test_validate_init_data_too_old() -> None:
    bot_token = "test-bot-token"
    old = int((dt.datetime.now(UTC) - dt.timedelta(days=2)).timestamp())
    init_data = build_init_data(
        bot_token=bot_token,
        fields={
            "auth_date": str(old),
            "query_id": "AAE2TestQuery",
            "user": json.dumps({"id": 1}, separators=(",", ":"), ensure_ascii=True),
        },
    )
    try:
        validate_init_data(init_data, bot_token=bot_token, max_age_sec=3600)
    except ValueError:
        return
    raise AssertionError("Expected ValueError")


def test_validate_init_data_requires_auth_date() -> None:
    bot_token = "test-bot-token"
    init_data = build_init_data(
        bot_token=bot_token,
        fields={
            "query_id": "AAE2TestQuery",
            "user": json.dumps({"id": 1}, separators=(",", ":"), ensure_ascii=True),
        },
    )
    try:
        validate_init_data(init_data, bot_token=bot_token, max_age_sec=3600)
    except ValueError:
        return
    raise AssertionError("Expected ValueError")


def test_validate_init_data_rejects_future_auth_date() -> None:
    bot_token = "test-bot-token"
    future = int((dt.datetime.now(UTC) + dt.timedelta(minutes=5)).timestamp())
    init_data = build_init_data(
        bot_token=bot_token,
        fields={
            "auth_date": str(future),
            "query_id": "AAE2TestQuery",
            "user": json.dumps({"id": 1}, separators=(",", ":"), ensure_ascii=True),
        },
    )
    try:
        validate_init_data(init_data, bot_token=bot_token, max_age_sec=3600)
    except ValueError:
        return
    raise AssertionError("Expected ValueError")
