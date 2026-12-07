#!/usr/bin/env python3
"""
STICKMAN EXPLAINER — Deterministic Local Video Renderer (100% Free)
Renders any HTML Stickman Motion Engine scene frame-by-frame in headless Chromium
and pipes raw frames directly to FFmpeg to produce a crisp H.264/AAC MP4.

Features:
  - 16:9 YouTube (1920x1080 or 4K), 9:16 Shorts/Reels/TikTok (1080x1920), 1:1 Square
  - Automatically injects voiceover.json (speech energy envelope + synced captions!)
  - Mixes Voiceover + Procedural SFX (from scene cues) + Ducked Royalty-Free Music Bed
  - Normalizes final audio to -14 LUFS broadcast/YouTube standard
  - Supports `--stills 0.5,2.0,4.5` for instant QC snapshots + automatic contact sheet
"""
from __future__ import annotations

import argparse
import json
import subprocess
import sys
import tempfile
from pathlib import Path

from playwright.sync_api import sync_playwright

SKILL_DIR = Path(__file__).resolve().parent.parent
ENGINE_DIR = SKILL_DIR / "resources" / "engine"
SFX_SCRIPT = SKILL_DIR / "scripts" / "sfx_and_music.py"

FORMATS = {
    "16x9": (1920, 1080),
    "9x16": (1080, 1920),
    "1x1": (1080, 1080),
}


def launch_browser(pw):
    exe = pw.chromium.executable_path
    if exe and Path(exe).exists():
        return pw.chromium.launch(headless=True)
    for ch in ("chrome", "msedge"):
        try:
            return pw.chromium.launch(headless=True, channel=ch)
        except Exception:
            continue
    return pw.chromium.launch(headless=True)


def build_injected_html(scene_html: Path, vo_meta: dict | None, width: int, height: int) -> str:
    raw = scene_html.read_text(encoding="utf-8")
    css = (ENGINE_DIR / "stickman.css").read_text(encoding="utf-8")
    js = (ENGINE_DIR / "stickman.js").read_text(encoding="utf-8")
    vo_json = json.dumps(vo_meta) if vo_meta else "null"
    inject_head = (
        f"<style>{css}</style>"
        f"<script>window.__SE_W={width};window.__SE_H={height};window.__SE_VO_META={vo_json};</script>"
        f"<script>{js}</script>"
    )
    if "</head>" in raw:
        return raw.replace("</head>", inject_head + "\n</head>", 1)
    return f"<!doctype html><html><head><meta charset='utf-8'>{inject_head}</head><body>{raw}</body></html>"


def mix_audio(
    out_wav: Path,
    duration: float,
    vo_wav: Path | None,
    cues: list[dict],
    music_mode: str,
    music_file: Path | None,
    music_gain_db: float,
) -> Path | None:
    tmp_dir = out_wav.parent
    sfx_wav = tmp_dir / "_sfx_track.wav"
    mus_wav = tmp_dir / "_music_track.wav"

    has_sfx = False
    if cues:
        cues_json = tmp_dir / "_cues.json"
        cues_json.write_text(json.dumps(cues), encoding="utf-8")
        subprocess.run(
            [sys.executable, str(SFX_SCRIPT), "cues", str(cues_json), f"{duration:.3f}", str(sfx_wav)],
            check=True,
        )
        has_sfx = True

    has_music = False
    if music_file and music_file.exists():
        mus_wav = music_file
        has_music = True
    elif music_mode and music_mode != "none":
        subprocess.run(
            [sys.executable, str(SFX_SCRIPT), "music", f"{duration:.3f}", str(mus_wav), "--mood", music_mode],
            check=True,
        )
        has_music = True

    has_vo = vo_wav is not None and vo_wav.exists()
    if not (has_vo or has_sfx or has_music):
        return None

    # Build FFmpeg filtergraph: duck music cleanly beneath voiceover, mix SFX, loudness normalize
    inputs: list[str] = []
    filters: list[str] = []
    mix_labels: list[str] = []
    idx = 0

    vo_idx = None
    if has_vo:
        inputs += ["-i", str(vo_wav)]
        vo_idx = idx
        filters.append(f"[{idx}:a]aresample=44100,aformat=channel_layouts=stereo,apad=whole_dur={duration:.3f},atrim=0:{duration:.3f}[vo_raw]")
        if has_music:
            filters.append("[vo_raw]asplit=2[vo_mix][vo_sc]")
            mix_labels.append("[vo_mix]")
        else:
            mix_labels.append("[vo_raw]")
        idx += 1

    if has_music:
        inputs += ["-stream_loop", "-1", "-i", str(mus_wav)]
        filters.append(f"[{idx}:a]aresample=44100,aformat=channel_layouts=stereo,atrim=0:{duration:.3f},volume={music_gain_db}dB[mus_pre]")
        if vo_idx is not None:
            filters.append("[mus_pre][vo_sc]sidechaincompress=threshold=0.04:ratio=5:attack=40:release=320[mus_duck]")
            mix_labels.append("[mus_duck]")
        else:
            mix_labels.append("[mus_pre]")
        idx += 1

    if has_sfx:
        inputs += ["-i", str(sfx_wav)]
        filters.append(f"[{idx}:a]aresample=44100,aformat=channel_layouts=stereo,apad=whole_dur={duration:.3f},atrim=0:{duration:.3f},volume=-4dB[sfx_mix]")
        mix_labels.append("[sfx_mix]")
        idx += 1

    if len(mix_labels) == 1:
        filters.append(f"{mix_labels[0]}loudnorm=I=-14:TP=-1.5:LRA=11[aout]")
    else:
        filters.append(f"{''.join(mix_labels)}amix=inputs={len(mix_labels)}:duration=first:normalize=0,loudnorm=I=-14:TP=-1.5:LRA=11[aout]")

    cmd = [
        "ffmpeg", "-y", "-hide_banner", "-loglevel", "error",
        *inputs,
        "-filter_complex", ";".join(filters),
        "-map", "[aout]",
        "-c:a", "pcm_s16le", "-ar", "44100",
        str(out_wav),
    ]
    subprocess.run(cmd, check=True)
    return out_wav


