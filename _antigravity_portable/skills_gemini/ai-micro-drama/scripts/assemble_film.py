"""Deterministic FFmpeg assembler & QC frame extractor for AI Micro Drama."""

from __future__ import annotations

import argparse
import json
import os
import subprocess
from pathlib import Path
from typing import Any


def _run(cmd: list[str]) -> None:
    subprocess.run(cmd, check=True)


def _probe_json(path: str) -> dict[str, Any]:
    out = subprocess.check_output(
        ["ffprobe", "-v", "error", "-show_format", "-show_streams", "-of", "json", path],
        text=True,
    )
    return json.loads(out)


def _has_audio(info: dict[str, Any]) -> bool:
    return any(s.get("codec_type") == "audio" for s in info.get("streams", []))


def _escape_ass_path(p: Path) -> str:
    return str(p.resolve()).replace("\\", "/").replace(":", "\\:")


def assemble(manifest_path: Path, extract_qc_frames: bool = False) -> dict[str, Any]:
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    project_root = manifest_path.parent.parent
    work_dir = project_root / "05_edit" / "_work"
    work_dir.mkdir(parents=True, exist_ok=True)
    deliverables_dir = project_root / "06_deliverables"
    deliverables_dir.mkdir(parents=True, exist_ok=True)

    slug = manifest.get("slug", project_root.name)
    width = int(manifest.get("width", 1080))
    height = int(manifest.get("height", 1920))
    fps = int(manifest.get("fps", 30))

    norm_clips: list[Path] = []
    for idx, clip in enumerate(manifest["clips"], start=1):
        src = Path(clip["path"])
        if not src.is_absolute():
            src = (project_root / src).resolve()
        if not src.exists():
            raise FileNotFoundError(f"Clip {idx} missing: {src}")

        info = _probe_json(str(src))
        out_clip = work_dir / f"clip_{idx:02d}.mp4"
        start = clip.get("trim_start")
        duration = clip.get("duration")

        vf = (
            f"scale={width}:{height}:force_original_aspect_ratio=increase,"
            f"crop={width}:{height},setsar=1,fps={fps},format=yuv420p"
        )
        cmd = ["ffmpeg", "-y"]
        if start is not None:
            cmd += ["-ss", str(start)]
        cmd += ["-i", str(src)]
        if not _has_audio(info):
            cmd += ["-f", "lavfi", "-i", "anullsrc=r=48000:cl=stereo"]
        if duration is not None:
            cmd += ["-t", str(duration)]
        cmd += ["-vf", vf, "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p"]
        if _has_audio(info):
            cmd += ["-c:a", "aac", "-ar", "48000", "-ac", "2", "-b:a", "192k"]
        else:
            cmd += ["-map", "0:v:0", "-map", "1:a:0", "-shortest", "-c:a", "aac", "-ar", "48000", "-ac", "2", "-b:a", "192k"]
        cmd.append(str(out_clip))
        _run(cmd)
        norm_clips.append(out_clip)

    concat_list = work_dir / "concat.txt"
    concat_list.write_text(
        "\n".join(f"file '{c.resolve().as_posix()}'" for c in norm_clips),
        encoding="utf-8",
    )

    joined_video = work_dir / "joined.mp4"
    _run([
        "ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", str(concat_list),
        "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p",
        "-c:a", "aac", "-ar", "48000", "-ac", "2", "-b:a", "192k",
        str(joined_video),
    ])

    # Optional BGM / narration mix
    clean_mp4 = deliverables_dir / f"{slug}_final_clean.mp4"
    bgm_cfg = manifest.get("bgm")
    narration_cfg = manifest.get("narration")

    if narration_cfg or bgm_cfg:
        cmd = ["ffmpeg", "-y", "-i", str(joined_video)]
        inputs_idx = 1
        nar_idx = None
        bgm_idx = None
        if narration_cfg:
            nar_path = Path(narration_cfg["path"])
            if not nar_path.is_absolute():
                nar_path = (project_root / nar_path).resolve()
            cmd += ["-i", str(nar_path)]
            nar_idx = inputs_idx
            inputs_idx += 1
        if bgm_cfg:
            bgm_path = Path(bgm_cfg["path"])
            if not bgm_path.is_absolute():
                bgm_path = (project_root / bgm_path).resolve()
            cmd += ["-stream_loop", "-1", "-i", str(bgm_path)]
            bgm_idx = inputs_idx
            inputs_idx += 1

        bgm_vol = float(bgm_cfg.get("volume", 0.14)) if bgm_cfg else 0.14
        clip_vol = float(manifest.get("clip_audio_volume", 1.0))

        if nar_idx is not None and bgm_idx is not None:
            fc = (
                f"[0:a]volume={clip_vol}[ca];"
                f"[{nar_idx}:a]aresample=48000[na];"
                f"[ca][na]amix=inputs=2:duration=first:normalize=0[voice];"
                f"[{bgm_idx}:a]aresample=48000,volume={bgm_vol}[bg];"
                f"[voice][bg]amix=inputs=2:duration=first:normalize=0,"
                f"loudnorm=I=-14:TP=-1.5:LRA=11[aout]"
            )
        elif nar_idx is not None:
            fc = (
                f"[0:a]volume={clip_vol}[ca];"
                f"[{nar_idx}:a]aresample=48000[na];"
                f"[ca][na]amix=inputs=2:duration=first:normalize=0,"
                f"loudnorm=I=-14:TP=-1.5:LRA=11[aout]"
            )
        else:
            fc = (
                f"[0:a]volume={clip_vol}[ca];"
                f"[{bgm_idx}:a]aresample=48000,volume={bgm_vol}[bg];"
                f"[ca][bg]amix=inputs=2:duration=first:normalize=0,"
                f"loudnorm=I=-14:TP=-1.5:LRA=11[aout]"
            )

        cmd += [
            "-filter_complex", fc,
            "-map", "0:v:0", "-map", "[aout]",
            "-c:v", "copy", "-c:a", "aac", "-ar", "48000", "-b:a", "192k",
            "-movflags", "+faststart", "-shortest", str(clean_mp4),
        ]
        _run(cmd)
    else:
        _run([
            "ffmpeg", "-y", "-i", str(joined_video),
            "-c:v", "copy",
            "-af", "loudnorm=I=-14:TP=-1.5:LRA=11",
            "-c:a", "aac", "-ar", "48000", "-b:a", "192k",
            "-movflags", "+faststart", str(clean_mp4),
        ])

    captioned_mp4 = deliverables_dir / f"{slug}_final_captioned.mp4"
    captions_path = manifest.get("captions_srt")
    if captions_path:
        srt = Path(captions_path)
        if not srt.is_absolute():
            srt = (project_root / srt).resolve()
        if srt.exists():
            sub_filter = (
                f"subtitles='{_escape_ass_path(srt)}':"
                "force_style='FontName=Arial,FontSize=15,Bold=1,"
                "PrimaryColour=&H00FFFFFF,OutlineColour=&H00000000,"
                "BorderStyle=1,Outline=2,Shadow=1,Alignment=2,MarginV=58'"
            )
            _run([
                "ffmpeg", "-y", "-i", str(clean_mp4),
                "-vf", sub_filter,
                "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p",
                "-c:a", "copy", "-movflags", "+faststart",
                str(captioned_mp4),
            ])
            # Copy SRT to deliverables
            (deliverables_dir / f"{slug}.srt").write_text(srt.read_text(encoding="utf-8"), encoding="utf-8")

    main_mp4 = captioned_mp4 if captioned_mp4.exists() else clean_mp4
    probe = _probe_json(str(main_mp4))
    v_stream = next(s for s in probe["streams"] if s["codec_type"] == "video")
    result = {
        "main_mp4": str(main_mp4),
        "clean_mp4": str(clean_mp4),
        "width": v_stream.get("width"),
        "height": v_stream.get("height"),
        "codec": v_stream.get("codec_name"),
        "duration_sec": round(float(probe["format"]["duration"]), 2),
        "qc_frames": [],
    }

    if extract_qc_frames:
        qc_dir = project_root / "05_edit" / "qc_frames"
        qc_dir.mkdir(parents=True, exist_ok=True)
        dur = float(probe["format"]["duration"])
        count = max(6, min(12, int(dur // 3)))
        for i in range(count):
            ts = round(max(0.2, (dur * (i + 0.5)) / count), 2)
            out_png = qc_dir / f"qc_{i+1:02d}_{ts:.1f}s.png"
            _run(["ffmpeg", "-y", "-ss", str(ts), "-i", str(main_mp4), "-frames:v", "1", "-q:v", "2", str(out_png)])
            result["qc_frames"].append(str(out_png))

    print(json.dumps(result, indent=2))
    return result


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--manifest", required=True, help="Path to edit_manifest.json")
    parser.add_argument("--extract-qc-frames", action="store_true", help="Extract QC inspection PNG frames")
    args = parser.parse_args()
    assemble(Path(args.manifest), extract_qc_frames=args.extract_qc_frames)


if __name__ == "__main__":
    main()
