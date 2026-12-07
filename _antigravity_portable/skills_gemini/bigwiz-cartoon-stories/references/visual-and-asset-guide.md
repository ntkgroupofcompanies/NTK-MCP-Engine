# Visual Direction, Era-Pure Prompt Recipes & Face Calibration Guide

The signature look of **BigWiz Cartoon Stories** comes from the hilarious contrast between **cinematic, era-accurate photorealistic worlds & costumed people** and **razor-sharp, 4x-supersampled hand-drawn cartoon eyes & mouths** floating organically over their faces—zero flat skin boxes, zero sticker patches.

---

## 1. Asset Generation Routing (Pick Whatever Fits the Project)

You can generate visual assets using:
- **Built-in `image-generator` subagent** (fastest native option inside Antigravity)
- **Gemini Nano Banana (`gemini-nano-banana-2.1` / `gemini-3-pro-image`)** or **Kling AI MCP** if requested
- **User-uploaded historical photos / paintings / custom artwork** (great for modern biographies, business/tech stories, or screenshots!)

Always save raw generated assets to `<project>/assets/raw/` and processed transparent PNG cutouts to `<project>/assets/cutouts/`, and background plates to `<project>/assets/plates/`.

---

## 2. Era-Pure Background Plate Prompts

**Critical rule:** Every building, bridge, streetlamp, road surface, vehicle, weapon, and furnishing MUST strictly belong to the story's exact year & region.

### Template — Exterior / Interior Scene Plate
```text
Photorealistic cinematic film still of [EXACT LOCATION & ERA, e.g., 1807 French country hunting estate meadow with stone manor in distance / 1324 bustling medieval Cairo spice market with sandstone arches], [LIGHTING: golden morning sunlight / warm torchlit interior / cool moonlit cobblestone street], rich cinematic depth of field, slightly soft distant background ready for foreground compositing, [9:16 vertical OR 16:9 widescreen] framing. STRICT: empty scene, NO people, NO animals, NO text, NO logos, NO modern buildings, NO power lines, NO asphalt, NO modern cars.
```

### Template — Overhead Tactical Parchment Map Plate
```text
Top-down flat-lay photorealistic photograph of an aged weathered [ERA] parchment map resting on a dark rustic wooden strategy table, subtle brass compass edge and candlelit warm vignette at outer corners, clean uncluttered parchment terrain in center showing [REGION GEOGRAPHY, e.g. Northern Italy / West Africa Sahara trade route / Eastern France]. STRICT: NO text, NO letters, NO city names, NO red arrows, NO pins, NO hands, completely blank geographic coastline/terrain ready for animated map overlays. [9:16 vertical OR 16:9 widescreen].
```

---

## 3. Cutout Character & Prop Prompts (Green vs. Magenta Screen!)

**Pro Upgrade:** If a character wears **green clothing** (medieval ranger, military olive uniform, botanical prop, forest foliage), use **pure magenta `#FF00FF`** instead of `#00FF00`! `prepare_cutout.py --mode auto` automatically detects BOTH `#00FF00` and `#FF00FF` and runs matching spill suppression!

### Template — Character Pose Cutout (Generate 2–3 Poses per Lead Character)
```text
Photorealistic full-body studio photograph of [CHARACTER & EXACT PERIOD COSTUME, e.g. 1807 Napoleon Bonaparte in navy imperial bicorne hat, white breeches, gold-epaulette coat], [POSE: standing smugly with one hand tucked in coat / gesturing dramatically while shouting / running backward in sheer panic with arms flailing], centered with full head and boots cleanly inside frame, face fully unobstructed looking slightly toward camera, crisp neutral studio lighting, isolated on a completely flat uniform pure chroma green (#00FF00) background [OR pure magenta (#FF00FF) if wearing green]. STRICT: NO floor shadow, NO gradient backdrop, NO props touching edges, NO text, NO cartoon eyes (keep natural realistic face so crisp animated cartoon eyes composite cleanly over it).
```

### Template — Hero Prop or Foreground Occlusion Cutout
```text
Photorealistic isolated studio photograph of [ERA-ACCURATE PROP, e.g. wooden 1800s rabbit cage / ornate gilded medieval oak bucket / 1925 brass Eiffel Tower blueprint scroll / dark silhouetted foreground oak tree branch], centered with clean margins on a completely flat uniform pure chroma green (#00FF00) [or pure magenta (#FF00FF) for green leaves/bushes] background. STRICT: NO shadow on floor, NO backdrop gradient, NO text.
```

---

## 4. Cutout Keying & ±1px Face Calibration Workflow (MANDATORY BEFORE RENDERING)

### Step A — Key Every Character & Prop Cutout
```bash
python "<skill-dir>/scripts/prepare_cutout.py" "<project>/assets/raw/napoleon_smug.png" \
  -o "<project>/assets/cutouts/napoleon_smug.png" --mode auto
```
- Use `--fill-all-holes` if white fur/lace inside the character silhouette ever gets punched out.
- Use `--mode rembg` if `rembg` is installed and you are cutting out a real-world historical photograph with a busy background.

### Step B — Generate 3x Face Coordinate Grid
```bash
python "<skill-dir>/scripts/calibrate_face.py" "<project>/assets/cutouts/napoleon_smug.png" \
  -o "<project>/assets/qc/napoleon_smug_grid.png"
```
Inspect `napoleon_smug_grid.png` with `read_file` and read off the exact original pixel coordinates:
- `le`: `[x, y]` center of the viewer's-left eye
- `re`: `[x, y]` center of the viewer's-right eye
- `mo`: `[x, y]` center of the mouth
- `r`: base eye radius (typically **~22–28% of the inter-eye distance** for viral punchy comic eyes!)
- `angle`: head tilt in degrees (usually `0`, or `-15..+15` for tilted heads)

### Step C — Visually Verify All 6 Moods Side-by-Side
```bash
python "<skill-dir>/scripts/calibrate_face.py" "<project>/assets/cutouts/napoleon_smug.png" \
  --face "232,186,306,186,269,258,22,0" \
  -o "<project>/assets/qc/napoleon_smug_preview.png"
```
Inspect `napoleon_smug_preview.png` with `read_file`. Confirm:
- Both cartoon eyes cover the photo's natural eyes cleanly with ZERO double-eye peeking.
- Mouth sits cleanly on the mouth area (not overlapping the nose or chin edge).
- Floating ink eyebrows sit cleanly on the forehead without colliding with hats/helmets (if a low hat brim blocks brows, set `"eyebrows": false` on that character!).

---

## 5. Scene Composition & Variety Checklist

- **Unique angle/scene per beat:** Never hold the same static background across consecutive beats without a major framing/insert/angle change.
- **3-plane depth:** Drop at least one softly blurred foreground occlusion layer (`occlusion: [...]`) on hero outdoor/crowd beats to create instant cinematic 2.5D parallax.
- **Lighting tint match:** Match `actor.tint` to the plate!
  - Sunny outdoor / candlelight / tavern: `{"warm": 0.25}`
  - Night / moonlight / snow / prison: `{"cool": 0.30, "dark": 0.12}`
  - Vintage archival flashback: `{"desat": 0.45, "warm": 0.15}`
- **Safe zones:**
  - `9:16` Shorts/TikTok/Reels: Keep captions around `y_frac: 0.70–0.73` and keep key faces between `y: 0.20–0.65` so bottom UI text and right-side like/comment icons never obscure eyes or captions.
  - `16:9` YouTube: Keep captions at `y_frac: 0.85–0.88` and use wider horizontal actor blocking (`x: 0.28` vs `x: 0.72` for two-character banter!).
