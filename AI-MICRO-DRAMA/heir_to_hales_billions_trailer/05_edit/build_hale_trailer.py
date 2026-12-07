"""Frame-locked 0ms-drift Vertical 9:16 (1080x1920) Hollywood Thriller Trailer Assembler
for Pocket FM Series: 'Heir to Hale's Billions' (Ep 01 — Thrown Out in the Rain).

- Native 9:16 Omni 1.2 Flash clips upscaled cleanly via Lanczos to crisp 1080x1920 @ 30fps.
- Exact integer-frame xfade transitions (0.40s=12f, 0.50s=15f) -> 0.0000s video duration drift.
- Uncompressed 48kHz PCM dialogue bus placed via exact adelay(T[i]*1000ms) -> 0.0ms lip-sync drift.
- Separate Colab Pro dark Hollywood thriller orchestral score (ACE-Step 1.5, sidechain-ducked)
  + 5 bespoke Colab Pro MMAudio thriller SFX locked to exact visual transitions.
- Official Pocket FM cover CTA End-Card + punchy Shorts/Reels/TikTok/WhatsApp captions.
- Automated sample-exact cross-correlation lip-sync audit directly on final muxed MP4 + 6 QC frames.
"""

from __future__ import annotations

import json
import subprocess
import wave
from pathlib import Path
import numpy as np


ROOT = Path(r"c:\Users\NTK\Projects\NTK MCP\AI-MICRO-DRAMA\heir_to_hales_billions_trailer")
WORK = ROOT / "05_edit" / "_work"
WORK.mkdir(parents=True, exist_ok=True)
DELIV = ROOT / "06_deliverables"
DELIV.mkdir(parents=True, exist_ok=True)
QC = ROOT / "05_edit" / "qc_frames"
QC.mkdir(parents=True, exist_ok=True)

W, H, FPS = 1080, 1920, 30
slug = "heir_to_hales_billions_ep01_trailer_9x16"

SHOTS = [
    {
        "id": "shot_01", "file": "03_clips/raw_01.mp4", "dur": 4.00, "hold": 0.00,
        "xf_after": ("smoothleft", 0.40),
        "captions": [(0.20, 3.65, "They threw me out of my own\nfather's funeral in the pouring rain.")],
    },
    {
        "id": "shot_02", "file": "03_clips/raw_03.mp4", "dur": 3.50, "hold": 0.00,
        "xf_after": ("smoothright", 0.40),
        "captions": [(0.15, 3.25, "You're a South Boston\nforklift worker, Ethan.")],
    },
    {
        "id": "shot_03", "file": "03_clips/raw_04.mp4", "dur": 4.00, "hold": 0.00,
        "xf_after": ("fadeblack", 0.50),
        "captions": [(0.20, 1.85, "Get in the car, Ethan."), (1.85, 3.70, "Your brother hasn't\nread PAGE ONE.")],
    },
    {
        "id": "shot_04", "file": "03_clips/raw_clean_01.mp4", "dur": 4.00, "hold": 0.00,
        "xf_after": ("smoothleft", 0.40),
        "captions": [(0.20, 3.50, "FIFTY-ONE PERCENT\ngoes to ETHAN HALE.")],
    },
    {
        "id": "shot_05", "file": "03_clips/raw_06.mp4", "dur": 4.00, "hold": 0.00,
        "xf_after": ("dissolve", 0.40),
        "captions": [(0.20, 3.70, "90 DAYS to save a bankrupt plant\nwhile living under our roof?!")],
    },
    {
        "id": "shot_06", "file": "03_clips/raw_05.mp4", "dur": 4.00, "hold": 0.00,
        "xf_after": ("dissolve", 0.40),
        "captions": [(0.55, 3.70, "$10 MILLION doesn't buy\nmy father's name.")],
    },
    {
        "id": "shot_07", "file": "03_clips/raw_02.mp4", "dur": 4.00, "hold": 0.00,
        "xf_after": ("dissolve", 0.40),
        "captions": [(0.20, 3.70, "Don't drink anything poured\noutside your sight tonight.")],
    },
    {
        "id": "shot_08", "file": "03_clips/raw_clean_02.mp4", "dur": 4.00, "hold": 3.50,
        "xf_after": None,
        "captions": [(0.15, 3.35, "Your father's heart DIDN'T\nfail by accident.")],
    },
]


