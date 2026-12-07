# STICKMAN EXPLAINER (v2.0) — Portable Multi-Pose AI Skill

Turn **any topic** into a high-retention animated stickman explainer video (16:9 YouTube, 9:16 Shorts/Reels/TikTok, or 1:1 Square) using **100% free tools** — **11 built-in characters with 66 aligned transparent poses** (or your own uploaded character), speech-reactive squash-and-stretch motion, seamless pose switching, kinetic typography, animated charts, hand-drawn SVG doodles, synced karaoke captions, procedural SFX, ducked music, and free neural voiceover.

## What's Inside
- `SKILL.md` — Main AI agent runbook (Phase 0 Free-Tools Wizard → Phase 1 Interactive Intake & Character Selection → Phase 2 Multi-Pose Setup, Script & Free Voiceover → Phase 3 Motion Engine & Render → Phase 4 QC & MP4 Delivery)
- `resources/characters/`
  - `roster_sheet.png` — Visual 12-slot character picker menu (`#1`–`#11` built-in multi-pose characters + `#12` Upload Your Own)
  - `BigWiz_Explainer_Pose_Guide.pdf` — Official 3-page visual guide showing all **66 aligned 768×768 transparent poses**
  - `Pose_Directions.txt` — Battle-tested 3×2 pose sprite-sheet prompt recipe for custom characters
  - `roster.json` — Full v2.0 character & pose metadata (framing, themes, pose keys)
  - `poses/` — All **66 transparent 768×768 PNG poses** (6 per character: `welcome`, `point-left`, `present-right`, `think`, `compare`, + custom signature pose)
  - `originals/` & `cutouts/` — Original reference figures + bonus `#1` `neutral` & `unimpressed` cutouts
- `resources/engine/` — Zero-dependency deterministic motion engine (`stickman.css` + `stickman.js`) with named pose switching, waist-up framing support, speech-reactive talk-bounce, and 6 curated themes (`whiteboard`, `paper-sketch`, `chalkboard`, `dark-neon`, `corporate-cyan`, `pop-comic`)
- `scripts/`
  - `check_free_tools.py` — Audits local free tools before starting
  - `copy_character_poses.py` — Copies any built-in character's full pose pack into a project in 1 command
  - `prepare_character.py` — Free automatic background remover for custom user uploads
  - `generate_voiceover.py` — Free Microsoft Neural Edge-TTS (with word timestamps & speech envelope), offline SAPI/say/Piper fallback, and `--audio` sync for bring-your-own free web voiceovers
  - `sfx_and_music.py` — Procedural 100% free SFX & 4 royalty-free background music beds
  - `render_scene.py` — Deterministic Playwright + FFmpeg 1080p/4K MP4 renderer
  - `stitch_beats.py` — Multi-chapter MP4 stitcher
  - `build_roster_sheet.py` — Regenerates `roster_sheet.png`
- `references/` — 66-pose character roster catalog, 100% free tools guide, and motion cookbook
- `examples/demo_compound_interest.html` — Ready-to-render multi-pose sample scene (`welcome` → `point-left` → `think` → `compare` → `chart-demo`)

## Installing in Any AI Coding/Agent Tool
Copy the `stickman-explainer/` folder into your AI tool's skills directory:
- **Antigravity (Global)**: `~/.gemini/config/skills/stickman-explainer/`
- **Antigravity (Workspace)**: `<project>/.agents/skills/stickman-explainer/`
- **Claude Code / Cursor / Codex / Gemini CLI**: Place inside your agent's skills directory and point your agent to `SKILL.md`.

## One-Time Free Local Dependencies
```bash
python -m pip install playwright pillow numpy scipy edge-tts
```
Requires FFmpeg (`winget install Gyan.FFmpeg` / `brew install ffmpeg` / `sudo apt install ffmpeg`). Uses system Chrome or Edge automatically if installed (or run `python -m playwright install chromium`).
