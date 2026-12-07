# Studio #11 — NTK AI Music & Film Score Studio (`YuE2-3B` + `MiniMax-Music3`)

**Notebook file:** `11_NTK_AI_Music_Studio.ipynb`

## Dual-Winner Workflow (Nigerian + US/UK English)
1. **`m-a-p/YuE2-3B` (`Comfy-Org/YuE2`) — Nigerian Songs, Afrobeats, Gospel & Film Scores (`48 kHz Stereo`)**:
   - Best Nigerian vocal rhythm, talking-drum / Afrobeats feel, editable ABC score planning (`YuE2GenerateABC`), `~45–90s` per minute on L4.
   - *License note:* **`CC-BY-NC-4.0`** *(non-commercial — check license before monetized release).*
2. **`MiniMaxAI/MiniMax-Music3` (`Comfy-Org/MiniMax-Music-3`) — US/UK English Songs & Commercial Tracks (`44.1 kHz Stereo`)**:
   - Crisp English pop/R&B/cinematic vocal articulation, structured verse/chorus arcs up to 5 minutes, punchy broadcast mix.
   - *License note:* **MiniMax Community License** — free commercial use under **`<$20M USD` annual revenue** with visible attribution (`"MiniMax-Music3"`).

*(Note: Open-source `ACE-Step` and `HeartMuLa` remain reserved for your free weekly Kaggle workflow.)*

## Tips for Best Results
- **Nigerian songs (`YuE2`):** Keep tempo `95–115 BPM` for Afrobeats/Afro-pop, specify Nigerian instrumentation (`talking drum`, `shaker`, `log-drum`, `muted highlife guitar`, `kora`), and use `[Intro]`, `[Verse]`, `[Chorus]` tags.
- **US/UK English tracks (`MiniMax-Music3`):** Use the 3-part caption format (`Global Metadata: ... Vocal Details: ... Arrangement: ...`) for pinpoint control over genre, voice gender/timbre, and emotional build.
- Export lossless **`.wav` (16-bit PCM)** for DaVinci/Premiere editing, **`320 kbps .mp3`** for easy sharing, or **both**.

## GPU Requirement
- Requires **`L4 GPU` (24 GB)** or **`A100 GPU`** *(T4 15 GB will reject cleanly in `STEP 1` because MiniMax-Music3's BF16 encoder is `16.7 GB`).*
