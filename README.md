# NTK MCP Engine (Portable Brain, Skills, Formats & Studios)

Private portable backup of **NTK's Antigravity `NTK MCP` environment** — designed to spin up an identical Antigravity setup on any Windows PC in minutes, with **zero heavy media files** and **zero plaintext secrets**.

## Quick Restore Prompt for Antigravity on a New PC
Open Antigravity on the new computer and tell it:
> *"Clone my private GitHub repo `ntkgroupofcompanies/NTK-MCP-Engine` into my `NTK MCP` workspace, read `RESTORE_ON_NEW_PC.md`, and run `restore_ntk_mcp.ps1` to restore my preferences, memory, skills, folder structure, and MCP setup."*

## What's Inside
| Path | Purpose |
| :--- | :--- |
| `AGENTS.md` | Project operating standard (MCP routing, Kaggle/Colab compute workflow, PreaBeauty Street Talk standing standards) |
| `WORKFLOW_GUIDE.md` | End-to-end Kaggle / Colab / Hugging Face / local production guide |
| `colab_mcp_bridge.py` | Auto-refreshing OAuth2 stdio bridge for Google Colab MCP |
| `NTK_AI_Studios/` | 16 Colab Pro AI media studios + master director pipeline |
| `NTK_Kaggle_Studio/` | Kaggle T4 x2 master studio notebook, `CAPABILITIES.json`, and production manifests |
| `AI-MICRO-DRAMA/` | Micro-drama & street-talk production scripts, shot lists, continuity bibles, and skill docs (no rendered media) |
| `documents/` | Reusable prompt templates (no personal docs or secrets) |
| `_antigravity_portable/` | Global `AGENTS.md`, `USER-PREFERENCES.md`, `NTK_V5_Transfer_Kit`, custom skills, and sanitized MCP config templates |
| `sync_backup.ps1` | Refreshes `_antigravity_portable/` and folder `.gitkeep` skeletons from your live PC with built-in secret-leak checks |
| `restore_ntk_mcp.ps1` | One-shot restore script for any new Windows PC |
| `export_local_secrets_vault.ps1` / `import_local_secrets_vault.ps1` | Optional AES-256 encrypted offline vault for transferring live OAuth/API tokens via USB/Drive |

## Intentionally Excluded (`.gitignore`)
- All media files & finished outputs (`.mp4`, `.wav`, `.mp3`, `.png`, `.jpg`, `.jpeg`, `.webp`, `.zip`, `download/`, `videos/`, `audio/`, `images/`, `music/`) — folder structure is preserved via `.gitkeep`.
- All plaintext secrets, OAuth tokens, `.env`, `Secretes.txt`, and `_LOCAL_SECRETS_DO_NOT_PUSH/`.
- Python `.venv` folders and caches (rebuilt cleanly via `.\restore_ntk_mcp.ps1 -SetupVenvs`).