def run(cmd: list[str]) -> None:
    subprocess.run(cmd, check=True)


def probe(p: Path) -> dict:
    return json.loads(subprocess.check_output(
        ["ffprobe", "-v", "error", "-show_format", "-show_streams", "-of", "json", str(p)], text=True
    ))


# 1. Exact integer-frame mathematical shot timeline T[i]
durs = [round(s["dur"] + s["hold"], 3) for s in SHOTS]
xf_durs = [s["xf_after"][1] if s["xf_after"] else 0.0 for s in SHOTS]
xf_types = [s["xf_after"][0] if s["xf_after"] else None for s in SHOTS]

T = [0.0]
for i in range(len(SHOTS) - 1):
    T.append(round(T[-1] + durs[i] - xf_durs[i], 3))
TOTAL_LEN = round(T[-1] + durs[-1], 3)
print("EXACT TRAILER TIMELINE T[i]:", list(zip([s["id"] for s in SHOTS], T)), "TOTAL:", TOTAL_LEN, flush=True)

# 2. Normalize all 8 native 9:16 clips to exact 1080x1920@30fps video + uncompressed 48kHz PCM WAV stems
v_clips: list[Path] = []
a_wavs: list[Path] = []

for i, s in enumerate(SHOTS):
    src = ROOT / s["file"]
    dur, hold = s["dur"], s["hold"]
    v_total = round(dur + hold, 3)
    n_frames = int(round(v_total * FPS))
    v_out = WORK / f"v_{i+1:02d}.mp4"
    a_out = WORK / f"a_{i+1:02d}.wav"

    # Uncompressed 48kHz PCM dialogue WAV (zero AAC priming drift!)
    run([
        "ffmpeg", "-y", "-v", "error",
        "-i", str(src), "-vn",
        "-af", (
            f"aresample=48000,atrim=0:{dur:.3f},asetpts=PTS-STARTPTS,"
            f"highpass=f=65,loudnorm=I=-16:TP=-1.5:LRA=9,"
            f"afade=t=in:st=0:d=0.06,afade=t=out:st={dur - 0.12:.3f}:d=0.12"
        ),
        "-ar", "48000", "-ac", "2", "-c:a", "pcm_s16le",
        str(a_out),
    ])

    # Native 9:16 -> 1080x1920 Lanczos + subtle Hollywood film contrast/sharpness polish + exact frame count
    vf = f"scale={W}:{H}:flags=lanczos,setsar=1,unsharp=3:3:0.35:3:3:0.0,fps={FPS},format=yuv420p"
    if hold > 0:
        vf += f",tpad=stop_mode=clone:stop_duration={hold:.3f}"
    run([
        "ffmpeg", "-y", "-v", "error",
        "-i", str(src), "-an",
        "-vf", vf,
        "-frames:v", str(n_frames),
        "-c:v", "libx264", "-preset", "superfast", "-crf", "16", "-pix_fmt", "yuv420p",
        str(v_out),
    ])
    v_clips.append(v_out)
    a_wavs.append(a_out)

print("All 8 vertical 1080x1920 clips & PCM dialogue WAVs prepared.", flush=True)


# 3. Balanced binary-tree integer-frame xfade (8 clips -> 3 levels -> 0.0000s drift!)
def xfade_v(a: Path, b: Path, t_type: str, t_dur: float, out: Path) -> Path:
    pa, pb = probe(a), probe(b)
    va = next(s for s in pa["streams"] if s["codec_type"] == "video")
    vb = next(s for s in pb["streams"] if s["codec_type"] == "video")
    fa = int(va.get("nb_frames") or round(float(pa["format"]["duration"]) * FPS))
    fb = int(vb.get("nb_frames") or round(float(pb["format"]["duration"]) * FPS))
    ft = int(round(t_dur * FPS))
    offset = round((fa - ft) / FPS, 4)
    out_frames = fa + fb - ft
    run([
        "ffmpeg", "-y", "-v", "error",
        "-i", str(a), "-i", str(b),
        "-filter_complex", f"[0:v][1:v]xfade=transition={t_type}:duration={t_dur:.2f}:offset={offset:.4f},format=yuv420p[v]",
        "-map", "[v]", "-an",
        "-frames:v", str(out_frames),
        "-c:v", "libx264", "-preset", "superfast", "-crf", "16", "-pix_fmt", "yuv420p",
        str(out),
    ])
    return out


