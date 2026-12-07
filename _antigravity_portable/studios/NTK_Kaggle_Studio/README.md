# NTK Kaggle Master Studio (`T4 x2` · Zero-Reload & One-Click Prompt Auto-Director)

Portable, zero-reload **Kaggle `T4 x2`** audio, music, multi-speaker Nigerian radio drama, SFX, speech-to-text, and cutout suite with a built-in **Higgsfield-style One-Click Prompt Auto-Director**.

> **Free GPU Budget:** Designed for Kaggle's free `30h/week` `T4 x2` quota (zero Colab Pro compute burned on audio, music, SFX, STT, or cutouts). Heavy video/avatar rendering routes cleanly to Colab Pro (`NTK_AI_Studios`).

---

## 1. One-Click Starter ("Paste Prompt -> Run All -> Download Output")

In **Step 3** of [NTK_Kaggle_Master_Studio.ipynb](NTK_Kaggle_Master_Studio.ipynb), just set:

- **`PROMPT`**: Paste either a **plain-English creative brief** (e.g., *"Create a lively 3-speaker Lagos street-talk radio drama about solar power with market ambience and danfo horn SFX"*) OR explicit **`Speaker: Dialogue`** script lines!
- **`MODE`**: Leave on `"Auto-Detect from Prompt (Higgsfield Mode)"` (or pin `"Radio Drama / Street Talk / Storytelling"`, `"Music — ACE-Step 1.5"`, `"Music — HeartMuLa 3B"`, `"SFX / Ambience — MMAudio FP16"`, `"Speech-to-Text (.srt) — NaijaVox-2.0"`, `"Image Cutout — BiRefNet_HR"`, or `"Default Showcase (Dec 2026 Lagos Drama)"`).
- Click **Run All** -> Step 3 previews audio inline (`Audio`) and renders clickable **`FileLink`** download links for your `.mp3`, `.wav`, `.srt`, and `kaggle_handoff_<project>.zip`.
- Toggle **`DRY_RUN_PLAN_ONLY = True`** anytime to inspect the generated JSON plan in ~2 seconds with **zero GPU cost**.

### Strict Capability Guardrail (`CAPABILITIES.json`)
`detect_prompt_capability()` & `check_capability()` run **first**. Prompts requesting cinema video, talking avatars, `LTX-2.5`, `MiniMax-H3`, `LongCat-Avatar-1.6`, `Higgs TTS 3`, `Fish Drama-3`, `YuE2-3B`, `Z-Image`, or `SeedVR2` stop immediately and route you to `NTK_AI_Studios` on Colab Pro (`L4`/`A100`).

### `$0` Planner Cascade & Custom Voices (`/kaggle/working/voices/`)
1. **Optional LLM Planner:** Add `GEMINI_API_KEY` to **Kaggle Secrets** to let `gemini-2.5-flash` script and cast multi-speaker manifests strictly using your verified voice bank.
2. **Built-In `$0` Keyless Director:** If no API key is configured, the deterministic local director automatically selects speakers, builds SFX/ambience cues, configures `ACE-Step 1.5` music beds, or preserves pasted `Speaker: Line` dialogue directly.
3. **7 Embedded Nigerian Reference Voices + Unlimited Custom Clips:** Includes verified 24 kHz reference clips (`amaka`, `tunde`, `ngozi`, `chidi`, `musa`, `aisha`, `emeka`) in `refs/`. Drop additional 6–12 second clean `.wav` recordings (plus optional matching `.txt` transcripts) into `/kaggle/working/voices/` or an attached Dataset `voices/` folder to cast your own speakers immediately.

---

## 2. Supported Kaggle `T4 x2` Capabilities & Models

| Category | Engines Included | Notes |
| :--- | :--- | :--- |
| **Voice & Radio Drama** | `VoxCPM2` (`48 kHz` Voice Clone), `OmniVoice`, `Qwen3-TTS 1.7B` | Multi-speaker synthesis, sentence chunking, `-14 LUFS` FFmpeg ducked mix |
| **Music Generation** | `ACE-Step 1.5` *(MIT commercial)*, `HeartMuLa 3B` | Instrumental beds & vocal tracks |
| **SFX & Foley** | `MMAudio large_44k_v2` (`FP16`) | Continuous street/room ambience beds + timeline-anchored event cues |
| **Speech-to-Text** | `NaijaVox-2.0`, `faster-whisper-small` | Pidgin, Nigerian English, Yoruba, Hausa, Igbo transcription & `.srt` |
| **Image Cutout** | `BiRefNet_HR` (`2048px`), `BiRefNet` (`1024px`) | Clean transparent alpha PNG cutouts |

---

## 3. Zero-Reload Multi-Account Architecture & Colab Handoff

- **Zero-Reload Attached Caches:** When attached to the 4 `ntk-kaggle-cache-*` notebook outputs, Step 1 restores Python 3.11 `.venv`s and links cached weights in ~30–60s with zero heavy Hugging Face downloads.
- **Standalone Portable Mode:** If opened on any fresh Kaggle account without cache Inputs attached, Step 1 automatically downloads only the models required for your prompt.
- **Kaggle -> Colab Pro Handoff (`drama_handoff.json`):** Every radio drama exports `kaggle_handoff_<project>.zip` containing `drama_manifest_input.json`, per-line clean voice stems (`lines/*.wav`), master stems, `.srt` captions, and `drama_handoff.json` ready for Colab Pro `00_NTK_Master_Director_Pipeline.ipynb` lip-sync and B-roll assembly.
