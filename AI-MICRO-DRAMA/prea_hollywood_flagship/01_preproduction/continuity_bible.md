# Continuity Bible — PREA Enterprise ("THE UNSEEN")

## 1. Cast & Visual Reference Locks (All from NTK's `images/` Library)

| Role | Name | Master Reference File | Appearance & Wardrobe Lock | Appearances |
| :--- | :--- | :--- | :--- | :--- |
| **Owner / CEO** | **PREA (CEO)** | `02_references/characters/ceo_prea_portrait.png` & `ceo_prea_full.png` | Radiant young Nigerian woman, glossy curly black bob with side-braided cornrow accent, diamond stud earrings, dainty pendant necklace, royal-blue tie-neck executive blouse & cream tailored trousers | Shots 05, 10, 11 |
| **Lead Advertiser / Host** | **Clara (Advertiser)** | `02_references/characters/advertiser_host.jpg` | Confident Nigerian spokesperson, shoulder-length wavy black hair, bold white-framed cat-eye glasses, tailored royal-blue blazer over matching royal-blue top, gold collar necklace, silver wristwatch | Shots 04, 06 (VO), 10, 12 |
| **Tech / App Client** | **David** | `02_references/characters/client_david_app.jpg` | Sharp young Nigerian startup founder, low-cut fade, neat full short beard, fitted dark charcoal crew-neck / smart dark overshirt | Shots 01, 07 |
| **Beauty / Cosmetics Client** | **Amaka** | `02_references/characters/client_amaka_makeup.jpg` | Striking young Nigerian woman with sleek natural hair updo; bare natural face in dark top (Shot 02) → luminous editorial red-carpet glam makeup & warm spotlight (Shot 06) | Shots 02, 06 |
| **AI Training Client** | **Zainab** | `02_references/characters/client_zainab_ai.png` | Warm intelligent Nigerian business lead, long black box braids, olive ribbed knit cardigan over rust/terracotta top | Shots 03, 08 |
| **Promo Video Client** | **Chief Mrs. Adeyemi** | `02_references/characters/client_adeyemi_promo.png` | Distinguished Nigerian brand matriarch in vibrant red-and-gold Ankara dress, sculpted matching gele headwrap, gold pendant & earrings | Shot 09 |

## 2. Cinematography & Color Language (Hollywood Movie Aesthetic)
- **Palette:** Deep midnight navy & slate-teal shadows paired with warm amber/tungsten practical highlights and clean skin tones (35mm anamorphic film look, subtle atmospheric haze, natural film grain).
- **Camera Movement Continuity:** Every shot features smooth motivated Steadicam or dolly motion so `0.45s` `xfade` transitions (`smoothleft`, `smoothright`, `dissolve`, `fadeblack`) glide seamlessly without jar or strobe.

## 3. Audio Separation Lock (STRICT)
- **Google Flow (Omni 1.2 Flash):** Prompted on every shot with *"Audio: clean close-mic spoken dialogue and subtle realistic room tone only. STRICTLY NO background music, NO soundtrack, NO score."*
- **Google Colab Pro (`NTK_AI_Studios`):**
  - Separate Hollywood orchestral-hybrid instrumental score (`04_audio/music/prea_hollywood_score.wav`) via Studio #11 (`MiniMax-Music3`).
  - 7 separate 44.1 kHz transition & scene SFX (`04_audio/sfx/sfx_01..07.wav`) via Studio #13 (`MMAudio large_44k_v2`).

## 4. Brand & Logo Lock
- **Primary End-Card Logo:** `02_references/logos/prea_logo_wide.png` (wide monogram + `"PREA Enterprise"` wordmark) + subtle badge accent `prea_logo_seal.png`.
- **Verified Contact Text (Composited via FFmpeg, never AI-rendered in pixels):**
  - `PREA ENTERPRISE`
  - `Multiple Services. One Purpose.`
  - `Beauty • Apps & Websites • AI Training • Promotional Films`
  - `preaenterprise.com` | `WhatsApp: 07069722864`
