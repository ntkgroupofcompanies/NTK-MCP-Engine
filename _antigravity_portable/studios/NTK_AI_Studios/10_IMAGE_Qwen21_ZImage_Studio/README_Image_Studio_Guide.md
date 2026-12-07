# Studio #10 — NTK Photorealistic Image & Consistent Character Studio

**Notebook file:** `10_NTK_Image_And_Character_Studio.ipynb`

## Two Locked Engines in One Studio
1. **`Tongyi-MAI/Z-Image-Turbo` (Apache 2.0 Commercial)** — **#1 Pure Photorealistic Text-to-Image (`STEP 2A`)**:
   - Hyper-real Nigerian portraits, street scenes, embroidered kaftans/Ankara clothing, thumbnails, and cinematic backdrops (`8 NFEs`, `1280×704` or `704×1280`).
2. **`Qwen/Qwen-Image-2.1-Turbo` (`qwen-research` license)** — **#1 Consistent Character Identity Editor (`STEP 2B`) & Unified T2I**:
   - Upload any character portrait (`talking head female.jpg`, brand model, founder photo) and place them into brand-new studios, outfits, lighting, and angles while preserving exact facial features and hairline (`use_kv_cache=True`, `8 steps`).

## How It Feeds Into Video
- Output **`1280×704` (16:9)** or **`704×1280` (9:16)** matches **Studio #1 (`01_NTK_LTX25_All_In_One_Studio.ipynb`)** and **Studio #2 (`02_NTK_MiniMax_H3_All_In_One_Studio.ipynb`)** at exact pixel resolution — zero resizing artifacts before `I2V`!

## GPU Requirement
- Requires **`L4 GPU` (24 GB)** or **`A100 GPU` (40/80 GB)** (`bfloat16` native — `Z-Image-Turbo` overflows in T4 `float16`).
- Zero Hugging Face gating — works out of the box without requiring an `HF_TOKEN` (optional `HF_TOKEN` Colab Secret speeds up downloads).
