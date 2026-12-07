#!/usr/bin/env python3
"""
BIGWIZ CARTOON STORIES — 3x Face Landmark Calibration Grid & Mood Preview Sheet
Mode 1 (Grid): Renders a 3x zoomed upper-head region with labeled original-pixel coordinates
               so you can read exact (left_eye, right_eye, mouth, radius) to ±1px.
Mode 2 (Preview): Composites 6 cartoon moods (neutral, smug, laugh, panic, angry, speaking)
                  side-by-side onto the cutout so you visually confirm alignment before rendering.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

from cartoon_faces import composite_cartoon_face  # noqa: E402


def load_small_font(size: int = 16) -> ImageFont.ImageFont:
    for p in (
        r"C:\Windows\Fonts\arialbd.ttf",
        r"C:\Windows\Fonts\consolab.ttf",
        "/System/Library/Fonts/Supplemental/Arial Bold.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
    ):
        if Path(p).exists():
            try:
                return ImageFont.truetype(p, size)
            except Exception:
                pass
    return ImageFont.load_default()


def build_grid(img: Image.Image, crop_frac_y: float = 0.48, zoom: int = 3, step: int = 25) -> tuple[Image.Image, dict]:
    w, h = img.size
    cy1 = max(64, int(h * crop_frac_y))
    crop = img.crop((0, 0, w, cy1))

    # Place on a clean checker/slate backdrop so transparent contours are unmistakable
    bg = Image.new("RGBA", crop.size, (34, 38, 48, 255))
    bg.alpha_composite(crop)
    zoomed = bg.resize((w * zoom, cy1 * zoom), Image.Resampling.NEAREST)
    draw = ImageDraw.Draw(zoomed)
    font = load_small_font(15)

    for x in range(0, w, step):
        zx = x * zoom
        major = (x % (step * 2) == 0)
        col = (255, 220, 60, 220) if major else (120, 220, 255, 130)
        draw.line([(zx, 0), (zx, cy1 * zoom)], fill=col, width=2 if major else 1)
        if major:
            draw.rectangle([zx + 2, 2, zx + 42, 22], fill=(0, 0, 0, 200))
            draw.text((zx + 5, 4), str(x), font=font, fill=(255, 230, 80, 255))

    for y in range(0, cy1, step):
        zy = y * zoom
        major = (y % (step * 2) == 0)
        col = (255, 220, 60, 220) if major else (120, 220, 255, 130)
        draw.line([(0, zy), (w * zoom, zy)], fill=col, width=2 if major else 1)
        if major:
            draw.rectangle([2, zy + 2, 42, zy + 22], fill=(0, 0, 0, 200))
            draw.text((5, zy + 4), str(y), font=font, fill=(255, 230, 80, 255))

    return zoomed.convert("RGB"), {"image_width": w, "image_height": h, "grid_crop_y": cy1, "grid_step_px": step}


def build_preview(img: Image.Image, face_spec: dict, eyebrows: bool = True) -> Image.Image:
    w, h = img.size
    le, re, mo = face_spec["le"], face_spec["re"], face_spec["mo"]
    r = float(face_spec["r"])
    cx = (le[0] + re[0] + mo[0]) / 3.0
    cy = (le[1] + re[1] + mo[1]) / 3.0
    span = max(r * 10.5, 160)
    x0 = max(0, int(cx - span))
    y0 = max(0, int(cy - span * 0.95))
    x1 = min(w, int(cx + span))
    y1 = min(h, int(cy + span * 1.05))

    tests = [
        ("neutral", False, 0.0),
        ("smug", False, 0.0),
        ("laugh", False, 0.0),
        ("panic", False, 0.0),
        ("angry", False, 0.0),
        ("speaking", True, 0.72),
    ]
    tile_w, tile_h = 340, 340
    sheet = Image.new("RGB", (tile_w * 3, tile_h * 2), (24, 26, 34))
    font = load_small_font(20)

    for idx, (label, spk, mo_open) in enumerate(tests):
        mood = "neutral" if label == "speaking" else label
        comp = composite_cartoon_face(
            img, face_spec, mood=mood, speaking=spk, mouth_open=mo_open, eyebrows=eyebrows
        )
        head = comp.crop((x0, y0, x1, y1))
        tile = Image.new("RGBA", head.size, (42, 46, 58, 255))
        tile.alpha_composite(head)
        tile = tile.resize((tile_w, tile_h), Image.Resampling.LANCZOS).convert("RGB")
        td = ImageDraw.Draw(tile)
        td.rectangle([8, 8, 150, 38], fill=(0, 0, 0))
        td.text((14, 12), label.upper(), font=font, fill=(255, 212, 0))
        col = idx % 3
        row = idx // 3
        sheet.paste(tile, (col * tile_w, row * tile_h))

    return sheet


def main() -> int:
    p = argparse.ArgumentParser(description="Calibrate cartoon face landmarks on a character cutout.")
    p.add_argument("cutout", help="Path to transparent PNG cutout")
    p.add_argument("-o", "--output", required=True, help="Output grid or preview PNG path")
    p.add_argument("--face", help="Preview face spec: 'le_x,le_y,re_x,re_y,mo_x,mo_y,r[,angle]'")
    p.add_argument("--no-eyebrows", action="store_true", help="Disable floating cartoon eyebrows in preview")
    p.add_argument("--crop-y", type=float, default=0.48, help="Vertical fraction to show in grid mode (default: 0.48)")
    p.add_argument("--step", type=int, default=25, help="Grid line step in source pixels (default: 25)")
    args = p.parse_args()

    img = Image.open(args.cutout).convert("RGBA")
    out = Path(args.output)
    out.parent.mkdir(parents=True, exist_ok=True)

    if args.face:
        vals = [float(v.strip()) for v in args.face.split(",")]
        if len(vals) < 7:
            print("Error: --face needs 7 or 8 comma-separated numbers: le_x,le_y,re_x,re_y,mo_x,mo_y,r[,angle]", file=sys.stderr)
            return 2
        spec = {
            "le": [vals[0], vals[1]],
            "re": [vals[2], vals[3]],
            "mo": [vals[4], vals[5]],
            "r": vals[6],
            "angle": vals[7] if len(vals) >= 8 else 0.0,
        }
        sheet = build_preview(img, spec, eyebrows=not args.no_eyebrows)
        sheet.save(out, format="PNG")
        print(json.dumps({"mode": "preview", "output": str(out), "face_spec": spec}, indent=2))
    else:
        grid, meta = build_grid(img, crop_frac_y=args.crop_y, step=args.step)
        grid.save(out, format="PNG")
        print(json.dumps({"mode": "grid", "output": str(out), **meta}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
