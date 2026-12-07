# Studio #00 — NTK Master Director Pipeline ("Higgsfield-Style" One-Click Starter)

**Files:**
- `00_NTK_Master_Director_Pipeline.ipynb` — One-click Google Colab `L4` / `A100` Auto-Director & Full Studio Runner
- `ntk_assemble.py` — Standalone Broadcast FFmpeg Assembler (`-14 LUFS` dialogue loudnorm, automatic music sidechain ducking, timed SFX mixing, Ken Burns image animation, and burned stylized `.srt` subtitles)
- `example_manifests/` — Optional manual blueprints for **Commercial Adverts**, **2-Host Podcasts**, and **Audio-First Narrative Movies**

---

## How to Run Like Higgsfield (Paste 1 Prompt -> Download Final MP4)
1. **Upload `00_NTK_Master_Director_Pipeline.ipynb` to Google Colab** (`colab.research.google.com`).
2. **Pick GPU (`Runtime -> Change runtime type`):** Select **`L4 GPU`** or **`A100 GPU`** -> **Save** *(never `T4`)*.
3. **Secrets (once per Colab account):** Add **`HF_TOKEN`** in the left-sidebar **Secrets** panel and toggle **Notebook access ON**. *(Optional: add `GEMINI_API_KEY` too; if omitted, STEP 0 automatically uses Colab's built-in `google.colab.ai`.)*
4. **Paste Your Prompt in `STEP 0`:**
   - Type your creative brief into `PROMPT`, pick `9:16` or `16:9`, set `TARGET_SCENES`, and optionally check `UPLOAD_REFERENCE_PHOTO` to animate your presenter or product photo via `LTX-2.5 I2V`.
   - *(You can still switch `INPUT_MODE` to upload an existing `manifest.json` or an audio file for Audio-to-Narrative mode.)*
5. **Click `Runtime -> Run all`:**
   - **STEP 0 (Auto-Director):** Converts your plain-English prompt into a structured `manifest.json` storyboard.
   - **STEP 1 (Environment):** Verifies `L4`/`A100`, sets `HF_TOKEN` + XET fast downloads, and installs ComfyUI/deps.
   - **STEP 2 (Full-Capability Staged Execution):** Runs **Studio #04 `VoxCPM2` (`48 kHz` voiceover + synced `.srt`)** -> **Studio #14 `BiRefNet_HR` / Studio #10 `Z-Image-Turbo`** -> **Studio #01 `LTX-2.5` (`22B int8_convrot` T2V/I2V HD)** -> **Studio #11 `YuE2-3B` (`48 kHz` music)** -> **Studio #15 `RIFE 4.9` (`48 fps`)**, flushing GPU VRAM between every stage and checkpointing completed assets.
   - **STEP 3 (Broadcast Master & Download):** Assembles `-14 LUFS` audio with sidechain music ducking + responsive subtitles, previews inline, and auto-downloads `<project>_MASTER.mp4` to your PC.
6. **Disconnect When Done:** Click **`Runtime -> Disconnect and delete runtime`** right after the download completes.
