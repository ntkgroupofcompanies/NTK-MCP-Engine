# Project Operating Intelligence — NTK MCP

> **Scope:** Project-specific operational standard for `NTK MCP` (`c:\Users\NTK\Projects\NTK MCP`). Complements the global NTK Operating Standard (`~/.gemini/config/AGENTS.md`).

---

## A. Project Identity
- **Project Name:** NTK MCP
- **Purpose:** Workspace and reference hub for NTK's Antigravity 2.0 Model Context Protocol (MCP) server integrations, authentication hygiene, and BrowserOS neo automation routing.
- **Primary Users:** NTK (local engineering & AI workflows across Antigravity 2.0)
- **Current Phase:** Active Configuration
- **Latest Verified Milestone:** 2026-11-27 — Configured official Google Colab MCP (`https://colaboratory.googleapis.com/mcp`) via auto-refreshing OAuth2 stdio bridge (`colab_mcp_bridge.py`), Hugging Face MCP (`https://huggingface.co/mcp?login`), Kaggle MCP, and BrowserOS neo (`http://127.0.0.1:9010/mcp`, profile `FEAICCWS`).
- **Authoritative Source References:**
  - Global Antigravity MCP config: `~/.gemini/config/mcp_config.json` (`C:\Users\NTK\.gemini\config\mcp_config.json`)
  - Global Operating Standard: `~/.gemini/config/AGENTS.md` (`C:\Users\NTK\.gemini\config\AGENTS.md`)
  - Antigravity MCP Docs: `https://antigravity.google/docs/mcp.md`
  - BrowserOS neo runtime config: `C:\Users\NTK\AppData\Local\BrowserClaw\User Data\.browseros\config.json`

---

## B. Configured MCP Servers (`~/.gemini/config/mcp_config.json`)
| Server Key | Transport / Endpoint | Auth / Profile State | Purpose |
| :--- | :--- | :--- | :--- |
| `huggingface` | Streamable HTTP (`https://huggingface.co/mcp?login`) | Antigravity OAuth 2.0 PKCE (CIMD/DCR) — tokens cached locally in `~/.gemini/antigravity/mcp_oauth_tokens.json` after clicking **Authenticate** | Hub search/details (models, datasets, Spaces, papers), docs search, repos/buckets, HF Jobs, enabled MCP Spaces |
| `browseros-neo` | Streamable HTTP (`http://127.0.0.1:9010/mcp` proxy -> `9210` server) | Live local browser session; Default loaded profile `FEAICCWS` (`browserProfileId: DFBFA0779A8F5A60FA89F7463C8E7018`, signed into Hugging Face as `feaiccws`) | Browser-authenticated Hugging Face UIs, gated repo approvals, `/settings/mcp` toggles, Gradio/Space UIs, OAuth consent |
| `playwright` | Stdio (`npx -y @playwright/mcp@latest --browser chrome --headless --isolated`) | Ephemeral isolated browser | Automated reproducible browser QA without personal logins |
| `kaggle` | Streamable HTTP (`https://www.kaggle.com/mcp`) | Configured Authorization header in local `~/.gemini/config/mcp_config.json` | Kaggle competitions, datasets, models, and notebooks |
| `colab` | Stdio bridge (`colab_mcp_bridge.py` -> `https://colaboratory.googleapis.com/mcp`) | Agentic OAuth 2.0 client in GCP project `ntk-note` (`colaboratory.googleapis.com` enabled); auto-refreshing tokens in `~/.gemini/config/colab_mcp_oauth.json` | Google Colab Pro runtimes, sessions, hardware specs, and remote Python execution |

---

## C. Environment & Verification Notes
- **Selected Environment:** Native Windows + Antigravity 2.0 App
- **BrowserOS neo Port Mapping (Verified):** BrowserClaw `0.52.1.1` listens on `proxy: 9010` (`/mcp`), `server: 9210` (`/mcp`), and `cdp: 9110`. Port `9200` is not active on this machine; keep `browseros-neo` pointed to `http://127.0.0.1:9010/mcp`.
- **Token / Secret Policy:**
  - Never hardcode or commit raw `HF_TOKEN` values into any repository or tracked config file.
  - Default authentication for `huggingface` uses `?login` OAuth PKCE (Hugging Face advertises both `client_id_metadata_document_supported: true` and DCR `/oauth/register`).
  - If non-interactive headless auth is ever needed via a local-only untracked override, pass `"headers": { "Authorization": "Bearer <HF_TOKEN>" }` against `https://huggingface.co/mcp` without committing the file.

---

## D. Hugging Face vs. BrowserOS Neo Routing Workflow

