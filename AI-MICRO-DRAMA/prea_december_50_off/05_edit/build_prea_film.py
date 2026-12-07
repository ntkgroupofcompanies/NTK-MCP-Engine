"""Deterministic broadcast assembly + QC frame extractor for PREA Enterprise 60s Micro-Drama."""

from __future__ import annotations

import json
import subprocess
from pathlib import Path


ROOT = Path(r"c:\Users\NTK\Projects\NTK MCP\AI-MICRO-DRAMA\prea_december_50_off")
MANIFEST = json.loads((ROOT / "05_edit" / "edit_manifest.json").read_text(encoding="utf-8"))
WORK = ROOT / "05_edit" / "_work"
WORK.mkdir(parents=True, exist_ok=True)
DELIV = ROOT / "06_deliverables"
DELIV.mkdir(parents=True, exist_ok=True)
QC = ROOT / "05_edit" / "qc_frames"
QC.mkdir(parents=True, exist_ok=True)


def run(cmd: list[str]) -> None:
    subprocess.run(cmd, check=True)


def probe(path: Path) -> dict:
    out = subprocess.check_output(
        ["ffprobe", "-v", "error", "-show_format", "-show_streams", "-of", "json", str(path)],
        text=True,
    )
    return json.loads(out)


W, H, FPS = MANIFEST["width"], MANIFEST["height"], MANIFEST["fps"]
slug = MANIFEST["slug"]

norm_files: list[Path] = []
for idx, c in enumerate(MANIFEST["clips"], start=1):
    src = ROOT / c["path"]
    out = WORK / f"norm_{idx:02d}.mp4"
    dur = float(c["duration"])
    hold = float(c.get("hold_tail_sec", 0.0))

    vf_parts = []
    if c.get("crop_border"):
        # Remove subtle 35mm rounded border on shot_01 cleanly
        vf_parts.append("crop=iw*0.95:ih*0.95")
    vf_parts.append(f"scale={W}:{H}:flags=lanczos:force_original_aspect_ratio=increase")
    vf_parts.append(f"crop={W}:{H},setsar=1,fps={FPS},format=yuv420p")
    if hold > 0:
        vf_parts.append(f"tpad=stop_mode=clone:stop_duration={hold:.2f}")

    # Smooth micro fade on audio edges (0.04s) to prevent any click between cuts
    af_parts = [
        "aresample=48000",
        "afade=t=in:st=0:d=0.04",
        f"afade=t=out:st={max(0.1, dur - 0.08):.2f}:d=0.08",
    ]
    if hold > 0:
        af_parts.append(f"apad=pad_dur={hold:.2f}")

    if out.exists() and out.stat().st_size > 100_000:
        norm_files.append(out)
        continue

    total_dur = dur + hold
    run([
        "ffmpeg", "-y", "-v", "error",
        "-i", str(src),
        "-t", f"{dur:.2f}",
        "-vf", ",".join(vf_parts),
        "-af", ",".join(af_parts),
        "-t", f"{total_dur:.2f}",
        "-c:v", "libx264", "-preset", "fast", "-crf", "17", "-pix_fmt", "yuv420p",
        "-c:a", "aac", "-ar", "48000", "-ac", "2", "-b:a", "192k",
        str(out),
    ])
    norm_files.append(out)

concat_txt = WORK / "concat.txt"
concat_txt.write_text("\n".join(f"file '{p.resolve().as_posix()}'" for p in norm_files), encoding="utf-8")

joined = WORK / "joined.mp4"
run([
    "ffmpeg", "-y", "-v", "error",
    "-f", "concat", "-safe", "0", "-i", str(concat_txt),
    "-c", "copy",
    str(joined),
])

total_len = float(probe(joined)["format"]["duration"])

# Layer subtle ducked Afrobeats BGM starting at 14.0s (when PREA enters!) + crisp CTA overlay fading in at 51.0s
bgm = ROOT / MANIFEST["bgm"]["path"]
endcard = ROOT / MANIFEST["endcard_overlay"]["path"]
bgm_start_ms = int(MANIFEST["bgm"]["start_sec"] * 1000)
bgm_vol = float(MANIFEST["bgm"]["volume"])
fade_in_t = float(MANIFEST["endcard_overlay"]["fade_in_sec"])
fade_dur = float(MANIFEST["endcard_overlay"]["fade_dur_sec"])

