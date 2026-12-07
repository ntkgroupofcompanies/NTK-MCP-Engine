#!/usr/bin/env python3
"""
BIGWIZ CARTOON STORIES — Environment & Capability Audit
Verifies zero-friction local rendering tools, voiceover engines, word-alignment tools,
and available system fonts across Windows, macOS, and Linux.
"""
from __future__ import annotations

import importlib.util
import json
import os
import platform
import shutil
import subprocess
from pathlib import Path


def has_module(name: str) -> bool:
    try:
        return importlib.util.find_spec(name) is not None
    except (ModuleNotFoundError, ValueError):
        return False


def cmd_version(cmd: list[str]) -> str | None:
    exe = shutil.which(cmd[0])
    if not exe:
        return None
    try:
        out = subprocess.check_output(cmd, stderr=subprocess.STDOUT, text=True, timeout=6)
        return out.strip().splitlines()[0][:120] if out.strip() else exe
    except Exception:
        return exe


def discover_fonts() -> dict[str, str | None]:
    candidates = {
        "impact": [
            r"C:\Windows\Fonts\impact.ttf",
            "/System/Library/Fonts/Supplemental/Impact.ttf",
            "/Library/Fonts/Impact.ttf",
            "/usr/share/fonts/truetype/msttcorefonts/Impact.ttf",
            "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
        ],
        "bold_sans": [
            r"C:\Windows\Fonts\arialbd.ttf",
            r"C:\Windows\Fonts\segoeuib.ttf",
            r"C:\Windows\Fonts\bahnschrift.ttf",
            "/System/Library/Fonts/Supplemental/Arial Bold.ttf",
            "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
            "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
        ],
        "serif": [
            r"C:\Windows\Fonts\georgiab.ttf",
            r"C:\Windows\Fonts\timesbd.ttf",
            "/System/Library/Fonts/Supplemental/Georgia Bold.ttf",
            "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf",
            "/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf",
        ],
    }
    found: dict[str, str | None] = {}
    for role, paths in candidates.items():
        match = next((p for p in paths if Path(p).exists()), None)
        found[role] = match
    return found


def main() -> int:
    os_name = platform.system()
    ffmpeg = cmd_version(["ffmpeg", "-version"])
    ffprobe = cmd_version(["ffprobe", "-version"])

    mods = {
        "pillow": has_module("PIL"),
        "numpy": has_module("numpy"),
        "scipy": has_module("scipy"),
        "edge_tts": has_module("edge_tts"),
        "faster_whisper": has_module("faster_whisper"),
        "whisper": has_module("whisper"),
        "google_genai": has_module("google.genai"),
        "rembg": has_module("rembg"),
    }

    missing_core = []
    if not ffmpeg or not ffprobe:
        missing_core.append("ffmpeg+ffprobe")
    for pkg, key in [("pillow", "pillow"), ("numpy", "numpy"), ("scipy", "scipy")]:
        if not mods[key]:
            missing_core.append(pkg)

    voice_ready = []
    if mods["edge_tts"]:
        voice_ready.append("edge-tts (FREE neural voices + exact word timestamps)")
    if mods["google_genai"] and bool(os.environ.get("GEMINI_API_KEY")):
        voice_ready.append("gemini-tts (Expressive Gemini TTS via GEMINI_API_KEY)")
    elif mods["google_genai"]:
        voice_ready.append("gemini-tts (SDK installed; set GEMINI_API_KEY to activate)")
    if os_name == "Windows":
        voice_ready.append("windows-sapi (Offline fallback)")
    elif os_name == "Darwin" and shutil.which("say"):
        voice_ready.append("macos-say (Offline fallback)")
    voice_ready.append("byo-audio (Upload MP3/WAV + automatic alignment)")

    alignment_mode = (
        "faster-whisper (true local word timestamps for uploaded MP3/WAV)"
        if mods["faster_whisper"]
        else ("openai-whisper (local word timestamps)" if mods["whisper"] else "script-guided speech-burst alignment")
    )

    install_hints = []
    pip_core = [p for p, k in [("pillow", "pillow"), ("numpy", "numpy"), ("scipy", "scipy")] if not mods[k]]
    if pip_core:
        install_hints.append(f"python -m pip install {' '.join(pip_core)}")
    if not mods["edge_tts"]:
        install_hints.append("python -m pip install edge-tts")
    if not ffmpeg:
        if os_name == "Windows":
            install_hints.append("winget install Gyan.FFmpeg")
        elif os_name == "Darwin":
            install_hints.append("brew install ffmpeg")
        else:
            install_hints.append("sudo apt-get install -y ffmpeg")

    report = {
        "skill": "bigwiz-cartoon-stories",
        "os": os_name,
        "python": platform.python_version(),
        "core_render_ready": len(missing_core) == 0,
        "missing_core": missing_core,
        "tools": {
            "ffmpeg": bool(ffmpeg),
            "ffmpeg_version": ffmpeg,
            "ffprobe": bool(ffprobe),
            **mods,
            "gemini_api_key_set": bool(os.environ.get("GEMINI_API_KEY")),
        },
        "voice_engines": voice_ready,
        "uploaded_audio_alignment": alignment_mode,
        "fonts": discover_fonts(),
        "recommended_install_commands": install_hints,
    }
    print(json.dumps(report, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