Use the lightest, most direct tool for each task:

| Task Type | Use `huggingface` MCP Directly | Use `browseros-neo` (`FEAICCWS`) |
| :--- | :---: | :---: |
| Search/inspect models, datasets, Spaces, papers, or HF docs | Yes | No |
| Read/write Hub repos, Storage Buckets, or manage HF Jobs | Yes (after OAuth) | Fallback only |
| Run MCP-enabled Spaces toggled on in `/settings/mcp` | Yes (after OAuth) | No |
| Authorize Antigravity's Hugging Face OAuth sign-in / consent screen | — | Yes |
| Toggle built-in tools & MCP Spaces at `https://huggingface.co/settings/mcp` | No | Yes |
| Accept gated model/dataset terms or licenses | No | Yes |
| Interact with non-MCP Gradio/Streamlit/Docker Space UIs or verify visual output | No | Yes |
| Account actions (Access Tokens, Billing/PRO/ZeroGPU quota, Orgs, Webhooks) | No | Yes |

### BrowserOS Neo Session Checklist for Hugging Face
1. Call `browser_target` (`action="get"`) to confirm the active profile is `FEAICCWS` (or `browser_target` `action="set"`, `name="FEAICCWS"` after `browser_profiles` `action="list"`/`"load"` if another profile was selected).
2. Call `name_session` with a concise 2–3 word task label before opening tabs.
3. Open a new tab with `tabs` (`action="new"`) for exploratory tasks so existing user tabs stay intact, and clean up temporary agent tabs when finished.

---

## F. Compute Workflow: Kaggle / Colab → PC → (optional) Hugging Face
**Standing instruction from NTK (2026-11-27):** Antigravity runs this loop; NTK only approves.

1. **Pick compute:** Kaggle first (free weekly GPU ~30h / TPU 20h, resets Saturday 00:00 UTC). Colab Pro only for A100/L4/TPU v6e or when Kaggle quota is gone.
2. **Fast start (no searching/re-downloading):**
   - Kaggle: attach models/datasets as notebook **Inputs** (mounted read-only at `/kaggle/input/...`, ready instantly). Kaggle images already include `torch`/`transformers`.
   - Colab: VMs start empty each time. Use `HF_XET_HIGH_PERFORMANCE=1` for fast HF downloads, `load_dataset(..., streaming=True)` for datasets, and one setup cell for installs.
   - Auth: `HF_TOKEN` stored as a Kaggle Secret / Colab Secret. Never put it in notebook code.
3. **Run the test** via `kaggle` (`save_notebook`, `create_notebook_session`, `get_notebook_session_status`) or `colab` (`create_runtime`, `create_session`, `execute_code`).
4. **Download outputs to the PC:** `c:\Users\NTK\Projects\NTK MCP\download\<test-name>\` (Kaggle: `download_notebook_output`; Colab: return small files directly, large files via Kaggle/HF route with approval).
5. **Verify the files exist locally**, then **stop compute** (`colab` `delete_runtime` / `kaggle` `cancel_notebook_session`). Report, then move to the next test.
6. **Hugging Face push:** `push_to_hub=True` is pre-approved for saving **training checkpoints** to private HF repos (`100 GB` free). Ask NTK before publishing public models, datasets, or new Spaces. Free tier only: 100 GB private / 6.9 TB public storage, free CPU Spaces (2 vCPU / 16 GB), 5 min/day ZeroGPU usage.

---

## G. Video & Media Skill Integration (`stickman-explainer` & `bigwiz-cartoon-stories`)
- **Installed globally** (auto-discovered across all Antigravity workspaces):
  - `C:\Users\NTK\.gemini\config\skills\stickman-explainer` — `.venv\Scripts\python.exe` (`playwright` via system Chrome, `pillow`, `numpy`, `scipy`, `edge-tts`) + system `ffmpeg`/`ffprobe`.
  - `C:\Users\NTK\.gemini\config\skills\bigwiz-cartoon-stories` — `.venv\Scripts\python.exe` (`pillow`, `numpy`, `scipy`) + system `ffmpeg`/`ffprobe` + Windows fonts (`impact.ttf`, `arialbd.ttf`, `georgiab.ttf`).
- **NTK narration default:** Do **not** use Edge-TTS or Windows SAPI unless explicitly requested. Sync external audio narration (generated on Kaggle/Colab GPU TTS or provided directly by NTK) via `--audio <narration_file> --script-file <script.txt>` (`generate_voiceover.py` for stickman, `audio_pipeline.py --align auto` for cartoon stories), then render animation + procedural SFX (+ optional ducked music) over that narration.

---

## H. PreaBeauty Street Talk — Standing Production Standard
**Locked preferences from NTK (2026-12-05):**
1. **Constant Presenter Identity (Flexible Outfits):** Prea's face and identity stay **constant** across every video (default reference `c:\Users\NTK\Projects\NTK MCP\images\PREA\PREA Beauty.jpeg`), even when her **clothes/outfit change** via new presenter image(s) NTK supplies. Presenter introduces herself on camera at the start of every video as **"Prea on PreaBeauty Street Talk"** and announces the topic of the day.
2. **Topic-by-Topic Naming (No Episode Numbers):** Organize and title videos by **topic** (e.g., *Double Dating Wahala*), not *"Episode 1 / Episode 2"*.
3. **Agent Autonomy on Tone & Runtime:** Antigravity automatically selects the optimal Nigerian English / Pidgin mix, comedy intensity, and video length (`~34s` / `~42s` / `~55s`, staying `<= 60s` for Shorts/Reels/TikTok/single-clip WhatsApp Status) based on what best fits the chosen topic and audience.
4. **Spoken + On-Screen CTA & Brand Plug:** Prea must **both speak AND display on-screen** the subscribe/follow CTA, comment prompt (e.g., *"Comment who's the most wicked!"*), channel/handle name, and `preaenterprise.com` so viewers who miss spoken spelling still read it cleanly.
   - **Official Brand Links & Socials (growing list):**
     - Website: `https://preaenterprise.com`
     - Facebook: **Milago** (`https://www.facebook.com/people/Milago/61569557647914/`)
     - YouTube: **PreaBeauty** (`@PreaBeauty` — `https://www.youtube.com/@PreaBeauty`)
     - *(More socials pending from NTK — add here as provided.)*
