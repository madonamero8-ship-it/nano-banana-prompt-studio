#!/usr/bin/env python3
"""
Nano Banana Prompt Studio — Spatial Scene-Graph Multi-Turn Prompt Compiler
==========================================================================
Author:  Eng. Ibrahim Elghazaly (م. إبراهيم الغزالي)
Role:    AI Solutions Lead @ ELARABY Group | Founder @ Learn AI Academy
Web:     https://tantajobs.com | https://tantajobs.com/projects
Contact: WhatsApp +20 109 803 0332
License: MIT

Inspired by Google's Nano Banana 3 spatial editing paradigm:
- Object-level bounding-box spatial editing (`[y1, x1, y2, x2]` in 0..1000 scale)
- Explicit Z-layer decomposition (`background`, `midground`, `subject`, `foreground`)
- Native Alpha RGBA matte cutout directives
- Multi-turn character identity & lighting consistency locks
- Arabic RTL & English LTR editorial overlay layout presets
"""

from __future__ import annotations

import argparse
import hashlib
import json
from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence, Tuple

VALID_ACTIONS = ("replace", "relight", "recolor", "reposition", "remove", "extract_rgba")
VALID_LAYERS = ("background", "midground", "subject", "foreground")
VALID_ASPECTS = ("16:9", "1:1", "9:16", "4:5", "21:9")

EDITORIAL_PRESETS: Dict[str, Dict[str, Any]] = {
    "cairo_tech_magazine": {
        "name_en": "Cairo Tech Magazine Cover (Bilingual)",
        "name_ar": "غلاف مجلة تقنية عربية (ثنائي اللغة)",
        "safe_zone": [0.05, 0.56, 0.44, 0.95],  # [y1, x1, y2, x2]
        "direction": "rtl",
        "headline_ar": "ثورة التحرير المكاني بالذكاء الاصطناعي",
        "headline_en": "SPATIAL AI STUDIO",
        "subline_ar": "تحكم بالطبقات والإضاءة بدقة البكسل",
        "typography_spec": "Bold geometric Cairo/IBM Plex Arabic masthead aligned right inside clean negative space, high-contrast cyan accent rule.",
    },
    "executive_keynote_card": {
        "name_en": "Executive Keynote 16:9 Hero Slide",
        "name_ar": "شريحة عرض تنفيذي 16:9",
        "safe_zone": [0.10, 0.05, 0.85, 0.42],
        "direction": "ltr",
        "headline_ar": "بنية الذكاء الاصطناعي للمؤسسات",
        "headline_en": "ENTERPRISE AI ARCHITECTURE",
        "subline_ar": "من الفكرة إلى الإنتاج في دقائق",
        "typography_spec": "Left-aligned ultra-clean Swiss grid negative space with dark matte vignette for crisp slide typography.",
    },
    "ecommerce_rgba_packshot": {
        "name_en": "Native RGBA E-Commerce Packshot Cutout",
        "name_ar": "صورة منتج مفرغة RGBA للتجارة الإلكترونية",
        "safe_zone": [0.04, 0.04, 0.22, 0.96],
        "direction": "rtl",
        "headline_ar": "إصدار 2026 الحصري",
        "headline_en": "2026 EDITION",
        "subline_ar": "جاهز للتركيب المباشر على أي خلفية",
        "typography_spec": "Zero text burned onto product; pure centered hero object on transparent alpha channel with contact shadow isolated.",
    },
    "cinematic_arabic_poster": {
        "name_en": "Cinematic Arabic Documentary Poster",
        "name_ar": "ملصق وثائقي سينمائي عربي",
        "safe_zone": [0.72, 0.08, 0.95, 0.92],
        "direction": "rtl",
        "headline_ar": "مستقبل الصناعة الذكية",
        "headline_en": "FUTURE OF SMART INDUSTRY",
        "subline_ar": "إنتاج أكاديمية تعلم الذكاء الاصطناعي",
        "typography_spec": "Bottom-third cinematic title lockup with subtle atmospheric mist behind gold-white bilingual billing block.",
    },
}


