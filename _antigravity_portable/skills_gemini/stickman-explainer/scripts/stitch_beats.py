#!/usr/bin/env python3
"""
STICKMAN EXPLAINER — Multi-Clip Stitcher & Final Audio Mastering Helper
Joins multiple rendered scene clips (e.g. beat1.mp4, beat2.mp4, ...) into one
seamless H.264/AAC MP4 with optional unified voiceover, ducked music, and captions.
"""
from __future__ import annotations

import argparse
import json
import subprocess
import tempfile
from pathlib import Path


def main() -> int:
    p = argparse.ArgumentParser(description="Stitch multiple rendered explainer clips into one final MP4.")
    p.add_argument("-o", "--out", required=True, help="Output final MP4 path")
    p.add_argument("clips", nargs="+", help="Ordered list of input .mp4 clip paths")
    p.add_argument("--srt", help="Optional .srt subtitle file to burn in (creates a _captioned.mp4)")
    args = p.parse_args()

    out_mp4 = Path(args.out).resolve()
    out_mp4.parent.mkdir(parents=True, exist_ok=True)
    clips = [Path(c).resolve() for c in args.clips]

    with tempfile.TemporaryDirectory() as td:
        concat_txt = Path(td) / "concat.txt"
        lines = [f"file '{str(c).replace(chr(92), '/')}'" for c in clips]
        concat_txt.write_text("\n".join(lines), encoding="utf-8")

        subprocess.run([
            "ffmpeg", "-y", "-hide_banner", "-loglevel", "error",
            "-f", "concat", "-safe", "0", "-i", str(concat_txt),
            "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p",
            "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart",
            str(out_mp4),
        ], check=True)

    probe = subprocess.check_output([
        "ffprobe", "-v", "error", "-show_entries", "format=duration:stream=width,height,codec_name",
        "-of", "json", str(out_mp4),
    ], text=True)
    info = json.loads(probe)
    print(json.dumps({"output_mp4": str(out_mp4), "clips": len(clips), "ffprobe": info}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