5. **Pre-Production Prompt Gate:** Before starting each new `PreaBeauty Street Talk` video, **always ask NTK** for:
   - The **exact channel / handle** viewers should subscribe or follow to (until permanently locked here).
   - The **topic of the day** (and any scene, presenter-outfit, or interviewee reference image(s)).
6. **Multi-Image Scene Flow, Living Backgrounds & Flexible Interviewees:** NTK may provide **1 to 5+ reference images** showing how a scene unfolds anywhere in Lagos (street, marketplace, party, stepping off the street into someone's house or compound, etc.). Stitch those images into a cohesive scene around Prea, keep background crowds/extras **actively animated and alive** (passersby walking, market shoppers buying/selling—never static or empty), and either use NTK's supplied interviewee images or generate fitting interviewees naturally when NTK leaves that to Antigravity.
7. **Image-Driven Ambient Soundscape:** Always inspect the supplied scene image(s) first and match the **very faint** background ambient bed strictly to what is visibly in frame—never recycle a generic traffic bed blindly (e.g., marketplace → faint vendor calls & crowd chatter; party → very faint party music & mingling voices; quiet pedestrian/bicycle street → light footsteps, chatter & bicycle sounds with zero engine/car noise; main street with cars/lorries/trailers → faint heavy-vehicle rumble & distant horns; house/compound → subtle domestic/neighborhood ambiance).
8. **Production & Audio Standard:** Native `9:16` (`720x1280` -> `1080x1920 @ 30fps`) dialogue-only clips via Google Flow (`Omni 1.2 Flash`, `1G MOAY`, zero Flow music); exact integer-frame `xfade` whip-pans + uncompressed 48 kHz PCM `adelay` dialogue bus (`0.0 ms` cross-correlation verified lip-sync); very low sidechain-ducked background music (when appropriate for the scene) + image-matched faint ambient bed + comedy reaction SFX (reusable local stems stored at `AI-MICRO-DRAMA\preabeauty_street_talk_ep01\04_audio\`).

---

## E. Quality & Acceptance Gates
1. `~/.gemini/config/mcp_config.json` parses as valid JSON and preserves all pre-existing servers (`browseros-neo`, `playwright`, `kaggle`).
2. Zero raw `HF_TOKEN` secrets appear in workspace files or `mcp_config.json`.
3. `http://127.0.0.1:9010/mcp` responds `200 OK` to MCP `initialize` and `browseros-neo` reports profile `FEAICCWS` loaded and signed into `https://huggingface.co/` (`feaiccws`).
4. `https://huggingface.co/mcp?login` responds with `401` + valid OAuth Protected Resource Metadata (`https://huggingface.co/.well-known/oauth-protected-resource/mcp?login`), and `https://huggingface.co/mcp` responds `200 OK` to MCP `initialize`.
