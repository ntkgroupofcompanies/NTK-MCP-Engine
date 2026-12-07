# Phase 2–6 Reference: Visual Reference Packs, Video Generation & QC

## 1. Master Reference Pack Standards (`02_references/`)
- **Characters (`02_references/characters/`):** Clean front/three-quarter portrait + upper-body or full-body plate with neutral studio/scene lighting, zero text overlays or flyer clutter.
- **Outfits (`02_references/outfits/`):** Lock exact colors, lapel/button details, jewelry, eyewear, and fabric texture.
- **Locations (`02_references/locations/`):** Clean empty-room establishing plate matching lighting mood and color palette.
- **Google Flow Profile Trick:** Save every recurring **character** AND every recurring **location** as a Google Flow Character/Element reference profile (or Ingredients-to-Video assets) so faces, voices, and rooms remain locked across all shots.

## 2. Shot Generation Standards (`03_clips/`)
- Never pass noisy promotional flyers directly as video start frames when clean character/location plates are needed — extract or generate clean photographic plates that faithfully match the founder/brand look.
- For Google Flow Veo (`Veo 3.1` / `Veo 3` / `Omni 1.2 Flash`):
  - Select aspect ratio (`9:16` vertical for Shorts/Reels/TikTok, `16:9` widescreen for YouTube).
  - Attach master reference plates (`Ingredients to Video` / `Frames to Video` / Flow Character Profiles) to every shot.
  - Include exact spoken dialogue in quotes with voice/accent direction so native lip-synced audio generates cleanly, OR record clean dialogue stems via Kaggle/Colab (`VoxCPM2` / `Higgs TTS 3`) and sync/mix in Phase 5.
  - Inspect every generated clip BEFORE downloading; regenerate any shot with facial drift, garbled text, frozen frames, or bad lip-sync.

## 3. Audio & Caption Standards (`04_audio/` & `05_edit/`)
- Normalize final dialogue/mix to **-14 LUFS** broadcast standard (`loudnorm=I=-14:TP=-1.5:LRA=11`).
- Duck BGM under speech (`-16` to `-20 dB` or FFmpeg `sidechaincompress`) so every word is crisp.
- Place burned captions in vertical **9:16 safe zones** (bottom ~20–24% margin, away from faces/eyes and TikTok/Reels UI buttons).

## 4. QC Review Gate (`05_edit/qc_frames/`)
Run:
```bash
python "<skill-dir>/scripts/assemble_film.py" --manifest 05_edit/edit_manifest.json --extract-qc-frames
```
Inspect extracted PNG frames visually and check `ffprobe` stream specs (`h264`, `yuv420p`, `aac`, `1080x1920`, exact runtime) before declaring delivery complete.
