# Studio #12 — NTK Long-Form Talking Avatar Studio (`LongCat-Video-Avatar-1.6`)

**Notebook file:** `12_NTK_LongCat_Avatar_Studio.ipynb`

## Winner Workflow (`MIT` License — 100% Commercial-Free)
- **Model:** `Comfy-Org/LongCat-Video-Avatar` (`longcat-avatar-1.6_int8_convrot` + `dmd_lora_rank128_bf16` + `opsd_lora_rank128_bf16` + `whisper_large_v3_encoder_fp16`)
- **Output:** Native **`25 fps`** smooth continuous lip-sync across **`30–60s+`** audio tracks with natural blinking, head motion, and expressive conversational gestures.
- **Audio Conditioning:** Powered by **`Whisper-large-v3`**, making it especially strong on Nigerian English, Pidgin, Yoruba-inflected voices (from **Studios #03–#06**), and conversational pauses.

## Best Practices
- **Best Workflow Pairing:** Generate a character still in **Studio #10** (`Z-Image-Turbo` / `Qwen-Image-2.1-Turbo`) + voice track in **Studio #03 (`Higgs TTS 3`)** or **Studio #04 (`VoxCPM2 48kHz`)**, then upload both in **Step 2** here to produce long-form presenters, explainers, and talking avatars.
- **Keep `MAX_SEGMENTS = 0`:** Automatically renders the full duration of your uploaded audio file without cutting off the end. Set `MAX_SEGMENTS = 2` (`~6s`) only when previewing pose/prompt styling quickly before rendering a full minute.
- **Codec Choice:** Pick **`h264 (Universal Compatibility)`** for instant playback in browsers, WhatsApp, and mobile editors, or keep native **`hevc`** for smaller file size.

## GPU Requirement
- Requires **`L4 GPU` (24 GB)** or **`A100 GPU`** *(T4 15 GB will reject cleanly in `STEP 1`)*.
- Expect ~1.3 min per rendered second on Colab **L4** (~45 min for a full 34s continuous take), significantly faster on **A100**.
