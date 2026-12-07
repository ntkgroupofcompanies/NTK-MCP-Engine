# BigWiz Cartoon Stories — 2.5D Storytelling Video Skill

Created by **BigWiz Media** (`BigWiz Media` / `NYARKOWIZ` / `BIGWIZ TV`).

Turn **any story or topic** (History, African & World Untold Legends, Bizarre True Stories, Money & Business Backfires, Science & Inventions, or custom scripts) into a high-retention **2.5D layered cutout + 4×-supersampled hand-drawn cartoon-face** MP4 video in **9:16 Vertical Shorts** (`1080×1920`) or **16:9 YouTube** (`1920×1080` / `4K`), from **30 seconds to 10+ minutes**.

---

## Key Features
- **Reusable JSON Storyboard Engine (`scripts/render_story.py`):** Edit any beat, mood, caption highlight, map pin, or aspect ratio (`9:16` ↔ `16:9`) and re-render in seconds—no rewriting Python.
- **Zero OpenCV / Pydub Needed:** Runs natively on Windows, macOS, and Linux using only `Pillow`, `NumPy`, `SciPy`, and `FFmpeg`.
- **4×-Supersampled Transparent Cartoon Faces (`scripts/cartoon_faces.py`):** 14 moods, floating hand-drawn ink eyebrows, zero skin boxes/patches, strict dialogue-only lip-sync (never during narration, never on animals), plus 8 animated comic FX & speech bubbles.
- **Hybrid Green & Magenta Keying + 3× Face Calibration:** Automatically keys `#00FF00` green screens, `#FF00FF` magenta screens (for green costumes/foliage), and solid backdrops (`scripts/prepare_cutout.py`), with a 3× coordinate grid & 6-mood preview sheet (`scripts/calibrate_face.py`).
- **All-in-One Voiceover & Sync (`scripts/audio_pipeline.py`):** Free Microsoft Neural Edge-TTS (exact word timestamps), Gemini 3.8 Flash TTS, offline fallback, or Bring-Your-Own MP3/WAV with automatic local `faster-whisper` word alignment & `.srt` export.
- **Studio Audio Mastering (`scripts/audio_fx.py`):** 28+ procedural storytelling SFX, 6 narrative music beds, and automatic FFmpeg sidechain voice ducking normalized to **-14 LUFS**.
- **Built-In Viral Inserts & Captions:** Animated tactical parchment maps (marching dashed routes, bouncing 3D pins, slamming stamps), vintage newspapers, animated count-up stat cards, lower thirds, and 4 caption presets (`bigwiz_pop`, `classic_word`, `karaoke_pill`, `subtle_doc`).

---

## Quick Setup (1 Minute)

### 1. Install the Skill
Unzip `bigwiz-cartoon-stories` into your AI agent's skills folder:
- **Antigravity (Global):** `~/.gemini/config/skills/bigwiz-cartoon-stories/`
- **Workspace / Project-Specific:** `<your-project>/.agents/skills/bigwiz-cartoon-stories/`
- **Claude Code / Cursor / Compatible Agents:** Drop the `bigwiz-cartoon-stories/` folder into your agent's skills directory.

### 2. Install Free Local Dependencies (Python 3.10+ & FFmpeg)
```bash
# Core render & free voiceover packages
pip install pillow numpy scipy edge-tts

# Optional: true local word timestamps for uploaded MP3/WAV voiceovers
pip install faster-whisper

# Optional: Gemini 3.8 TTS support (requires GEMINI_API_KEY)
pip install google-genai
```
Install **FFmpeg** if not already installed:
- **Windows:** `winget install Gyan.FFmpeg`
- **macOS:** `brew install ffmpeg`
- **Linux:** `sudo apt-get install -y ffmpeg`

Verify everything is ready:
```bash
python bigwiz-cartoon-stories/scripts/check_env.py
```

---

## How to Use It
Just open your AI coding agent and type:
- *"Make a cartoon story video"* (interactive 10-story pitch menu across all niches)
- *"Make a 60-second 9:16 cartoon story short about Mansa Musa's Gold Crash"*
- *"Make a 2-minute 16:9 YouTube cartoon story about how Pepsi ended up with a naval fleet"*

---

Built for creators by **BigWiz Media**.