@dataclass
class BoundingBox:
    """Normalized [0.0..1.0] spatial region (x1, y1 = top-left; x2, y2 = bottom-right)."""

    x1: float
    y1: float
    x2: float
    y2: float

    def validate(self) -> None:
        coords = (self.x1, self.y1, self.x2, self.y2)
        if any(not (0.0 <= c <= 1.0) for c in coords):
            raise ValueError(f"BoundingBox values must be within [0.0, 1.0], got {coords}")
        if self.x1 >= self.x2 or self.y1 >= self.y2:
            raise ValueError(f"BoundingBox requires x1 < x2 and y1 < y2, got {coords}")

    def to_gemini_1000(self) -> List[int]:
        """Convert to Gemini/Nano Banana spatial format `[ymin, xmin, ymax, xmax]` on 0..1000 grid."""
        self.validate()
        return [
            int(round(self.y1 * 1000)),
            int(round(self.x1 * 1000)),
            int(round(self.y2 * 1000)),
            int(round(self.x2 * 1000)),
        ]


@dataclass
class EditableObject:
    """Object-level editable node in the spatial scene graph."""

    object_id: str
    label: str
    layer: str  # background | midground | subject | foreground
    action: str  # replace | relight | recolor | reposition | remove | extract_rgba
    instruction: str
    bbox: BoundingBox
    preserve_neighbors: bool = True
    alpha_extract: bool = False

    def validate(self) -> None:
        if not self.object_id.strip():
            raise ValueError("object_id must be non-empty")
        if self.layer not in VALID_LAYERS:
            raise ValueError(f"Invalid layer '{self.layer}'; expected one of {VALID_LAYERS}")
        if self.action not in VALID_ACTIONS:
            raise ValueError(f"Invalid action '{self.action}'; expected one of {VALID_ACTIONS}")
        self.bbox.validate()


@dataclass
class LightingLock:
    """Locks global illumination across multi-turn edits to prevent drift."""

    key_direction: str = "top-left 45-degree softbox"
    color_temp_kelvin: int = 5600
    rim_light: str = "subtle cool cyan edge separation"
    shadow_softness: str = "medium diffused studio shadow"
    locked: bool = True


@dataclass
class CharacterLock:
    """Preserves facial structure, wardrobe, and identity across sequential turns."""

    enabled: bool = True
    identity_description: str = "Middle Eastern AI engineer, crisp navy smart-casual blazer, confident warm expression"
    wardrobe_lock: str = "Keep identical navy blazer, white collar, and wristwatch across every turn"
    seed_salt: str = "learn-ai-academy-2026"


@dataclass
class EditorialOverlay:
    """Bilingual Arabic/English typography & negative-space composition directive."""

    enabled: bool = True
    preset: str = "cairo_tech_magazine"
    headline_ar: str = ""
    headline_en: str = ""
    subline_ar: str = ""
    render_text_in_model: bool = False  # False = reserve crisp negative space for vector post-overlay


@dataclass
class SceneGraph:
    """Complete structured spatial scene graph compiled into Nano Banana 3 prompts."""

    project_title: str
    aspect_ratio: str = "16:9"
    camera_lens: str = "35mm prime f/2.0, natural shallow depth of field, ultra-sharp micro-contrast"
    background: str = "Modern glass AI research studio overlooking Cairo twilight skyline with warm bokeh"
    subject: str = "Eng. Ibrahim presenting a holographic 3D neural architecture diagram over a sleek dark desk"
    lighting: LightingLock = field(default_factory=LightingLock)
    character_lock: CharacterLock = field(default_factory=CharacterLock)
    alpha_cutout_mode: bool = False
    editorial: EditorialOverlay = field(default_factory=EditorialOverlay)
    editable_objects: List[EditableObject] = field(default_factory=list)
    negative_constraints: List[str] = field(
        default_factory=lambda: [
            "no watermarks",
            "no distorted hands or extra fingers",
            "no unintended lighting shifts outside edited bbox",
            "no muddy alpha fringe halos",
        ]
    )

    def validate(self) -> None:
        if not self.project_title.strip():
            raise ValueError("project_title must be non-empty")
        if self.aspect_ratio not in VALID_ASPECTS:
            raise ValueError(f"Unsupported aspect_ratio '{self.aspect_ratio}'; expected {VALID_ASPECTS}")
        if self.editorial.enabled and self.editorial.preset not in EDITORIAL_PRESETS:
            raise ValueError(
                f"Unknown editorial preset '{self.editorial.preset}'; expected {list(EDITORIAL_PRESETS)}"
            )
        seen_ids = set()
        for obj in self.editable_objects:
            obj.validate()
            if obj.object_id in seen_ids:
                raise ValueError(f"Duplicate object_id '{obj.object_id}' in scene graph")
            seen_ids.add(obj.object_id)

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "SceneGraph":
        lighting = LightingLock(**data.get("lighting", {}))
        char_lock = CharacterLock(**data.get("character_lock", {}))
        editorial = EditorialOverlay(**data.get("editorial", {}))
        objects = [
            EditableObject(
                object_id=o["object_id"],
                label=o["label"],
                layer=o["layer"],
                action=o["action"],
                instruction=o["instruction"],
                bbox=BoundingBox(**o["bbox"]),
                preserve_neighbors=o.get("preserve_neighbors", True),
                alpha_extract=o.get("alpha_extract", False),
            )
            for o in data.get("editable_objects", [])
        ]
        scene = cls(
            project_title=data["project_title"],
            aspect_ratio=data.get("aspect_ratio", "16:9"),
            camera_lens=data.get("camera_lens", cls.camera_lens),
            background=data["background"],
            subject=data["subject"],
            lighting=lighting,
            character_lock=char_lock,
            alpha_cutout_mode=bool(data.get("alpha_cutout_mode", False)),
            editorial=editorial,
            editable_objects=objects,
            negative_constraints=data.get("negative_constraints", []),
        )
        scene.validate()
        return scene


