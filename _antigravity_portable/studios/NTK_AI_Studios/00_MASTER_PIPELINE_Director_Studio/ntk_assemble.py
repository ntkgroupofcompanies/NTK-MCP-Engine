"""NTK Master Broadcast Assembler — Stage-verified local/Colab FFmpeg pipeline.

Assembles generated visuals (video clips, talking avatars, or still images
animated with smooth Ken Burns zoom), dialogue voice tracks, timed SFX cues,
auto-ducked background music (FFmpeg sidechaincompress), and burned subtitles
from a JSON Production Manifest into one mastered MP4.
"""

from __future__ import annotations

import argparse
import json
import os
import shutil
import subprocess
from pathlib import Path
from typing import Any


def _probe_duration(media_path: str) -> float:
    out = subprocess.check_output(
        [
            "ffprobe",
            "-v",
            "error",
            "-show_entries",
            "format=duration",
            "-of",
            "default=noprint_wrappers=1:nokey=1",
            media_path,
        ],
        text=True,
    ).strip()
    return float(out)


def _has_audio_stream(media_path: str) -> bool:
    out = subprocess.check_output(
        [
            "ffprobe",
            "-v",
            "error",
            "-select_streams",
            "a",
            "-show_entries",
            "stream=index",
            "-of",
            "csv=p=0",
            media_path,
        ],
        text=True,
    ).strip()
    return bool(out)


def _escape_sub_path(path_str: str) -> str:
    """Escape a subtitle path cleanly for FFmpeg's libass subtitles filter."""
    abs_p = os.path.abspath(path_str).replace("\\", "/")
    return abs_p.replace(":", "\\:")


def _probe_dims(media_path: str) -> tuple[int, int]:
    out = subprocess.check_output(
        [
            "ffprobe",
            "-v",
            "error",
            "-select_streams",
            "v:0",
            "-show_entries",
            "stream=width,height",
            "-of",
            "csv=p=0:s=x",
            media_path,
        ],
        text=True,
    ).strip()
    w_s, h_s = out.split("x")
    return int(w_s), int(h_s)


def _aspect_filter(src_w: int, src_h: int, width: int, height: int, fps: int, pad_sec: float = 0.0) -> list[str]:
    """Use blurred pillarbox if aspect ratio differs >1.35x so faces/heads never crop off."""
    src_ar = src_w / max(src_h, 1)
    dst_ar = width / max(height, 1)
    ratio = max(src_ar / dst_ar, dst_ar / src_ar)
    tail = f",tpad=stop_mode=clone:stop_duration={pad_sec:.3f}" if pad_sec > 0 else ""
    if ratio > 1.35:
        fc = (
            f"[0:v]split=2[bg][fg];"
            f"[bg]scale={width}:{height}:force_original_aspect_ratio=increase,"
            f"crop={width}:{height},boxblur=24:6,setsar=1[b];"
            f"[fg]scale={width}:{height}:force_original_aspect_ratio=decrease,setsar=1[f];"
            f"[b][f]overlay=(W-w)/2:(H-h)/2,fps={fps},format=yuv420p{tail}[vout]"
        )
        return ["-filter_complex", fc, "-map", "[vout]"]
    vf = (
        f"scale={width}:{height}:force_original_aspect_ratio=increase,"
        f"crop={width}:{height},setsar=1,fps={fps},format=yuv420p{tail}"
    )
    return ["-vf", vf]


