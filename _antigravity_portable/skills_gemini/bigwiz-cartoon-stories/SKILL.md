---
name: bigwiz-cartoon-stories
description: >-
  End-to-end 2.5D cartoon-face storytelling video director and reusable JSON-storyboard
  render engine for BigWiz Media (9:16 Shorts/Reels/TikTok for NYARKOWIZ and 16:9 YouTube
  for BigWiz Media / BIGWIZ TV, 30s to 10+ min). Covers multi-niche storytelling (History,
  Weird True Stories, Biographies, Money/Business, Science, African & World Untold Stories,
  and custom topics) with era-pure separated plates, hybrid green/magenta cutout keying,
  4x-supersampled transparent hand-drawn cartoon faces (14 moods, floating brows, comic FX,
  strict dialogue-only lip-sync, zero skin patches), 3-plane parallax, animated tactical maps,
  vintage newspapers, count-up stat cards, all-in-one voiceover (Free Edge-TTS, Gemini 3.8 TTS,
  or uploaded MP3/WAV with faster-whisper word sync), procedural SFX + ducked music normalized
  to -14 LUFS, multi-style viral captions, and instant JSON re-rendering. Use whenever the user
  asks to make a cartoon-face history short, 2.5D cutout storytelling video, viral animated
  story short, or BigWiz cartoon story video.
---

# BigWiz Cartoon Stories — 2.5D Storytelling Director & Render Engine

> **NTK Local Integration & Default Narration Override:**
> - **Pre-configured Python environment:** Always run helper scripts with `C:\Users\NTK\.gemini\config\skills\bigwiz-cartoon-stories\.venv\Scripts\python.exe` (includes `pillow`, `numpy`, and `scipy` alongside system `ffmpeg`/`ffprobe` and Windows fonts; uses built-in script-guided speech-burst alignment, or install optional `faster-whisper` into this venv for neural word alignment).
> - **Default voiceover workflow (Audio-First / Bring-Your-Own Narration):** NTK does **not** use Edge-TTS or local system TTS by default. Expect NTK to provide a pre-generated narration file (e.g., from Kaggle/Colab GPU TTS or another chosen voice) or ask to generate narration on Kaggle/Colab first, then align it via:
>   `audio_pipeline.py --audio "<narration_file>" --script-file "<project>/audio/script.txt" --align auto --fps 24 -o "<project>/audio"`
>   Only use Edge-TTS, Gemini TTS, or Windows SAPI if NTK explicitly requests them. Always default to **clean (no BigWiz/NYARKOWIZ watermark)** unless NTK asks for NTK Hub branding.

Create high-retention **2.5D layered cutout + 4x-supersampled hand-drawn cartoon-face** storytelling videos on **any topic** for **9:16 Vertical Shorts** (`1080×1920`, NYARKOWIZ / TikTok / Reels) and **16:9 YouTube** (`1920×1080` or `4K`, BigWiz Media / BIGWIZ TV) from **30 seconds up to 10+ minutes**.

Every video is compiled from a single human-editable **`storyboard.json`**, so changing a beat's expression, swapping a pose, editing a caption highlight, adjusting a map pin, or re-rendering from `9:16` to `16:9` takes seconds—zero code rewrites.

## Non-Negotiable Quality Standards

1. **Zero Skin Patches:** Cartoon eyes, floating ink eyebrows, and mouths are 4x-supersampled transparent RGBA overlays (`scripts/cartoon_faces.py`). Never draw flat skin rectangles above eyes or oval sticker patches around mouths.
2. **Strict Dialogue-Only Lip-Sync:** Characters ONLY animate talking mouths during their own tagged dialogue lines (`dialogue_spans`), NEVER during narrator lines, and animals (`is_animal: true`) NEVER talk or wear talking mouths.
3. **Era-Pure Visuals & 3x Face Calibration:** Every background plate strictly matches the story's year/region (`NO modern buildings, NO power lines, NO people, NO text`). Always calibrate every character cutout with `scripts/calibrate_face.py` before full render.
4. **Captions Always Last & Clean Delivery:** Compositing order is `Plates → 2.5D Cutouts + Contact Shadows + Comic FX → Animated Inserts → Blurred Foreground Occlusion → Transition Blurs → Grade/Vignette/Grain → Viral Captions LAST`. Videos ship **100% clean (no watermark)** unless the user explicitly enables a BigWiz Media / NYARKOWIZ / BIGWIZ TV intro badge or closing CTA card.
5. **Playable Verified MP4 Deliverable:** Always deliver an H.264 (`yuv420p`, CRF 19) + AAC 192 kbps `-14 LUFS` MP4, `.srt` captions, a visually inspected 3×3 QA contact sheet, and the editable `storyboard.json`.

---

## Stage 0: Fast Environment Check (Silent First Step)

Run once at the start of a project to confirm local tools (`ffmpeg`, `Pillow`, `NumPy`, `SciPy`, `edge-tts`, `faster-whisper`, `google-genai`, system fonts):

