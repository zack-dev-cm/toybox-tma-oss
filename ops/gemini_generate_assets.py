#!/usr/bin/env python3
"""Generate Toybox Mini app assets with Gemini image generation (Vertex AI).

Outputs (PNG):
- miniapp/assets/stickers/*.png
"""

from __future__ import annotations

import base64
import os
import time
from pathlib import Path
from typing import Any, Dict, Optional, Tuple

import google.auth
import requests
from google.auth.transport.requests import Request as GoogleAuthRequest


PROJECT_ROOT = Path(__file__).resolve().parents[1]
OUT_STICKERS = PROJECT_ROOT / "miniapp" / "assets" / "stickers"


def _extract_inline_image(resp_json: Dict[str, Any]) -> Tuple[Optional[str], Optional[bytes]]:
    candidates = resp_json.get("candidates")
    if not isinstance(candidates, list):
        return None, None
    for cand in candidates:
        content = cand.get("content") if isinstance(cand, dict) else None
        parts = content.get("parts") if isinstance(content, dict) else None
        if not isinstance(parts, list):
            continue
        for part in parts:
            if not isinstance(part, dict):
                continue
            inline = part.get("inlineData") or part.get("inline_data")
            if not isinstance(inline, dict):
                continue
            b64_data = str(inline.get("data") or "").strip()
            if not b64_data:
                continue
            mime = str(inline.get("mimeType") or inline.get("mime_type") or "").strip().lower() or "image/png"
            try:
                raw = base64.b64decode(b64_data, validate=False)
            except Exception:
                raw = b""
            if raw:
                return mime, raw
    return None, None


def _get_vertex_creds() -> tuple[Any, str]:
    creds, project = google.auth.default(scopes=["https://www.googleapis.com/auth/cloud-platform"])
    if not project:
        project = str(os.getenv("GOOGLE_CLOUD_PROJECT") or os.getenv("GCLOUD_PROJECT") or "").strip()
    if not project:
        raise SystemExit("Missing GCP project. Set gcloud default project or env GOOGLE_CLOUD_PROJECT.")
    creds.refresh(GoogleAuthRequest())
    return creds, str(project)


def _vertex_generate_image(
    *,
    creds: Any,
    project: str,
    model: str,
    prompt: str,
    seed: int,
    timeout_sec: int,
) -> bytes:
    url = (
        f"https://aiplatform.googleapis.com/v1/projects/{project}/locations/global/"
        f"publishers/google/models/{model}:generateContent"
    )

    payload: Dict[str, Any] = {
        "contents": [{"role": "user", "parts": [{"text": str(prompt)}]}],
        "generationConfig": {
            "responseModalities": ["IMAGE", "TEXT"],
            "imageConfig": {"aspectRatio": "1:1"},
            "temperature": 0.85,
            "seed": int(seed % 2147483647) or 1,
        },
    }

    for attempt in range(4):
        if getattr(creds, "expired", False):
            creds.refresh(GoogleAuthRequest())
        r = requests.post(
            url,
            headers={"Authorization": f"Bearer {creds.token}", "Content-Type": "application/json"},
            json=payload,
            timeout=int(timeout_sec),
        )
        if r.status_code in (429, 500, 502, 503, 504):
            time.sleep(1.0 * (2**attempt))
            continue
        if r.status_code >= 400:
            raise RuntimeError(f"Vertex image gen failed http={r.status_code} body={r.text[:800]}")

        data = r.json() if r.text else {}
        _, raw = _extract_inline_image(data if isinstance(data, dict) else {})
        if raw:
            return raw
        raise RuntimeError(f"Vertex image gen returned no image. keys={list((data or {}).keys())}")

    raise RuntimeError("Vertex image gen failed after retries")


def main() -> None:
    OUT_STICKERS.mkdir(parents=True, exist_ok=True)
    creds, project = _get_vertex_creds()

    # Prefer quality; fall back to faster if needed.
    models = ["gemini-3.1-pro-image-preview", "gemini-2.5-flash-image"]

    # Keep prompts very short to avoid text artifacts.
    base = (
        "Flat vector sticker, thick outline, pastel colors, subtle paper texture, "
        "centered, white background, no text, no watermark."
    )
    stickers = [
        ("bee", f"{base} Cute friendly bee character."),
        ("star", f"{base} Cute five-point star."),
        ("heart", f"{base} Cute heart."),
        ("flower", f"{base} Cute simple flower."),
        ("sun", f"{base} Cute sun."),
        ("moon", f"{base} Cute crescent moon."),
        ("cloud", f"{base} Cute cloud."),
        ("leaf", f"{base} Cute leaf."),
        ("block", f"{base} Cute toy block."),
        ("note", f"{base} Cute musical note."),
        ("honeyjar", f"{base} Cute honey jar."),
        ("spark", f"{base} Cute sparkles icon."),
    ]

    for i, (sid, prompt) in enumerate(stickers, start=1):
        out = OUT_STICKERS / f"{sid}.png"
        print(f"[{i}/{len(stickers)}] {out}")
        last_err: Optional[str] = None
        for m in models:
            try:
                raw = _vertex_generate_image(
                    creds=creds,
                    project=project,
                    model=m,
                    prompt=prompt,
                    seed=100 + i,
                    timeout_sec=120,
                )
                out.write_bytes(raw)
                last_err = None
                break
            except Exception as exc:
                last_err = str(exc)
                continue
        if last_err:
            raise SystemExit(f"Failed sticker {sid}: {last_err}")

    print(f"ok wrote {OUT_STICKERS}")


if __name__ == "__main__":
    main()