def _render_normalized_scene(
    scene: dict[str, Any],
    idx: int,
    work_dir: Path,
    base_dir: Path,
    width: int,
    height: int,
    fps: int,
) -> tuple[str, str | None, float]:
    """Normalize one scene into uniform H.264/48kHz intermediate files."""
    src_raw = scene["visual"]
    src_path = str((base_dir / src_raw).resolve()) if not os.path.isabs(src_raw) else src_raw
    if not os.path.exists(src_path):
        raise FileNotFoundError(f"Scene {idx} visual not found: {src_path}")

    voice_raw = scene.get("voice")
    voice_path = None
    if voice_raw:
        voice_path = str((base_dir / voice_raw).resolve()) if not os.path.isabs(voice_raw) else voice_raw
        if not os.path.exists(voice_path):
            raise FileNotFoundError(f"Scene {idx} voice not found: {voice_path}")

    kind = scene.get("kind", "video")
    target_dur = float(scene.get("duration") or 0.0)
    if target_dur <= 0:
        if voice_path:
            target_dur = _probe_duration(voice_path)
        elif kind == "image":
            target_dur = 4.0
        else:
            target_dur = _probe_duration(src_path)

    out_vid = str(work_dir / f"scene_{idx:03d}.mp4")

    if kind == "image":
        if scene.get("ken_burns", True):
            # Centered smooth Ken Burns gentle push-in over target_dur
            total_frames = max(int(round(target_dur * fps)), fps)
            kb_filter = (
                f"scale={width*2}:{height*2}:force_original_aspect_ratio=increase,"
                f"crop={width*2}:{height*2},"
                f"zoompan=z='min(zoom+0.0005,1.06)':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d={total_frames}:s={width}x{height}:fps={fps},"
                f"setsar=1,format=yuv420p"
            )
        else:
            kb_filter = (
                f"scale={width}:{height}:force_original_aspect_ratio=increase,"
                f"crop={width}:{height},setsar=1,fps={fps},format=yuv420p"
            )
        subprocess.run(
            [
                "ffmpeg",
                "-y",
                "-v",
                "error",
                "-loop",
                "1",
                "-i",
                src_path,
                "-vf",
                kb_filter,
                "-t",
                f"{target_dur:.3f}",
                "-c:v",
                "libx264",
                "-crf",
                "17",
                "-preset",
                "medium",
                "-an",
                out_vid,
            ],
            check=True,
        )
    else:
        src_dur = _probe_duration(src_path)
        src_w, src_h = _probe_dims(src_path)
        pad_sec = max(0.0, target_dur - src_dur) if src_dur < target_dur - 0.05 else 0.0
        v_args = _aspect_filter(src_w, src_h, width, height, fps, pad_sec=pad_sec)
        subprocess.run(
            [
                "ffmpeg",
                "-y",
                "-v",
                "error",
                "-i",
                src_path,
                *v_args,
                "-t",
                f"{target_dur:.3f}",
                "-c:v",
                "libx264",
                "-crf",
                "17",
                "-preset",
                "medium",
                "-an",
                out_vid,
            ],
            check=True,
        )

    # Normalize speech/scene audio to 48 kHz stereo PCM wav matched to target_dur
    out_aud = str(work_dir / f"scene_{idx:03d}.wav")
    audio_src = voice_path or (src_path if scene.get("keep_video_audio", True) and _has_audio_stream(src_path) else None)
    if audio_src:
        subprocess.run(
            [
                "ffmpeg",
                "-y",
                "-v",
                "error",
                "-i",
                audio_src,
                "-af",
                f"aresample=48000,aformat=channel_layouts=stereo,apad,atrim=0:{target_dur:.3f}",
                "-c:a",
                "pcm_s16le",
                out_aud,
            ],
            check=True,
        )
        return out_vid, out_aud, target_dur

    # Generate clean digital silence for silent B-roll slots
    subprocess.run(
        [
            "ffmpeg",
            "-y",
            "-v",
            "error",
            "-f",
            "lavfi",
            "-i",
            "anullsrc=r=48000:cl=stereo",
            "-t",
            f"{target_dur:.3f}",
            "-c:a",
            "pcm_s16le",
            out_aud,
        ],
        check=True,
    )
    return out_vid, out_aud, target_dur


