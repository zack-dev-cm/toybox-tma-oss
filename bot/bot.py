from __future__ import annotations

import argparse
import json
import os
import re
import sys
import time
from typing import Any, Dict, Optional

import requests


TG_API = "https://api.telegram.org/bot{token}/{method}"

SRC_SAFE_RE = re.compile(r"^[a-zA-Z0-9_.-]{1,64}$")


def _tg_call(*, token: str, method: str, payload: Dict[str, Any], timeout: int = 20) -> Dict[str, Any]:
    url = TG_API.format(token=token, method=method)
    r = requests.post(url, json=payload, timeout=timeout)
    if int(r.status_code or 0) >= 400:
        raise RuntimeError(f"Telegram API http={r.status_code}")
    try:
        data = r.json()
    except Exception:
        data = {}
    if not isinstance(data, dict) or not data.get("ok"):
        raise RuntimeError("Telegram API error")
    return data


def _build_webapp_reply_markup(*, webapp_url: str, button_text: str) -> Dict[str, Any]:
    return {"inline_keyboard": [[{"text": button_text, "web_app": {"url": webapp_url}}]]}


def _with_src(public_base: str, src: str) -> str:
    base = str(public_base or "").strip()
    if not base:
        return base
    s = str(src or "").strip()
    if not s or not SRC_SAFE_RE.match(s):
        return base
    sep = "&" if ("?" in base) else "?"
    return f"{base}{sep}src={s}"


def parse_args() -> argparse.Namespace:
    p = argparse.ArgumentParser(description="Toybox Mini Telegram bot (long polling)")
    p.add_argument("--token-env", default="TELEGRAM_BOT_TOKEN", help="Env var holding the bot token")
    p.add_argument(
        "--public-base",
        default=str(os.getenv("TOYBOX_PUBLIC_BASE", "") or "").strip(),
        help="Public HTTPS URL of the Toybox Mini TMA (required for real use).",
    )
    p.add_argument("--poll-timeout", type=int, default=25, help="Long polling timeout (seconds)")
    p.add_argument("--dry-run", action="store_true", help="Do not call Telegram APIs; print intended actions")
    return p.parse_args()


def _extract_message_text(update: Dict[str, Any]) -> Optional[str]:
    msg = update.get("message") or update.get("edited_message") or {}
    if not isinstance(msg, dict):
        return None
    text = msg.get("text")
    if isinstance(text, str) and text.strip():
        return text.strip()
    return None


def _extract_chat_id(update: Dict[str, Any]) -> Optional[int]:
    msg = update.get("message") or update.get("edited_message") or {}
    chat = msg.get("chat") if isinstance(msg, dict) else None
    cid = chat.get("id") if isinstance(chat, dict) else None
    try:
        return int(cid)
    except Exception:
        return None


def main() -> None:
    args = parse_args()
    token = str(os.getenv(args.token_env, "") or "").strip()
    if not token:
        raise SystemExit(f"Missing bot token in env var: {args.token_env}")

    public_base = str(args.public_base or "").strip()
    if not public_base and not args.dry_run:
        raise SystemExit("Missing --public-base (HTTPS TMA URL)")

    offset = 0
    while True:
        payload = {"timeout": int(args.poll_timeout), "offset": int(offset)}
        if args.dry_run:
            print(json.dumps({"method": "getUpdates", "payload": payload}, ensure_ascii=True))
            time.sleep(2)
            continue

        data = _tg_call(token=token, method="getUpdates", payload=payload, timeout=max(10, int(args.poll_timeout) + 10))
        updates = data.get("result") if isinstance(data, dict) else None
        if not isinstance(updates, list):
            time.sleep(1)
            continue

        for upd in updates:
            if not isinstance(upd, dict):
                continue
            update_id = upd.get("update_id")
            try:
                offset = max(offset, int(update_id) + 1)
            except Exception:
                pass

            text = _extract_message_text(upd) or ""
            chat_id = _extract_chat_id(upd)
            if not chat_id:
                continue

            # Campaign attribution:
            # - allow "/start CODE" from video comments
            # - allow a bare CODE message (e.g. "yt_20260215_01")
            src = ""
            parts = text.split()
            if parts and parts[0].startswith("/start") and len(parts) >= 2:
                src = parts[1].strip()
            elif SRC_SAFE_RE.match(text) and len(text) <= 64:
                src = text.strip()

            if text.startswith("/start") or src:
                msg = "Toybox Mini: open the mini app and play calm toddler activities."
                reply_markup = _build_webapp_reply_markup(
                    webapp_url=_with_src(public_base, src),
                    button_text="Open Toybox Mini",
                )
                send_payload = {"chat_id": chat_id, "text": msg, "reply_markup": reply_markup}
                _tg_call(token=token, method="sendMessage", payload=send_payload, timeout=20)
                continue

            if text.startswith("/help"):
                msg = (
                    "Toybox Mini activities:\n"
                    "- Colors (Honey Pop)\n"
                    "- Shapes (Shape Parade)\n"
                    "- Sounds (Sound Garden)\n"
                    "- Build (Block Builder)\n"
                    "- Stories (Story Stars)\n"
                )
                reply_markup = _build_webapp_reply_markup(webapp_url=public_base, button_text="Open Toybox Mini")
                send_payload = {"chat_id": chat_id, "text": msg, "reply_markup": reply_markup}
                _tg_call(token=token, method="sendMessage", payload=send_payload, timeout=20)


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        sys.exit(0)

