#!/usr/bin/env python3
"""Generate Toybox TMA UI mocks with Gemini image generation (Vertex AI).

This script is intentionally "local only": it writes PNGs to disk.

Why Vertex AI:
- Works with Google Cloud credentials (ADC) instead of an API key.
- Uses Gemini image-capable models (e.g. gemini-3.1-pro-image-preview, gemini-2.5-flash-image).

Output:
- docs/mocks/toybox_tma_gemini/*.png
- miniapp/assets/concepts/*.png
"""

from __future__ import annotations

import argparse
import base64
import json
import os
import time
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Dict, Iterable, List, Optional, Tuple

import google.auth
import requests
from google.auth.transport.requests import Request as GoogleAuthRequest


PROJECT_ROOT = Path(__file__).resolve().parents[1]
OUT_MOCKS = PROJECT_ROOT / "docs" / "mocks" / "toybox_tma_gemini"
OUT_ASSETS = PROJECT_ROOT / "miniapp" / "assets" / "concepts"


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
    aspect_ratio: str,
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
            "imageConfig": {"aspectRatio": str(aspect_ratio)},
            "temperature": 0.85,
            "seed": int(seed % 2147483647) or 1,
        },
    }

    # Some models may reject unknown config fields. If that happens, retry without seed.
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
            txt = r.text or ""
            if attempt == 0 and "seed" in txt and "Unknown name" in txt:
                # Retry once without seed.
                payload.get("generationConfig", {}).pop("seed", None)
                continue
            raise RuntimeError(f"Vertex image gen failed http={r.status_code} body={txt[:800]}")

        data = r.json() if r.text else {}
        mime, raw = _extract_inline_image(data if isinstance(data, dict) else {})
        if raw:
            return raw
        raise RuntimeError(f"Vertex image gen returned no image. keys={list((data or {}).keys())}")

    raise RuntimeError("Vertex image gen failed after retries")


@dataclass(frozen=True)
class Job:
    out_name: str
    prompt: str


def _base_style() -> str:
    # Keep text minimal: Gemini sometimes garbles long UI copy.
    return (
        "High-fidelity mobile app UI mockup for a Telegram Mini App for toddlers (ages 1-4). "
        "Award-caliber product design. Calm, low-stimulation, toy-like. "
        "Big 48dp touch targets, rounded shapes, soft shadows, subtle paper texture. "
        "Warm pastel palette (honey yellow, sky blue, mint, blush), NO purple. "
        "Vector illustration style, clean layout, generous spacing. "
        "No photorealism, no watermark, no busy background, no tiny text."
    )


def _jobs() -> List[Job]:
    style = _base_style()

    return [
        Job(
            out_name="01_welcome.png",
            prompt=(
                f"{style} "
                "Screen: Parent Welcome. "
                "Top: small brand mark and title 'Toybox Mini'. "
                "Center: friendly mascot (cute moth or bear) holding a wooden toy. "
                "Card with short headline 'Calm mini games' and 3 small pills 'No ads', 'Kid Mode', '2-5 min'. "
                "Bottom: one large primary button 'Start' and a secondary 'Skip'."
            ),
        ),
        Job(
            out_name="02_setup.png",
            prompt=(
                f"{style} "
                "Screen: Setup. "
                "A clean card with sections: Age band (1-2, 2-3, 3-4) as big segmented buttons; "
                "Language (EN, RU, ES); Audio (Off, Gentle, Full). "
                "Bottom: Back and Continue buttons. Minimal text, clear icons."
            ),
        ),
        Job(
            out_name="03_privacy.png",
            prompt=(
                f"{style} "
                "Screen: Privacy snapshot. "
                "A parent-facing card titled 'Kids-first by default'. "
                "Three bullet rows with icons: 'No ads', 'Minimal data', 'Best inside Telegram'. "
                "Bottom: Back and Continue buttons."
            ),
        ),
        Job(
            out_name="04_toybox.png",
            prompt=(
                f"{style} "
                "Screen: Kid Home 'Toybox'. "
                "A grid of 5 big tiles with simple icons and single-word labels: Colors, Shapes, Sounds, Build, Stories. "
                "A big soft button 'Sticker Book'. "
                "A tiny 'Today' score pill on the bottom right (simple). "
                "No parent controls visible."
            ),
        ),
        Job(
            out_name="05_intro.png",
            prompt=(
                f"{style} "
                "Screen: Activity intro for a mini game called 'Honey Pop'. "
                "Shows one big instruction 'Tap the color' with a large animated tap cue icon (ring). "
                "Big primary button 'Tap to begin'. Secondary 'Back'. "
                "Cute honey drop illustration."
            ),
        ),
        Job(
            out_name="06_play.png",
            prompt=(
                f"{style} "
                "Screen: Gameplay. "
                "Top HUD: left has a home icon, target color swatch, and the word 'Tap'. "
                "Right has score and time in chunky pills and a Done check button. "
                "Main area: large floating honey drops in 3 colors. "
                "No small text. No clutter."
            ),
        ),
        Job(
            out_name="07_reward.png",
            prompt=(
                f"{style} "
                "Screen: Reward and closure. "
                "A sticker book cabinet grid with 12 sticker slots, 1 slot highlighted as newly earned. "
                "Title 'Nice work'. "
                "Buttons: 'Toybox' and 'Play again'. "
                "Calm, celebratory but not overstimulating."
            ),
        ),
        Job(
            out_name="08_gate.png",
            prompt=(
                f"{style} "
                "Screen: Parent gate. "
                "Title 'Parent gate'. "
                "A large simple math question '3 + 4 = ?' and three big answer buttons. "
                "A single Back button."
            ),
        ),
        Job(
            out_name="09_parent.png",
            prompt=(
                f"{style} "
                "Screen: Parent dashboard. "
                "Two-column layout on mobile: Settings card (age band, language, session 2m/3m/5m, Kid Mode toggle). "
                "Progress card with Best, Today, Stickers counters. "
                "Optional Leaderboard section collapsed. "
                "Bottom primary button 'Back to Kid Mode'."
            ),
        ),
        Job(
            out_name="A1_mascot.png",
            prompt=(
                f"{style} "
                "Asset sheet: a single friendly mascot character (cute moth or bear) as a flat vector sticker. "
                "Thick outline, pastel colors, white background, centered."
            ),
        ),
        Job(
            out_name="A2_icons.png",
            prompt=(
                f"{style} "
                "Asset sheet: 5 simple toy-like icons matching the tiles: Colors, Shapes, Sounds, Build, Stories. "
                "Flat vector, thick outline, on white background, arranged in a neat row."
            ),
        ),
        Job(
            out_name="A3_stickers.png",
            prompt=(
                f"{style} "
                "Asset sheet: 12 kid-friendly stickers (bee, star, heart, flower, sun, moon, cloud, leaf, block, note, honey jar, spark). "
                "Flat vector stickers, thick outline, pastel colors, on white background, arranged in a grid."
            ),
        ),
    ]


