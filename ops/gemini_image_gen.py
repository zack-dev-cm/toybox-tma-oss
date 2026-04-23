#!/usr/bin/env python3
"""Generate simple assets via Gemini image generation (Vertex AI).

This is a local/offline-friendly wrapper: it writes files to disk and does not post anywhere.

Auth:
- Uses Google Cloud ADC (Application Default Credentials).
"""

from __future__ import annotations

import argparse
import base64
import mimetypes
import os
import re
import time
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

import google.auth
import requests
from google.auth.transport.requests import Request as GoogleAuthRequest


MODEL_ALIAS = {
    # Keep legacy/typo aliases mapped to documented model ids.
    "gemini-3-pro": "gemini-3.1-pro-image-preview",
    "gemini3pro": "gemini-3.1-pro-image-preview",
    "nano-banana-pro": "gemini-3.1-pro-image-preview",
    "nanobanana": "gemini-3.1-pro-image-preview",
    # Retired Gemini 2.0 preview ids -> a newer fallback.
    "gemini-2.0-flash-preview-image-generation": "gemini-2.5-flash-image",
    "gemini-2.0-flash-exp-image-generation": "gemini-2.5-flash-image",
}


def _model_candidates(raw: str) -> List[str]:
    parts = [p.strip() for p in str(raw or "").split(",") if p.strip()]
    if not parts:
        parts = ["gemini-3.1-pro-image-preview", "gemini-2.5-flash-image"]
    out: List[str] = []
    for p in parts:
        key = re.sub(r"[^0-9a-z.-]+", "", p.strip().lower())
        model = MODEL_ALIAS.get(key, p.strip())
        if model and model not in out:
            out.append(model)
    if not out:
        out = ["gemini-2.5-flash-image", "gemini-3.1-pro-image-preview"]
    return out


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
    reference_images: List[Path],
    aspect_ratio: str,
    seed: int,
    timeout_sec: int,
) -> bytes:
    url = (
        f"https://aiplatform.googleapis.com/v1/projects/{project}/locations/global/"
        f"publishers/google/models/{model}:generateContent"
    )

    parts: List[Dict[str, Any]] = [{"text": str(prompt)}]
    for ref in reference_images:
        if not ref.exists():
            continue
        raw = ref.read_bytes()
        if not raw:
            continue
        mime = mimetypes.guess_type(str(ref))[0] or "image/png"
        parts.append(
            {
                "inlineData": {
                    "mimeType": mime,
                    "data": base64.b64encode(raw).decode("ascii"),
                }
            }
        )

    payload: Dict[str, Any] = {
        "contents": [{"role": "user", "parts": parts}],
        "generationConfig": {
            "responseModalities": ["IMAGE", "TEXT"],
            "imageConfig": {"aspectRatio": str(aspect_ratio)},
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


def parse_args() -> argparse.Namespace:
    p = argparse.ArgumentParser(description="Gemini image generator (Vertex AI)")
    p.add_argument("--prompt", required=True, help="Text prompt for the image")
    p.add_argument("--out", required=True, help="Output file path (e.g., assets/out.png)")
    p.add_argument("--seed", type=int, default=1, help="Seed for style stability (best-effort)")
    p.add_argument("--models", default="gemini-3.1-pro-image-preview,gemini-2.5-flash-image", help="Comma-separated model ids")
    p.add_argument("--timeout", type=int, default=90, help="HTTP timeout seconds")
    p.add_argument("--aspect", default="9:16", help="Aspect ratio (e.g., 9:16, 1:1, 16:9)")
    p.add_argument(
        "--reference-image",
        action="append",
        default=[],
        help="Optional reference image path (repeatable) for identity/style consistency.",
    )
    return p.parse_args()


def main() -> None:
    args = parse_args()

    out_path = Path(str(args.out))
    out_path.parent.mkdir(parents=True, exist_ok=True)

    creds, project = _get_vertex_creds()

    last_err: Optional[str] = None
    reference_images = [Path(str(p)).expanduser().resolve() for p in (args.reference_image or []) if str(p).strip()]
    for model in _model_candidates(args.models):
        try:
            raw = _vertex_generate_image(
                creds=creds,
                project=project,
                model=str(model),
                prompt=str(args.prompt),
                reference_images=reference_images,
                aspect_ratio=str(args.aspect),
                seed=int(args.seed),
                timeout_sec=int(args.timeout),
            )
            out_path.write_bytes(raw)
            print(f"ok model={model} out={out_path} project={project} bytes={len(raw)}")
            return
        except Exception as exc:
            last_err = str(exc)
            continue

    raise SystemExit(f"Failed to generate image: {last_err or 'unknown error'}")


if __name__ == "__main__":
    main()