def assemble_manifest(manifest_path: str, output_path: str) -> dict[str, Any]:
    """Build final mastered MP4 from a NTK JSON production manifest."""
    mpath = Path(manifest_path).resolve()
    base_dir = mpath.parent
    manifest = json.loads(mpath.read_text(encoding="utf-8"))

    width = int(manifest.get("width", 1280))
    height = int(manifest.get("height", 704))
    fps = int(manifest.get("fps", 25))
    scenes = manifest.get("scenes", [])
    if not scenes:
        raise ValueError("Manifest contains no scenes.")

    out_file = Path(output_path).resolve()
    out_file.parent.mkdir(parents=True, exist_ok=True)
    work_dir = out_file.parent / f"._{out_file.stem}_work"
    shutil.rmtree(work_dir, ignore_errors=True)
    work_dir.mkdir(parents=True, exist_ok=True)

    scene_vids: list[str] = []
    scene_auds: list[str] = []
    total_dur = 0.0
    for idx, sc in enumerate(scenes):
        v, a, d = _render_normalized_scene(sc, idx, work_dir, base_dir, width, height, fps)
        scene_vids.append(v)
        scene_auds.append(a)
        total_dur += d

    # Concat normalized video & speech stems cleanly
    vid_list = work_dir / "vids.txt"
    aud_list = work_dir / "auds.txt"
    vid_list.write_text("\n".join(f"file '{Path(p).as_posix()}'" for p in scene_vids), encoding="utf-8")
    aud_list.write_text("\n".join(f"file '{Path(p).as_posix()}'" for p in scene_auds), encoding="utf-8")

    concat_vid = str(work_dir / "concat_video.mp4")
    speech_stem = str(work_dir / "speech_stem.wav")
    subprocess.run(
        ["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", str(vid_list), "-c:v", "copy", concat_vid],
        check=True,
    )
    subprocess.run(
        ["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", str(aud_list), "-c:a", "pcm_s16le", speech_stem],
        check=True,
    )

    # Normalize speech stem to broadcast -14 LUFS
    speech_norm = str(work_dir / "speech_norm.wav")
    subprocess.run(
        [
            "ffmpeg",
            "-y",
            "-v",
            "error",
            "-i",
            speech_stem,
            "-af",
            "loudnorm=I=-14:TP=-1.5:LRA=11",
            "-c:a",
            "pcm_s16le",
            speech_norm,
        ],
        check=True,
    )

    # Optional timed SFX mixing + optional auto-ducked Music Score
    master_audio = speech_norm
    cmd_inputs = ["-i", speech_norm]
    filter_parts: list[str] = ["[0:a]asplit=2[sp_mix][sp_sc]"]
    mix_labels: list[str] = ["[sp_mix]"]
    in_idx = 1

    for sfx in manifest.get("sfx", []):
        s_raw = sfx["path"]
        s_path = str((base_dir / s_raw).resolve()) if not os.path.isabs(s_raw) else s_raw
        if not os.path.exists(s_path):
            raise FileNotFoundError(f"SFX file not found: {s_path}")
        delay_ms = max(0, int(round(float(sfx.get("offset_sec", 0.0)) * 1000)))
        gain_db = float(sfx.get("gain_db", -6.0))
        lbl = f"sfx{in_idx}"
        cmd_inputs.extend(["-i", s_path])
        filter_parts.append(
            f"[{in_idx}:a]aresample=48000,aformat=channel_layouts=stereo,"
            f"volume={gain_db}dB,adelay={delay_ms}|{delay_ms}[{lbl}]"
        )
        mix_labels.append(f"[{lbl}]")
        in_idx += 1

    music_cfg = manifest.get("music")
    if music_cfg and music_cfg.get("path"):
        m_raw = music_cfg["path"]
        m_path = str((base_dir / m_raw).resolve()) if not os.path.isabs(m_raw) else m_raw
        if not os.path.exists(m_path):
            raise FileNotFoundError(f"Music file not found: {m_path}")
        base_gain_db = float(music_cfg.get("base_gain_db", -12.0))
        fade_out_dur = float(music_cfg.get("fade_out_sec", 2.0))
        fade_start = max(0.0, total_dur - fade_out_dur)
        cmd_inputs.extend(["-stream_loop", "-1", "-i", m_path])
        filter_parts.append(
            f"[{in_idx}:a]aresample=48000,atrim=0:{total_dur:.3f},"
            f"afade=t=in:st=0:d=0.8,afade=t=out:st={fade_start:.3f}:d={fade_out_dur:.3f},"
            f"volume={base_gain_db}dB[bgm_raw]"
        )
        # Sidechain compress music under dialogue automatically
        filter_parts.append(
            "[bgm_raw][sp_sc]sidechaincompress=threshold=0.02:ratio=6:attack=40:release=450[bgm_duck]"
        )
        mix_labels.append("[bgm_duck]")
        in_idx += 1

    if len(mix_labels) > 1:
        master_audio = str(work_dir / "master_mix.wav")
        fc = ";".join(filter_parts) + f";{''.join(mix_labels)}amix=inputs={len(mix_labels)}:duration=first:normalize=0,alimiter=limit=0.95[aout]"
        subprocess.run(
            ["ffmpeg", "-y", "-v", "error", *cmd_inputs, "-filter_complex", fc, "-map", "[aout]", "-c:a", "pcm_s16le", master_audio],
            check=True,
        )

    # Final video + audio mux (+ optional burned SRT subtitles)
    srt_raw = manifest.get("subtitles_srt")
    vf_final: list[str] = []
    if srt_raw:
        srt_path = str((base_dir / srt_raw).resolve()) if not os.path.isabs(srt_raw) else srt_raw
        if not os.path.exists(srt_path):
            raise FileNotFoundError(f"Subtitle file not found: {srt_path}")
        esc = _escape_sub_path(srt_path)
        if height > width:
            sub_style = "FontName=Arial,FontSize=11,Bold=1,PrimaryColour=&H00FFFFFF,OutlineColour=&H00000000,BackColour=&H70000000,BorderStyle=1,Outline=1.5,Shadow=1,MarginL=16,MarginR=16,MarginV=26"
        else:
            sub_style = "FontName=Arial,FontSize=20,Bold=1,PrimaryColour=&H00FFFFFF,OutlineColour=&H00000000,Outline=2,MarginV=34"
        vf_final = [
            "-vf",
            f"subtitles='{esc}':force_style='{sub_style}'",
            "-c:v",
            "libx264",
            "-crf",
            "17",
            "-preset",
            "medium",
            "-pix_fmt",
            "yuv420p",
        ]
    else:
        vf_final = ["-c:v", "copy"]

    subprocess.run(
        [
            "ffmpeg",
            "-y",
            "-v",
            "error",
            "-i",
            concat_vid,
            "-i",
            master_audio,
            "-map",
            "0:v:0",
            "-map",
            "1:a:0",
            *vf_final,
            "-c:a",
            "aac",
            "-b:a",
            "192k",
            "-shortest",
            "-movflags",
            "+faststart",
            str(out_file),
        ],
        check=True,
    )

    shutil.rmtree(work_dir, ignore_errors=True)
    return {
        "output": str(out_file),
        "bytes": out_file.stat().st_size,
        "duration_sec": round(total_dur, 3),
        "scenes": len(scenes),
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="NTK Master Broadcast Assembler")
    parser.add_argument("--manifest", required=True, help="Path to JSON production manifest")
    parser.add_argument("--output", required=True, help="Output mastered .mp4 path")
    args = parser.parse_args()
    res = assemble_manifest(args.manifest, args.output)
    print(json.dumps(res, indent=2))


if __name__ == "__main__":
    main()
