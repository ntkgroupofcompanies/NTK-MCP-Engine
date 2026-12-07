"""Sample-exact cross-correlation lip-sync audit (all 10 shots) + QC frame extractor for 60s WhatsApp Status."""
import json
import subprocess
import wave
from pathlib import Path
import numpy as np

ROOT = Path(r"c:\Users\NTK\Projects\NTK MCP\AI-MICRO-DRAMA\prea_hollywood_flagship")
WORK = ROOT / "05_edit" / "_work_wa60"
DELIV = ROOT / "06_deliverables"
QC = ROOT / "05_edit" / "qc_frames_wa60"
QC.mkdir(parents=True, exist_ok=True)

T = [0.0, 5.1, 10.5, 17.1, 22.5, 27.7, 32.9, 38.9, 45.3, 50.4]
SHOTS = ["shot_01", "shot_03", "shot_05", "shot_06", "shot_07", "shot_08", "shot_09", "shot_10", "shot_11", "shot_12"]


def read_mono(p: Path):
    with wave.open(str(p), "rb") as w:
        sr = w.getframerate()
        ch = w.getnchannels()
        x = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).reshape(-1, ch).mean(axis=1).astype(np.float32)
    return sr, x


sr, bus = read_mono(WORK / "dialogue_bus_wa60.wav")
results = []
for i, (sh, t0) in enumerate(zip(SHOTS, T)):
    _, clip = read_mono(WORK / f"wa_{i+1:02d}.wav")
    mid_off = int(1.5 * sr)
    seg = clip[mid_off:mid_off + int(2.0 * sr)]
    exp_idx = int(round(t0 * sr)) + mid_off
    search_pad = int(0.5 * sr)
    win_start = max(0, exp_idx - search_pad)
    win = bus[win_start:min(len(bus), exp_idx + len(seg) + search_pad)]
    s8, w8 = seg[::8], win[::8]
    corr = np.correlate(w8, s8, mode="valid")
    best = int(np.argmax(corr)) * 8
    actual_idx = win_start + best
    drift_ms = round((actual_idx - exp_idx) * 1000.0 / sr, 2)
    results.append({"shot": sh, "T_sec": t0, "xcorr_drift_ms": drift_ms})

cap = DELIV / "prea_hollywood_whatsapp_60s_9x16_captioned.mp4"
clean = DELIV / "prea_hollywood_whatsapp_60s_9x16_clean.mp4"

# Also check sync directly on the FINAL muxed AAC audio extracted from captioned.mp4!
final_wav = WORK / "final_muxed_audio.wav"
subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(cap), "-vn", "-ar", "48000", "-ac", "2", "-c:a", "pcm_s16le", str(final_wav)], check=True)
_, fbus = read_mono(final_wav)
for r, i in zip(results, range(len(SHOTS))):
    _, clip = read_mono(WORK / f"wa_{i+1:02d}.wav")
    mid_off = int(1.5 * sr)
    seg = clip[mid_off:mid_off + int(2.0 * sr)]
    exp_idx = int(round(T[i] * sr)) + mid_off
    search_pad = int(0.5 * sr)
    win_start = max(0, exp_idx - search_pad)
    win = fbus[win_start:min(len(fbus), exp_idx + len(seg) + search_pad)]
    s8, w8 = seg[::8], win[::8]
    corr = np.correlate(w8, s8, mode="valid")
    best = int(np.argmax(corr)) * 8
    actual_idx = win_start + best
    r["final_mp4_drift_ms"] = round((actual_idx - exp_idx) * 1000.0 / sr, 2)

qc_out = []
for idx, rel in [(0, 1.8), (4, 2.0), (7, 2.2), (9, 5.2)]:
    ts_f = round(T[idx] + rel, 2)
    p = QC / f"qc_{SHOTS[idx]}_{ts_f:.1f}s.png"
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-ss", f"{ts_f:.2f}", "-i", str(cap), "-frames:v", "1", "-q:v", "2", str(p)], check=True)
    qc_out.append(str(p))

info = json.loads(subprocess.check_output(["ffprobe", "-v", "error", "-show_format", "-show_streams", "-of", "json", str(cap)], text=True))
v = next(s for s in info["streams"] if s["codec_type"] == "video")
a = next(s for s in info["streams"] if s["codec_type"] == "audio")
print(json.dumps({
    "captioned_mb": round(cap.stat().st_size / 1048576, 2),
    "clean_mb": round(clean.stat().st_size / 1048576, 2),
    "resolution": f"{v['width']}x{v['height']}",
    "fps": v["r_frame_rate"],
    "nb_frames": v["nb_frames"],
    "video_dur": v["duration"],
    "audio_dur": a["duration"],
    "format_dur": info["format"]["duration"],
    "all_10_shots_xcorr_sync": results,
    "qc_frames": qc_out,
}, indent=2))
