"""Fast Balanced-Tree Transitional Hollywood Cinema FFmpeg Assembler (12 clips -> 11 smooth xfade + acrossfade + Colab score + 7 SFX)."""

from __future__ import annotations

import json
import shutil
import subprocess
from pathlib import Path


ROOT = Path(r"c:\Users\NTK\Projects\NTK MCP\AI-MICRO-DRAMA\prea_hollywood_flagship")
M = json.loads((ROOT / "05_edit" / "edit_manifest.json").read_text(encoding="utf-8"))
WORK = ROOT / "05_edit" / "_work"
WORK.mkdir(parents=True, exist_ok=True)
DELIV = ROOT / "06_deliverables"
DELIV.mkdir(parents=True, exist_ok=True)
QC = ROOT / "05_edit" / "qc_frames"
QC.mkdir(parents=True, exist_ok=True)


def run(cmd: list[str]) -> None:
    subprocess.run(cmd, check=True)


def probe(p: Path) -> dict:
    out = subprocess.check_output(
        ["ffprobe", "-v", "error", "-show_format", "-show_streams", "-of", "json", str(p)],
        text=True,
    )
    return json.loads(out)


def dur_of(p: Path) -> float:
    return float(probe(p)["format"]["duration"])


def xfade_pair(a: Path, b: Path, t_type: str, t_dur: float, out: Path) -> Path:
    da = dur_of(a)
    offset = round(da - t_dur, 3)
    fc = (
        f"[0:v][1:v]xfade=transition={t_type}:duration={t_dur:.2f}:offset={offset:.3f},format=yuv420p[v];"
        f"[0:a][1:a]acrossfade=d={t_dur:.2f}:c1=tri:c2=tri[a]"
    )
    run([
        "ffmpeg", "-y", "-v", "error",
        "-i", str(a), "-i", str(b),
        "-filter_complex", fc,
        "-map", "[v]", "-map", "[a]",
        "-c:v", "libx264", "-preset", "superfast", "-crf", "16", "-pix_fmt", "yuv420p",
        "-c:a", "aac", "-ar", "48000", "-ac", "2", "-b:a", "256k",
        str(out),
    ])
    return out


W, H, FPS = int(M["width"]), int(M["height"]), int(M["fps"])
slug = M["slug"]

# 1. Reuse already-normalized 1920x1080 clips (norm_01..12.mp4)
norm_paths: list[Path] = []
for idx, c in enumerate(M["clips"], start=1):
    out = WORK / f"norm_{idx:02d}.mp4"
    assert out.exists() and out.stat().st_size > 150_000, f"Missing normalized clip {out}"
    norm_paths.append(out)

# 2. Balanced binary tree xfade (never more than 2 video streams decoded at once -> 10x faster & low RAM!)
# Level 1: pairs (0+1), (2+3), (4+5), (6+7), (8+9), (10+11)
xf = [c["xfade_after"] for c in M["clips"]]
lvl1 = [
    xfade_pair(norm_paths[0], norm_paths[1], xf[0]["type"], xf[0]["dur"], WORK / "t1_01.mp4"),
    xfade_pair(norm_paths[2], norm_paths[3], xf[2]["type"], xf[2]["dur"], WORK / "t1_02.mp4"),
    xfade_pair(norm_paths[4], norm_paths[5], xf[4]["type"], xf[4]["dur"], WORK / "t1_03.mp4"),
    xfade_pair(norm_paths[6], norm_paths[7], xf[6]["type"], xf[6]["dur"], WORK / "t1_04.mp4"),
    xfade_pair(norm_paths[8], norm_paths[9], xf[8]["type"], xf[8]["dur"], WORK / "t1_05.mp4"),
    xfade_pair(norm_paths[10], norm_paths[11], xf[10]["type"], xf[10]["dur"], WORK / "t1_06.mp4"),
]
print("Level 1 pairs complete.", flush=True)

# Level 2: (0..3), (4..7), (8..11)
lvl2 = [
    xfade_pair(lvl1[0], lvl1[1], xf[1]["type"], xf[1]["dur"], WORK / "t2_01.mp4"),
    xfade_pair(lvl1[2], lvl1[3], xf[5]["type"], xf[5]["dur"], WORK / "t2_02.mp4"),
    xfade_pair(lvl1[4], lvl1[5], xf[9]["type"], xf[9]["dur"], WORK / "t2_03.mp4"),
]
print("Level 2 acts complete.", flush=True)

# Level 3: (0..7) + (8..11) -> full seamless transitional cut!
act12 = xfade_pair(lvl2[0], lvl2[1], xf[3]["type"], xf[3]["dur"], WORK / "t3_01.mp4")
xfade_full = xfade_pair(act12, lvl2[2], xf[7]["type"], xf[7]["dur"], WORK / "xfade_full.mp4")

total_len = dur_of(xfade_full)
print(f"Full seamless transitional cut ready: {total_len:.2f}s", flush=True)

# 3. Mix separate Colab Hollywood orchestral score (sidechain-ducked under dialogue!) + all 7 Colab MMAudio SFX + crisp wide End-Card overlay
score_path = ROOT / M["score"]["path"]
endcard_path = ROOT / M["endcard"]["path"]
fade_in_t = float(M["endcard"]["fade_in_sec"])
fade_dur = float(M["endcard"]["fade_dur_sec"])
base_vol = float(M["score"]["base_volume"])
fin_vol = float(M["score"]["finale_volume"])

