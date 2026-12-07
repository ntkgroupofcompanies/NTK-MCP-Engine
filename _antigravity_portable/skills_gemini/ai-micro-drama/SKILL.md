---
name: ai-micro-drama
description: >-
  End-to-end AI micro-drama filmmaking workflow from duration-first intake,
  story/character development, and continuity bible creation through capability
  verification, reusable visual references, video scene generation, synchronized
  dialogue and sound design, editing, QC review/repair, and playable MP4 export.
  Use whenever the user asks to make, direct, plan, or produce an AI micro-drama
  or short vertical drama film.
---

# AI Micro Drama — End-to-End Filmmaking Skill

## Mandatory Mandate & Completion Rule

The final deliverable of this skill **must be an actual playable video file** (MP4 with H.264 video and AAC audio), rendered, inspected, and made available to the user.

- **Completion rule**: The task is complete **only** when the finished video has been rendered, checked against the review checklist, and delivered to the user with its actual file location or link.
- **Intermediate artifacts are never completion**: Scripts, storyboards, prompts, reference images, and individual clips are intermediate deliverables. Never describe an unfinished project as a completed video.

---

## Project Workspace Layout

Create a dedicated project folder (inside the active workspace, or under `<scratch>/<project-slug>/` if no workspace is open):

```text
<project-slug>/
├── 01_preproduction/
│   ├── creative_brief.md
│   ├── screenplay.md
│   ├── shot_list.json
│   └── continuity_bible.md
├── 02_references/
│   ├── characters/
│   ├── outfits/
│   └── locations/
├── 03_clips/
├── 04_audio/
│   ├── dialogue/
│   ├── ambience/
│   ├── sfx/
│   └── music/
├── 05_edit/
│   ├── edit_manifest.json
│   ├── captions.srt
│   └── qc_frames/
└── 06_deliverables/
    ├── <slug>_final_captioned.mp4
    ├── <slug>_final_clean.mp4
    └── <slug>.srt
```

---

## Phase 0: Duration-First Creative Intake & Pre-Production

Read [references/intake-and-screenplay.md](./references/intake-and-screenplay.md) for pacing tables, genre hooks, screenplay format, and the continuity bible template.

Always follow this intake sequence:

1. **Ask for preferred duration FIRST.** Do not generate topics, characters, or scripts before the user picks a target runtime (e.g., 30s, 60s, 90s, 2 min, 3 min, or custom).
2. **Offer topic suggestions or accept a custom topic.** Propose 4–6 punchy micro-drama concepts calibrated to the chosen duration, or develop the user's own premise.
3. **Confirm production parameters:**
   - **Visual style** (e.g., cinematic live-action drama, anime, 2D/3D animation, stylized motion graphics).
   - **Aspect ratio & resolution** (default: vertical **9:16**, target **1080 × 1920**, unless the user selects another format).
   - **Captions** (enabled by default unless the user explicitly disables them).
   - **Authorized budget & tool constraints** (confirm spending cap before any paid API calls).
4. **Establish characters** using user-provided references/descriptions or newly generated characters tailored to the premise.
5. **Write the Screenplay, Director's Shot List, and Continuity Bible**, locking:
   - Hook in the opening 2–3 seconds, escalating tension, clear turning point, and ending payoff.
   - Exact spoken lines sized to natural speaking cadence plus reaction/movement pauses.
   - Recurring character appearance, hairstyles, proportions, outfits, props, locations, screen direction, and character knowledge across every scene.
   - Obtain user sign-off on the creative package before spending generation credits.

---

## Phase 1: Check Available Production Capabilities

Before generating any assets, verify what tools are actually available in this environment:

1. Run the capability audit script:
   ```bash
   python "<skill-dir>/scripts/check_capabilities.py"
   ```
