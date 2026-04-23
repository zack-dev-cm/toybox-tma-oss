from __future__ import annotations

import hashlib
import hmac
import time
from urllib.parse import urlencode

from fastapi.testclient import TestClient

from server.server import create_app


def _login_params(*, bot_token: str, user_id: int = 42, first_name: str = "Zack") -> dict:
    # Minimal Telegram Login Widget payload.
    auth_date = int(time.time())
    data = {
        "id": str(int(user_id)),
        "first_name": str(first_name),
        "username": "toy_user",
        "auth_date": str(auth_date),
    }
    check_str = "\n".join([f"{k}={data[k]}" for k in sorted(data.keys())])
    secret = hashlib.sha256(str(bot_token).encode("utf-8")).digest()
    data["hash"] = hmac.new(secret, check_str.encode("utf-8"), hashlib.sha256).hexdigest()
    return data


def test_web_login_sets_cookie_and_allows_score_submit(tmp_path) -> None:
    bot_token = "123456:TESTTOKEN_FOR_UNIT_TESTS_ONLY"
    db_path = str(tmp_path / "toybox.sqlite")

    app = create_app(
        db_path=db_path,
        bot_tokens=[bot_token],
        bot_username="toybox_mini_bot",
        insecure_skip_initdata_check=False,
        max_auth_age_sec=86400,
        session_secret="unit-test-secret",
        session_ttl_sec=3600,
    )

    params = _login_params(bot_token=bot_token, user_id=777, first_name="Toy")
    params["next"] = "/?src=yt_20260214_01"

    with TestClient(app) as c:
        r = c.get("/auth/telegram?" + urlencode(params), follow_redirects=False)
        assert r.status_code == 302
        assert "toybox_session=" in (r.headers.get("set-cookie") or "")

        r_me = c.get("/api/me")
        assert r_me.status_code == 200
        data = r_me.json()
        assert data.get("ok") is True
        assert data.get("auth") == "telegram_web"
        assert (data.get("user") or {}).get("id") == 777

        payload = {
            "initData": "",
            "clientId": "",
            "src": "yt_20260214_01",
            "gameId": "honey_pop",
            "mode": "standard",
            "score": 5,
            "durationMs": 30000,
            "lang": "en",
            "clientTs": 0,
        }
        r_score = c.post("/api/score/submit", json=payload)
        assert r_score.status_code == 200
        sdata = r_score.json()
        assert sdata.get("ok") is True
        assert sdata.get("auth") == "telegram_web"


def test_web_login_invalid_hash_is_rejected(tmp_path) -> None:
    bot_token = "123456:TESTTOKEN_FOR_UNIT_TESTS_ONLY"
    db_path = str(tmp_path / "toybox.sqlite")

    app = create_app(
        db_path=db_path,
        bot_tokens=[bot_token],
        bot_username="toybox_mini_bot",
        insecure_skip_initdata_check=False,
        max_auth_age_sec=86400,
        session_secret="unit-test-secret",
        session_ttl_sec=3600,
    )

    params = _login_params(bot_token=bot_token, user_id=1, first_name="Toy")
    params["hash"] = "0" * 64

    with TestClient(app) as c:
        r = c.get("/auth/telegram?" + urlencode(params), follow_redirects=False)
        assert r.status_code == 401


def test_web_login_rejects_scheme_relative_next_url(tmp_path) -> None:
    bot_token = "123456:TESTTOKEN_FOR_UNIT_TESTS_ONLY"
    db_path = str(tmp_path / "toybox.sqlite")

    app = create_app(
        db_path=db_path,
        bot_tokens=[bot_token],
        bot_username="toybox_mini_bot",
        insecure_skip_initdata_check=False,
        max_auth_age_sec=86400,
        session_secret="unit-test-secret",
        session_ttl_sec=3600,
    )

    params = _login_params(bot_token=bot_token, user_id=777, first_name="Toy")
    params["next"] = "//example.invalid/path"

    with TestClient(app) as c:
        r = c.get("/auth/telegram?" + urlencode(params), follow_redirects=False)
        assert r.status_code == 302
        assert r.headers.get("location") == "/"


def test_logout_rejects_scheme_relative_next_url(tmp_path) -> None:
    app = create_app(
        db_path=str(tmp_path / "toybox.sqlite"),
        bot_tokens=[],
        bot_username="",
        insecure_skip_initdata_check=True,
        max_auth_age_sec=86400,
        session_secret="unit-test-secret",
        session_ttl_sec=3600,
    )

    with TestClient(app) as c:
        r = c.get("/auth/logout?next=//example.invalid/path", follow_redirects=False)
        assert r.status_code == 302
        assert r.headers.get("location") == "/"