def main() -> int:
    p = argparse.ArgumentParser(description="Render a STICKMAN EXPLAINER HTML scene to MP4 or QC stills.")
    p.add_argument("scene", help="Path to scene .html file")
    p.add_argument("-o", "--out", help="Output .mp4 file path")
    p.add_argument("--format", choices=["16x9", "9x16", "1x1"], default="16x9")
    p.add_argument("--4k", dest="uhd", action="store_true", help="Render at 2x (4K) resolution")
    p.add_argument("--fps", type=int, default=30, help="Frames per second (default: 30)")
    p.add_argument("--vo-json", help="Path to voiceover.json generated by generate_voiceover.py")
    p.add_argument("--vo-wav", help="Override path to voiceover WAV/MP3")
    p.add_argument("--music", default="curious", choices=["curious", "upbeat", "dark-focus", "lofi-paper", "none"])
    p.add_argument("--music-file", help="Path to custom royalty-free music file (overrides --music)")
    p.add_argument("--music-db", type=float, default=-17.0, help="Music bed level in dB (default: -17)")
    p.add_argument("--no-sfx", action="store_true", help="Disable procedural SFX cues")
    p.add_argument("--stills", help="Comma-separated timestamps in seconds to capture PNG stills (e.g. 0.5,2.5,5.0)")
    p.add_argument("--contact-sheet", action="store_true", help="Also generate a 3x2 QC contact sheet JPG beside output MP4")
    args = p.parse_args()

    scene_path = Path(args.scene).resolve()
    w, h = FORMATS[args.format]
    if args.uhd:
        w, h = w * 2, h * 2

    vo_meta = None
    vo_wav = Path(args.vo_wav).resolve() if args.vo_wav else None
    if args.vo_json:
        vo_meta = json.loads(Path(args.vo_json).read_text(encoding="utf-8"))
        if vo_wav is None and vo_meta.get("audio_wav"):
            cand = Path(vo_meta["audio_wav"])
            if cand.exists():
                vo_wav = cand

    wrapped_html = build_injected_html(scene_path, vo_meta, w, h)
    # Write temporary wrapped HTML in same folder so relative character image paths resolve cleanly
    tmp_html = scene_path.parent / f"._render_{scene_path.stem}.html"
    tmp_html.write_text(wrapped_html, encoding="utf-8")

    try:
        with sync_playwright() as pw:
            browser = launch_browser(pw)
            page = browser.new_page(viewport={"width": w, "height": h}, device_scale_factor=1)
            errors = []
            page.on("pageerror", lambda err: errors.append(str(err)))
            page.goto(tmp_html.as_uri(), wait_until="networkidle")
            if errors:
                print("[JS ERRORS]", errors, file=sys.stderr)
                browser.close()
                return 1
            meta = page.evaluate("() => window.__SE_META || { duration: 5, cues: [] }")
            duration = float(meta.get("duration", 5.0))
            cues = [] if args.no_sfx else list(meta.get("cues", []))

            if args.stills:
                stamps = [float(x.strip()) for x in args.stills.split(",") if x.strip()]
                saved = []
                for ts in stamps:
                    t_clamped = max(0.0, min(duration, ts))
                    page.evaluate(f"window.__SE_SEEK({t_clamped:.4f})")
                    out_png = scene_path.parent / f"{scene_path.stem}_still_{t_clamped:.2f}s.png"
                    page.screenshot(path=str(out_png), type="png")
                    saved.append(str(out_png))
                browser.close()
                if errors:
                    print("[JS ERRORS]", errors, file=sys.stderr)
                print(json.dumps({"stills": saved, "duration": duration, "errors": errors}, indent=2))
                return 0 if not errors else 1

            if not args.out:
                print("Error: Provide -o OUTPUT.mp4 or --stills ...", file=sys.stderr)
                return 2

            out_mp4 = Path(args.out).resolve()
            out_mp4.parent.mkdir(parents=True, exist_ok=True)
            total_frames = max(1, int(round(duration * args.fps)))

            with tempfile.TemporaryDirectory() as td:
                td_path = Path(td)
                raw_video = td_path / "video_only.mp4"
                ff_cmd = [
                    "ffmpeg", "-y", "-hide_banner", "-loglevel", "error",
                    "-f", "image2pipe", "-vcodec", "png", "-r", str(args.fps), "-i", "-",
                    "-c:v", "libx264", "-preset", "medium", "-crf", "18",
                    "-pix_fmt", "yuv420p", "-movflags", "+faststart",
                    str(raw_video),
                ]
                proc = subprocess.Popen(ff_cmd, stdin=subprocess.PIPE)
                assert proc.stdin is not None
                for f_idx in range(total_frames):
                    t_cur = f_idx / float(args.fps)
                    page.evaluate(f"window.__SE_SEEK({t_cur:.5f})")
                    png_bytes = page.screenshot(type="png")
                    proc.stdin.write(png_bytes)
                proc.stdin.close()
                rc = proc.wait()
                browser.close()
                if rc != 0:
                    raise RuntimeError(f"FFmpeg video encode failed with exit code {rc}")

                mixed_audio = mix_audio(
                    td_path / "mixed.wav",
                    duration,
                    vo_wav,
                    cues,
                    args.music,
                    Path(args.music_file).resolve() if args.music_file else None,
                    args.music_db,
                )

                if mixed_audio and mixed_audio.exists():
                    subprocess.run([
                        "ffmpeg", "-y", "-hide_banner", "-loglevel", "error",
                        "-i", str(raw_video), "-i", str(mixed_audio),
                        "-c:v", "copy", "-c:a", "aac", "-b:a", "192k",
                        "-shortest", "-movflags", "+faststart",
                        str(out_mp4),
                    ], check=True)
                else:
                    subprocess.run([
                        "ffmpeg", "-y", "-hide_banner", "-loglevel", "error",
                        "-i", str(raw_video), "-f", "lavfi", "-i", "anullsrc=r=44100:cl=stereo",
                        "-c:v", "copy", "-c:a", "aac", "-shortest", "-movflags", "+faststart",
                        str(out_mp4),
                    ], check=True)

            sheet_path = None
            if args.contact_sheet:
                sheet_path = out_mp4.with_name(out_mp4.stem + "_sheet.jpg")
                fps_sample = max(0.2, 6.0 / max(1.0, duration))
                subprocess.run([
                    "ffmpeg", "-y", "-hide_banner", "-loglevel", "error",
                    "-i", str(out_mp4),
                    "-vf", f"fps={fps_sample:.3f},scale=480:-2,tile=3x2",
                    "-frames:v", "1", str(sheet_path),
                ], check=True)

            # Save cues beside output for editability
            out_mp4.with_suffix(".cues.json").write_text(json.dumps(cues, indent=2), encoding="utf-8")

            if errors:
                print("[JS ERRORS]", errors, file=sys.stderr)
            print(json.dumps({
                "output_mp4": str(out_mp4),
                "width": w,
                "height": h,
                "fps": args.fps,
                "duration": duration,
                "sfx_count": len(cues),
                "contact_sheet": str(sheet_path) if sheet_path else None,
                "errors": errors,
            }, indent=2))
            return 0 if not errors else 1
    finally:
        tmp_html.unlink(missing_ok=True)


if __name__ == "__main__":
    raise SystemExit(main())
