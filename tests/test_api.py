from __future__ import annotations

from fastapi.testclient import TestClient

from server.server import create_app


def test_healthz_and_score_submit_dev_mode(tmp_path) -> None:
    db_path = str(tmp_path / "toybox.sqlite")
    app = create_app(
        db_path=db_path,
        bot_tokens=[],
        bot_username="",
        insecure_skip_initdata_check=True,
        max_auth_age_sec=86400,
        session_secret="dev",
        session_ttl_sec=30 * 86400,
    )

    with TestClient(app) as c:
        r = c.get("/healthz")
        assert r.status_code == 200
        assert r.json().get("ok") is True

        payload = {
            "initData": "",
            "clientId": "dev-client-1",
            "gameId": "honey_pop",
            "mode": "standard",
            "score": 7,
            "durationMs": 30000,
            "lang": "en",
            "clientTs": 0,
        }
        r2 = c.post("/api/score/submit", json=payload)
        assert r2.status_code == 200
        assert r2.json().get("ok") is True

        r3 = c.get("/api/leaderboard?gameId=honey_pop&mode=standard&days=7")
        assert r3.status_code == 200
        data = r3.json()
        assert data.get("ok") is True
        assert isinstance(data.get("rows"), list)