class NanoBananaPromptCompiler:
    """Compiles a validated SceneGraph into Nano Banana 3 multi-turn prompts & Gemini payloads."""

    @staticmethod
    def compute_fingerprint(scene: SceneGraph) -> str:
        canonical = json.dumps(
            {
                "subject": scene.subject,
                "character": asdict(scene.character_lock),
                "lighting": asdict(scene.lighting),
            },
            sort_keys=True,
            ensure_ascii=False,
        )
        return hashlib.sha256(canonical.encode("utf-8")).hexdigest()[:12].upper()

    def compile(self, scene: SceneGraph) -> Dict[str, Any]:
        scene.validate()
        fingerprint = self.compute_fingerprint(scene)

        # Turn 1: Base Master Scene with Character & Lighting Locks
        lighting_clause = (
            f"LIGHTING LOCK [ACTIVE]: Key light from {scene.lighting.key_direction} at "
            f"{scene.lighting.color_temp_kelvin}K, rim light ({scene.lighting.rim_light}), "
            f"{scene.lighting.shadow_softness}. Maintain photometric consistency across all turns."
            if scene.lighting.locked
            else f"Natural adaptive illumination ({scene.lighting.color_temp_kelvin}K)."
        )
        char_clause = (
            f"CHARACTER CONSISTENCY LOCK [ID:{fingerprint}]: {scene.character_lock.identity_description}. "
            f"{scene.character_lock.wardrobe_lock}."
            if scene.character_lock.enabled
            else ""
        )
        neg_clause = (
            "STRICT CONSTRAINTS: " + "; ".join(scene.negative_constraints) + "."
            if scene.negative_constraints
            else ""
        )
        turn_1 = " ".join(
            part
            for part in (
                f"[TURN 1 — BASE MASTER COMPOSITION | AR {scene.aspect_ratio}]",
                f"SUBJECT: {scene.subject}.",
                f"BACKGROUND LAYER: {scene.background}.",
                f"OPTICS: {scene.camera_lens}.",
                lighting_clause,
                char_clause,
                neg_clause,
            )
            if part
        )

        # Turn 2: Object-Level Spatial Bounding-Box Edits (sorted back-to-front by Z-layer)
        layer_order = {name: idx for idx, name in enumerate(VALID_LAYERS)}
        ordered_objects = sorted(scene.editable_objects, key=lambda o: layer_order[o.layer])
        spatial_edits: List[Dict[str, Any]] = []
        for idx, obj in enumerate(ordered_objects, start=1):
            bbox_1000 = obj.bbox.to_gemini_1000()
            neighbor_rule = (
                "Keep all pixels outside this exact bounding box strictly unchanged."
                if obj.preserve_neighbors
                else "Blend naturally across region boundary."
            )
            prompt_text = (
                f"[TURN 2.{idx} — SPATIAL EDIT | OBJECT:{obj.object_id} | LAYER:{obj.layer.upper()} | "
                f"ACTION:{obj.action.upper()} | BBOX_1000:{bbox_1000}] "
                f"Target '{obj.label}' inside normalized coordinates [ymin={bbox_1000[0]}, xmin={bbox_1000[1]}, "
                f"ymax={bbox_1000[2]}, xmax={bbox_1000[3]}]. Directive: {obj.instruction}. "
                f"{neighbor_rule} Preserve Character Lock [ID:{fingerprint}] and global {scene.lighting.color_temp_kelvin}K lighting."
            )
            spatial_edits.append(
                {
                    "step": idx,
                    "object_id": obj.object_id,
                    "label": obj.label,
                    "layer": obj.layer,
                    "action": obj.action,
                    "bbox_1000": bbox_1000,
                    "alpha_extract": obj.alpha_extract,
                    "prompt": prompt_text,
                }
            )

        # Turn 3: Native Alpha RGBA Cutout Directive
        alpha_targets = [o.label for o in ordered_objects if o.alpha_extract or o.action == "extract_rgba"]
        if scene.alpha_cutout_mode or alpha_targets:
            target_desc = ", ".join(alpha_targets) if alpha_targets else scene.subject
            turn_3_alpha = (
                f"[TURN 3 — NATIVE ALPHA RGBA CUTOUT | ID:{fingerprint}] "
                f"Isolate ({target_desc}) onto a clean 100% transparent RGBA alpha matte (alpha=0 background). "
                "Preserve sub-pixel edge fidelity for hair strands, translucent glass, and anti-aliased rims; "
                "zero background color spill or white fringe halos; emit separate clean contact shadow pass."
            )
        else:
            turn_3_alpha = None

        # Turn 4: Bilingual Arabic/English Editorial Overlay Safe-Zone Directive
        turn_4_editorial = None
        editorial_meta = None
        if scene.editorial.enabled:
            preset_cfg = EDITORIAL_PRESETS[scene.editorial.preset]
            h_ar = scene.editorial.headline_ar or preset_cfg["headline_ar"]
            h_en = scene.editorial.headline_en or preset_cfg["headline_en"]
            sub_ar = scene.editorial.subline_ar or preset_cfg["subline_ar"]
            sz = [int(round(v * 1000)) for v in preset_cfg["safe_zone"]]
            if scene.editorial.render_text_in_model:
                text_mode = (
                    f"Render crisp editorial typography inside safe zone {sz} ({preset_cfg['direction'].upper()}): "
                    f"Arabic Headline '{h_ar}' | English Tag '{h_en}' | Subline '{sub_ar}'."
                )
            else:
                text_mode = (
                    f"Reserve unobstructed, low-frequency negative space inside safe zone [ymin,xmin,ymax,xmax]={sz} "
                    f"for post-production vector overlay ({preset_cfg['direction'].upper()}): "
                    f"AR='{h_ar}' | EN='{h_en}'. Do NOT bake blurry raster text into the image."
                )
            turn_4_editorial = (
                f"[TURN 4 — EDITORIAL LAYOUT | PRESET:{scene.editorial.preset}] "
                f"{text_mode} Visual style: {preset_cfg['typography_spec']}"
            )
            editorial_meta = {
                "preset": scene.editorial.preset,
                "direction": preset_cfg["direction"],
                "safe_zone_1000": sz,
                "headline_ar": h_ar,
                "headline_en": h_en,
                "subline_ar": sub_ar,
                "render_text_in_model": scene.editorial.render_text_in_model,
            }

        # Assemble Gemini GenAI SDK ready multi-turn message sequence
        multi_turn_messages: List[Dict[str, Any]] = [{"role": "user", "turn": 1, "text": turn_1}]
        for edit in spatial_edits:
            multi_turn_messages.append(
                {
                    "role": "user",
                    "turn": len(multi_turn_messages) + 1,
                    "object_id": edit["object_id"],
                    "bbox_1000": edit["bbox_1000"],
                    "text": edit["prompt"],
                }
            )
        if turn_3_alpha:
            multi_turn_messages.append(
                {"role": "user", "turn": len(multi_turn_messages) + 1, "mode": "rgba_cutout", "text": turn_3_alpha}
            )
        if turn_4_editorial:
            multi_turn_messages.append(
                {"role": "user", "turn": len(multi_turn_messages) + 1, "mode": "editorial", "text": turn_4_editorial}
            )

        layer_manifest = [
            {
                "z_index": 0,
                "layer": "background",
                "description": scene.background,
                "rgba_cutout": False,
            },
            {
                "z_index": 10,
                "layer": "subject",
                "description": scene.subject,
                "character_lock_id": fingerprint if scene.character_lock.enabled else None,
                "rgba_cutout": scene.alpha_cutout_mode,
            },
        ]
        for idx, edit in enumerate(spatial_edits, start=1):
            layer_manifest.append(
                {
                    "z_index": (layer_order[edit["layer"]] + 1) * 10 + idx,
                    "layer": edit["layer"],
                    "object_id": edit["object_id"],
                    "label": edit["label"],
                    "action": edit["action"],
                    "bbox_1000": edit["bbox_1000"],
                    "rgba_cutout": edit["alpha_extract"] or edit["action"] == "extract_rgba",
                }
            )

        return {
            "compiler": "nano-banana-prompt-studio/1.0.0",
            "author": "Eng. Ibrahim Elghazaly (م. إبراهيم الغزالي) — https://tantajobs.com",
            "project_title": scene.project_title,
            "aspect_ratio": scene.aspect_ratio,
            "scene_fingerprint": fingerprint,
            "alpha_cutout_mode": scene.alpha_cutout_mode,
            "turn_1_base_prompt": turn_1,
            "turn_2_spatial_edits": spatial_edits,
            "turn_3_alpha_cutout_prompt": turn_3_alpha,
            "turn_4_editorial_overlay_prompt": turn_4_editorial,
            "editorial_metadata": editorial_meta,
            "layer_manifest": sorted(layer_manifest, key=lambda l: l["z_index"]),
            "multi_turn_messages": multi_turn_messages,
        }