def parse_args() -> argparse.Namespace:
    p = argparse.ArgumentParser(description="Generate Toybox TMA UI mocks via Vertex Gemini image generation")
    p.add_argument("--models", default="gemini-3.1-pro-image-preview,gemini-2.5-flash-image", help="Comma-separated model ids (first successful wins)")
    p.add_argument("--aspect", default="9:16", help="Aspect ratio (e.g. 9:16)")
    p.add_argument("--seed", type=int, default=7)
    p.add_argument("--timeout", type=int, default=120)
    p.add_argument("--only", default="", help="Substring filter on out_name to generate a subset")
    p.add_argument("--dry-run", action="store_true")
    return p.parse_args()


def main() -> None:
    args = parse_args()
    only = str(args.only or "").strip().lower()

    OUT_MOCKS.mkdir(parents=True, exist_ok=True)
    OUT_ASSETS.mkdir(parents=True, exist_ok=True)

    creds, project = _get_vertex_creds()

    models = [m.strip() for m in str(args.models or "").split(",") if m.strip()]
    if not models:
        models = ["gemini-3.1-pro-image-preview", "gemini-2.5-flash-image"]

    jobs = _jobs()
    if only:
        jobs = [j for j in jobs if only in j.out_name.lower()]
    if not jobs:
        raise SystemExit("No jobs matched --only filter.")

    for idx, job in enumerate(jobs, start=1):
        is_asset = job.out_name.startswith("A")
        out_dir = OUT_ASSETS if is_asset else OUT_MOCKS
        out_path = out_dir / job.out_name

        print(f"[{idx}/{len(jobs)}] {out_path}")
        if args.dry_run:
            continue

        last_err: Optional[str] = None
        for model in models:
            try:
                raw = _vertex_generate_image(
                    creds=creds,
                    project=project,
                    model=str(model),
                    prompt=str(job.prompt),
                    aspect_ratio=str(args.aspect),
                    seed=int(args.seed) + idx,
                    timeout_sec=int(args.timeout),
                )
                out_path.write_bytes(raw)
                last_err = None
                break
            except Exception as exc:
                last_err = str(exc)
                continue

        if last_err:
            raise SystemExit(f"Failed job {job.out_name}: {last_err}")

    meta = {
        "ok": True,
        "project": project,
        "models": models,
        "aspect": str(args.aspect),
        "seed": int(args.seed),
        "ts": int(time.time()),
    }
    (OUT_MOCKS / "_meta.json").write_text(json.dumps(meta, indent=2) + "\n", encoding="utf-8")
    print(f"ok wrote {OUT_MOCKS} and {OUT_ASSETS}")


if __name__ == "__main__":
    main()