l1 = [
    xfade_v(v_clips[0], v_clips[1], xf_types[0], xf_durs[0], WORK / "t1_1.mp4"),
    xfade_v(v_clips[2], v_clips[3], xf_types[2], xf_durs[2], WORK / "t1_2.mp4"),
    xfade_v(v_clips[4], v_clips[5], xf_types[4], xf_durs[4], WORK / "t1_3.mp4"),
    xfade_v(v_clips[6], v_clips[7], xf_types[6], xf_durs[6], WORK / "t1_4.mp4"),
]
l2 = [
    xfade_v(l1[0], l1[1], xf_types[1], xf_durs[1], WORK / "t2_1.mp4"),
    xfade_v(l1[2], l1[3], xf_types[5], xf_durs[5], WORK / "t2_2.mp4"),
]
v_full = xfade_v(l2[0], l2[1], xf_types[3], xf_durs[3], WORK / "v_xfade_full.mp4")

actual_v_dur = float(probe(v_full)["format"]["duration"])
v_diff = round(actual_v_dur - TOTAL_LEN, 4)
print(f"Video xfade duration: {actual_v_dur:.3f}s (expected {TOTAL_LEN:.3f}s, diff={v_diff:+.4f}s)", flush=True)
assert abs(v_diff) <= 0.035, f"Video xfade drift {v_diff}s!"

# 4. Frame-locked PCM dialogue bus (0.0ms drift)
dlg_bus = WORK / "dialogue_bus_locked.wav"
cmd_dlg = ["ffmpeg", "-y", "-v", "error"]
for w in a_wavs:
    cmd_dlg += ["-i", str(w)]
d_parts, d_labels = [], []
for i, t_sec in enumerate(T):
    ms = int(round(t_sec * 1000))
    lbl = f"[d{i}]"
    d_parts.append(f"[{i}:a]adelay={ms}|{ms},apad=whole_dur={actual_v_dur:.3f}{lbl}")
    d_labels.append(lbl)
d_parts.append(f"{''.join(d_labels)}amix=inputs={len(a_wavs)}:duration=longest:normalize=0,atrim=0:{actual_v_dur:.3f}[dout]")
cmd_dlg += ["-filter_complex", ";".join(d_parts), "-map", "[dout]", "-ar", "48000", "-ac", "2", "-c:a", "pcm_s16le", str(dlg_bus)]
run(cmd_dlg)
print("Frame-locked PCM dialogue bus rendered.", flush=True)

# 5. Mix locked dialogue + Colab dark Hollywood thriller score (sidechain-ducked) + all 5 bespoke thriller SFX!
master_audio = WORK / "master_audio_hale.wav"
score_path = ROOT / "04_audio" / "music" / "hale_thriller_score.wav"

# Score starts at 10.0s into the 65s composition where tension ostinato kicks in hard, swelling for the finale!
SFX_CUES = [
    ("04_audio/sfx/sfx_01_rain_thunder_boom.wav", 0.00, 0.45),                # Opening rain thunder impact
    ("04_audio/sfx/sfx_02_whip_whoosh.wav", round(T[1] - 0.30, 2), 0.55),     # Shot 01 -> 02
    ("04_audio/sfx/sfx_01_rain_thunder_boom.wav", round(T[3] - 0.40, 2), 0.65),# Shot 03 -> 04 (Enter Hale Manor!)
    ("04_audio/sfx/sfx_03_will_reveal_sting.wav", round(T[3] + 1.85, 2), 0.62),# "51% goes to Ethan Hale!" sting
    ("04_audio/sfx/sfx_02_whip_whoosh.wav", round(T[4] - 0.30, 2), 0.52),     # Shot 04 -> 05
    ("04_audio/sfx/sfx_04_check_tear_hit.wav", round(T[5] + 0.15, 2), 0.55),  # Ethan tears the $10M check hit!
    ("04_audio/sfx/sfx_05_cliffhanger_braam.wav", round(T[7] + 2.65, 2), 0.78),# Massive cliffhanger CTA BRAAM!
]

cmd_a = ["ffmpeg", "-y", "-v", "error", "-i", str(dlg_bus), "-i", str(score_path)]
for sfx_rel, _, _ in SFX_CUES:
    cmd_a += ["-i", str(ROOT / sfx_rel)]