def render_markdown_report(bundle: Dict[str, Any]) -> str:
    """Format a compiled prompt bundle as readable Markdown."""
    lines = [
        f"# Nano Banana Compiled Prompt Bundle — {bundle['project_title']}",
        f"- **Scene Fingerprint:** `{bundle['scene_fingerprint']}`",
        f"- **Aspect Ratio:** `{bundle['aspect_ratio']}`",
        f"- **Total Multi-Turn Prompts:** `{len(bundle['multi_turn_messages'])}`",
        "",
        "## Turn 1 — Base Master Composition",
        f"> {bundle['turn_1_base_prompt']}",
        "",
    ]
    if bundle["turn_2_spatial_edits"]:
        lines.append("## Turn 2 — Object-Level Spatial Edits")
        for edit in bundle["turn_2_spatial_edits"]:
            lines.append(f"### `{edit['object_id']}` ({edit['layer']} / {edit['action']}) — `bbox_1000={edit['bbox_1000']}`")
            lines.append(f"> {edit['prompt']}")
            lines.append("")
    if bundle["turn_3_alpha_cutout_prompt"]:
        lines.append("## Turn 3 — Native Alpha RGBA Cutout")
        lines.append(f"> {bundle['turn_3_alpha_cutout_prompt']}")
        lines.append("")
    if bundle["turn_4_editorial_overlay_prompt"]:
        lines.append("## Turn 4 — Bilingual Editorial Layout")
        lines.append(f"> {bundle['turn_4_editorial_overlay_prompt']}")
    return "\n".join(lines) + "\n"


