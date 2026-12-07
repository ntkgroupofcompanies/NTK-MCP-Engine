# Studio #13 — NTK AI Foley & Sound Effects Studio (`MMAudio large_44k_v2`)

**Notebook file:** `13_NTK_MMAudio_SFX_Studio.ipynb`

## What It Does
- **Video-to-Audio Foley:** Upload any silent or AI-generated `.mp4` (such as B-roll from **Studio #01 `LTX-2.5`**) and `MMAudio large_44k_v2` watches the visual motion frame-by-frame to generate **synced `44.1 kHz` foley** (traffic, footsteps, rain, doors, crowds) and muxes it straight onto your MP4.
- **Text-to-SFX Generator:** Generate standalone `44.1 kHz` `.wav` (or `320k .mp3`) sound effects in **~3 seconds** on L4 (whooshes, cinematic impacts, room tone, market ambiance).

## Verified Reliability Fixes Built Into `STEP 1`
- **No GitHub Throttling:** Downloads `synchformer_state_dict.pth` (`950 MB`) and `v1-44.pth` (`1.2 GB`) directly from Hugging Face (`hkchengrex/MMAudio`) at ~100 MB/s instead of slow GitHub release mirrors.
- **OOM Fix:** Enforces `torch.inference_mode()` + `bfloat16` autocast so VRAM stays low on L4/T4 without PyTorch autograd spikes.

## License & GPU
- **License:** `CC-BY-NC-4.0` *(non-commercial — swap with commercial SFX packs when monetizing paid client adverts)*.
- **GPU:** Works on **`L4 GPU`** (recommended), **`A100 GPU`**, or **`T4 GPU`**.