clean_mp4 = DELIV / f"{slug}_final_clean.mp4"
cmd2 = [
    "ffmpeg", "-y", "-v", "error",
    "-i", str(xfade_full),
    "-i", str(score_path),
    "-loop", "1", "-t", f"{total_len:.2f}", "-i", str(endcard_path),
]
for cue in M["sfx_cues"]:
    cmd2 += ["-i", str(ROOT / cue["path"])]

v_mix = (
    f"[2:v]format=rgba,fade=t=in:st={fade_in_t:.2f}:d={fade_dur:.2f}:alpha=1,"
    f"fade=t=out:st={total_len - 0.85:.2f}:d=0.80:alpha=1[card];"
    f"[0:v]fade=t=in:st=0:d=0.70[vin];"
    f"[vin][card]overlay=0:0:enable='gte(t,{fade_in_t:.2f})':shortest=1,"
    f"fade=t=out:st={total_len - 0.85:.2f}:d=0.80,format=yuv420p[vout]"
)

a_parts = [
    "[0:a]asplit=2[dlg_main][dlg_sc]",
    f"[1:a]aresample=48000,atrim=0:{total_len:.2f},afade=t=in:st=0:d=1.2,"
    f"volume='if(gte(t,{total_len - 5.5:.2f}),{fin_vol:.3f},{base_vol:.3f})':eval=frame,"
    f"afade=t=out:st={total_len - 1.6:.2f}:d=1.5[score_raw]",
    "[score_raw][dlg_sc]sidechaincompress=threshold=0.025:ratio=4.5:attack=25:release=380:makeup=1.0[score_ducked]",
]

sfx_labels = []
for idx, cue in enumerate(M["sfx_cues"], start=3):
    delay_ms = int(round(float(cue["at_sec"]) * 1000))
    vol = float(cue["volume"])
    lbl = f"[sfx{idx}]"
    a_parts.append(f"[{idx}:a]aresample=48000,volume={vol:.3f},adelay={delay_ms}|{delay_ms}{lbl}")
    sfx_labels.append(lbl)

all_audio_inputs = "[dlg_main][score_ducked]" + "".join(sfx_labels)
n_inputs = 2 + len(sfx_labels)
a_parts.append(f"{all_audio_inputs}amix=inputs={n_inputs}:duration=first:normalize=0,loudnorm=I=-14:TP=-1.5:LRA=11[aout]")

cmd2 += [
    "-filter_complex", v_mix + ";" + ";".join(a_parts),
    "-map", "[vout]", "-map", "[aout]",
    "-t", f"{total_len:.2f}",
    "-c:v", "libx264", "-preset", "superfast", "-crf", "18", "-pix_fmt", "yuv420p",
    "-c:a", "aac", "-ar", "48000", "-ac", "2", "-b:a", "192k",
    "-movflags", "+faststart",
    str(clean_mp4),
]
run(cmd2)
print("Clean master complete.", flush=True)

# 4. Burn crisp cinema-style captions onto main deliverable + copy SRT
srt_src = ROOT / M["captions_srt"]
srt_deliv = DELIV / f"{slug}.srt"
srt_deliv.write_text(srt_src.read_text(encoding="utf-8"), encoding="utf-8")

esc_srt = str(srt_src.resolve()).replace("\\", "/").replace(":", "\\:")
captioned_mp4 = DELIV / f"{slug}_final_captioned.mp4"
sub_style = (
    "FontName=Arial,FontSize=17,Bold=1,"
    "PrimaryColour=&H00FFFFFF,OutlineColour=&H00080808,"
    "BorderStyle=1,Outline=2,Shadow=1,Alignment=2,MarginV=30,MarginL=60,MarginR=60"
)
run([
    "ffmpeg", "-y", "-v", "error",
    "-i", str(clean_mp4),
    "-vf", f"subtitles='{esc_srt}':force_style='{sub_style}'",
    "-c:v", "libx264", "-preset", "superfast", "-crf", "18", "-pix_fmt", "yuv420p",
    "-c:a", "copy",
    "-movflags", "+faststart",
    str(captioned_mp4),
])

# 5. Extract 12 QC frames + 3 final mixed audio previews across Acts I, II, III
qc_times = [2.5, 9.5, 16.0, 22.5, 29.0, 35.5, 42.0, 48.5, 55.0, 61.5, 68.0, 77.8]
qc_paths = []
for i, ts in enumerate(qc_times, start=1):
    out_png = QC / f"qc_{i:02d}_{ts:.1f}s.png"
    run(["ffmpeg", "-y", "-v", "error", "-ss", f"{ts:.2f}", "-i", str(captioned_mp4), "-frames:v", "1", "-q:v", "2", str(out_png)])
    qc_paths.append(str(out_png))

run(["ffmpeg", "-y", "-v", "error", "-ss", "16", "-t", "12", "-i", str(captioned_mp4), "-vn", "-c:a", "libmp3lame", "-q:a", "4", str(QC / "qc_audio_act1_to_act2.mp3")])
run(["ffmpeg", "-y", "-v", "error", "-ss", "68", "-t", "14", "-i", str(captioned_mp4), "-vn", "-c:a", "libmp3lame", "-q:a", "4", str(QC / "qc_audio_finale.mp3")])

info = probe(captioned_mp4)
v = next(s for s in info["streams"] if s["codec_type"] == "video")
a = next(s for s in info["streams"] if s["codec_type"] == "audio")
print(json.dumps({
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
}, indent=2))