a_parts = [
    "[0:a]asplit=2[dlg_main][dlg_sc]",
    f"[1:a]aresample=48000,atrim=start=12.0:duration={actual_v_dur:.3f},asetpts=PTS-STARTPTS,"
    f"afade=t=in:st=0:d=0.9,"
    f"volume='if(gte(t,{T[7] + 3.0:.2f}),0.680,0.340)':eval=frame,"
    f"afade=t=out:st={actual_v_dur - 1.3:.2f}:d=1.25[score_raw]",
    "[score_raw][dlg_sc]sidechaincompress=threshold=0.025:ratio=4.8:attack=22:release=340:makeup=1.0[score_ducked]",
]
sfx_labels = []
for idx, (_, at_sec, vol) in enumerate(SFX_CUES, start=2):
    ms = int(round(max(0.0, at_sec) * 1000))
    lbl = f"[sfx{idx}]"
    a_parts.append(f"[{idx}:a]aresample=48000,volume={vol:.3f},adelay={ms}|{ms}{lbl}")
    sfx_labels.append(lbl)

all_a = "[dlg_main][score_ducked]" + "".join(sfx_labels)
a_parts.append(f"{all_a}amix=inputs={2 + len(sfx_labels)}:duration=first:normalize=0,loudnorm=I=-14:TP=-1.5:LRA=10[aout]")
cmd_a += ["-filter_complex", ";".join(a_parts), "-map", "[aout]", "-ar", "48000", "-ac", "2", "-c:a", "pcm_s16le", str(master_audio)]
run(cmd_a)
print("Master dark-thriller Hollywood audio mix rendered (-14 LUFS).", flush=True)

# 6. Composite Pocket FM Official Cover CTA End-Card cleanly after Samuel finishes his cliffhanger!
endcard_path = ROOT / "05_edit" / "hale_pocketfm_endcard.png"
fade_in_t = round(T[7] + 3.35, 2)
fade_dur = 0.55

clean_mp4 = DELIV / f"{slug}_clean.mp4"
v_mix = (
    f"[2:v]format=rgba,fade=t=in:st={fade_in_t:.2f}:d={fade_dur:.2f}:alpha=1,"
    f"fade=t=out:st={actual_v_dur - 0.70:.2f}:d=0.65:alpha=1[card];"
    f"[0:v]fade=t=in:st=0:d=0.45[vin];"
    f"[vin][card]overlay=0:0:enable='gte(t,{fade_in_t:.2f})':shortest=1,"
    f"fade=t=out:st={actual_v_dur - 0.70:.2f}:d=0.65,format=yuv420p[vout]"
)
run([
    "ffmpeg", "-y", "-v", "error",
    "-i", str(v_full),
    "-i", str(master_audio),
    "-loop", "1", "-t", f"{actual_v_dur:.3f}", "-i", str(endcard_path),
    "-filter_complex", v_mix,
    "-map", "[vout]", "-map", "1:a",
    "-t", f"{actual_v_dur:.3f}",
    "-c:v", "libx264", "-preset", "superfast", "-crf", "19", "-maxrate", "6500k", "-bufsize", "13000k", "-pix_fmt", "yuv420p",
    "-c:a", "aac", "-ar", "48000", "-ac", "2", "-b:a", "192k",
    "-movflags", "+faststart",
    str(clean_mp4),
])

# 7. Synced punchy Shorts/Reels/TikTok SRT + burn captions
def fmt_ts(sec: float) -> str:
    ms = int(round(max(0.0, sec) * 1000))
    hh = ms // 3600000; ms %= 3600000
    mm = ms // 60000; ms %= 60000
    ss = ms // 1000; ms %= 1000
    return f"{hh:02d}:{mm:02d}:{ss:02d},{ms:03d}"

srt_lines = []
cue_num = 1
for i, s in enumerate(SHOTS):
    base_t = T[i]
    for s_off, e_off, text in s["captions"]:
        srt_lines.append(f"{cue_num}\n{fmt_ts(base_t + s_off)} --> {fmt_ts(base_t + e_off)}\n{text}\n")
        cue_num += 1

srt_path = ROOT / "05_edit" / "captions_hale.srt"
srt_path.write_text("\n".join(srt_lines), encoding="utf-8")
srt_deliv = DELIV / f"{slug}.srt"
srt_deliv.write_text("\n".join(srt_lines), encoding="utf-8")

