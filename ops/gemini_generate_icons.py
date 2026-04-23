#!/usr/bin/env python3
"""Generate Toybox Mini tile icons with Gemini image generation (Vertex AI).

Outputs (PNG):
- miniapp/assets/icons/*.png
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
OUT_ICONS = PROJECT_ROOT / "miniapp" / "assets" / "icons"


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
            "temperature": 0.75,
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
    OUT_ICONS.mkdir(parents=True, exist_ok=True)
    creds, project = _get_vertex_creds()

    # Prefer quality; fall back to faster if needed.
    models = ["gemini-3.1-pro-image-preview", "gemini-2.5-flash-image"]

    base = (
        "Flat vector icon for a toddler mini game tile. Thick outline, pastel colors, subtle paper texture, "
        "centered, white background, no text, no watermark. Clean and simple, toy-like."
    )

    icons = [
        ("colors", f"{base} A cute paint palette with a brush and 3 color blobs."),
        ("shapes", f"{base} A circle, triangle, and square arranged like toys."),
        ("sounds", f"{base} A friendly musical note and small sound waves."),
        ("build", f"{base} Two stacked toy blocks with a simple star imprint."),
        ("stories", f"{base} A cute star with a small open book."),
    ]

    for i, (iid, prompt) in enumerate(icons, start=1):
        out = OUT_ICONS / f"{iid}.png"
        print(f"[{i}/{len(icons)}] {out}")
        last_err: Optional[str] = None
        for m in models:
            try:
                raw = _vertex_generate_image(
                    creds=creds,
                    project=project,
                    model=m,
                    prompt=prompt,
                    seed=300 + i,
                    timeout_sec=120,
                )
                out.write_bytes(raw)
                last_err = None
                break
            except Exception as exc:
                last_err = str(exc)
                continue
        if last_err:
            raise SystemExit(f"Failed icon {iid}: {last_err}")

    print(f"ok wrote {OUT_ICONS}")


if __name__ == "__main__":
    main()
