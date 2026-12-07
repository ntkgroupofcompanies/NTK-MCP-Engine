"""Capability audit script for the AI Micro Drama skill."""

from __future__ import annotations

import json
import os
import shutil
import socket
import subprocess
from pathlib import Path


def _cmd_version(cmd: list[str]) -> str | None:
    exe = shutil.which(cmd[0])
    if not exe:
        return None
    try:
        out = subprocess.check_output(cmd, stderr=subprocess.STDOUT, text=True, timeout=5)
        return out.splitlines()[0].strip() if out.splitlines() else exe
    except Exception:
        return exe


def _port_open(host: str, port: int) -> bool:
    try:
        with socket.create_connection((host, port), timeout=1.0):
            return True
    except OSError:
        return False


def main() -> None:
    local_app_data = Path(os.environ.get("LOCALAPPDATA", ""))
    chrome_dtp = local_app_data / "Google" / "Chrome" / "User Data" / "DevToolsActivePort"
    chrome_debug_port = None
    if chrome_dtp.exists():
        lines = [l.strip() for l in chrome_dtp.read_text(encoding="utf-8", errors="ignore").splitlines() if l.strip()]
        if lines and lines[0].isdigit():
            chrome_debug_port = int(lines[0])

    ntk_root = Path(r"c:\Users\NTK\Projects\NTK MCP")
    kaggle_caps = ntk_root / "NTK_Kaggle_Studio" / "CAPABILITIES.json"
    colab_studios = ntk_root / "NTK_AI_Studios"

    report = {
        "local_media_tools": {
            "ffmpeg": _cmd_version(["ffmpeg", "-version"]),
            "ffprobe": _cmd_version(["ffprobe", "-version"]),
            "magick": _cmd_version(["magick", "-version"]),
            "python": _cmd_version(["python", "--version"]),
            "node": _cmd_version(["node", "--version"]),
        },
        "browser_video_platforms": {
            "chrome_remote_debugging": {
                "devtools_active_port_file": str(chrome_dtp) if chrome_dtp.exists() else None,
                "port": chrome_debug_port,
                "listening": _port_open("127.0.0.1", chrome_debug_port) if chrome_debug_port else False,
            },
            "browseros_neo_mcp": {
                "proxy_9010_listening": _port_open("127.0.0.1", 9010),
                "cdp_9110_listening": _port_open("127.0.0.1", 9110),
            },
        },
        "ntk_cloud_studios": {
            "kaggle_studio_manifest": str(kaggle_caps) if kaggle_caps.exists() else None,
            "colab_ai_studios_dir": str(colab_studios) if colab_studios.exists() else None,
        },
    }
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
