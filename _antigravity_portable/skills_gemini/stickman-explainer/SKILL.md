---
name: stickman-explainer
description: >-
  Create high-retention animated stickman explainer videos on ANY topic using the
  11 built-in selectable stickman/meme characters with 66 pre-cut aligned multi-poses
  (6 poses per character: Welcome, Point Left, Present Right, Think, Compare, plus
  each character's signature pose — plus custom user uploads), with speech-reactive
  squash-and-stretch character motion, kinetic typography, hand-drawn diagrams,
  procedural SFX/music, and 100% FREE voiceover & local rendering. Always guides
  the user through free tools and interactive intake questions before producing the
  final playable MP4 video. Use whenever the user asks to make a stickman explainer,
  doodle explainer, cartoon topic breakdown, YouTube stickman video, or animated
  explainer video.
---

# STICKMAN EXPLAINER — Free End-to-End Multi-Pose Animated Explainer Skill

> **NTK Local Integration & Default Narration Override:**
> - **Pre-configured Python environment:** Always run helper scripts with `C:\Users\NTK\.gemini\config\skills\stickman-explainer\.venv\Scripts\python.exe` (already has `playwright`, `pillow`, `numpy`, `scipy`, and `edge-tts` installed alongside system `ffmpeg` and Chrome/Edge).
> - **Default voiceover workflow (Audio-First / Bring-Your-Own Narration):** NTK does **not** use Edge-TTS or local system TTS by default. Instead, expect NTK to supply a pre-generated narration file (e.g., from Kaggle/Colab GPU TTS or any chosen audio source) or ask to generate the narration on Kaggle/Colab first, then feed it via:
>   `generate_voiceover.py --audio "<narration_file>" --script-file "<script.txt>" -o "<project>/audio"`
>   This preserves NTK's exact voiceover audio, extracts the 15 fps speech amplitude envelope for speech-reactive stickman motion and phrase sync, and lets `render_scene.py` layer procedural SFX (`--music none` or chosen ducked bed) + animation over NTK's audio. Only use `edge-tts` or Windows SAPI if NTK explicitly requests them.

Turn **any topic** into a crisp, high-retention animated stickman explainer video (16:9 YouTube, 9:16 Shorts/Reels/TikTok, or 1:1 Square) using **100% free tools** — **11 built-in characters with 66 aligned transparent poses** (or the user's own uploaded character), speech-reactive squash-and-stretch puppet animation, seamless mid-sentence pose switching, kinetic typography, animated charts, hand-drawn SVG doodles, synced karaoke captions, procedural SFX, ducked royalty-free music, and free neural voiceover.

## Mandatory Completion Rule

- **Final deliverable**: An actual playable **MP4 video** (H.264 `yuv420p` + AAC audio normalized to `-14 LUFS`), visually verified via QC stills/contact sheet, plus `.srt` captions and the editable `.html` scene source.
- **Never skip intake or free-tool guidance**: ALWAYS run Phase 0 (Free Tools Check) and Phase 1 (Interactive Intake + Character Selection) BEFORE generating voiceover or rendering video.
- **Zero hidden paid requirements**: Default to 100% free tools at every stage. Never require paid APIs unless the user explicitly asks to use one.

---

## Phase 0: Check & Guide Free Tools (ALWAYS FIRST)

Before asking the user to install anything or promising capabilities, audit what is already installed in their AI environment:

```bash
python "<skill-dir>/scripts/check_free_tools.py"
```

Read [references/free-tools-guide.md](./references/free-tools-guide.md) when helping a user set up free tools.

1. **Report clearly what is ready vs. missing** in 3–5 bullet points.
2. **Guide the user through any missing free tools** using exact 1-line free commands (or free browser alternatives if they cannot install locally):
   - **Free Local Render Engine** (`ffmpeg`, `playwright` + system Chrome/Edge or Chromium, `pillow`, `numpy`, `scipy`): Renders 1080p/4K deterministic motion graphics with zero watermarks and zero API cost.
   - **Free Voiceover Options** (present the choice clearly!):
     1. **Built-in Free Edge-TTS** (`pip install edge-tts`): Unlimited free Microsoft Neural voices + automatic word-level timestamps for perfect karaoke captions & speech-reactive stickman bounce.
     2. **100% Offline Free Fallback**: Windows SAPI / macOS `say` / Piper neural TTS (zero internet needed).
     3. **Bring-Your-Own Free Web Voiceover**: Guide them to generate & upload an MP3/WAV from **Google AI Studio (Gemini TTS)**, **Microsoft Clipchamp**, **ElevenLabs Free Tier**, **CapCut**, or their own microphone — then pass `--audio <file>` to auto-sync the stickman animation!
   - **Custom Character Multi-Pose Pack (Optional for Slot #12 Uploads)**: All 11 built-in characters ALREADY include 6+ aligned transparent poses (`resources/characters/BigWiz_Explainer_Pose_Guide.pdf`). If a user uploads their own character (`#12`) and wants a matching 6-pose sprite sheet, guide them using the bundled battle-tested prompt in `<skill-dir>/resources/characters/Pose_Directions.txt` with any free AI image tool!
3. If core rendering tools are missing, ask permission to install them (or guide the user to run the one-line install) before proceeding to production.

---

## Phase 1: Interactive Intake & Character Selection

**Show the Built-in Character Roster visually first!**
Present `<skill-dir>/resources/characters/roster_sheet.png` (and `<skill-dir>/resources/characters/BigWiz_Explainer_Pose_Guide.pdf` if the user wants to browse all 66 poses in detail; read [references/character-roster.md](./references/character-roster.md) for slot IDs, framing, and pose keys) so the user can see all **11 multi-pose character slots** plus **Slot 12: Upload Your Own Character**.

Ask these core questions in one concise round (use `ask_question` if available, or a numbered list so they can reply in one message):

1. **What topic are we explaining?** (Or paste an outline/script/article link.)
2. **Which character(s) should host the explainer?**
   - Pick any 1 or more slots from `#1`–`#11` in the bundled 66-pose roster (you can pair two characters, e.g., `#2 Professor Einstein` teaching `#1 Paint-Style Tan Stickman`, or drop in `#11 Mr. Bean` for a `comic-reveal` cutaway!), **OR**
   - **Upload your own character image(s)** (`#12` — stickman, mascot, doodle, avatar, or cutout).
3. **Format & target duration?**
   - `16:9 YouTube` (1920×1080) or `9:16 Shorts / Reels / TikTok` (1080×1920) or `1:1 Square`
   - Target length: `30s Short`, `60s Deep Short`, `2–3 min Explainer`, or `Custom`
4. **Visual stage theme & music mood?**
   - Themes: `whiteboard` (classic marker studio), `paper-sketch` (warm cream parchment), `chalkboard` (dark slate), `dark-neon` (sleek dark psychology/tech), `corporate-cyan` (editorial Vox/business), `pop-comic` (bold comic YouTube) — or `Auto-match my character`
   - Music: `curious`, `upbeat`, `dark-focus`, `lofi-paper`, `My own track`, or `SFX only (no music)`
5. **Free voiceover choice?**
   - `Auto free Edge-TTS` (pick vibe: energetic male/female, friendly storyteller, British professor, dramatic)
   - `Offline local TTS` (Windows SAPI / macOS say / Piper)
   - `I'll upload my own VO` (recorded or generated in Google AI Studio / Clipchamp / ElevenLabs free tier)

**Wait for the user's answers before generating assets.**

---

## Phase 2: Prepare Multi-Pose Characters, Script & Free Voiceover

Create a clean project workspace folder (`<workspace>/<topic-slug>/`, or `scratch/<topic-slug>/` if no workspace is active):

```text
<topic-slug>/
├── characters/        # Copied multi-pose folders (or prepared custom upload)
├── audio/             # voiceover.wav, voiceover.json, captions.srt, custom music if any
├── scenes/            # Editable HTML scene file(s) + QC stills
└── deliverables/      # Final H.264/AAC MP4, contact sheet, SRT captions
```

1. **Copy Built-in Multi-Pose Pack (1 command) or Prepare Custom Upload:**
   - For any built-in roster pick (`#1`–`#11`), copy ALL 6+ aligned transparent poses and get a ready-to-paste JS `poses` map in one command:
     ```bash
     python "<skill-dir>/scripts/copy_character_poses.py" finance-blue-tie paint-stickman --to "<project>/characters"
     ```
     *(Every pose is `768×768` transparent PNG with aligned baselines, so swapping poses keeps the character locked in place with zero position jitter! Note: `#5 Storytime Doodle`, `#7 Dark Shadow Pointer`, and `#11 Mr. Bean` are `waist-up` — pass `waistUp: true` to `SE.char(...)`!)*
   - For any **user-uploaded character** (`#12`), run the free local background remover:
     ```bash
     python "<skill-dir>/scripts/prepare_character.py" "<user_image>" -o "<project>/characters/custom_char.png"
     ```
     - Use `--green` for green-screen uploads, `--no-bottom-seed` for waist-up portraits, or `--step-tol 0 --tolerance 15` for photos on white backgrounds. Visually inspect the cutout before rendering!
2. **Write the High-Retention Explainer Script & Pose-Driven Beat Map:**
   - Size word count to natural speaking speed (~2.5 words/sec: ~75 words for 30s, ~150 words for 60s, ~300 words for 2 min).
   - Map every beat to a purposeful **character pose** (all directions follow the viewer's perspective):
     - **Hook / Intro (0–3s)** → `welcome` (or `#7 point-to-viewer` for intense hooks)
     - **Calling out headline/chart on viewer's LEFT** → `point-left` (place character on RIGHT!)
     - **Presenting card/visual on viewer's RIGHT** → `present-right` (place character on LEFT!)
     - **Asking a question / curiosity gap** → `think`
     - **Myth vs Fact / Option A vs B** → `compare` (place character in CENTER between two cards!)
     - **Big insight / climax / recap** → Character's **signature pose** (`key-idea`, `atom-model`, `phone-demo`, `strategy`, `surprised`, `dumbbell-curl`, `point-to-viewer`, `thumbs-up`, `chart-demo`, `recap`, `comic-reveal`, or `#1 unimpressed` for deadpan comedy!)
   - Share the script & beat plan with the user for a quick thumbs-up if they want edits before rendering.
3. **Generate or Sync the Free Voiceover:**
   - Using free Edge-TTS:
     ```bash
     python "<skill-dir>/scripts/generate_voiceover.py" \
       --script-file "<project>/audio/script.txt" \
       --engine auto --voice energetic-male \
       -o "<project>/audio"
     ```
   - Or using the user's own uploaded audio file:
     ```bash
     python "<skill-dir>/scripts/generate_voiceover.py" \
       --audio "<user_audio_file>" --script-file "<project>/audio/script.txt" \
       -o "<project>/audio"
     ```
   - Inspect `<project>/audio/voiceover.json`: use its exact `duration`, `phrases`, and `words` timestamps to lock every beat transition, pose switch, and SFX cue to the real spoken words!

---

## Phase 3: Choreograph & Render Incredible Stickman Motion

Read [references/motion-cookbook.md](./references/motion-cookbook.md) for the full Stickman Motion Engine API, multi-pose choreography patterns, and SVG doodle recipes.

**Choreography Rules (what makes the video feel ALIVE):**
- **Active Multi-Pose Acting**: Switch poses every **2–4 seconds** to match what the narrator is saying (`host.pose(t, "point-left")`, `host.pose(t, "think")`, `host.pose(t, "compare")`, `host.pose(t, "chart-demo")`). Always place graphics on the side the character is pointing/presenting toward!
- **Never a Static Slideshow**: Every character uses `SE.char(...)` with `idle: true`, `talkSync: true`, and `poses: {...}`, so poses preload cleanly and the character breathes during pauses and bounces/tilts dynamically in sync with the real voiceover syllables!
- **Expressive Motion + Camera Rig**: Combine pose swaps with `hop`/`pop`/`drop` entrances, `jump()`, `nod()`, `shake()`, `lean()`, `SE.cam.zoom(...)`, and `SE.cam.shake(...)`.
- **Visual Density & Sound Design**: Introduce a new visual element every **1.5–2.5 seconds** (keyword highlight, SVG arrow/circle, stat count-up, bar chart, speech bubble, stamp) and trigger `SE.sfx(name, t, gain)` on every hit (`pop`, `boing`, `whoosh`, `swoosh`, `chalk`, `ding`, `impact`, `sparkle`, `buzzer`, `tick`).

**Step 3A — Fast Visual Still Check (iterate before full render):**
```bash
python "<skill-dir>/scripts/render_scene.py" "<project>/scenes/explainer.html" \
  --format 16x9 --vo-json "<project>/audio/voiceover.json" \
  --stills 1.0,4.5,9.0,14.0
```
Visually inspect every still! Confirm:
- Pointing direction matches graphic placement (`point-left` on right side pointing left; `present-right` on left side presenting right)
- Waist-up characters (`#5`, `#7`, `#11`) sit cleanly anchored with `waistUp: true` (no floating cut edge, no awkward ground shadow)
- Captions never collide with headlines or character faces

**Step 3B — Full MP4 Render (with VO + SFX + Ducked Music):**
```bash
python "<skill-dir>/scripts/render_scene.py" "<project>/scenes/explainer.html" \
  -o "<project>/deliverables/<slug>_explainer.mp4" \
  --format 16x9 --fps 30 \
  --vo-json "<project>/audio/voiceover.json" \
  --music curious --contact-sheet
```
*(For long 2–5 minute explainers, split into 30–45s chapter HTML scenes and join with `python "<skill-dir>/scripts/stitch_beats.py" -o final.mp4 ch1.mp4 ch2.mp4 ...`.)*

---

## Phase 4: Visual & Audio QC + Delivery

1. Inspect the generated `*_sheet.jpg` contact sheet visually to confirm crisp pose swaps and zero layout errors.
2. Verify video metadata via `ffprobe` (confirm H.264, `yuv420p`, AAC audio, exact resolution & duration).
3. Deliver to the user with clickable file links:
   - **Final Playable MP4** (`<project>/deliverables/<slug>_explainer.mp4`)
   - **SRT Captions** (`<project>/audio/captions.srt`)
   - **Editable HTML Scene(s)** (`<project>/scenes/explainer.html`) — remind the user they can ask for instant tweaks ("swap to Professor Einstein", "use `think` pose at 4s", "re-render in 9:16 Shorts format") in seconds!
