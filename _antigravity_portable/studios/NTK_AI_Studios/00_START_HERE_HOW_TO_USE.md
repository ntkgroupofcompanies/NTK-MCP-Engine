# NTK AI Studios — Complete Beginner's Guide (No Tutorials Needed!)

Welcome! This folder contains all of your ready-to-use **Google Colab AI Studio** notebooks (Video + Voice TTS), neatly organized so you can open them from **any computer** and **any Google Colab Pro account**.

---

## Which Studio Should I Open? (Quick Picker)

### Video Studios
- **`01_VIDEO_PRIMARY_LTX25_Studio`** *(Start here for video!)* — **Nigerian English / Pidgin speech**, crispest **720p HD** talking portraits (Image-to-Video) & cinema scenes (Text-to-Video), **`48 kHz` audio**, ~45–60s warm renders.
- **`02_VIDEO_SECONDARY_MiniMax_H3_Studio`** — **Scene Teleportation (Reference-to-Video)** to put a person from a photo into a brand-new location, expressive hand gestures, general cinema.

### Voice / TTS Studios
- **`03_TTS_PRIMARY_Higgs_TTS3_Studio`** *(Start here for mixed Nigerian speech!)* — **#1 Overall** for **Yoruba + Nigerian Pidgin + Nigerian English** together, natural human tone, plus inline emotions & laughter/sighs.
- **`04_TTS_PRIMARY_VoxCPM2_48kHz_Studio`** *(Start here for pure Nigerian English!)* — **#1 Pure Nigerian English** at broadcast **`48 kHz` HD**, 100% **Apache 2.0 commercial**, plus Voice Design.
- **`05_TTS_STORYTELLING_Fish_Drama3_Studio`** — **Most expressive US/UK English storytelling** (`44.1 kHz`, `[laughs]` / `[sighs]` acting tags, auto-tunes for L4 or A100).
- **`06_TTS_BACKUP_OmniVoice_Qwen3_Studio`** — Two fast commercial-friendly backups (**OmniVoice** in ~3 seconds + **Qwen3-TTS 1.7B** Apache 2.0).
- **`07_TTS_EXPERIMENTAL_YarnGPT2_Lab`** — Experimental Nigerian TTS R&D lab (Colab & Free Kaggle).

### Speech-to-Text (STT) & Subtitle Studios
- **`08_STT_PRIMARY_NaijaVox2_Studio`** *(Start here for Nigerian Pidgin, Yoruba, Hausa, Igbo & Nigerian English!)* — Upload any audio or video (even 1-hour podcasts!) → auto-downloads **`.txt` + `.srt` subtitles** (Apache 2.0, works on L4, A100, and even Free T4).
- **`09_STT_ENGLISH_Qwen3_ASR_Studio`** *(Start here for crisp English stories & podcasts!)* — Cleanest punctuation, zero stutters, optional word-aligned **`.srt` captions** (Apache 2.0).

### Images, Music, Avatar, SFX, Cutout, Upscaling & Automation
- **`10_IMAGE_Qwen21_ZImage_Studio`** — Photorealistic Nigerian stills (`Z-Image-Turbo`, Apache 2.0) + exact face/hair Consistent Character Edits (`Qwen-Image-2.1-Turbo`).
- **`11_MUSIC_YuE2_MiniMax3_Studio`** — **YuE2-3B** (`48 kHz` Nigerian Afrobeats, Gospel & Nollywood scores) + **MiniMax-Music3** (`44.1 kHz` US/UK commercial music).
- **`12_AVATAR_LongCat16_Studio`** — Long-form `30–60s+` `25 fps` talking avatars (`LongCat-Video-Avatar-1.6`, MIT commercial).
- **`13_SFX_MMAudio_Studio`** — Video-to-Audio synced foley + fast `44.1 kHz` Text-to-SFX (`MMAudio large_44k_v2`).
- **`14_CUTOUT_BiRefNet_Studio`** — 100% commercial **MIT** product & actor cutouts (`BiRefNet_HR` `2048px` hero + `BiRefNet_Base` `1024px` fast batch, works on **T4**).
- **`15_UPSCALE_SeedVR2_RealESRGAN_RIFE_Studio`** — Restore `480p` avatars to DSLR `960p/1080p @ 50 fps` (`SeedVR2-3B`, Apache 2.0) + `11×` fast batch upscaler (`Real-ESRGAN + RIFE`).
- **`00_MASTER_PIPELINE_Director_Studio`** *(All-in-One End-to-End Automation!)* — Executes a `manifest.json` (or auto-transcribes uploaded audio) across your locked studios with resume checkpoints + `-14 LUFS` sidechain-ducked broadcast assembly.

---

## Before You Start (Do This ONCE Per Google Colab Pro Account)

> **Good news:** Reuse your **exact same `HF_TOKEN`** on every Google Colab Pro account you use — you never need a second Hugging Face account!

1. Open your local PC Notepad file: `documents\Secretes.txt`.
2. Copy the key under **`[Entry #2 — RECOMMENDED]`** (`HF - antigravity-kaggle-colab`, starts with `hf_...`).
3. Go to **[colab.research.google.com](https://colab.research.google.com/)** and sign into your Google Colab Pro account.
4. Click **File → Upload notebook** (or open directly from your GitHub tab inside Colab!) and pick the `.ipynb` file you want.
5. **Select your GPU (CRITICAL):**
   - Click **Runtime → Change runtime type** at the top.
   - Choose **`L4 GPU`** (recommended) or **`A100 GPU`**.
   - **Never choose `T4 GPU`** for Video, Higgs TTS 3, or Drama-3.
   - Click **Save**.
6. **Save `HF_TOKEN` once (10 seconds):**
   - Click the **Key icon (`🔑 Secrets`)** on the far-left sidebar of Colab.
   - Click **`+ Add new secret`** → Name: **`HF_TOKEN`** → Value: paste your `hf_...` token → turn **Notebook access ON**.

---

## 3 Simple Clicks to Generate (Zero Coding!)
1. Click **▶ Play on `STEP 1`** once (~1–2 minutes) and wait for **`ALL READY!`**.
2. Fill in the easy form in **`STEP 2`** (upload a photo or 6–10s voice clip if needed, type your script) → click **▶ Play**. Your `.mp4` or `.wav` previews right on screen and **auto-downloads** to your PC.
3. **ALWAYS disconnect when finished:** Click **`Runtime → Disconnect and delete runtime`** so your Colab Compute Units stop draining!
