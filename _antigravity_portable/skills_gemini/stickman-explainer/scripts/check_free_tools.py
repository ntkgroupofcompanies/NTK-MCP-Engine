#!/usr/bin/env python3
"""
STICKMAN EXPLAINER — Free Tools Capability Audit & Guided Setup Advisor
Checks what free local tools are installed so the AI agent can guide the user
into the best 100% free workflow BEFORE generating any video.
"""
from __future__ import annotations

import importlib.util
import json
import platform
import shutil
import subprocess
import sys


def has_module(name: str) -> bool:
    return importlib.util.find_spec(name) is not None


def cmd_version(cmd: list[str]) -> str | None:
    exe = shutil.which(cmd[0])
    if not exe:
        return None
    try:
        out = subprocess.check_output(cmd, stderr=subprocess.STDOUT, text=True, timeout=6)
        return out.strip().splitlines()[0][:120] if out.strip() else exe
    except Exception:
        return exe


def check_browser() -> tuple[bool, str | None]:
    if not has_module("playwright"):
        return False, None
    from pathlib import Path
    try:
        from playwright.sync_api import sync_playwright
        with sync_playwright() as p:
            exe = p.chromium.executable_path
            if exe and Path(exe).exists():
                return True, "playwright-chromium"
            for ch in ("chrome", "msedge"):
                try:
                    b = p.chromium.launch(headless=True, channel=ch)
                    b.close()
                    return True, f"system-{ch}"
                except Exception:
                    pass
    except Exception:
        pass
    return False, None


def main() -> int:
    os_name = platform.system()
    ffmpeg = cmd_version(["ffmpeg", "-version"])
    ffprobe = cmd_version(["ffprobe", "-version"])
    piper = cmd_version(["piper", "--help"])
    espeak = cmd_version(["espeak-ng", "--version"]) or cmd_version(["espeak", "--version"])
    mac_say = shutil.which("say") if os_name == "Darwin" else None

    mods = {
        "playwright": has_module("playwright"),
        "pillow": has_module("PIL"),
        "numpy": has_module("numpy"),
        "scipy": has_module("scipy"),
        "edge_tts": has_module("edge_tts"),
        "rembg": has_module("rembg"),
    }
    chromium_ready, browser_source = check_browser()

    missing_core = []
    if not ffmpeg:
        missing_core.append("ffmpeg")
    if not mods["playwright"] or not chromium_ready:
        missing_core.append("playwright+chromium")
    if not mods["numpy"] or not mods["scipy"]:
        missing_core.append("numpy+scipy")
    if not mods["pillow"]:
        missing_core.append("pillow")

    voice_options = []
    if mods["edge_tts"]:
        voice_options.append("edge-tts (READY — free unlimited Microsoft Neural voices + word timestamps)")
    else:
        voice_options.append("edge-tts (installable in 5s: pip install edge-tts)")
    if piper:
        voice_options.append("piper (READY — 100% offline neural TTS)")
    if os_name == "Windows":
        voice_options.append("Windows SAPI (READY — built-in offline fallback)")
    if mac_say:
        voice_options.append("macOS say (READY — built-in offline fallback)")
    if espeak:
        voice_options.append("espeak (READY — offline fallback)")
    voice_options.append("Bring-Your-Own Free Web VO (Google AI Studio / Clipchamp / ElevenLabs Free / CapCut / Mic)")

    install_hints = []
    pip_needed = [p for p, k in [("playwright", "playwright"), ("pillow", "pillow"), ("numpy", "numpy"), ("scipy", "scipy"), ("edge-tts", "edge_tts")] if not mods[k]]
    if pip_needed:
        install_hints.append(f"python -m pip install {' '.join(pip_needed)}")
    if not chromium_ready:
        install_hints.append("python -m playwright install chromium")
    if not ffmpeg:
        if os_name == "Windows":
            install_hints.append("winget install Gyan.FFmpeg")
        elif os_name == "Darwin":
            install_hints.append("brew install ffmpeg")
        else:
            install_hints.append("sudo apt-get install -y ffmpeg")

    report = {
        "os": os_name,
        "python": platform.python_version(),
        "render_engine_ready": len(missing_core) == 0,
        "missing_core": missing_core,
        "tools": {
            "ffmpeg": bool(ffmpeg),
            "ffmpeg_version": ffmpeg,
            "ffprobe": bool(ffprobe),
            "playwright": mods["playwright"],
            "chromium": chromium_ready,
            "browser_source": browser_source,
            "pillow": mods["pillow"],
            "numpy": mods["numpy"],
            "scipy": mods["scipy"],
            "edge_tts": mods["edge_tts"],
            "rembg": mods["rembg"],
            "piper": bool(piper),
            "windows_sapi": os_name == "Windows",
            "macos_say": bool(mac_say),
            "espeak": bool(espeak),
        },
        "voice_options": voice_options,
        "recommended_install_commands": install_hints,
    }

    print(json.dumps(report, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
