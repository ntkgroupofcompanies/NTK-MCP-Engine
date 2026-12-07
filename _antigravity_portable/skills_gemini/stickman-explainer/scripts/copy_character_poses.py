#!/usr/bin/env python3
"""
STICKMAN EXPLAINER — Character Pose Pack Copier
Copies all bundled poses for one or more roster character IDs (or slot numbers 1..11)
into a project's `characters/` folder and prints a ready-to-paste `SE.char` poses map.
"""
from __future__ import annotations

import argparse
import json
import shutil
import sys
from pathlib import Path

SKILL_DIR = Path(__file__).resolve().parent.parent
CHAR_DIR = SKILL_DIR / "resources" / "characters"
ROSTER_PATH = CHAR_DIR / "roster.json"


def find_character(roster: dict, query: str) -> dict | None:
    q = query.strip().lstrip("#").lower()
    for ch in roster["characters"]:
        if str(ch["slot"]) == q or ch["id"].lower() == q:
            return ch
    return None


def main() -> int:
    p = argparse.ArgumentParser(description="Copy a built-in character's full pose pack into a project folder.")
    p.add_argument("characters", nargs="*", help="Character IDs or slot numbers (e.g. 9, finance-blue-tie, 1, mr-bean-meme)")
    p.add_argument("--to", dest="dest", help="Destination project characters/ folder")
    p.add_argument("--rel-prefix", default="../characters", help="Relative URL prefix from scene HTML to dest folder")
    p.add_argument("--list", action="store_true", help="List all available characters and their pose keys")
    args = p.parse_args()

    roster = json.loads(ROSTER_PATH.read_text(encoding="utf-8"))

    if args.list or not args.characters:
        for ch in roster["characters"]:
            keys = ", ".join(ch["poses"].keys())
            print(f"#{ch['slot']:02d}  {ch['id']:20s} ({ch['framing']:9s})  poses: {keys}")
        return 0

    if not args.dest:
        print("Error: --to <dest_folder> is required when copying poses.", file=sys.stderr)
        return 2

    dest_root = Path(args.dest).resolve()
    dest_root.mkdir(parents=True, exist_ok=True)
    result = {}

    for q in args.characters:
        ch = find_character(roster, q)
        if not ch:
            print(f"Error: Unknown character '{q}'. Run with --list to see valid IDs/slots.", file=sys.stderr)
            return 2
        sub = dest_root / ch["id"]
        sub.mkdir(parents=True, exist_ok=True)
        pose_map = {}
        for pose_key, pinfo in ch["poses"].items():
            src = CHAR_DIR / pinfo["file"]
            dst_name = f"{pose_key}{src.suffix}"
            shutil.copy2(src, sub / dst_name)
            pose_map[pose_key] = f"{args.rel_prefix.rstrip('/')}/{ch['id']}/{dst_name}"
        result[ch["id"]] = {
            "slot": ch["slot"],
            "name": ch["name"],
            "framing": ch["framing"],
            "waistUp": ch["framing"] == "waist-up",
            "recommended_theme": ch["recommended_theme"],
            "signature_pose": ch["signature_pose"],
            "poses": pose_map,
        }

    print(json.dumps(result, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
