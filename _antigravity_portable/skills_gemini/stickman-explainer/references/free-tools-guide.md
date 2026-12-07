# STICKMAN EXPLAINER — 100% Free Tools Guide

Always guide the user through the **easiest 100% free path** available in their own AI environment before producing any video. Never assume paid APIs.

---

## 1. Free Local Rendering Engine (Zero Watermarks, Unlimited Renders)
Everything renders locally via Python + headless Chromium (Playwright) + FFmpeg — no Node/npm, no CapCut watermark, no per-minute video credits.

One-time free setup commands:
```bash
# Python packages (free & open-source)
python -m pip install playwright pillow numpy scipy edge-tts
python -m playwright install chromium
```
Install FFmpeg if missing:
- **Windows**: `winget install Gyan.FFmpeg`
- **macOS**: `brew install ffmpeg`
- **Linux (Ubuntu/Debian)**: `sudo apt-get install -y ffmpeg`

Run `python "<skill-dir>/scripts/check_free_tools.py"` anytime to verify readiness.

---

## 2. Free Voiceover Options (Pick What Fits the User Best)

### Option A (Recommended): Built-in Free `edge-tts`
- **Cost**: $0, unlimited, no API key or account required.
- **Quality**: Crisp Microsoft Neural voices + **exact word-level timestamps** (drives both karaoke captions AND speech-reactive stickman bounce!).
- **Recommended built-in presets** (pass to `--voice`):
  - `energetic-male` (`en-US-AndrewNeural`) — great for YouTube explainers & Shorts
  - `friendly-male` (`en-US-BrianNeural`) — warm conversational narrator
  - `storyteller-male` (`en-US-ChristopherNeural`) — deep documentary/storytime
  - `british-professor` (`en-GB-RyanNeural`) — awesome with `#2 Professor Einstein` or `#4 Noir Executive`
  - `energetic-female` (`en-US-AvaNeural`) — punchy modern explainer
  - `friendly-female` (`en-US-AriaNeural`) — clear educational tutor
  - `british-female` (`en-GB-SoniaNeural`) — sharp editorial narrator
  - `dramatic-male` (`en-US-GuyNeural`) — great with `#7 Dark Shadow Pointer`

### Option B: 100% Offline Free TTS (No Internet Required)
- **Windows**: Built-in Windows SAPI (`--engine sapi`) — works out of the box with zero installs.
- **macOS**: Built-in `say` (`--engine say`) — works out of the box.
- **Piper TTS** (`--engine piper --piper-model <model.onnx>`): Ultra-fast, high-quality open-source offline neural voices from [rhasspy/piper](https://github.com/rhasspy/piper).

### Option C: Free Web AI Voiceover Tools (Bring-Your-Own Audio)
If the user wants ultra-expressive studio acting voices for free, guide them to generate an MP3/WAV in one of these free web tools and drop the file into chat:
1. **Google AI Studio (Gemini Speech / TTS)** — Free tier via [aistudio.google.com](https://aistudio.google.com); great expressive control and multi-speaker dialogue!
2. **Microsoft Clipchamp** — Free unlimited Text-to-Speech export inside the browser or Windows app.
3. **ElevenLabs Free Tier** — ~10,000 free characters/month of ultra-realistic voices.
4. **User's Own Voice Recording** — Phone voice memo or free Audacity recording (gives the most authentic YouTube creator feel!).

Then analyze and sync it automatically:
```bash
python "<skill-dir>/scripts/generate_voiceover.py" --audio "<user_vo.mp3>" --script-file "<script.txt>" -o "<project>/audio"
```

---

## 3. Built-in 66-Pose Pack & Generating a 6-Pose Sheet for Custom Uploads (`#12`)
All **11 built-in characters** already ship with **6 aligned transparent 768×768 poses** (`welcome`, `point-left`, `present-right`, `think`, `compare`, and each character's signature pose — see `resources/characters/BigWiz_Explainer_Pose_Guide.pdf`).

If the user uploads their own custom character (`#12`) and wants a matching **6-pose sprite sheet** for free:
1. **Check the user's own AI environment first**: Many AI agents (Antigravity `image-generator`, Gemini, ChatGPT Free, Microsoft Designer / Bing Image Creator, Ideogram Free, Leonardo Free) include free image generation.
2. **Use the bundled battle-tested prompt recipe**: Open `<skill-dir>/resources/characters/Pose_Directions.txt` — it contains the exact `COMMON PROMPT` for generating a **3×2 aligned transparent pose sheet** (Welcome, Point Left, Present Right, Think, Compare, + Custom Signature Pose) from any single reference character!
3. Slice the 3×2 sheet into 6 individual `768×768` transparent PNGs (and run `scripts/prepare_character.py` if the generator produced a solid white/green background instead of true alpha), then pass all 6 into `SE.char(..., { poses: {...} })`!

---

## 4. Free SFX & Royalty-Free Background Music
- **Built-in Procedural Audio (`scripts/sfx_and_music.py`)**: 100% free, zero copyright claims, generated locally with `numpy` + `scipy`.
  - SFX: `pop`, `boing`, `whoosh`, `swoosh`, `chalk`, `pencil`, `ding`, `chime`, `impact`, `tick`, `buzzer`, `sparkle`.
  - Music beds: `curious`, `upbeat`, `dark-focus`, `lofi-paper` (automatically ducked beneath the voiceover!).
- **Optional Free External Music**: If the user wants acoustic/cinematic tracks, point them to **YouTube Audio Library** (100% free & safe for monetization) or **Pixabay Music**, then pass `--music-file "<track.mp3>"` to `render_scene.py`.