def main(argv: Optional[Sequence[str]] = None) -> int:
    parser = argparse.ArgumentParser(description="Nano Banana 3 Spatial Prompt Compiler CLI")
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_comp = sub.add_parser("compile", help="Compile a JSON scene graph into multi-turn prompts")
    p_comp.add_argument("scene_json", type=Path, help="Path to scene graph JSON file")
    p_comp.add_argument("--out", type=Path, default=None, help="Optional output file path")
    p_comp.add_argument("--format", choices=("json", "markdown"), default="json")

    sub.add_parser("presets", help="List available bilingual Arabic/English editorial presets")

    args = parser.parse_args(argv)
    if args.cmd == "presets":
        print(json.dumps(EDITORIAL_PRESETS, indent=2, ensure_ascii=False))
        return 0

    raw = json.loads(args.scene_json.read_text(encoding="utf-8"))
    scene = SceneGraph.from_dict(raw)
    bundle = NanoBananaPromptCompiler().compile(scene)
    output_text = (
        render_markdown_report(bundle)
        if args.format == "markdown"
        else json.dumps(bundle, indent=2, ensure_ascii=False)
    )
    if args.out:
        args.out.parent.mkdir(parents=True, exist_ok=True)
        args.out.write_text(output_text, encoding="utf-8")
    else:
        print(output_text)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