2. Also inspect available agent tools, subagents (e.g., `image-generator`), connected MCP servers, installed plugins/CLIs, and marketplace plugins if a required media capability is missing.
3. **Never invent APIs, assume access, or promise free/unlimited generation without verification.**
4. **Match tools to the requested visual style:**
   - **Cinematic live-action drama**: Use tools actually capable of generating live-action video footage (e.g., **Google Flow / Veo** via connected Chrome/BrowserOS neo, or NTK's Colab Pro `LTX-2.5` / `MiniMax-H3` / `LongCat-1.6` studios).
   - **Code-based / stylized animation**: Use code-based animation pipelines only when they genuinely match the user's selected style.
   - **Never silently substitute a slideshow** (panning stills/Ken Burns images) for filmed or animated character performance.
5. **Budget discipline**: Track estimated and actual costs against the user's authorized budget. Obtain explicit approval before exceeding it.
6. **Missing capability protocol**: If a necessary capability (e.g., video generation, voice synthesis, or lip-sync for live-action speaking shots) is unavailable, clearly explain the exact missing requirement and request **only** what is needed to proceed (such as connecting a plugin/API key, supplying footage/assets, or approving an alternate style). Do not fabricate completion.

---

## Phase 2: Create Reusable Visual References

Read [references/production-and-qc.md](./references/production-and-qc.md) for reference pack standards.

1. Before generating scene clips, build a **Master Reference Pack** in `02_references/` for every recurring:
   - Character (consistent face, age, skin tone, hairstyle, body proportions)
   - Outfit and accessories
   - Location / environment and lighting mood
2. Use user-supplied reference images whenever provided; otherwise generate clean, high-consistency references strictly from the continuity bible.
3. Reuse these master references across every scene prompt and image/video conditioning step (and in Google Flow, save both recurring characters **and** recurring locations as Character Profiles so environments never drift).
4. Log any deliberate visual changes (e.g., wardrobe change on a new day, injury, prop state change) in `01_preproduction/continuity_bible.md` and create updated reference plates when needed.

---

## Phase 3: Generate the Actual Scenes

1. Convert `screenplay.md` and `shot_list.json` into actual video clips saved in `03_clips/`.
2. Plan shot durations around the selected video model's supported clip lengths and the target runtime, leaving room for dialogue delivery, reactions, blocking, and emotional beats.
3. Use reference-conditioned generation, starting frames, ending frames, or video continuation features whenever supported to preserve character and spatial continuity.
4. Direct every shot explicitly: acting performance, blocking, camera framing, movement, lighting, background continuity, and emotional intent.
5. Produce visible character action and performance matching the chosen style. Never silently fall back to static slideshows.

---

## Phase 4: Produce Character Dialogue and Audio

1. Assign each speaking character a **distinct, consistent voice** and record the voice ID/settings in the continuity bible.
2. Generate the exact screenplay dialogue with natural pacing and emotion, verifying speaker assignments across every line and scene.
3. For visible speaking shots, use native synchronized dialogue generation (e.g., Google Flow Veo / LTX-2.5) or an available lip-sync workflow, and verify mouth movements align with speech.
4. Layer scene-appropriate ambience, sound effects (SFX), and background music (BGM) from generated, user-provided, or properly licensed sources.
5. Mix for clarity: keep dialogue crisp and intelligible, duck music underneath speech, and smooth all audio transitions (crossfades, room tone continuity, no harsh cuts).

---

## Phase 5: Edit the Complete Film

1. Assemble all clips and audio tracks into a coherent, emotionally paced drama using `05_edit/edit_manifest.json` and [scripts/assemble_film.py](./scripts/assemble_film.py) (or an equivalent deterministic editing pipeline).
2. Apply motivated cuts, reaction shots, close-ups, establishing shots, and audio transitions (J-cuts/L-cuts/fades) to strengthen dramatic pacing.
3. Preserve spatial continuity, 180-degree screen direction, prop positions, character knowledge, and emotional arc.
4. Generate accurately timed captions (`05_edit/captions.srt`) and burn readable captions into the main deliverable by default (unless disabled by the user), positioned inside safe zones clear of faces, eyes, and critical action.
5. Hit the requested target duration naturally without unnaturally speeding up dialogue or padding with empty filler.

---

## Phase 6: Review and Repair

Inspect the rendered output visually and audibly (extract QC frames with `assemble_film.py --extract-qc-frames`, inspect frames, check `ffprobe` metadata, and verify audio playback/levels/sync). Verify every item:

- [ ] Character identity, wardrobe, and location consistency across all cuts
- [ ] Correct dialogue text and speaker assignments
- [ ] Lip-sync alignment and voice continuity
- [ ] No missing, duplicated, frozen, or visibly broken/glitched shots
- [ ] Caption accuracy, readability, placement, and timing
- [ ] Balanced music/SFX levels with clear, intelligible dialogue
- [ ] Story clarity, strong opening hook, and satisfying ending payoff
- [ ] Actual exported runtime, aspect ratio, resolution, and playback compatibility

Regenerate or repair any failing shots within the authorized budget while preserving successful clips. If an issue cannot be resolved, report it transparently instead of claiming the video passed QC.

---

## Phase 7: Export and Deliver

1. Export the finished film as a broadly compatible **MP4** using **H.264** video (`libx264`, `yuv420p`, `+faststart`) and **AAC** audio.
2. Default to **vertical 9:16** targeting **1080 × 1920** unless the user chose another format. Always report the **actual exported resolution** and runtime measured via `ffprobe`.
3. Deliver and clearly list:
   - **Main playable MP4** (clearly identified with its exact path/clickable link)
   - **Clean MP4 without captions** (when practical)
   - **SRT subtitle file** (when captions are generated)
   - **Screenplay & Continuity Bible**
   - **Editable project / reproducible assembly files** (`edit_manifest.json`, shot list, assembly command)
   - **Asset pack**: reusable character/location references, generated clips, and audio stems
