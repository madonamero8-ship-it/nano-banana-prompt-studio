# AGENTS.md — AI Agent Operating Instructions

## Project Identity
- **Repository:** `madonamero8-ship-it/nano-banana-prompt-studio`
- **Author:** Eng. Ibrahim Elghazaly (م. إبراهيم الغزالي) — AI Solutions Lead @ ELARABY Group | Founder @ Learn AI Academy
- **Website:** https://tantajobs.com
- **Projects Portfolio:** https://tantajobs.com/projects
- **WhatsApp:** +20 109 803 0332
- **License:** MIT

## Purpose
Structured JSON Scene-Graph Prompt Compiler + Interactive Bounding-Box Web Studio + Gemini GenAI SDK multi-turn runner inspired by Google's Nano Banana 3 (object-level spatial editing, Z-layer decomposition, native Alpha RGBA cutouts, multi-turn character/lighting locks, and Arabic/English editorial presets).

## Security Invariant
- `GEMINI_API_KEY` MUST ONLY be read from environment variables (`os.environ["GEMINI_API_KEY"]`). Never hardcode keys in source files, tests, presets, or logs.

## File Map
- `src/prompt_compiler.py`: `SceneGraph` schema validator, `[ymin, xmin, ymax, xmax]` 0..1000 Gemini spatial encoder, multi-turn prompt compiler, Markdown exporter, and CLI.
- `src/run_gemini_image.py`: Gemini GenAI SDK multi-turn runner with `--dry-run` mode and strict env-only API key guard.
- `presets/sample_scene.json`: Complete bilingual reference scene graph.
- `web/index.html`: Zero-build interactive bounding-box spatial canvas + live compiler studio.
- `tests/test_compiler.py`: Automated unittest suite verifying compilation, bbox validation, dry-run & missing-key guard, and web JS syntax.

## Standard Commands
```bash
# Run automated test suite
python3 -m unittest discover -s tests -v

# Compile sample scene JSON to Markdown or JSON
python3 -m src.prompt_compiler compile presets/sample_scene.json --format markdown
python3 -m src.prompt_compiler compile presets/sample_scene.json --out output/compiled.json

# Inspect Gemini GenAI SDK execution plan offline (zero API calls)
python3 -m src.run_gemini_image presets/sample_scene.json --dry-run --out-dir output/plan

# Execute live against Gemini image model (requires env key)
export GEMINI_API_KEY="your_api_key_here"
python3 -m src.run_gemini_image presets/sample_scene.json --out-dir output/live_run
```