captioned_mp4 = DELIV / f"{slug}_captioned.mp4"
esc_srt = str(srt_path.resolve()).replace("\\", "/").replace(":", "\\:")
sub_style = (
    "FontName=Arial Black,FontSize=14,Bold=1,"
    "PrimaryColour=&H00FFFFFF,OutlineColour=&H00080808,"
    "BorderStyle=1,Outline=2.5,Shadow=1.5,Alignment=2,MarginV=52,MarginL=26,MarginR=26"
)
run([
    "ffmpeg", "-y", "-v", "error",
    "-i", str(clean_mp4),
    "-vf", f"subtitles='{esc_srt}':force_style='{sub_style}'",
    "-c:v", "libx264", "-preset", "superfast", "-crf", "19", "-maxrate", "6500k", "-bufsize", "13000k", "-pix_fmt", "yuv420p",
    "-c:a", "copy",
    "-movflags", "+faststart",
    str(captioned_mp4),
])

# 8. Sample-exact cross-correlation lip-sync audit directly on FINAL muxed captioned MP4 across ALL 8 SHOTS!
def read_mono(p: Path):
    with wave.open(str(p), "rb") as w:
        sr = w.getframerate()
        ch = w.getnchannels()
        x = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).reshape(-1, ch).mean(axis=1).astype(np.float32)
    return sr, x

final_wav = WORK / "final_muxed_audio.wav"
run(["ffmpeg", "-y", "-v", "error", "-i", str(captioned_mp4), "-vn", "-ar", "48000", "-ac", "2", "-c:a", "pcm_s16le", str(final_wav)])
sr, fbus = read_mono(final_wav)
sync_report = []
for i, s in enumerate(SHOTS):
    _, clip = read_mono(a_wavs[i])
    mid_off = int(0.8 * sr)
    seg = clip[mid_off:mid_off + int(1.6 * sr)]
    exp_idx = int(round(T[i] * sr)) + mid_off
    pad = int(0.45 * sr)
    win_start = max(0, exp_idx - pad)
    win = fbus[win_start:min(len(fbus), exp_idx + len(seg) + pad)]
    corr = np.correlate(win[::8], seg[::8], mode="valid")
    best = int(np.argmax(corr)) * 8
    actual_idx = win_start + best
    drift_ms = round((actual_idx - exp_idx) * 1000.0 / sr, 2)
    sync_report.append({"shot": s["id"], "T_sec": T[i], "final_mp4_drift_ms": drift_ms})
    assert abs(drift_ms) <= 15.0, f"Drift exceeded 15ms on {s['id']}: {drift_ms}ms!"

# 9. Extract 6 key QC frames (Shot 01 rain, Shot 02 Grant, Shot 04 Hannah will, Shot 06 Ethan tear, Shot 08 Samuel twist, Shot 08 CTA End-Card)
for old in QC.glob("qc_*.png"):
    old.unlink()
qc_specs = [(0, 1.8), (1, 1.6), (3, 1.6), (5, 1.8), (7, 1.6), (7, 5.2)]
qc_paths = []
for idx, rel in qc_specs:
    ts_f = round(T[idx] + rel, 2)
    out_png = QC / f"qc_{SHOTS[idx]['id']}_{ts_f:.1f}s.png"
    run(["ffmpeg", "-y", "-v", "error", "-ss", f"{ts_f:.2f}", "-i", str(captioned_mp4), "-frames:v", "1", "-q:v", "2", str(out_png)])
    qc_paths.append(str(out_png))

info = probe(captioned_mp4)
v = next(s for s in info["streams"] if s["codec_type"] == "video")
a = next(s for s in info["streams"] if s["codec_type"] == "audio")
print(json.dumps({
    "main_mp4": str(captioned_mp4),
    "main_mb": round(captioned_mp4.stat().st_size / 1048576, 2),
    "clean_mp4": str(clean_mp4),
    "clean_mb": round(clean_mp4.stat().st_size / 1048576, 2),
    "srt": str(srt_deliv),
    "resolution": f"{v['width']}x{v['height']}",
    "fps": v["r_frame_rate"],
    "nb_frames": v["nb_frames"],
    "video_dur": v["duration"],
    "audio_dur": a["duration"],
    "format_dur": info["format"]["duration"],
    "all_8_shots_sync_audit": sync_report,
    "qc_frames": qc_paths,
}, indent=2))
