# STICKMAN EXPLAINER — Built-in Character & 66-Pose Roster (v2.0)

Every one of the **11 built-in characters** includes **6 aligned `768×768` transparent PNG poses** (66 poses total, plus 2 bonus original cutouts for `#1 Paint-Style Tan Stickman`) — designed so swapping poses at the same scale and position keeps the presenter locked in place with zero jitter!

- **Visual Character Picker**: `<skill-dir>/resources/characters/roster_sheet.png`
- **Full 3-Page 66-Pose Visual Guide PDF**: `<skill-dir>/resources/characters/BigWiz_Explainer_Pose_Guide.pdf`
- **6-Pose Prompt Recipe (for custom uploads)**: `<skill-dir>/resources/characters/Pose_Directions.txt`
- **Machine-Readable Manifest**: `<skill-dir>/resources/characters/roster.json`
- **One-Command Pose Copier**:
  ```bash
  python "<skill-dir>/scripts/copy_character_poses.py" <slot-or-id> --to "<project>/characters"
  ```

---

## Standard 5 Poses Shared by Every Character (Viewer's Perspective)

| Pose Key | Action | Where to Place Character & Graphics |
|---|---|---|
| `welcome` | Open-hand friendly wave | Center or side — opening hook / greeting |
| `point-left` | Extended index finger pointing to **viewer's LEFT** | Place character on **RIGHT**, graphic/headline on **LEFT** |
| `present-right` | Open palm-up display shelf toward **viewer's RIGHT** | Place character on **LEFT**, card/chart on **RIGHT** |
| `think` | Head tilted, hand on chin | Any side — rhetorical question, mystery, "Wait—why?" |
| `compare` | Both palms up balancing two sides | Place character in **CENTER**, Option A on left & Option B on right |

---

## All 11 Built-in Characters + Signature 6th Pose (+ Slot #12 Custom Upload)

| Slot | ID | Name | Framing | Signature Pose Key (`Label`) | Bonus Poses | Recommended Theme | Best Topics |
|---:|---|---|---|---|---|---|---|
| **1** | `paint-stickman` | **Paint-Style Tan Stickman** | Full body | `key-idea` *(One idea)* | `neutral`, `unimpressed` | `whiteboard` | Everyday psychology, dry humor, relatable explainers |
| **2** | `professor-einstein` | **Professor Einstein Stickman** | Full body | `atom-model` *(Atom model)* | — | `chalkboard` | Science, physics, history, myth-busting |
| **3** | `casual-pointer` | **Casual Cartoon Guy** | Full body | `phone-demo` *(Phone demo)* | — | `pop-comic` | Tech, AI tutorials, apps, step-by-step guides |
| **4** | `noir-suit` | **Noir Executive Silhouette** | Full body | `strategy` *(Next step)* | — | `corporate-cyan` | Business strategy, economics, geopolitics, Vox-style |
| **5** | `storytime-doodle` | **Storytime Doodle** | **Waist-up** (`waistUp: true`) | `surprised` *(Plot twist)* | — | `whiteboard` | Storytime, plot twists, relatable awkward lessons |
| **6** | `gym-stickman` | **Gym Whiteboard Stickman** | Full body | `dumbbell-curl` *(Dumbbell curl)* | — | `whiteboard` | Fitness, habits, discipline, health |
| **7** | `dark-shadow` | **Dark Shadow Pointer** | **Waist-up** (`waistUp: true`) | `point-to-viewer` *(Direct address)* | — | `dark-neon` | Dark psychology, mindset, hard truths, viral hooks |
| **8** | `hoodie-cap` | **Hoodie & Cap Cartoon** | Full body | `thumbs-up` *(Thumbs up)* | — | `pop-comic` | YouTube Shorts, TikTok trivia, pop culture |
| **9** | `finance-blue-tie` | **Finance Blue-Tie Stickman** | Full body | `chart-demo` *(Chart demo)* | — | `whiteboard` | Personal finance, investing, crypto, business math |
| **10** | `paper-gold-tie` | **Paper-Sketch Gold-Tie Stickman** | Full body | `recap` *(Recap)* | — | `paper-sketch` | Video essays, philosophy, economics, warm stories |
| **11** | `mr-bean-meme` | **Mr. Bean (Bonus Meme Presenter)** | **Waist-up** (`waistUp: true`) | `comic-reveal` *(Comic reveal)* | — | `pop-comic` | Comedy cutaways, ironic reveals, meme punchlines |
| **12** | `custom-upload` | **Upload Your Own Character** | Auto | Prepared via `prepare_character.py` | Optional 6-pose sheet via `Pose_Directions.txt` | Any | Any custom mascot, stickman, or avatar |

---

## Waist-Up Framing Rule (`#5`, `#7`, `#11`)
For `Storytime Doodle`, `Dark Shadow Pointer`, and `Mr. Bean`, all 6 poses share a clean horizontal waist crop:
- Pass `waistUp: true` to `SE.char("#host", { waistUp: true, ... })` (automatically hides the foot ground shadow).
- Position their container flush to the bottom edge of the stage (or flush above the caption bar / behind a bottom card border) so the waist crop looks intentional like a broadcast presenter!

## Mixing Multiple Characters
Pair any two built-in characters for instant dialogue energy:
- **Student + Professor**: `#1 Paint-Style Tan Stickman` (`think` / `unimpressed`) + `#2 Professor Einstein` (`present-right` / `atom-model`).
- **Finance + Comedy Punchline**: `#9 Finance Blue-Tie` (`chart-demo`) + `#11 Mr. Bean` popping up with `comic-reveal`.
- **Storytime + Dark Truth**: `#5 Storytime Doodle` (`surprised`) + `#7 Dark Shadow Pointer` (`point-to-viewer`).
