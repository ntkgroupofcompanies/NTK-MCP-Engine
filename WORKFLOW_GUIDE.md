# NTK Compute & Storage Workflow Guide (Kaggle + Colab Pro + Hugging Face Free Tier)

> Saved reference for NTK's multi-platform AI compute workflow managed by Antigravity.

---

## 1. Roles of Each Platform
- **Hugging Face (`@feaiccws`, Free Tier):** Permanent cloud storage (`100 GB` private / `6.9 TB` public / `20 TB` egress per 30 days), free `CPU Basic` Spaces (`2 vCPU, 16 GB RAM`), `5 min/day` ZeroGPU, and model/dataset Hub.
- **Kaggle (Free Weekly Quota):** Primary compute (`30h/week` GPU, `20h/week` TPU, resets Saturday `00:00 UTC`). Best for instant-start runs with models/datasets attached as `/kaggle/input/...` and background runs up to 12 hours.
- **Google Colab Pro (`colab` MCP):** Heavy-duty / overflow compute (`A100`, `L4`, `T4`, `G4`, `TPU v5e-1`, `TPU v6e-1`) when Kaggle quota is exhausted or a job needs A100/L4/v6e.

---

## 2. Speed & Efficiency Setup
1. **Pulling Models:**
   - **Kaggle:** Attach models/datasets as Notebook **Inputs** -> mounted read-only at `/kaggle/input/...` in seconds (zero search/re-download).
   - **Colab:** Fresh VMs start empty; use `HF_XET_HIGH_PERFORMANCE=1` + single setup cell so pulls take ~10–30s (1–3B) or ~1–3m (7B).
2. **Pulling Datasets:**
   - **Kaggle:** Attach as Notebook Input (instant).
   - **Colab:** Use `load_dataset(..., streaming=True)` so training starts immediately without full dataset download.
3. **Training & Checkpoints:**
   - **`push_to_hub=True` (pre-approved by NTK for training checkpoints):** Save intermediate checkpoints to private HF repos (`100 GB` free) so long runs survive timeouts/disconnects and can resume on either Kaggle or Colab.
4. **Cross-Platform Mobility (Kaggle ↔ Colab ↔ HF ↔ PC):**
   - Train or infer on Kaggle or Colab → save artifacts to private/public HF → pull back on either platform anytime, or download outputs to `c:\Users\NTK\Projects\NTK MCP\download\<test-name>\`.
5. **Runtime Hygiene:**
   - Every test follows: **Start compute → Run test → Download outputs to PC → Verify local files → Stop compute (`delete_runtime` / `cancel_notebook_session`) → Next test.**

---

## 3. Hugging Face Free CPU Spaces (`2 vCPU, 16 GB RAM`)
- **Great on CPU:** Small chat LLMs (`1–3B` GGUF via `llama-cpp-python`), lightweight TTS (Kokoro / KittenTTS / Piper), faster-whisper STT (`small`/`base` int8), embeddings (`Qwen3-Embedding` / `BGE` / `EmbeddingGemma`), image background removal (ONNX `BiRefNet`/`RMBG`/`rembg`), OCR (`RapidOCR`/`EasyOCR`), and Gradio/Streamlit utilities.
- **Sleep behavior:** Free CPU Spaces sleep after ~48h of inactivity and wake in ~30–60s when accessed.
- **Safety:** Always confirm with NTK before publishing final public models/datasets/Spaces or using any paid tier/credits.