clean_mp4 = DELIV / f"{slug}_final_clean.mp4"
fc = (
    # Video: fade in transparent PNG CTA card smoothly from fade_in_t onward + gentle fade out last 0.6s
    f"[2:v]format=rgba,fade=t=in:st={fade_in_t:.2f}:d={fade_dur:.2f}:alpha=1[card];"
    f"[0:v][card]overlay=0:0:shortest=1,"
    f"fade=t=out:st={total_len - 0.55:.2f}:d=0.55,format=yuv420p[vout];"
    # Audio: keep native Veo dialogue crisp, bring in subtle Afrobeats groove at 14s with gentle swell on final 3s hold
    f"[1:a]aresample=48000,afade=t=in:st=0:d=1.8,adelay={bgm_start_ms}|{bgm_start_ms},"
    f"volume='if(gte(t,{total_len - 3.2:.2f}),{bgm_vol * 2.1:.3f},{bgm_vol:.3f})':eval=frame,"
    f"afade=t=out:st={total_len - 1.2:.2f}:d=1.2[bgm];"
    f"[0:a]aresample=48000[dlg];"
    f"[dlg][bgm]amix=inputs=2:duration=first:normalize=0,"
    f"loudnorm=I=-14:TP=-1.5:LRA=11[aout]"
)

run([
    "ffmpeg", "-y", "-v", "error",
    "-i", str(joined),
    "-stream_loop", "-1", "-i", str(bgm),
    "-loop", "1", "-t", f"{total_len:.2f}", "-i", str(endcard),
    "-filter_complex", fc,
    "-map", "[vout]", "-map", "[aout]",
    "-t", f"{total_len:.2f}",
    "-c:v", "libx264", "-preset", "fast", "-crf", "18", "-pix_fmt", "yuv420p",
    "-c:a", "aac", "-ar", "48000", "-ac", "2", "-b:a", "192k",
    "-movflags", "+faststart",
    str(clean_mp4),
])

# Burn safe-zone captions onto main deliverable
srt_src = ROOT / MANIFEST["captions_srt"]
srt_deliv = DELIV / f"{slug}.srt"
srt_deliv.write_text(srt_src.read_text(encoding="utf-8"), encoding="utf-8")

esc_srt = str(srt_src.resolve()).replace("\\", "/").replace(":", "\\:")
captioned_mp4 = DELIV / f"{slug}_final_captioned.mp4"
sub_style = (
    "FontName=Arial,FontSize=14,Bold=1,"
    "PrimaryColour=&H00FFFFFF,OutlineColour=&H00120804,"
    "BorderStyle=1,Outline=2,Shadow=1,Alignment=2,MarginV=62,MarginL=32,MarginR=32"
)
run([
    "ffmpeg", "-y", "-v", "error",
    "-i", str(clean_mp4),
    "-vf", f"subtitles='{esc_srt}':force_style='{sub_style}'",
    "-c:v", "libx264", "-preset", "fast", "-crf", "18", "-pix_fmt", "yuv420p",
    "-c:a", "copy",
    "-movflags", "+faststart",
    str(captioned_mp4),
])

# Extract 10 QC frames across every single shot + CTA end card
qc_times = [2.5, 10.5, 17.5, 24.5, 31.5, 38.5, 45.5, 50.0, 53.5, 57.0]
qc_paths = []
for i, ts in enumerate(qc_times, start=1):
    out_png = QC / f"qc_{i:02d}_{ts:.1f}s.png"
    run(["ffmpeg", "-y", "-v", "error", "-ss", f"{ts:.2f}", "-i", str(captioned_mp4), "-frames:v", "1", "-q:v", "2", str(out_png)])
    qc_paths.append(str(out_png))

info = probe(captioned_mp4)
v = next(s for s in info["streams"] if s["codec_type"] == "video")
a = next(s for s in info["streams"] if s["codec_type"] == "audio")
summary = {
    "main_mp4": str(captioned_mp4),
    "main_mb": round(captioned_mp4.stat().st_size / (1024 * 1024), 2),
    "clean_mp4": str(clean_mp4),
    "clean_mb": round(clean_mp4.stat().st_size / (1024 * 1024), 2),
    "srt": str(srt_deliv),
    "resolution": f"{v['width']}x{v['height']}",
    "video_codec": f"{v['codec_name']} ({v.get('pix_fmt')})",
    "fps": v.get("r_frame_rate"),
    "audio_codec": f"{a['codec_name']} {a.get('sample_rate')}Hz {a.get('channels')}ch",
    "duration_sec": round(float(info["format"]["duration"]), 2),
    "qc_frames": qc_paths,
}
print(json.dumps(summary, indent=2))
