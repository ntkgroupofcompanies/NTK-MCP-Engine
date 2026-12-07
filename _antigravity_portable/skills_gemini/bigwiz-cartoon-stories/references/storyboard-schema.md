# Storyboard JSON Schema Reference — BigWiz Cartoon Stories

Every video is driven by a single human-editable **`storyboard.json`** file. To tweak ANY beat, expression, caption highlight, camera move, SFX, or map pin, edit the JSON and re-render in seconds without writing new Python code.

---

## Top-Level Structure

```json
{
  "title": "Story Title",
  "channel": "clean_9x16",
  "format": "9x16",
  "fps": 24,
  "voiceover": "audio/voiceover.json",
  "audio": {
    "music": "historical_jaunt",
    "music_file": null,
    "music_gain_db": -17.0,
    "sfx_gain_db": -2.0,
    "duck_music": true
  },
  "captions": {
    "enabled": true,
    "style": "bigwiz_pop",
    "y_frac": 0.72,
    "accent_color": "#FFD400",
    "highlight_words": ["NAPOLEON", "3,000", "RABBITS"]
  },
  "branding": {
    "intro_badge": null,
    "end_card": null
  },
  "characters": { ... },
  "dialogue_spans": [ ... ],
  "sfx": [ ... ],
  "beats": [ ... ]
}
```

### Channel Presets (`channel`)
| Preset | Default Format | Default Caption Style | Notes |
|---|---|---|---|
| `clean_9x16` | `9x16` (1080×1920) | `bigwiz_pop` (`y=0.72`) | Clean unbranded Shorts/Reels/TikTok (default) |
| `clean_16x9` | `16x9` (1920×1080) | `subtle_doc` (`y=0.87`) | Clean unbranded YouTube long-form |
| `nyarkowiz_9x16` | `9x16` | `bigwiz_pop` (`y=0.71`) | NYARKOWIZ Shorts channel preset |
| `bigwiz_media_16x9` | `16x9` | `subtle_doc` (`y=0.87`) | BigWiz Media YouTube preset |
| `bigwiz_tv_16x9` | `16x9` | `karaoke_pill` (`y=0.84`) | BIGWIZ TV editorial preset |

### Optional Clean Branding (`branding`)
Leave `intro_badge: null` and `end_card: null` for 100% clean videos. When requested, enable either:
```json
"branding": {
  "intro_badge": {"text": "BIGWIZ MEDIA", "dur": 2.4},
  "end_card": {"text": "SUBSCRIBE TO BIGWIZ MEDIA", "dur": 2.2}
}
```

### Caption Styles (`captions.style`)
- `bigwiz_pop`: Bold Impact single-word pop-in with BigWiz yellow (`#FFD400`) on `highlight_words` & numbers, red (`#FF3E3A`) on dramatic words & exclamations, razor-sharp black outline.
- `classic_word`: Pure white bold single-word pop-in.
- `karaoke_pill`: 3-word centered dark translucent pill where the currently spoken word glows in `accent_color`.
- `subtle_doc`: Clean 16:9 YouTube bottom-third phrase subtitle bar.

---

## `characters` Registry
Define each transparent PNG cutout pose once with its calibrated face coordinates:
```json
"characters": {
  "lead_smug": {
    "image": "assets/cutouts/lead_smug.png",
    "face": {"le": [232, 186], "re": [306, 186], "mo": [269, 258], "r": 22, "angle": 0},
    "eyebrows": true,
    "is_animal": false
  },
  "rabbit_army": {
    "image": "assets/cutouts/rabbit.png",
    "face": null,
    "is_animal": true
  }
}
```
- **`is_animal: true`** guarantees the engine NEVER puts a talking mouth on animals/creatures.
- **`face: null`** renders the cutout as-is without cartoon face overlay.

---

