#!/usr/bin/env python3
"""
Gemini GenAI SDK Multi-Turn Spatial Image Runner (Nano Banana 3 Ready)
======================================================================
Author:  Eng. Ibrahim Elghazaly (م. إبراهيم الغزالي)
Role:    AI Solutions Lead @ ELARABY Group | Founder @ Learn AI Academy
Web:     https://tantajobs.com | https://tantajobs.com/projects
Contact: WhatsApp +20 109 803 0332
License: MIT

Reads `GEMINI_API_KEY` strictly from the runtime environment (ZERO hardcoded keys).
Supports `--dry-run` for offline payload inspection & CI testing, and live multi-turn
execution against Gemini image generation models via the official `google-genai` SDK.
"""

from __future__ import annotations

import argparse
import base64
import json
import os
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence

from src.prompt_compiler import NanoBananaPromptCompiler, SceneGraph

DEFAULT_IMAGE_MODEL = "gemini-2.5-flash-image-preview"


def build_genai_request_plan(
    bundle: Dict[str, Any],
    model: str = DEFAULT_IMAGE_MODEL,
) -> Dict[str, Any]:
    """Build a deterministic Gemini GenAI SDK multi-turn execution plan."""
    turns: List[Dict[str, Any]] = []
    for msg in bundle["multi_turn_messages"]:
        turns.append(
            {
                "turn": msg["turn"],
                "model": model,
                "config": {
                    "response_modalities": ["TEXT", "IMAGE"],
                    "aspect_ratio": bundle["aspect_ratio"],
                },
                "contents": [msg["text"]],
            }
        )
    return {
        "model": model,
        "scene_fingerprint": bundle["scene_fingerprint"],
        "project_title": bundle["project_title"],
        "total_turns": len(turns),
        "turns": turns,
    }


def run_gemini_pipeline(
    scene_path: Path,
    out_dir: Path,
    model: str = DEFAULT_IMAGE_MODEL,
    dry_run: bool = False,
) -> Dict[str, Any]:
    """Compile scene JSON and either emit dry-run request plan or execute live via Gemini SDK."""
    raw = json.loads(Path(scene_path).read_text(encoding="utf-8"))
    scene = SceneGraph.from_dict(raw)
    bundle = NanoBananaPromptCompiler().compile(scene)
    plan = build_genai_request_plan(bundle, model=model)

    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    plan_file = out_dir / "compiled_plan.json"
    plan_file.write_text(json.dumps(plan, indent=2, ensure_ascii=False), encoding="utf-8")

    if dry_run:
        return {
            "status": "dry_run_ok",
            "plan_file": str(plan_file),
            "scene_fingerprint": bundle["scene_fingerprint"],
            "total_turns": plan["total_turns"],
        }

    api_key = os.environ.get("GEMINI_API_KEY", "").strip()
    if not api_key:
        raise EnvironmentError(
            "Missing GEMINI_API_KEY environment variable. Export your key before live execution: "
            "`export GEMINI_API_KEY=your_key` or run with `--dry-run`."
        )

    try:
        from google import genai  # type: ignore
        from google.genai import types  # type: ignore
    except ImportError as exc:
        raise RuntimeError(
            "Live execution requires `google-genai`. Install with `pip install google-genai`."
        ) from exc

    client = genai.Client(api_key=api_key)
    chat = client.chats.create(model=model)
    saved_images: List[str] = []

    for turn_spec in plan["turns"]:
        turn_no = turn_spec["turn"]
        response = chat.send_message(
            turn_spec["contents"][0],
            config=types.GenerateContentConfig(response_modalities=["TEXT", "IMAGE"]),
        )
        for cand in getattr(response, "candidates", []) or []:
            for part_idx, part in enumerate(getattr(cand.content, "parts", []) or []):
                inline = getattr(part, "inline_data", None)
                if inline and getattr(inline, "data", None):
                    img_bytes = (
                        inline.data
                        if isinstance(inline.data, (bytes, bytearray))
                        else base64.b64decode(inline.data)
                    )
                    ext = "png" if "png" in str(getattr(inline, "mime_type", "png")).lower() else "jpg"
                    img_path = out_dir / f"turn_{turn_no:02d}_part_{part_idx}.{ext}"
                    img_path.write_bytes(img_bytes)
                    saved_images.append(str(img_path))

    return {
        "status": "completed",
        "model": model,
        "plan_file": str(plan_file),
        "saved_images": saved_images,
        "total_turns": plan["total_turns"],
    }


def main(argv: Optional[Sequence[str]] = None) -> int:
    parser = argparse.ArgumentParser(description="Run Nano Banana multi-turn prompt bundle on Gemini GenAI SDK")
    parser.add_argument("scene_json", type=Path, help="Input scene graph JSON")
    parser.add_argument("--out-dir", type=Path, default=Path("output/nano_banana_run"))
    parser.add_argument("--model", default=DEFAULT_IMAGE_MODEL)
    parser.add_argument("--dry-run", action="store_true", help="Compile & emit SDK plan without network call")
    args = parser.parse_args(argv)

    result = run_gemini_pipeline(
        scene_path=args.scene_json,
        out_dir=args.out_dir,
        model=args.model,
        dry_run=args.dry_run,
    )
    print(json.dumps(result, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
