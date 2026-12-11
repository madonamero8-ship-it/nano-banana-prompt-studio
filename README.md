# Nano Banana Prompt Studio 🍌🎨


> 🎬 **Official Hands-On Video Walkthrough (Dec 11, 2026 — 5:41 HD):** [**تجربة نانو بانانا 3 (Nano Banana 3) عملياً: تعديل إعلانات 8K وفصل العناصر في ثواني بدون فوتوشوب!**](https://youtu.be/lpwB0XW1vsA)  
> 📖 **Full Arabic Step-by-Step Visual Guide:** [`tantajobs.com/learn/nano-banana-3-arabic-guide`](https://tantajobs.com/learn/nano-banana-3-arabic-guide) · 📄 **Learn AI Academy 6 Practical Tracks (PDF):** [`Learn-AI-Academy-Tracks-Guide.pdf`](https://tantajobs.com/Learn-AI-Academy-Tracks-Guide.pdf) · 💬 **1-on-1 Live Coaching (Egypt & GCC):** [`+20 109 803 0332`](https://wa.me/201098030332)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB.svg)](src/prompt_compiler.py)
[![Spatial BBox](https://img.shields.io/badge/Spatial-0..1000%20Bounding%20Boxes-eab308.svg)](src/prompt_compiler.py)
[![Native RGBA](https://img.shields.io/badge/Layers-Native%20Alpha%20RGBA%20Cutout-10b981.svg)](web/index.html)
[![Gemini GenAI SDK](https://img.shields.io/badge/SDK-Google%20GenAI%20Ready-2563eb.svg)](src/run_gemini_image.py)

**Interactive Spatial Prompt Studio & Multi-Turn Scene-Graph Compiler** inspired by **Google Nano Banana 3** — featuring **object-level spatial bounding-box editing (`[ymin, xmin, ymax, xmax]` on 0..1000 coordinates)**, **Z-layer decomposition**, **native Alpha RGBA cutout passes**, **multi-turn character & lighting consistency locks**, **Arabic RTL / English LTR editorial safe-zone presets**, a **zero-build Interactive Web Studio**, and a **Gemini GenAI SDK runner**.

> **استوديو أوامر نانو بنانا (Nano Banana Prompt Studio)** — أداة مفتوحة المصدر تضم محرر ويب تفاعلي لرسم مربعات التعديل المكاني (Bounding Boxes) ومُجمّع Python يحوّل مشاهد JSON المهيكلة إلى سلسلة أوامر متعددة الأدوار (Multi-Turn Prompts) متوافقة مع **Gemini GenAI SDK**، مع قفل ثبات الشخصية والإضاءة، تفريغ شفاف RGBA أصلي، وقوالب تصميم تحريرية للعربية والإنجليزية.

---

## 🔥 Live December 2026 Hands-On Proof: Google Nano Banana 3 in Google Flow (Arabic 2K Ads, Live Color Picker, Native Transparent PNG & 8K Upscale!)

> 📖 **Full Arabic Step-by-Step Illustrated Guide:** [https://tantajobs.com/learn/nano-banana-3-arabic-guide](https://tantajobs.com/learn/nano-banana-3-arabic-guide)  
> 🎓 **Free Interactive Media & Excel Lessons (Learn AI Academy):** [https://tantajobs.com/free-lessons](https://tantajobs.com/free-lessons)

Tested live on **December 9, 2026** by **Eng. Ibrahim Elghazaly (Learn AI Academy)** using a single casual Egyptian Arabic prompt (*"اعمل تصميم لتلاجه ك اعلان وعليه كتابه كلام و صور وتفاصيل عشان اجرب نانو بانانا"*):

| Flawless 2K Arabic Ad + Smart Object Select (`Refrigerator`) | Live Object `Color Picker` (Magenta / `#10B981`) — Zero Arabic Text Corruption |
| :---: | :---: |
| ![Smart Select Arabic Ad](docs/live_test_dec2026/01_smart_select_arabic_ad.jpg) | ![Live Color Picker](docs/live_test_dec2026/04_live_color_picker_magenta.jpg) |

| One-Click `Extract [NB3]` & `Remove background [NB3]` | True Alpha Transparent PNG Cutout + `2K / 4K / 8K Upscaled` Download |
| :---: | :---: |
| ![Extract NB3 Menu](docs/live_test_dec2026/03_extract_remove_bg_nb3.jpg) | ![Transparent PNG 8K](docs/live_test_dec2026/08_transparent_png_8k_download.jpg) |

---

## 🏗️ Spatial Compilation Pipeline / معمارية التجميع المكاني

```mermaid
flowchart LR
    SG["Structured Scene Graph JSON\n(presets/sample_scene.json)"] --> VAL["Schema & BBox Validator\n([0..1] -> Gemini 0..1000)"]
    VAL --> T1["Turn 1: Base Master\n(Subject + BG + Lighting & Character Lock)"]
    VAL --> T2["Turn 2.x: Spatial Edits\n(Sorted BG -> Mid -> Subject -> FG)"]
    VAL --> T3["Turn 3: Native Alpha RGBA\n(Edge-Fidelity Transparent Matte)"]
    VAL --> T4["Turn 4: Bilingual Editorial\n(Arabic RTL / English Safe Zone)"]
    T1 & T2 & T3 & T4 --> SDK["Gemini GenAI SDK Multi-Turn Runner\n(src/run_gemini_image.py)"]
```

---

## ✨ Key Capabilities / المميزات الرئيسية

| Module | Capability |
|---|---|
| **`web/index.html`** | Interactive single-file **Spatial Prompt Studio**: click-and-drag directly on the canvas to define editable bounding boxes, preview Alpha RGBA checkerboard & editorial safe zones, configure lighting/character locks, switch Arabic/English UI, and copy/download compiled prompts or Scene JSON. |
| **`src/prompt_compiler.py`** | Validates scene graphs, computes deterministic SHA-256 character consistency fingerprints, orders edits by Z-layer (`background -> midground -> subject -> foreground`), emits Gemini `[ymin, xmin, ymax, xmax]` `0..1000` spatial directives, and compiles ready-to-send multi-turn bundles (`JSON` or `Markdown`). |
| **`src/run_gemini_image.py`** | Official `google-genai` SDK multi-turn runner reading `GEMINI_API_KEY` strictly from environment variables (zero hardcoded secrets), with offline `--dry-run` plan generation for CI & prompt auditing. |
| **`presets/sample_scene.json`** | Reference Cairo Tech Magazine bilingual spatial scene with 3 multi-layer bounding-box edits + RGBA cutout + Arabic RTL editorial safe zone. |

---

## 🚀 Quickstart / التشغيل السريع

```bash
git clone https://github.com/madonamero8-ship-it/nano-banana-prompt-studio.git
cd nano-banana-prompt-studio

# 1. Run automated unit tests (zero external dependencies required!)
python3 -m unittest discover -s tests -v

# 2. Compile the sample scene graph to Markdown or JSON
python3 -m src.prompt_compiler compile presets/sample_scene.json --format markdown
python3 -m src.prompt_compiler compile presets/sample_scene.json --out output/compiled.json

# 3. Preview the exact Gemini GenAI SDK multi-turn payload offline (--dry-run)
python3 -m src.run_gemini_image presets/sample_scene.json --dry-run --out-dir output/plan

# 4. Run live image generation with your own Gemini API key
pip install -r requirements.txt
export GEMINI_API_KEY="your_api_key_here"
python3 -m src.run_gemini_image presets/sample_scene.json --out-dir output/live_run
```

Open [`web/index.html`](web/index.html) directly in any browser to sketch spatial bounding-box edits interactively with zero build step.

---

## 📁 Project Structure

```text
nano-banana-prompt-studio/
├── src/
│   ├── __init__.py
│   ├── prompt_compiler.py   # SceneGraph validator, spatial 0..1000 encoder & multi-turn compiler CLI
│   └── run_gemini_image.py  # Gemini GenAI SDK multi-turn runner (env-only GEMINI_API_KEY + --dry-run)
├── presets/
│   └── sample_scene.json    # Complete bilingual spatial scene graph preset
├── web/
│   └── index.html           # Interactive single-file Spatial Bounding-Box Web Studio
├── tests/
│   └── test_compiler.py     # Automated compiler, geometry, security & JS syntax test suite
├── AGENTS.md                # Machine-readable instructions for AI coding agents
├── pyproject.toml
├── requirements.txt
└── LICENSE
```

---

## 👨‍🏫 Author & Maintainer / المطور والجهة الداعمة

**Eng. Ibrahim Elghazaly (م. إبراهيم الغزالي)**  
**AI Solutions Lead @ ELARABY Group | Founder @ Learn AI Academy**

- 🌐 **Official Website:** [https://tantajobs.com](https://tantajobs.com)
- 🧩 **Projects Portfolio:** [https://tantajobs.com/projects](https://tantajobs.com/projects)
- 💬 **WhatsApp:** [+20 109 803 0332](https://wa.me/201098030332)

Licensed under the [MIT License](LICENSE).
