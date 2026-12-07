---
name: media-toolbox
description: Use when producing, editing, converting, or inspecting media on NTK's Windows machine — video cutting/merging/transcoding/thumbnails (ffmpeg/ffprobe/ffplay), batch photo processing and annotations (ImageMagick), downloading video/audio from the web (yt-dlp), and high-end Photoshop editing via the photoshop-mcp server. Covers tool versions, exact binary paths, verified command patterns, and PATH refresh notes.
---

# Media Toolbox (NTK Windows)

## Tool inventory (installed 2026-09-13, all E2E-verified)

| Tool | Version | Location / PATH |
|---|---|---|
| `ffmpeg` | 9.0.1 full build | `C:\Users\NTK\AppData\Local\Microsoft\WinGet\Packages\Gyan.FFmpeg_Microsoft.Winget.Source_8wekyb3d8bbwe\ffmpeg-9.0.1-full_build\bin\ffmpeg.exe` — on PATH, aliases `ffmpeg`/`ffplay`/`ffprobe` |
| `ffprobe` | 9.0.1 | same bin dir as ffmpeg |
| `ffplay` | 9.0.1 | same bin dir as ffmpeg |
| `magick` (ImageMagick) | 7.1.2-31 Q16-HDRI | installed via `winget install --id ImageMagick.ImageMagick` — on PATH |
| `yt-dlp` | 2026.8.19 | `C:\Users\NTK\AppData\Local\Programs\Python\Python311\Scripts\yt-dlp.exe` |

Node.js v26.7.0 + npm 11.19.0 available (needed for photoshop-mcp, already running globally).

## PATH refresh (important)

Winget installs update the machine/user PATH but **existing shells do not see it**. In a fresh PowerShell session:

```powershell
$env:Path = [System.Environment]::GetEnvironmentVariable("Path","Machine") + ";" + [System.Environment]::GetEnvironmentVariable("Path","User")
```

If `ffmpeg`/`magick` are not found, use full paths above instead of relying on PATH.

## Verified command patterns (ran successfully 2026-09-13)

### Generate test video (h264+aac)
```powershell
ffmpeg -y -f lavfi -i testsrc2=size=640x360:rate=30 -f lavfi -i sine=frequency=440:duration=3 -c:v libx264 -pix_fmt yuv420p -c:a aac -shortest out.mp4
```

### Read metadata
```powershell
ffprobe -v error -show_entries format=duration,size:stream=codec_name,codec_type,width,height -of json out.mp4
```

### Transcode to WebM (VP9)
```powershell
ffmpeg -y -i input.mp4 -c:v libvpx-vp9 -b:v 0 -crf 30 -an out.webm
```

### Extract thumbnail frame
```powershell
ffmpeg -y -i input.mp4 -ss 00:00:01 -frames:v 1 -q:v 2 thumb.png
```

### Resize + annotate with ImageMagick
```powershell
magick thumb.png -resize 320x180 -annotate +10+160 "CAPTION" thumb_text.jpg
```

### Download from the web
```powershell
yt-dlp -o "%(title)s.%(ext)s" "URL"
```

## Photoshop automation (photoshop-mcp, installed globally)

- npm package `@alisaitteke/photoshop-mcp` v1.7.6 installed globally at `C:\Users\NTK\AppData\Roaming\npm\node_modules\@alisaitteke\photoshop-mcp`; launcher `C:\Users\NTK\AppData\Roaming\npm\photoshop-mcp.cmd`; registers **118 tools + 23 prompts** over stdio.
- Wired into opencode `C:\Users\NTK\.config\opencode\opencode.json` as MCP server `photoshop-mcp` with `PHOTOSHOP_PATH` env = `C:\Program Files\Adobe\Adobe Photoshop 2026\Photoshop.exe`. Requires opencode restart after config changes.
- **Windows detector bug workaround:** the built-in detector only scans years 2012–2025 and a registry entry pointing at a nonexistent portable path, so it misses Photoshop 2026. Always pass `PHOTOSHOP_PATH` (as `env` in MCP config or the User environment variable) to the installed exe.
- Uses ExtendScript via COM (works for all Photoshop versions; UXP not callable externally). GPU/AI features (Generative Fill, Neural Filters, Select Subject v2, Sky Replacement) verified available on the 2026 install.
- **Photoshop must be running** for tools to connect; use `photoshop_ping` once at session start, `photoshop_get_capabilities` once before AI features, and `photoshop_get_state` before mutating tools (capture `document.id` and pass `document_id` to pin edits).
- Preferred workflow: recipe tools (`photoshop_recipe_*`) for whole jobs (remove background, export for web, portrait enhance, etc.), atomic tools for precise edits, `photoshop_get_preview` once per major step for visual confirmation.
- Portable Photoshop `C:\Apps\Adobe Photoshop 2026 v27.10.0.26 (x64)` does NOT register COM (registry points to v27.7.0.11 folder that does not exist) — drive the portable copy with vision-based tools (computer-use) instead, not photoshop-mcp.

## Related

- Installed Photoshop: `C:\Program Files\Adobe\Adobe Photoshop 2026\Photoshop.exe` (27.7.0.11)
- GUI automation server: `C:\Users\NTK\.agents\win-computer-use` (vision/OCR; OCR needs `nest_asyncio` + `winrt-Windows.Globalization` in its venv — already installed)
- Media test artifacts were verified then cleaned from `C:\Users\NTK\AppData\Local\Temp\opencode\media-test\` (recreate with the commands above)