```bash
python "<skill-dir>/scripts/check_env.py"
```

If any core dependency (`ffmpeg`, `pillow`, `numpy`, `scipy`) is missing, report it clearly with the exact 1-line install command before continuing.

---

## Stage 1: Niche & Story Intake (Interactive Pitch)

When the user starts a new video without already supplying a finished script/topic:

1. Read [references/story-niches-and-pitches.md](./references/story-niches-and-pitches.md) for curated pitch banks across:
   - **Historical Comedy & Royal Blunders**
   - **African & World Untold Legends**
   - **Bizarre True Stories & Wild Heists**
   - **Money, Business & Tech Backfires**
   - **Science & Accidental Inventions**
2. Pitch **10 fresh, punchy story titles** (a curated mix across niches, or focused on the niche the user named), each with a 1-line comedic/curiosity hook, and remind them:
   > **Or send your own custom story/topic — any niche, any era!**
3. In the same intake round (using `ask_question` when available), lock in:
   - **Format & Channel Preset:** `9:16 Shorts (clean / NYARKOWIZ)` or `16:9 YouTube (clean / BigWiz Media / BIGWIZ TV)`
   - **Target Duration:** `30s`, `45s`, `60s`, `90s`, `2–3 min`, `5–10 min` (or custom)
   - **Voiceover Choice:** `Free Edge-TTS` (pick vibe) / `Gemini 3.8 TTS` (expressive) / `Upload my own MP3/WAV` (auto word-synced via `faster-whisper`)
   - **Caption Style & Branding:** `bigwiz_pop` (yellow/red emphasis) / `classic_word` / `karaoke_pill` / `subtle_doc`, and whether to keep clean or add an optional BigWiz/NYARKOWIZ CTA end-card.

**Wait for the user's choices before writing the script or generating assets.**

---

## Stage 2: Fact-Checked Script & All-in-One Voiceover Sync

Create a clean project directory (`<workspace>/<story-slug>/`, or a new `<story-slug>/` folder inside the default scratch/projects directory if no workspace is active):

```text
<story-slug>/
├── audio/           # script.txt, voiceover.wav, voiceover.json, captions.srt
├── assets/
│   ├── raw/         # raw generated or uploaded images
│   ├── plates/      # era-pure 9:16 or 16:9 background plates & parchment map
│   ├── cutouts/     # keyed transparent PNG characters, props & fg occlusion
│   └── qc/          # 3x face coordinate grids & 6-mood calibration sheets
├── storyboard.json  # editable master timeline
└── deliverables/    # final MP4, 3x3 QA contact sheet, thumbnail PNG, SRT
```

1. **Verify Facts First:** Fact-check dates, locations, numbers, and names via web search.
2. **Write the Script (`audio/script.txt`):**
   - Follow the pacing table in [references/story-niches-and-pitches.md](./references/story-niches-and-pitches.md) (~145–155 WPM for Shorts, ~135–145 WPM for 16:9).
   - Tag ONLY actual character spoken lines with `[SPEAKER: char_id] "Line here!"` so `audio_pipeline.py` strips the tag before TTS AND locks exact `dialogue_spans` automatically!
   - Present the clean script to the user for approval (or wait for their uploaded MP3/WAV if they chose BYO Voiceover).
3. **Generate or Sync Voiceover (Exact Word Timestamps + RMS Envelope):**
   - **Free Edge-TTS (recommended zero-cost default):**
     ```bash
     python "<skill-dir>/scripts/audio_pipeline.py" \
       --script-file "<project>/audio/script.txt" \
       --engine edge --voice storyteller-male --fps 24 \
       -o "<project>/audio"
     ```
   - **Expressive Gemini 3.8 TTS (when `GEMINI_API_KEY` is configured):**
     ```bash
     python "<skill-dir>/scripts/audio_pipeline.py" \
       --script-file "<project>/audio/script.txt" \
       --engine gemini --voice Charon --fps 24 \
       -o "<project>/audio"
     ```
   - **User-Uploaded MP3/WAV (auto local `faster-whisper` word alignment):**
     ```bash
     python "<skill-dir>/scripts/audio_pipeline.py" \
       --audio "<uploaded_file.mp3>" \
       --script-file "<project>/audio/script.txt" \
       --align auto --fps 24 \
       -o "<project>/audio"
     ```
   - Inspect `<project>/audio/voiceover.json` to read exact `duration`, `words`, `phrases`, and auto-matched `dialogue_spans`.

---

## Stage 3: Era-Pure Plates, Hybrid Keyed Cutouts & ±1px Face Calibration

Read [references/visual-and-asset-guide.md](./references/visual-and-asset-guide.md) for battle-tested prompts.

