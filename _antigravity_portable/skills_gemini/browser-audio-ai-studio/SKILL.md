---
name: browser-audio-ai-studio
description: >-
  Build or extend static-first browser audio, music, and podcast studio web
  applications with Meta HTDemucs v4 4-stem neural separation (hybrid local
  PyTorch helper + pure static in-browser WebGPU/WASM ONNX cached in
  IndexedDB), 4-track synchronized Web Audio console mixing, OfflineAudioContext
  waveform trimming and mastering FX chains, binary ID3v2.3 metadata and cover
  art tagging, 320kbps MP3 encoding (lamejs), multi-file ZIP packaging (JSZip),
  1080p Canvas + MediaRecorder karaoke visualizer video rendering (.TXT/.LRC/.SRT),
  and offline-capable PWA vaults. Trigger whenever the user asks to build an
  audio editor, stem separator, karaoke maker, web DAW, audio mastering tool,
  or client-side MP3/WAV/video studio.
---

# Browser Audio & AI Stem Studio

## Overview

Provides a complete, static-host-compatible architecture and verified ES module library for building professional browser audio applications that deploy cleanly to GitHub Pages, Firebase Hosting, Cloudflare Pages, or local desktops.

Combines a two-tier **Meta HTDemucs v4** neural stem separation engine (`vocals`, `drums`, `bass`, `other`, plus summed `instrumental`) with client-side Web Audio mixing, `OfflineAudioContext` waveform trimming and mastering FX, binary UTF-16LE ID3v2.3 metadata and cover art injection, 320kbps `lamejs` MP3 encoding, `JSZip` archive packaging, 1080p Canvas karaoke video rendering (`.TXT`, `.LRC`, `.SRT`), and an `IndexedDB` offline vault.

Read `references/architecture-and-pitfalls.md` before modifying any DSP, ONNX Runtime Web, or ID3 binary framing code.

## Dependencies

Reference and activate these installed skills during execution rather than duplicating their workflows:

- **`uv`**: Required before running `scripts/studio_cli.py`. Always execute the helper script via `uv run` (never bare `python` or `python3`).
- **`managing-python-dependencies`**: Required whenever setting up or installing optional local PyTorch (`torch`, `demucs`, `scipy`, `numpy`) inside a project virtual environment for Tier 1 local acceleration. Never run global `pip install`.
- **`frontend-design`**: Use when designing custom studio interfaces, tactile mixer faders, interactive waveform trimmers, and mobile-first responsive controls.
- **`browseros-neo`**: Mandatory for live end-to-end verification across desktop (`1366x900`) and mobile (`375x812`) viewports, including real audio playback, stem separation, file exports, and PWA Service Worker checks.

## Quick Start

Set `<SKILL_DIR>` to the directory containing this `SKILL.md`, then probe the machine, scaffold modules, vendor browser libraries, and audit the static build:

```bash
uv run "<SKILL_DIR>/scripts/studio_cli.py" check-env \
  --output ./scratch/env_report.json

uv run "<SKILL_DIR>/scripts/studio_cli.py" scaffold \
  --target-dir . \
  --layout three-folder \
  --modules all \
  --output ./scratch/scaffold_report.json

uv run "<SKILL_DIR>/scripts/studio_cli.py" fetch-libs \
  --target-dir ./working \
  --libs all \
  --output ./scratch/libs_report.json

uv run "<SKILL_DIR>/scripts/studio_cli.py" audit-static \
  --source-dir ./working \
  --deploy-dir ./completed \
  --sync \
  --output ./scratch/audit_report.json
```

Inspect only the needed fields from the generated JSON files rather than dumping large logs to stdout.

## Utility Scripts

All programmatic setup, vendoring, scaffolding, and static verification run through `scripts/studio_cli.py` (Python 3 stdlib only, PEP 723 metadata, file-only JSON output via `--output`).

### 1. `check-env`

