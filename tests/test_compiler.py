"""Automated tests for Nano Banana Prompt Studio compiler, SDK runner, and Web Studio."""

from __future__ import annotations

import json
import os
import re
import subprocess
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from src.prompt_compiler import (
    BoundingBox,
    EDITORIAL_PRESETS,
    NanoBananaPromptCompiler,
    SceneGraph,
    render_markdown_report,
)
from src.run_gemini_image import run_gemini_pipeline

ROOT = Path(__file__).resolve().parent.parent


class TestNanoBananaPromptStudio(unittest.TestCase):
    def test_sample_scene_compilation_and_layer_order(self) -> None:
        sample = json.loads((ROOT / "presets" / "sample_scene.json").read_text(encoding="utf-8"))
        scene = SceneGraph.from_dict(sample)
        bundle = NanoBananaPromptCompiler().compile(scene)

        self.assertEqual(bundle["aspect_ratio"], "16:9")
        self.assertEqual(len(bundle["scene_fingerprint"]), 12)
        self.assertIn("LIGHTING LOCK [ACTIVE]", bundle["turn_1_base_prompt"])
        self.assertIn("CHARACTER CONSISTENCY LOCK", bundle["turn_1_base_prompt"])

        # Spatial edits must be ordered back-to-front: background -> midground -> foreground
        layers = [e["layer"] for e in bundle["turn_2_spatial_edits"]]
        self.assertEqual(layers, ["background", "midground", "foreground"])

        # Verify Gemini 0..1000 bbox encoding [ymin, xmin, ymax, xmax]
        holo = next(e for e in bundle["turn_2_spatial_edits"] if e["object_id"] == "holo_cube")
        self.assertEqual(holo["bbox_1000"], [420, 340, 780, 560])

        # Alpha RGBA & Bilingual editorial turns must be emitted
        self.assertIsNotNone(bundle["turn_3_alpha_cutout_prompt"])
        self.assertIn("RGBA", bundle["turn_3_alpha_cutout_prompt"])
        self.assertIsNotNone(bundle["turn_4_editorial_overlay_prompt"])
        self.assertIn("ثورة التحرير المكاني", bundle["turn_4_editorial_overlay_prompt"])

        # Multi-turn message sequence = 1 base + 3 spatial + 1 alpha + 1 editorial = 6 turns
        self.assertEqual(len(bundle["multi_turn_messages"]), 6)

        md = render_markdown_report(bundle)
        self.assertIn("# Nano Banana Compiled Prompt Bundle", md)
        self.assertIn("Turn 3 — Native Alpha RGBA Cutout", md)

    def test_bounding_box_validation_rejects_bad_geometry(self) -> None:
        with self.assertRaises(ValueError):
            BoundingBox(x1=0.6, y1=0.1, x2=0.4, y2=0.8).validate()
        with self.assertRaises(ValueError):
            BoundingBox(x1=-0.1, y1=0.1, x2=0.5, y2=0.5).validate()
        with self.assertRaises(ValueError):
            BoundingBox(x1=0.1, y1=0.2, x2=0.9, y2=1.2).validate()

    def test_gemini_runner_dry_run_and_missing_key_guard(self) -> None:
        scene_path = ROOT / "presets" / "sample_scene.json"
        with tempfile.TemporaryDirectory() as tmp:
            out_dir = Path(tmp) / "run_out"
            result = run_gemini_pipeline(scene_path=scene_path, out_dir=out_dir, dry_run=True)
            self.assertEqual(result["status"], "dry_run_ok")
            self.assertEqual(result["total_turns"], 6)
            self.assertTrue((out_dir / "compiled_plan.json").exists())

            # Without --dry-run and without GEMINI_API_KEY, must refuse cleanly
            with mock.patch.dict(os.environ, {}, clear=True):
                with self.assertRaises(EnvironmentError):
                    run_gemini_pipeline(scene_path=scene_path, out_dir=out_dir, dry_run=False)

    def test_all_presets_valid_and_web_studio_js_syntax(self) -> None:
        self.assertGreaterEqual(len(EDITORIAL_PRESETS), 4)
        html = (ROOT / "web" / "index.html").read_text(encoding="utf-8")
        match = re.search(r"<script>([\s\S]*?)</script>", html)
        self.assertIsNotNone(match)
        with tempfile.NamedTemporaryFile("w", suffix=".js", delete=False, encoding="utf-8") as tf:
            tf.write(match.group(1))
            js_path = tf.name
        try:
            proc = subprocess.run(["node", "--check", js_path], capture_output=True, text=True)
            self.assertEqual(proc.returncode, 0, f"Web Studio JS error: {proc.stderr}")
        finally:
            Path(js_path).unlink(missing_ok=True)


if __name__ == "__main__":
    unittest.main()
