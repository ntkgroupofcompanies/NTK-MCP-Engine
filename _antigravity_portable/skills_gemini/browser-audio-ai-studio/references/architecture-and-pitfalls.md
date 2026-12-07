# Browser Audio AI Studio: Architecture & Pitfalls Reference

## 1. Never Use Mid/Side `(L + R) * 0.5` for Stem Separation

Naive Mid/Side phase math (`mid = (L + R) * 0.5`, `side = (L - R) * 0.5`) does **not** separate vocals from instruments. Modern mixes place kick drums, bass, snare, lead synths, and guitars directly in the stereo center alongside lead vocals.

- **Mandatory Architecture**: Always use **Meta HTDemucs v4** (`drums`, `bass`, `other`, `vocals` at `44,100 Hz` stereo), computing `instrumental` as the linear sum of `drums + bass + other` with peak-limiting protection (`0.985` ceiling).
- **Hybrid Two-Tier Execution**:
  1. **Tier 1 (Local Native AI)**: Probe `http://127.0.0.1:8899/api/stems/capabilities` (`1.4s` timeout). Remember to standardize the input waveform `(wav - ref.mean()) / (ref.std() + 1e-8)` before `demucs.apply.apply_model` and de-normalize afterwards.
  2. **Tier 2 (Pure Static Hosting)**: Load `onnxruntime-web` (`ort.webgpu.min.js`) and fetch `https://huggingface.co/timcsy/demucs-web-onnx/resolve/main/htdemucs_embedded.onnx` (`172 MB`), persisting the `ArrayBuffer` permanently inside `IndexedDB` (`ai_models` store).

---

## 2. Static Host `COOP` / `COEP` & `SharedArrayBuffer` Safety

Static hosts such as **GitHub Pages** cannot send `Cross-Origin-Opener-Policy: same-origin` and `Cross-Origin-Embedder-Policy: require-corp` headers (and enabling `COEP: require-corp` breaks loading external cover images or cross-origin media streams).

Always configure `onnxruntime-web` thread count dynamically:
```javascript
window.ort.env.wasm.numThreads = window.crossOriginIsolated
  ? Math.min(4, navigator.hardwareConcurrency || 2)
  : 1;
window.ort.env.wasm.simd = true;
```
Setting `numThreads > 1` when `window.crossOriginIsolated === false` throws an immediate `SharedArrayBuffer is not defined` runtime crash.

---

## 3. `demucs-web` STFT Boundary Window & Event-Loop Patches

Upstream `demucs-web@1.0.2` has three bugs that are already fixed in `resources/modules/demucs-web/processor.js`:

1. **Unwanted 3.9s Fade-In / Fade-Out**: Overlap-add triangular windowing must keep unity gain (`1.0`) at `start === 0` (first half of segment 0) and at `end >= totalSamples` (second half of final segment).
2. **Short Clips (`<= 7.8s`)**: `numSegments` must clamp to `Math.max(1, ...)` when `totalSamples <= TRAINING_SAMPLES` (`343,980` samples at `44.1 kHz`).
3. **Main-Thread UI Freeze**: Always yield `await new Promise(r => setTimeout(r, 0))` between segments so progress bars repaint smoothly.

---

## 4. Binary ID3v2.3 Specification Rules (`id3-writer.js`)

Media players (Windows Media Player, Apple Music, VLC, Android/iOS) are strict about ID3v2.3 framing:

- **Main 10-Byte Header (`ID3\x03\x00\x00`)**: Uses a **28-bit synchsafe integer** (`7` bits per byte, MSB `0`) for total tag size.
- **Individual Frame Headers (`TIT2`, `TPE1`, `TALB`, `TCON`, `TYER`, `USLT`, `APIC`)**: In ID3v2.3 (unlike v2.4!), individual frame sizes use a **standard 32-bit big-endian integer** (`(size >>> 24) & 0xFF`, etc.).
- **UTF-16 Text & Lyrics**: Prefix text encoding byte `0x01` followed by `0xFF 0xFE` Little-Endian BOM. `USLT` requires `0x01` + 3-byte ISO language (`eng`) + empty UTF-16 content descriptor (`FF FE 00 00`) + BOM-prefixed UTF-16LE lyrics.

---

## 5. ES Module Graph Cache-Busting

Browsers cache ES module sub-imports aggressively (`transferSize: 0`). If `app.js?v=2` imports `./audio-converter.js` while `stem-engine.js?v=2` imports `./audio-converter.js?v=2`, the browser instantiates two separate module entries and may serve stale v1 code for the unversioned specifier. Keep version query strings consistent across all relative imports when upgrading an existing deployment, and send `Cache-Control: no-cache, must-revalidate` on local dev servers.
