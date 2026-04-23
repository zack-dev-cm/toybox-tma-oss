from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import hmac
import os
import re
import sqlite3
from contextlib import asynccontextmanager
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

import uvicorn
from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import RedirectResponse
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from server.telegram_initdata import validate_init_data
from server.telegram_login_widget import validate_login_widget_data
from server.web_session import derive_session_secret, mint_session_cookie, parse_session_cookie


UTC = dt.timezone.utc

BOT_TOKEN_SPLIT_RE = re.compile(r"[,\s]+")
SESSION_COOKIE_NAME = "toybox_session"


class ScoreSubmit(BaseModel):
    initData: str = ""
    clientId: str = ""
    # Attribution for clips/comments. `?src=...` in the Mini App URL, or Telegram start_param.
    src: str = Field("", max_length=80)
    gameId: str = Field(..., min_length=1, max_length=40)
    mode: str = Field("standard", min_length=1, max_length=40)
    score: int = Field(..., ge=0, le=9999)
    durationMs: int = Field(0, ge=0, le=600_000)
    lang: str = Field("en", min_length=2, max_length=8)
    clientTs: int = Field(0, ge=0, le=4_000_000_000_000)


def _utc_iso_now() -> str:
    return dt.datetime.utcnow().replace(microsecond=0).isoformat(timespec="seconds")


def _bot_tokens_from_env(raw: str) -> List[str]:
    raw = str(raw or "").strip()
    if not raw:
        return []
    tokens = [t for t in BOT_TOKEN_SPLIT_RE.split(raw) if t]
    out: List[str] = []
    for t in tokens:
        t = str(t).strip()
        if t and t not in out:
            out.append(t)
    return out


def _anon_user_id_from_tg_user_id(telegram_user_id: str, *, token: str) -> str:
    # Use bot token as HMAC key so we never store raw Telegram user ids in SQLite.
    return hmac.new(
        str(token or "").encode("utf-8"),
        str(telegram_user_id or "").encode("utf-8"),
        hashlib.sha256,
    ).hexdigest()


def _anon_user_id_from_client_id(client_id: str) -> str:
    return hashlib.sha256(("client:" + str(client_id or "")).encode("utf-8")).hexdigest()


