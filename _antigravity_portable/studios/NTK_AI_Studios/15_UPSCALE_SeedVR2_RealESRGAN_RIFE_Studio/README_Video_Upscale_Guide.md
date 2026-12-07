# Studio #15 — NTK Broadcast Video Upscaler & `50/60 fps` Studio (`SeedVR2-3B` + `Real-ESRGAN` + `RIFE 4.9`)

**Notebook file:** `15_NTK_Video_Upscale_RIFE_Studio.ipynb`

## Commercial-Safe Dual Engine (`Apache 2.0` / `BSD-3` / `MIT`)
1. **`SeedVR2-3B FP8 + RIFE 2x` (Hero Avatar & Close-Up Cinema Restore — `Apache 2.0 + MIT`):**
   - Turns soft `480×832` (`LongCat-Avatar-1.6` Studio #12) footage into **DSLR-crisp `960×1664` / `1080p+ @ 50 fps`** — genuinely recovering eyelashes, eyebrow hairs, skin pores, lip texture, and crisp teeth while locking original `48 kHz` audio in sync.
2. **`Real-ESRGAN x2 + RIFE 2x` (Fast ~11× Batch Upscaler — `BSD-3 + MIT`):**
   - Upscales `150` frames in ~`60s` total on `L4` — ideal for fast scenery, B-roll, and text/graphic scenes.
3. **`RIFE 2x Only (FPS Smooth Without Resize)` (`MIT`):**
   - Doubles frame rate (`24 fps → 48 fps` or `25 fps → 50 fps`) on crisp native `720p` `LTX-2.5` clips in ~10–15 seconds without touching resolution.

## Hardware Auto-Tuning
- **`L4 GPU` (Recommended)** / **`A100 GPU`**: `SeedVR2` automatically runs fast `768×768` VAE tiles (`blocks_to_swap=8` on L4, `0` on A100).
- **`T4 GPU`**: `Real-ESRGAN + RIFE` and `RIFE Only` run fast; `SeedVR2` automatically shrinks tiles to `512×512` (`blocks_to_swap=24`) to stay under `15 GB` VRAM *(much slower than L4)*.