Probes workspace `.venv`, `VIRTUAL_ENV`, and system Python interpreters for Tier 1 local PyTorch + `demucs` support, checks `ffmpeg` on `PATH`, and performs a polite `HEAD` check against Hugging Face (`timcsy/demucs-web-onnx`) for Tier 2 browser ONNX weights.

```bash
uv run "<SKILL_DIR>/scripts/studio_cli.py" check-env \
  --output ./scratch/env_report.json
```

Optional flag: `--skip-network` skips the remote Hugging Face `HEAD` check when working offline.

### 2. `scaffold`

Copies verified, brand-neutral ES modules from `resources/modules/` (and optional local PyTorch server `resources/helper/demucs_server.py`) into the target project.

- `--layout three-folder`: Creates `files/` (read-only user inputs), `working/` (active development root), and `completed/` (clean static deployment bundle), writing modules into `working/`.
- `--layout existing`: Copies modules directly into `--target-dir` (`js/`, `lib/demucs-web/`, and optional `helper/`) for integration into an existing frontend repository.
- `--modules`: Comma-separated list of `core`, `stems`, `fx`, `id3`, `lyrics`, `zip`, `video`, `vault`, `local-server`, or `all`.

```bash
uv run "<SKILL_DIR>/scripts/studio_cli.py" scaffold \
  --target-dir ./my-audio-app \
  --layout existing \
  --modules core,stems,fx,id3,zip \
  --output ./scratch/scaffold_report.json
```

### 3. `fetch-libs`

Downloads and verifies pinned browser libraries (`lame.all.js` from `lamejs@1.2.1` and `jszip.min.js` from `jszip@3.10.1`) into `<target-dir>/lib/` with byte-length and SHA-256 reporting so offline PWAs work without external script failures.

```bash
uv run "<SKILL_DIR>/scripts/studio_cli.py" fetch-libs \
  --target-dir ./working \
  --libs lamejs,jszip \
  --output ./scratch/libs_report.json
```

Include a CDN fallback snippet in `index.html` in case `./lib/` is omitted on minimal embeds:

```html
<script src="./lib/lame.all.js"></script>
<script>
  if (!window.lamejs) {
    document.write('<script src="https://cdn.jsdelivr.net/npm/lamejs@1.2.1/lame.all.js"><\/script>');
  }
</script>
<script src="./lib/jszip.min.js"></script>
<script>
  if (!window.JSZip) {
    document.write('<script src="https://cdn.jsdelivr.net/npm/jszip@3.10.1/dist/jszip.min.js"><\/script>');
  }
</script>
```

### 4. `audit-static`

Scans the web source directory before release and exits with code `1` on any `FAIL`:

1. Verifies zero prohibited Mid/Side `(L + R) * 0.5` fake stem-cancellation formulas exist.
2. Resolves every relative ES module `import ... from './...'` and checks that `?v=` cache-busting query strings match across all importers.
3. Confirms `window.crossOriginIsolated` guards `ort.env.wasm.numThreads` in `js/stem-engine.js`.
4. Checks `manifest.json` and `sw.js` PWA readiness.
5. Mirrors `--source-dir` cleanly into `--deploy-dir` when `--sync` is passed and all checks pass.

```bash
uv run "<SKILL_DIR>/scripts/studio_cli.py" audit-static \
  --source-dir ./working \
  --deploy-dir ./completed \
  --sync \
  --output ./scratch/audit_report.json
```

## Workflow