def _connect(db_path: str) -> sqlite3.Connection:
    conn = sqlite3.connect(db_path, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    return conn


def _init_db(conn: sqlite3.Connection) -> None:
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS scores (
          id INTEGER PRIMARY KEY AUTOINCREMENT,
          ts_utc TEXT NOT NULL,
          anon_user_id TEXT NOT NULL,
          src TEXT NOT NULL DEFAULT '',
          game_id TEXT NOT NULL,
          mode TEXT NOT NULL,
          score INTEGER NOT NULL,
          duration_ms INTEGER NOT NULL,
          lang TEXT NOT NULL
        )
        """
    )
    conn.execute("CREATE INDEX IF NOT EXISTS idx_scores_game_mode_ts ON scores(game_id, mode, ts_utc)")
    conn.execute("CREATE INDEX IF NOT EXISTS idx_scores_user ON scores(anon_user_id)")
    conn.commit()

    # Lightweight migrations for existing DBs.
    cols = [str(r["name"]) for r in conn.execute("PRAGMA table_info(scores)").fetchall()]
    if "src" not in set(cols):
        conn.execute("ALTER TABLE scores ADD COLUMN src TEXT NOT NULL DEFAULT ''")
        conn.commit()


def _load_static_dir() -> Path:
    # server/server.py -> miniapp
    return Path(__file__).resolve().parents[1] / "miniapp"


def _safe_local_next_url(raw: str) -> str:
    next_url = str(raw or "").strip()
    if not next_url.startswith("/"):
        return "/"
    if next_url.startswith("//") or "://" in next_url or "\\" in next_url:
        return "/"
    return next_url or "/"


def create_app(
    *,
    db_path: str,
    bot_tokens: List[str],
    bot_username: str,
    insecure_skip_initdata_check: bool,
    max_auth_age_sec: int,
    session_secret: str,
    session_ttl_sec: int,
) -> FastAPI:
    static_dir = _load_static_dir()
    if not static_dir.exists():
        raise RuntimeError(f"Static dir not found: {static_dir}")

    @asynccontextmanager
    async def lifespan(app: FastAPI):
        Path(db_path).parent.mkdir(parents=True, exist_ok=True)
        conn = _connect(db_path)
        try:
            _init_db(conn)
        finally:
            conn.close()
        yield

    app = FastAPI(title="Toybox Mini", lifespan=lifespan)

    app.state.db_path = db_path
    app.state.bot_tokens = list(bot_tokens or [])
    app.state.bot_username = str(bot_username or "").strip().lstrip("@")
    app.state.insecure_skip_initdata_check = bool(insecure_skip_initdata_check)
    app.state.max_auth_age_sec = int(max_auth_age_sec)
    secret_base = str(session_secret or "").strip() or (app.state.bot_tokens[0] if app.state.bot_tokens else "dev")
    app.state.session_secret = derive_session_secret(base=secret_base)
    app.state.session_ttl_sec = int(session_ttl_sec or 0) if int(session_ttl_sec or 0) > 0 else 30 * 86400

    @app.get("/healthz")
    def healthz() -> Dict[str, Any]:
        return {"ok": True, "ts_utc": _utc_iso_now()}

    def _read_session_user(request: Request) -> Optional[Dict[str, Any]]:
        try:
            cookie_val = str(request.cookies.get(SESSION_COOKIE_NAME) or "")
        except Exception:
            cookie_val = ""
        if not cookie_val:
            return None
        return parse_session_cookie(cookie_value=cookie_val, secret=app.state.session_secret)

    def _resolve_anon_user_id(body: ScoreSubmit, request: Request) -> Tuple[str, str]:
        init_data = str(body.initData or "").strip()
        client_id = str(body.clientId or "").strip()

        if app.state.bot_tokens and not app.state.insecure_skip_initdata_check:
            # Production: accept either Telegram WebApp initData (inside Telegram) OR
            # a signed session cookie from Telegram Login Widget (web outside Telegram).
            if not init_data:
                sess_user = _read_session_user(request)
                if sess_user and sess_user.get("id"):
                    anon = _anon_user_id_from_tg_user_id(str(sess_user["id"]), token=app.state.bot_tokens[0])
                    return anon, "telegram_web"
                raise HTTPException(status_code=401, detail="initData or web session required")

            parsed: Optional[Dict[str, Any]] = None
            token_used: str = ""
            for token in app.state.bot_tokens:
                try:
                    parsed = validate_init_data(init_data, bot_token=token, max_age_sec=int(app.state.max_auth_age_sec))
                    token_used = str(token or "")
                    break
                except Exception:
                    parsed = None
                    continue
            if not parsed:
                raise HTTPException(status_code=401, detail="initData invalid")

            user = parsed.get("user") if isinstance(parsed, dict) else None
            telegram_user_id = str((user or {}).get("id") or "").strip() if isinstance(user, dict) else ""
            if not telegram_user_id:
                raise HTTPException(status_code=401, detail="initData user missing")

            anon = _anon_user_id_from_tg_user_id(telegram_user_id, token=token_used or app.state.bot_tokens[0])
            return anon, "telegram"

        if not client_id:
            raise HTTPException(status_code=400, detail="clientId required in dev mode")
        return _anon_user_id_from_client_id(client_id), "client"

    @app.get("/api/config")
    def api_config() -> Dict[str, Any]:
        enabled = bool(app.state.bot_tokens and app.state.bot_username)
        return {"ok": True, "webLogin": {"enabled": enabled, "botUsername": app.state.bot_username}}

    @app.get("/api/me")
    def api_me(request: Request) -> Dict[str, Any]:
        user = _read_session_user(request)
        if not user:
            return {"ok": True, "auth": "none"}
        return {"ok": True, "auth": "telegram_web", "user": user}

    @app.get("/auth/telegram")
    def auth_telegram(request: Request) -> RedirectResponse:
        # Telegram Login Widget callback. We support an optional `next` param, but must
        # exclude it from hash validation.
        qp = dict(request.query_params)
        next_url = _safe_local_next_url(str(qp.pop("next", "") or ""))

        if not app.state.bot_tokens:
            raise HTTPException(status_code=400, detail="web login not configured")

        user: Optional[Dict[str, Any]] = None
        for token in app.state.bot_tokens:
            try:
                user = validate_login_widget_data(
                    params=qp,
                    bot_token=token,
                    max_age_sec=int(app.state.max_auth_age_sec),
                )
                break
            except Exception:
                user = None
                continue
        if not user:
            raise HTTPException(status_code=401, detail="telegram login invalid")

        cookie_val = mint_session_cookie(
            user=user,
            secret=app.state.session_secret,
            ttl_sec=int(app.state.session_ttl_sec),
        )
        resp = RedirectResponse(url=next_url, status_code=302)
        xf_proto = str(request.headers.get("x-forwarded-proto") or "").split(",")[0].strip().lower()
        secure_cookie = (str(request.url.scheme or "") == "https") or (xf_proto == "https")
        resp.set_cookie(
            SESSION_COOKIE_NAME,
            cookie_val,
            max_age=int(app.state.session_ttl_sec),
            httponly=True,
            secure=secure_cookie,
            samesite="lax",
            path="/",
        )
        return resp

    @app.get("/auth/logout")
    def auth_logout(request: Request) -> RedirectResponse:
        qp = dict(request.query_params)
        next_url = _safe_local_next_url(str(qp.get("next") or ""))

        resp = RedirectResponse(url=next_url or "/", status_code=302)
        resp.delete_cookie(SESSION_COOKIE_NAME, path="/")
        return resp

    @app.post("/api/score/submit")
    async def submit_score(body: ScoreSubmit, request: Request) -> JSONResponse:
        # Minimal anti-abuse: reject unrealistic spikes.
        score = int(body.score or 0)
        duration_ms = int(body.durationMs or 0)
        if score < 0 or score > 9999:
            raise HTTPException(status_code=400, detail="score out of bounds")
        if duration_ms < 0 or duration_ms > 600_000:
            raise HTTPException(status_code=400, detail="durationMs out of bounds")

        anon_user_id, auth_mode = _resolve_anon_user_id(body, request)

        conn = _connect(app.state.db_path)
        try:
            conn.execute(
                """
                INSERT INTO scores(ts_utc, anon_user_id, src, game_id, mode, score, duration_ms, lang)
                VALUES(?,?,?,?,?,?,?,?)
                """,
                (
                    _utc_iso_now(),
                    anon_user_id,
                    str(body.src or "").strip()[:80],
                    str(body.gameId or "").strip(),
                    str(body.mode or "standard").strip(),
                    int(score),
                    int(duration_ms),
                    str(body.lang or "en").strip().lower(),
                ),
            )
            conn.commit()

            row = conn.execute(
                """
                SELECT MAX(score) AS best
                  FROM scores
                 WHERE anon_user_id=?
                   AND game_id=?
                   AND mode=?
                """,
                (anon_user_id, str(body.gameId or "").strip(), str(body.mode or "standard").strip()),
            ).fetchone()
            best = int(row["best"] or 0) if row else 0
        finally:
            conn.close()

        return JSONResponse({"ok": True, "auth": auth_mode, "best": best})

    @app.get("/api/leaderboard")
    def leaderboard(gameId: str = "honey_pop", mode: str = "standard", days: int = 7) -> Dict[str, Any]:
        days = int(days or 7)
        days = max(1, min(days, 60))
        start_dt = dt.datetime.utcnow().replace(tzinfo=UTC) - dt.timedelta(days=days - 1)
        start_iso = start_dt.replace(tzinfo=None).replace(microsecond=0).isoformat(timespec="seconds")

        conn = _connect(app.state.db_path)
        try:
            rows = conn.execute(
                """
                SELECT anon_user_id, MAX(score) AS best
                  FROM scores
                 WHERE game_id=?
                   AND mode=?
                   AND ts_utc >= ?
                 GROUP BY anon_user_id
                 ORDER BY best DESC
                 LIMIT 20
                """,
                (str(gameId or "").strip(), str(mode or "").strip(), start_iso),
            ).fetchall()
        finally:
            conn.close()

        out_rows = []
        for idx, r in enumerate(rows or [], start=1):
            anon = str(r["anon_user_id"] or "")
            out_rows.append({"rank": idx, "name": f"Toy {anon[:6]}", "score": int(r["best"] or 0)})

        return {"ok": True, "rows": out_rows}

    # Mount static last so /api/* works.
    app.mount("/", StaticFiles(directory=str(static_dir), html=True), name="miniapp")
    return app


def parse_args() -> argparse.Namespace:
    p = argparse.ArgumentParser(description="Toybox Mini backend server")
    p.add_argument("--host", default=str(os.getenv("TOYBOX_HOST", "127.0.0.1")))
    p.add_argument("--port", type=int, default=int(os.getenv("TOYBOX_PORT", "8000")))
    p.add_argument("--db", default=str(os.getenv("TOYBOX_DB_PATH", "data/toybox.sqlite")))
    p.add_argument("--bot-token-env", default="TELEGRAM_BOT_TOKEN")
    p.add_argument(
        "--bot-username",
        default=str(os.getenv("TELEGRAM_BOT_USERNAME", "") or os.getenv("TOYBOX_BOT_USERNAME", "") or "").strip(),
    )
    p.add_argument("--max-auth-age-sec", type=int, default=int(os.getenv("TOYBOX_MAX_AUTH_AGE_SEC", "86400")))
    p.add_argument("--session-secret-env", default="TOYBOX_SESSION_SECRET")
    p.add_argument("--session-ttl-sec", type=int, default=int(os.getenv("TOYBOX_SESSION_TTL_SEC", str(30 * 86400))))
    p.add_argument("--insecure-skip-initdata-check", action="store_true")
    return p.parse_args()


def main() -> None:
    args = parse_args()
    bot_tokens = _bot_tokens_from_env(os.getenv(args.bot_token_env, ""))
    insecure_env = str(os.getenv("TOYBOX_INSECURE_SKIP_INITDATA_CHECK", "0")).strip() == "1"
    insecure = bool(args.insecure_skip_initdata_check or insecure_env)
    session_secret = str(os.getenv(args.session_secret_env, "") or "").strip()

    app = create_app(
        db_path=str(args.db),
        bot_tokens=bot_tokens,
        bot_username=str(args.bot_username or ""),
        insecure_skip_initdata_check=insecure,
        max_auth_age_sec=int(args.max_auth_age_sec),
        session_secret=session_secret,
        session_ttl_sec=int(args.session_ttl_sec),
    )
    uvicorn.run(app, host=str(args.host), port=int(args.port), log_level="info")


if __name__ == "__main__":
    main()
