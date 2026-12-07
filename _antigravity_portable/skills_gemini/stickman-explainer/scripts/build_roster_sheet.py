#!/usr/bin/env python3
"""
STICKMAN EXPLAINER — Visual Character Roster Sheet Builder (v2.0 — 66 Multi-Poses!)
Reads resources/characters/roster.json and poses/ to generate the clean
user-facing selection sheet (roster_sheet.png) showcasing Welcome + Signature poses.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

SKILL_DIR = Path(__file__).resolve().parent.parent
CHAR_DIR = SKILL_DIR / "resources" / "characters"


def load_font(size: int, bold: bool = False):
    candidates = (
        [r"C:\Windows\Fonts\segoeuib.ttf", r"C:\Windows\Fonts\arialbd.ttf", "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"]
        if bold
        else [r"C:\Windows\Fonts\segoeui.ttf", r"C:\Windows\Fonts\arial.ttf", "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"]
    )
    for fp in candidates:
        if Path(fp).exists():
            return ImageFont.truetype(fp, size)
    return ImageFont.load_default()


def crop_alpha(im: Image.Image, pad: int = 8) -> Image.Image:
    bbox = im.split()[-1].getbbox()
    if not bbox:
        return im
    x0 = max(0, bbox[0] - pad)
    y0 = max(0, bbox[1] - pad)
    x1 = min(im.width, bbox[2] + pad)
    y1 = min(im.height, bbox[3] + pad)
    return im.crop((x0, y0, x1, y1))


def build_roster_sheet() -> Path:
    roster = json.loads((CHAR_DIR / "roster.json").read_text(encoding="utf-8"))
    W, H = 1600, 1280
    hdr_h = 108
    sheet = Image.new("RGB", (W, H), (248, 247, 242))
    sd = ImageDraw.Draw(sheet)

    f_title = load_font(36, bold=True)
    f_sub = load_font(18, bold=False)
    f_slot = load_font(22, bold=True)
    f_name = load_font(18, bold=True)
    f_tag = load_font(13, bold=False)
    f_pill = load_font(13, bold=True)

    sd.rectangle([0, 0, W, hdr_h], fill=(20, 23, 31))
    sd.text((36, 16), "STICKMAN EXPLAINER  —  SELECT YOUR CHARACTER (66 POSES INCLUDED)", font=f_title, fill=(255, 255, 255))
    sd.text(
        (38, 66),
        "Every character (#1–#11) includes 6+ aligned poses (Welcome, Point Left, Present Right, Think, Compare + Signature) — or upload your own (#12)!",
        font=f_sub,
        fill=(253, 224, 71),
    )

    card_w, card_h = 370, 360
    gap_x, gap_y = 22, 22
    start_x, start_y = 27, hdr_h + 22

    theme_bg = {
        "whiteboard": (252, 252, 250),
        "chalkboard": (32, 50, 44),
        "pop-comic": (255, 246, 212),
        "corporate-cyan": (14, 72, 96),
        "dark-neon": (20, 25, 42),
        "paper-sketch": (243, 234, 216),
    }

    for idx, ch_item in enumerate(roster["characters"]):
        col, row = idx % 4, idx // 4
        x0 = start_x + col * (card_w + gap_x)
        y0 = start_y + row * (card_h + gap_y)
        x1, y1 = x0 + card_w, y0 + card_h

        tbg = theme_bg.get(ch_item["recommended_theme"], (255, 255, 255))
        sd.rounded_rectangle([x0 + 6, y0 + 6, x1 + 6, y1 + 6], radius=18, fill=(20, 23, 31))
        sd.rounded_rectangle([x0, y0, x1, y1], radius=18, fill=tbg, outline=(20, 23, 31), width=3)

        strip_y = y1 - 76
        sd.rounded_rectangle([x0 + 2, strip_y, x1 - 2, y1 - 2], radius=14, fill=(255, 255, 255))
        sd.rectangle([x0 + 2, strip_y, x1 - 2, strip_y + 18], fill=(255, 255, 255))
        sd.line([(x0, strip_y), (x1, strip_y)], fill=(20, 23, 31), width=2)

        # Show Welcome + Signature pose side-by-side cleanly!
        poses = ch_item["poses"]
        sig_key = ch_item.get("signature_pose", "welcome")
        pair_keys = ["welcome", sig_key] if sig_key in poses and sig_key != "welcome" else ["welcome"]
        is_waist = ch_item.get("framing") == "waist-up"
        max_h = 205 if is_waist else 225

        for pi, pkey in enumerate(pair_keys):
            im = Image.open(CHAR_DIR / poses[pkey]["file"]).convert("RGBA")
            im = crop_alpha(im, pad=4)
            im.thumbnail((166, max_h), Image.Resampling.LANCZOS)
            cx_pos = x0 + (98 if pi == 0 else 270)
            px = cx_pos - im.width // 2
            py = strip_y - (0 if is_waist else 8) - im.height
            sheet.paste(im, (px, py), im)

        slot_num = ch_item["slot"]
        badge_col = (239, 68, 68) if slot_num == 11 else (37, 99, 235)
        sd.rounded_rectangle([x0 + 12, y0 + 12, x0 + 68, y0 + 48], radius=12, fill=badge_col, outline=(20, 23, 31), width=2)
        sd.text((x0 + 24 if slot_num < 10 else x0 + 18, y0 + 16), f"#{slot_num}", font=f_slot, fill=(255, 255, 255))

        pose_count = len(poses)
        sd.rounded_rectangle([x1 - 96, y0 + 12, x1 - 12, y0 + 40], radius=10, fill=(253, 224, 71), outline=(20, 23, 31), width=2)
        sd.text((x1 - 86, y0 + 17), f"{pose_count} POSES", font=f_pill, fill=(20, 23, 31))

        sd.text((x0 + 14, strip_y + 9), ch_item["name"][:31], font=f_name, fill=(20, 23, 31))
        sig_lbl = ch_item.get("signature_label", "")
        frame_lbl = "Waist-up" if is_waist else "Full body"
        sd.text(
            (x0 + 14, strip_y + 39),
            f"{frame_lbl}  |  Signature: {sig_lbl}  |  {ch_item['recommended_theme']}",
            font=f_tag,
            fill=(82, 88, 102),
        )

    # Slot 12: Upload Your Own Character card
    x0 = start_x + 3 * (card_w + gap_x)
    y0 = start_y + 2 * (card_h + gap_y)
    x1, y1 = x0 + card_w, y0 + card_h
    sd.rounded_rectangle([x0 + 6, y0 + 6, x1 + 6, y1 + 6], radius=18, fill=(20, 23, 31))
    sd.rounded_rectangle([x0, y0, x1, y1], radius=18, fill=(241, 245, 249), outline=(37, 99, 235), width=4)
    sd.rounded_rectangle([x0 + 12, y0 + 12, x0 + 74, y0 + 48], radius=12, fill=(22, 163, 74), outline=(20, 23, 31), width=2)
    sd.text((x0 + 20, y0 + 16), "#12", font=f_slot, fill=(255, 255, 255))
    cx, cy = (x0 + x1) // 2, y0 + 142
    sd.ellipse([cx - 52, cy - 52, cx + 52, cy + 52], fill=(219, 234, 254), outline=(37, 99, 235), width=4)
    sd.line([(cx - 24, cy), (cx + 24, cy)], fill=(37, 99, 235), width=7)
    sd.line([(cx, cy - 24), (cx, cy + 24)], fill=(37, 99, 235), width=7)
    sd.text((x0 + 48, y0 + 216), "UPLOAD YOUR OWN", font=f_slot, fill=(20, 23, 31))
    sd.text((x0 + 36, y0 + 252), "Drop any stickman, mascot, or avatar", font=f_tag, fill=(75, 85, 99))
    sd.text((x0 + 44, y0 + 274), "Auto background removal + built-in", font=f_tag, fill=(75, 85, 99))
    sd.text((x0 + 46, y0 + 296), "6-pose AI prompt recipe included!", font=f_tag, fill=(37, 99, 235))

    out = CHAR_DIR / "roster_sheet.png"
    sheet.save(out)
    return out


def main() -> int:
    p = argparse.ArgumentParser()
    _ = p.parse_args()
    out = build_roster_sheet()
    print("Roster sheet:", out)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
