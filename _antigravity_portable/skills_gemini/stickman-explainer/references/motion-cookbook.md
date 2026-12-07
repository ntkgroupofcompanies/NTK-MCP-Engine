# STICKMAN EXPLAINER — Motion Engine Cookbook & Multi-Pose Choreography

The renderer (`scripts/render_scene.py`) automatically injects `stickman.css`, `stickman.js`, and `window.__SE_VO_META`. **Never link them manually in your scene HTML.**

## Responsive Sizing Rules
- `1rem` = `shortSide / 48` in `16x9` landscape (22.5px at 1080p) and `width / 40` in `9x16` portrait (27px at 1080×1920).
- Size ALL layout coordinates, fonts, cards, and characters in `rem` or `%`.
- Use `.landscape-only` and `.portrait-only` helper classes for format-specific SVG arrows!
- Leave bottom `12%` clear in `16x9` (and `16%` in `9x16`) for the auto-synced `#se-captions` pill.

---

## Multi-Pose Choreography API (`v2.0`)

First copy the character's 6 aligned poses into your project folder:
```bash
python "<skill-dir>/scripts/copy_character_poses.py" finance-blue-tie --to "<project>/characters"
```
Then pass the printed `poses` map directly into `SE.char(...)`. Every pose is preloaded automatically and swaps at the exact same scale and foot/waist baseline with zero flicker!

```js
SE.scene({
  duration: 14.0,          // Auto-extends to voiceover.json duration + 0.45s!
  theme: "whiteboard",     // whiteboard | paper-sketch | chalkboard | dark-neon | corporate-cyan | pop-comic
  captions: true,          // Auto karaoke captions from voiceover.json
  build(SE) {
    SE.beat("#beat1", 0.0, 4.6);
    SE.beat("#beat2", 4.6, 9.2);
    SE.beat("#beat3", 9.2, 14.0);

    const FINANCE_POSES = {
      welcome:         "../characters/finance-blue-tie/welcome.png",
      "point-left":    "../characters/finance-blue-tie/point-left.png",
      "present-right": "../characters/finance-blue-tie/present-right.png",
      think:           "../characters/finance-blue-tie/think.png",
      compare:         "../characters/finance-blue-tie/compare.png",
      "chart-demo":    "../characters/finance-blue-tie/chart-demo.png",
    };

    // Full-body presenter on the right side pointing left at the headline, then revealing chart
    const host = SE.char("#host1", {
      enterAt: 0.15,
      enterType: "hop",    // pop | hop | slideLeft | slideRight | drop
      enterDur: 0.6,
      idle: true,
      talkSync: true,
      poses: FINANCE_POSES,
      initialPose: "welcome",
    });

    host.pose(1.3, "point-left")   // Points directly at the headline on the LEFT!
        .pointPulse(1.4, 0.4)
        .pose(3.0, "think")        // Curious chin-touch on rhetorical question
        .nod(3.4, 2, 0.55);

    // For waist-up characters (#5 Storytime Doodle, #7 Dark Shadow, #11 Mr. Bean):
    // SE.char("#bean", { waistUp: true, enterType: "slideUp", poses: BEAN_POSES, initialPose: "welcome" });

    // Camera choreography
    SE.cam.zoom(1.3, 1.06, -2, -0.8, 0.65)
          .zoom(4.5, 1.0, 0, 0, 0.4)
          .shake(6.2, 0.75, 0.24);

    // Text, charts, stamps & SVG doodles
    SE.wordRise("#title1", 0.3, { stagger: 0.08 });
    SE.popIn("#beat2 .se-card", 4.8, { stagger: 0.18 });
    SE.stamp("#myth-stamp", 6.2, { rot: -6 });
    SE.countUp("#big-num", 0, 298000, 5.2, 1.4, { prefix: "$" });
    SE.drawPath("#arrow1", 1.5, 0.5);
    SE.barsIn("#chart1", 6.2, { stagger: 0.22 });

    // Procedural SFX synced to hits & pose swaps
    SE.sfx("boing", 0.15, 0.5);
    SE.sfx("pop", 1.3, 0.45);
    SE.sfx("impact", 6.2, 0.6);
    SE.sfx("ding", 6.8, 0.55);
  }
});
```

---

## Beat-to-Pose Composition Playbook

| Explainer Beat | Layout | Character Placement | Pose Key |
|---|---|---|---|
| **1. Hook / Intro** | Headline left + Host right | Right | `welcome` → `point-left` |
| **2. Presenting a Concept / Card** | Host left + Card/Diagram right | Left | `present-right` |
| **3. Curiosity Question ("Why?")** | Big question centered/left + Host side | Either | `think` |
| **4. Myth vs Fact / A vs B** | Card A left + **Host center** + Card B right | **Center** | `compare` |
| **5. Big Takeaway / Climax** | Stat/Chart or Bold Takeaway + Host | Side or Center | Character's **signature pose** (`key-idea`, `atom-model`, `phone-demo`, `strategy`, `surprised`, `dumbbell-curl`, `point-to-viewer`, `thumbs-up`, `chart-demo`, `recap`, `comic-reveal`) |
| **6. Deadpan Comedy Beat** | Reaction cutaway | Center/Side | `#1 unimpressed` or `#11 comic-reveal` |

---

## Hand-Drawn SVG Doodle Snippets
Drop inside any `<section class="beat">` with `class="se-svg landscape-only"` and animate with `SE.drawPath("#my-arrow", t, 0.5)`:
- **Curved Arrow**: `<svg class="se-svg landscape-only" viewBox="0 0 1920 1080"><path id="my-arrow" d="M 880 560 Q 1020 420 1160 470 M 1135 445 L 1165 472 L 1130 492" fill="none" stroke="var(--accent2)" stroke-width="10" stroke-linecap="round" stroke-linejoin="round"/></svg>`
- **Marker Circle**: `<svg class="se-svg landscape-only" viewBox="0 0 1920 1080"><path id="my-circle" d="M 420 340 C 560 290, 740 310, 760 410 C 780 510, 560 540, 410 490 C 310 455, 320 365, 435 335" fill="none" stroke="var(--accent2)" stroke-width="9" stroke-linecap="round"/></svg>`
- **Big Checkmark**: `<path id="chk" d="M 20 60 L 50 92 L 110 20" fill="none" stroke="var(--good)" stroke-width="14" stroke-linecap="round" stroke-linejoin="round"/>`
