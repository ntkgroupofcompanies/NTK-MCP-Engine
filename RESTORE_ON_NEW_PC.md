# NTK MCP — Restore Guide for Antigravity on a New Computer

> **For Antigravity on the new PC:** Read this file completely and execute Steps 1–4 automatically for NTK. Only ask NTK for passwords/browser sign-ins when needed.

---

## What This Repository Contains
This private repository (`ntkgroupofcompanies/NTK-MCP-Engine`) is the complete portable **brain, standards, formats, skills, studios, and folder skeleton** for NTK's `NTK MCP` workspace — with **zero heavy media files** and **zero plaintext secrets**.

- **Workspace Brain & Guides:** `AGENTS.md`, `WORKFLOW_GUIDE.md`, `colab_mcp_bridge.py`
- **AI Production Studios:** `NTK_AI_Studios/` (16 Colab Pro studios + master pipeline), `NTK_Kaggle_Studio/` (Kaggle T4 x2 master studio + manifests), `AI-MICRO-DRAMA/` (skills, edit/build `.py` templates, shot lists, continuity bibles), `documents/` (prompt templates)
- **Full Folder Skeleton:** All working folders (`audio/`, `images/`, `videos/`, `music/`, `download/`, `documents/`, `AI-MICRO-DRAMA/*`) preserved via `.gitkeep`
- **Portable Global Antigravity Brain (`_antigravity_portable/`):**
  - Global operating standard & preferences (`AGENTS.md`, `USER-PREFERENCES.md`, `MASTER_OPERATING_STANDARD.md`, `DEVELOPMENT-STANDARDS.md`, `WORKFLOWS.md`, `PROJECT-REGISTRY.md`, `templates/`)
  - Standing Personal Intelligence (`knowledge/NTK_V5_Transfer_Kit/`)
  - Custom skills (`ai-micro-drama`, `bigwiz-cartoon-stories`, `stickman-explainer`, `browseros-neo`, `browser-audio-ai-studio`, `scout`, `security-audit`, `media-toolbox`, `user-operating-workflows`)
  - Sanitized MCP templates (`mcp_templates/mcp_config.template.json`, `colab_mcp_oauth.template.json`)

---

## Step 1 — Prerequisites on the New Windows PC
Verify these tools are installed (install any missing free tools first):
- **Git & GitHub CLI (`gh`)** — signed into `ntkgroupofcompanies` (`gh auth login`)
- **Python 3.11+** (`python --version`) + `httpx` (`python -m pip install httpx`)
- **Node.js / npx** (for `playwright` and `chrome-devtools` MCP servers)
- **FFmpeg / FFprobe** on `PATH` (for video/audio assembly)
- **BrowserOS neo (BrowserClaw)** listening on `http://127.0.0.1:9010/mcp`

---

## Step 2 — Clone & Run One-Shot Restore
Open PowerShell inside your desired workspace folder (e.g., `C:\Users\<YOU>\Projects\NTK MCP`):

```powershell
gh repo clone ntkgroupofcompanies/NTK-MCP-Engine "NTK MCP"
cd "NTK MCP"

# Restore global AGENTS.md, standing memory, custom skills, and MCP config template
.\restore_ntk_mcp.ps1 -SetupVenvs
```

What `restore_ntk_mcp.ps1` does automatically:
1. Backs up any pre-existing `~/.gemini/config` files into `ARCHIVE/`.
2. Copies global `AGENTS.md`, `USER-PREFERENCES.md`, `templates/`, and `NTK_V5_Transfer_Kit` into `~/.gemini/config/`.
3. Copies all custom NTK MCP skills into `~/.gemini/config/skills/` and `~/.agents/skills/`.
4. Generates `~/.gemini/config/mcp_config.json` with this new computer's actual paths (`python.exe`, `npx.cmd`, and `<NTK_MCP_DIR>\colab_mcp_bridge.py`).
5. With `-SetupVenvs`, rebuilds `.venv` for `stickman-explainer` and `bigwiz-cartoon-stories` and installs `httpx` for `colab_mcp_bridge.py`.

---

## Step 3 — Connect Live Credentials (Choose A or B)

### Option A — Import Encrypted Local Vault (Fastest, ~15 seconds)
If you exported `ntk_mcp_secrets.ntkvault` on the original PC (`.\export_local_secrets_vault.ps1`) and copied it over USB/Drive:

```powershell
.\import_local_secrets_vault.ps1 -VaultPath "E:\ntk_mcp_secrets.ntkvault"
```
This decrypts and path-adapts `mcp_config.json`, `colab_mcp_oauth.json`, and `mcp_oauth_tokens.json` straight into `~/.gemini/config/`.

### Option B — Fresh Sign-In on the New PC (~2 minutes, No USB Needed)
1. **Kaggle MCP:** In `~/.gemini/config/mcp_config.json`, replace `{{SET_KAGGLE_AUTHORIZATION}}` with your `Bearer <KAGGLE_API_TOKEN>` (from Kaggle Settings → API).
2. **Colab MCP:** Fill `client_id` & `client_secret` from GCP project `ntk-note` in `~/.gemini/config/colab_mcp_oauth.json`, then run:
   ```powershell
   python colab_mcp_bridge.py --login
   python colab_mcp_bridge.py --verify
   ```
3. **Hugging Face MCP (`https://huggingface.co/mcp?login`):** Restart Antigravity and click **Authenticate** when prompted (OAuth PKCE).
4. **BrowserOS neo (`http://127.0.0.1:9010/mcp`):** Launch BrowserOS neo, sign into profile `FEAICCWS` (Hugging Face account `feaiccws`, Google Flow, etc.), and confirm port `9010` is active.

---

## Step 4 — Verify Everything Works
Restart Antigravity, open the `NTK MCP` folder, and ask Antigravity to verify:
1. Project `AGENTS.md` and global `AGENTS.md` are loaded (ask: *"What are my PreaBeauty Street Talk standing rules and Kaggle/Colab compute rules?"*).
2. All MCP servers respond: `browseros-neo`, `huggingface`, `kaggle`, `colab`, `playwright`.
3. Custom skills (`ai-micro-drama`, `bigwiz-cartoon-stories`, `stickman-explainer`, `browseros-neo`, `media-toolbox`) appear in Available Skills.

---

## Keeping This Backup Up to Date (On Any PC)
Whenever you update preferences, `AGENTS.md`, studio notebooks, or custom skills:

```powershell
.\sync_backup.ps1
git status
git add -A
git commit -m "Update NTK MCP engine and preferences"
git push
```