1. **Generate Separated Visual Assets** (using `image-generator` subagent, Gemini Nano Banana, Kling AI, or user uploads):
   - **Distinct empty background plates** (`assets/plates/`) matching the exact era & aspect ratio (`9:16` or `16:9`), including a blank overhead weathered parchment map plate if the story has geography/routes.
   - **Full-body character poses** (`assets/raw/`) on flat `#00FF00` chroma green—OR flat `#FF00FF` magenta whenever the character wears green clothes! Generate 2–3 distinct poses per lead character (e.g. smug/calm, gesturing/shouting, panicked/running).
   - **Hero props & foreground occlusion cutouts** (bushes, table edge, pillars, parchment scroll) for 3-plane parallax depth.
2. **Key Every Cutout (Hole-Free + Spill-Suppressed):**
   ```bash
   python "<skill-dir>/scripts/prepare_cutout.py" "<project>/assets/raw/hero_smug.png" \
     -o "<project>/assets/cutouts/hero_smug.png" --mode auto
   ```
3. **Calibrate Every Character Face (±1px Verified):**
   ```bash
   # Step 1: Render 3x labeled coordinate grid
   python "<skill-dir>/scripts/calibrate_face.py" "<project>/assets/cutouts/hero_smug.png" \
     -o "<project>/assets/qc/hero_smug_grid.png"

   # Step 2: Inspect grid, then preview all 6 moods side-by-side
   python "<skill-dir>/scripts/calibrate_face.py" "<project>/assets/cutouts/hero_smug.png" \
     --face "232,186,306,186,269,258,22,0" \
     -o "<project>/assets/qc/hero_smug_preview.png"
   ```
   Visually inspect every `*_preview.png` via `read_file` before writing the storyboard.

---

## Stage 4: Build `storyboard.json`, Fast QC Stills & Full MP4 Render

Read [references/storyboard-schema.md](./references/storyboard-schema.md) and clone [examples/sample_storyboard.json](./examples/sample_storyboard.json) as your starting structure.

**Directing Rules That Make Videos Go Viral:**
- Cut to a fresh scene/angle every **1.6–3.2 seconds** (never recycle Beat 1 for the ending).
- Pair **3-plane parallax** (`bg` + `actors` with `shadow: true` & lighting `tint` + blurred `occlusion`) with smooth camera push/pan/drift and subtle micro-shakes (`3–7px`) ONLY on impacts/shouts.
- Layer in **at least 1–2 animated inserts** (`tactical_map` with moving routes/bouncing pins/stamps, `newspaper` headline spin, `stat_card` count-up, `lower_third`) and comedic `comic_fx` (`sweat_drop`, `shock_lines`, `anger_vein`, `exclamation`, `lightbulb`) + `speech_bubble` beats.
- Trigger selective, clearly audible diegetic SFX (`whoosh`, `whip`, `pop`, `pin_drop`, `stamp`, `cannon`, `coin_clink`, `record_scratch`, `suspense_sting`, `comic_rimshot`, etc.) matched to visual hits.
- For **5–10+ minute** YouTube stories, split into 60–90s chapter storyboards (`ch01.json`, `ch02.json`...) and join the rendered MP4 chapters seamlessly with `ffmpeg -f concat`.

**Step 4A — Fast Visual Still Check (2 seconds before full render):**
```bash
python "<skill-dir>/scripts/render_story.py" "<project>/storyboard.json" \
  --stills 0.8,3.2,6.5,12.0,18.0
```
Inspect every still in `<project>/qc_stills/` via `read_file`! Check face placement, lighting tint, safe zones, caption readability, and map/insert alignment.

**Step 4B — Full MP4 Render + 3×3 QA Contact Sheet + Thumbnail:**
```bash
python "<skill-dir>/scripts/render_story.py" "<project>/storyboard.json" \
  -o "<project>/deliverables/<slug>.mp4" \
  --contact-sheet --thumbnail-at 1.5 --preset medium
```
*(Add `--draft` for a 4x-faster half-res creative review pass, `--format 16x9` or `--format 9x16` to repurpose the exact same storyboard across channels, or `--4k` for UHD YouTube export!)*

---

## Stage 5: Visual/Audio QA & Clean Delivery

1. Visually inspect `<project>/deliverables/<slug>_sheet.jpg` (3×3 contact sheet) and thumbnail PNG.
2. Verify output stream specs via `ffprobe` (confirm `h264`, `yuv420p`, `aac`, resolution, FPS, duration).
3. Deliver clickable file links to:
   - **Final Playable MP4** (`<project>/deliverables/<slug>.mp4`)
   - **3×3 QA Contact Sheet & Thumbnail Frame**
   - **SRT Captions** (`<project>/audio/captions.srt`)
   - **Editable `storyboard.json`** — remind the user they can ask for instant tweaks ("change beat 4 mood to `furious`", "add a red `FAILED!` stamp at 14s", "export a 16:9 YouTube version") and re-render in seconds!
   - Optional **YouTube / Shorts Launch Kit** (3 title hooks, description, and pinned comment) if requested.