## `dialogue_spans` (Dialogue-Only Lip-Sync!)
Explicitly declare ONLY the exact timestamps where a character speaks a quoted line in the audio. Characters NEVER lip-sync during narrator voiceover!
```json
"dialogue_spans": [
  {"char": "napoleon", "start": 3.42, "end": 4.65, "line": "Bring me rabbits!"}
]
```
*(Match `"char"` to an actor's `"id"` or `"asset"` name.)*

---

## `beats` Array
Each beat covers `[start, end)` seconds with its own background plate, camera move, grade, actors, props, inserts, foreground occlusion, and optional beat-local `sfx`:

### Camera (`beat.camera`)
- `move`: `"push_in"` | `"pull_out"` | `"pan_left"` | `"pan_right"` | `"drift"` | `"snap_zoom"` | `"static"`
- `start_scale`, `end_scale`: e.g. `1.02` → `1.12`
- `pan_x`, `pan_y`: normalized fraction of frame width/height (e.g. `-0.06` to `0.06`)
- `angle`: subtle static dutch tilt degrees (e.g. `-2.5` or `3.0`)
- `shake`: list of subtle impact micro-shakes (`amp` clamped to `2..10px` for tasteful punch):
  `[{"t": 0.4, "dur": 0.24, "amp": 6.0}]`

### Transitions (`beat.transition_in`)
- `type`: `"cut"` | `"radial_zoom_blur"` | `"whip_left"` | `"whip_right"` | `"flash_white"` | `"fade_black"`
- `duration`: `0.15–0.28` seconds

### Color Grade (`beat.grade`)
- `{"sepia": 0.08, "warm": 0.15, "cool": 0.0, "vignette": 0.48, "grain": 0.025}`

### Actors (`beat.actors[]`)
- `id`: logical character name (matched by `dialogue_spans`)
- `asset`: key from `characters`
- `x`, `y`, `x_end`, `y_end`: normalized `0.0..1.0` canvas coordinates (`0.5, 0.62` = centered midground)
- `scale`: relative size (`1.0` ≈ 66% canvas height in 9:16, 78% in 16:9)
- `flip_x`: mirror horizontally (`true`/`false`)
- `enter`: `"none"` | `"hop_in"` | `"pop_in"` | `"slide_left"` | `"slide_right"` | `"rise_up"`
- `idle`: `true` (organic breathing & sway)
- `shadow`: `true` (soft elliptical contact shadow beneath character)
- `tint`: `{"warm": 0.0, "cool": 0.0, "dark": 0.0, "desat": 0.0}`
- `mood`: one of **14 expressions**:
  `neutral`, `smug`, `laugh`, `panic`, `worried`, `angry`, `furious`, `deadpan`, `shocked`, `scheming`, `crying`, `confused`, `impressed`, `whisper`
- `look_dx`, `look_dy`: pupil gaze `-1.0..+1.0`
- `mood_changes`: `[{"t": 1.4, "mood": "panic"}]` (beat-local seconds)
- `asset_swaps`: `[{"t": 1.4, "asset": "lead_running"}]` (mid-beat pose switch!)
- `comic_fx`: `[{"type": "sweat_drop", "t": 0.6, "dur": 1.5, "ox": 0.24, "oy": -0.34, "scale": 1.0}]`
  - Types: `sweat_drop`, `shock_lines`, `anger_vein`, `exclamation`, `question`, `lightbulb`, `sparkles`, `tear_stream`
- `speech_bubble`: `{"text": "RETREAT!", "t": 0.5, "dur": 1.4, "ox": 0.0, "oy": -0.45, "tail": "down-left"}`

### Animated Inserts (`beat.inserts[]`)
1. **`tactical_map`**:
   ```json
   {
     "type": "tactical_map",
     "pins": [{"x": 0.48, "y": 0.50, "label": "PARIS 1807", "t": 0.2, "color": "red"}],
     "routes": [{"points": [[0.24, 0.70], [0.42, 0.56], [0.64, 0.44]], "t": 0.4, "dur": 1.0, "color": "red", "dashed": true}],
     "stamps": [{"text": "FAILED!", "x": 0.52, "y": 0.48, "t": 1.4, "color": "red", "angle": -14}]
   }
   ```
2. **`newspaper`**:
   ```json
   {"type": "newspaper", "t": 0.15, "masthead": "THE PARIS CHRONICLE", "date": "JULY 1807", "headline": "EMPEROR FLED FROM BUNNIES", "subhead": "Thousands of tame rabbits storm the field", "x": 0.5, "y": 0.42, "angle": -3}
   ```
3. **`stat_card`**:
   ```json
   {"type": "stat_card", "t": 0.15, "from": 0, "to": 3000, "suffix": "", "label": "HUNGRY RABBITS", "count_dur": 1.0, "x": 0.5, "y": 0.25, "accent": "#FFD400"}
   ```
4. **`lower_third`**:
   ```json
   {"type": "lower_third", "t": 0.1, "dur": 2.4, "name": "NAPOLEON BONAPARTE", "role": "Emperor of the French"}
   ```

---

## Built-In Audio Catalog (`audio_fx.py`)
- **Music Moods (`audio.music`):** `historical_jaunt`, `sneaky_scheme`, `epic_march`, `quirky_doc`, `suspense_dark`, `modern_story`, or `null` (or provide `"music_file": "audio/custom.mp3"`).
- **28+ Procedural SFX (`sfx[].name`):**
  `pop`, `boing`, `whoosh`, `whip`, `swoosh_up`, `swoosh_down`, `slide_whistle`, `impact`, `boom`, `cannon`, `musket`, `explosion`, `sword_clash`, `stamp`, `suspense_sting`, `pin_drop`, `paper_flip`, `coin_clink`, `cash_register`, `glass_clink`, `clock_tick`, `war_drum`, `drum_roll`, `water_splash`, `ding`, `sparkle`, `buzzer`, `record_scratch`, `comic_rimshot`, `sad_trombone`
  *(Or pass `"file": "audio/my_sfx.wav"` on any cue to mix your own recorded SFX file!)*