1. **Probe Environment**: Run `check-env` first. If Tier 1 PyTorch + `demucs` is `PASS`, configure hybrid mode (`demucs_server.py` on port `8899` + automatic browser fallback). If `MISSING`, default seamlessly to Tier 2 In-Browser WebGPU/WASM ONNX unless the user asks for local Python setup (in which case follow `managing-python-dependencies`).
2. **Scaffold Modules & Vendor Libraries**: Run `scaffold` with the appropriate `--layout` and `--modules`, then run `fetch-libs` so `lame.all.js` and `jszip.min.js` reside locally in `lib/`.
3. **Wire UI & Enforce Hybrid Stem Fallback Policy**:
   - Follow `frontend-design` to connect `StemEngine`, `StemMixer`, `AudioFX`, `ID3Writer`, `ZipPackager`, `VideoGenerator`, and `VaultDB` to accessible, mobile-first controls.
   - **Auto-Fallback Rule**: `StemEngine.separate()` probes `http://127.0.0.1:8899/api/stems/capabilities` (`1.4s` timeout). When unreachable (such as on GitHub Pages or Firebase), automatically run `onnxruntime-web` (WebGPU preferred, SIMD WASM fallback) and update the UI engine badge so the user sees whether Local PyTorch or In-Browser WebGPU/WASM ONNX is active (including one-time `172 MB` model download progress into `IndexedDB`).
   - **Actionable Offline Error**: If the browser is offline and `htdemucs_embedded.onnx` is not yet cached in `IndexedDB`, surface a clear, actionable error telling the user to connect once to cache the neural weights or start `helper/demucs_server.py`.
4. **Static Audit & Sync**: Run `audit-static` (with `--deploy-dir` and `--sync` for `three-folder` workspaces) and fix any reported `FAIL` items.
5. **Live Browser Verification**: Start the local server (`uv run working/helper/demucs_server.py --serve --port 8899 --dir ./working` or a static server) and verify desktop and `375x812` mobile viewports in **`browseros-neo`**. Confirm real stem separation, console mute/solo/fader mixdown, waveform trim + FX preview/export, ID3v2.3 cover art tags, ZIP export, karaoke video recording, and zero console errors.

## Rate Limiting

All external HTTP calls in `scripts/studio_cli.py` (`cdn.jsdelivr.net` library downloads and `huggingface.co` model `HEAD` probes) use `PoliteHttpFetcher` backed by `CrossProcessRateLimiter`:

- **Ceiling**: `1.0` request per second (`REQUESTS_PER_SECOND = 1.0`).
- **Cross-Process Enforcement**: Combines `time.monotonic()` in-process pacing with an OS file lock (`msvcrt.locking` on Windows, `fcntl.flock` on POSIX) at `<tempdir>/browser_audio_ai_studio_ratelimit.lock` so concurrent subagents share the 1 req/s budget.
- **Retries & Diagnostics**: Retries transient `HTTP 429` and `5xx` responses with exponential backoff (`1s`, `2s`, `4s`) logged to `stderr`. Raises `RateLimitError` if `HTTP 429` persists, and includes up to `1000` characters of the response body on non-retriable `4xx` errors.

## Common Mistakes

1. **Falling back to Mid/Side `(L + R) * 0.5` phase subtraction**: Never implement Mid/Side vocal cancellation, even as an offline fallback. Kick, bass, snare, and lead instruments sit in the stereo center alongside vocals, so `(L + R) * 0.5` leaves the full instrumental mix audible. Always use HTDemucs v4 neural separation or surface an explicit offline error.
2. **Setting `ort.env.wasm.numThreads > 1` without `window.crossOriginIsolated`**: Static hosts like GitHub Pages lack `COOP`/`COEP` headers (and enabling `COEP: require-corp` blocks external cover art and media streams). Always gate thread count with `window.crossOriginIsolated ? Math.min(4, navigator.hardwareConcurrency || 2) : 1`.
3. **Inconsistent ES module cache-busting query strings or ID3v2.3 frame sizes**: Mixing `./audio-converter.js` and `./audio-converter.js?v=2` across files causes browsers to load duplicate or stale cached modules (`transferSize: 0`). In `id3-writer.js`, remember that ID3v2.3 uses a 28-bit synchsafe integer ONLY in the 10-byte main header while individual frames (`TIT2`, `USLT`, `APIC`) require standard 32-bit big-endian sizes. See `references/architecture-and-pitfalls.md` for full specifications.
