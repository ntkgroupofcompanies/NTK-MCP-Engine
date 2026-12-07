#!/usr/bin/env python3
"""
BIGWIZ CARTOON STORIES — 4x-Supersampled Hand-Drawn Cartoon Faces & Comic FX Engine
Pure Pillow + NumPy. ZERO flat skin boxes, ZERO oval skin sticker patches.

Draws crisp, organic, hand-drawn transparent RGBA cartoon eyes, optional floating ink
eyebrows, dialogue-only RMS-driven lip-sync mouths, and comic reaction FX overlays
directly over photorealistic character cutouts.
"""
from __future__ import annotations

import math
from typing import Iterable

import numpy as np
from PIL import Image, ImageDraw, ImageFont

INK = (16, 14, 15, 255)
WHITE = (252, 252, 249, 255)
MOUTH_DARK = (26, 18, 22, 255)
TONGUE = (234, 108, 112, 255)
GOLD = (255, 212, 0, 255)
RED = (232, 48, 52, 255)
SWEAT_BLUE = (92, 198, 255, 255)
SWEAT_RIM = (28, 86, 142, 255)

AVAILABLE_MOODS = (
    "neutral",
    "smug",
    "laugh",
    "panic",
    "worried",
    "angry",
    "furious",
    "deadpan",
    "shocked",
    "scheming",
    "crying",
    "confused",
    "impressed",
    "whisper",
)

AVAILABLE_COMIC_FX = (
    "sweat_drop",
    "shock_lines",
    "anger_vein",
    "exclamation",
    "question",
    "lightbulb",
    "sparkles",
    "tear_stream",
)


def _rot_pt(x: float, y: float, cx: float, cy: float, cos_a: float, sin_a: float) -> tuple[float, float]:
    dx, dy = x - cx, y - cy
    return (cx + dx * cos_a - dy * sin_a, cy + dx * sin_a + dy * cos_a)


def _ellipse_poly(
    cx: float,
    cy: float,
    rx: float,
    ry: float,
    steps: int = 36,
    clip_top_fn=None,
    tilt_top: float = 0.0,
) -> list[tuple[float, float]]:
    pts = []
    for i in range(steps):
        a = (2.0 * math.pi * i) / steps
        px = math.cos(a) * rx
        py = math.sin(a) * ry
        if py < 0 and tilt_top != 0.0:
            py = py * (1.0 - tilt_top * (px / max(1.0, rx)))
        if clip_top_fn is not None:
            lim = clip_top_fn(px)
            if py < lim:
                py = lim
        pts.append((cx + px, cy + py))
    return pts


def _quad_bezier(p0, p1, p2, steps: int = 10) -> list[tuple[float, float]]:
    pts = []
    for i in range(steps + 1):
        t = i / float(steps)
        u = 1.0 - t
        x = u * u * p0[0] + 2 * u * t * p1[0] + t * t * p2[0]
        y = u * u * p0[1] + 2 * u * t * p1[1] + t * t * p2[1]
        pts.append((x, y))
    return pts


def _paste_rgba(canvas: Image.Image, fg: Image.Image, x0: int, y0: int) -> None:
    cw, ch = canvas.size
    dx0, dy0 = max(0, x0), max(0, y0)
    dx1, dy1 = min(cw, x0 + fg.width), min(ch, y0 + fg.height)
    if dx0 >= dx1 or dy0 >= dy1:
        return
    sub = fg.crop((dx0 - x0, dy0 - y0, dx1 - x0, dy1 - y0))
    if canvas.mode == "RGBA":
        canvas.alpha_composite(sub, dest=(dx0, dy0))
    else:
        canvas.paste(sub, (dx0, dy0), sub)


def _draw_poly_with_outline(
    draw: ImageDraw.ImageDraw,
    pts: list[tuple[float, float]],
    fill: tuple[int, int, int, int],
    outline: tuple[int, int, int, int],
    width: int,
) -> None:
    draw.polygon(pts, fill=fill)
    draw.line(pts + [pts[0]], fill=outline, width=width, joint="curve")


def render_cartoon_face_layer(
    size: tuple[int, int],
    face_spec: dict,
    mood: str = "neutral",
    speaking: bool = False,
    mouth_open: float = 0.0,
    viseme: int = 0,
    blink: bool = False,
    look_dx: float = 0.0,
    look_dy: float = 0.0,
    eyebrows: bool = True,
    supersample: int = 4,
) -> Image.Image:
    """
    Render a standalone transparent RGBA layer containing crisp 4x-supersampled
    cartoon eyes, floating ink eyebrows, and mouth aligned to `face_spec`.

    `face_spec`:
      {
        "le": [x, y],      # left eye center in cutout pixels
        "re": [x, y],      # right eye center in cutout pixels
        "mo": [x, y],      # mouth center in cutout pixels
        "r": 24,           # base eye radius in cutout pixels
        "angle": 0.0       # optional head tilt degrees
      }
    """
    w, h = size
    le = tuple(face_spec["le"])
    re = tuple(face_spec["re"])
    mo = tuple(face_spec["mo"])
    r = float(face_spec.get("r", 22.0))
    angle = float(face_spec.get("angle", 0.0))

    # Work inside a tight padded bounding box around face features for speed!
    xs = [le[0], re[0], mo[0]]
    ys = [le[1], re[1], mo[1]]
    pad = int(max(r * 4.2, 48))
    bx0 = max(0, int(math.floor(min(xs) - pad)))
    by0 = max(0, int(math.floor(min(ys) - pad)))
    bx1 = min(w, int(math.ceil(max(xs) + pad)))
    by1 = min(h, int(math.ceil(max(ys) + pad)))
    bw, bh = max(8, bx1 - bx0), max(8, by1 - by0)

    ss = max(2, int(supersample))
    hi = Image.new("RGBA", (bw * ss, bh * ss), (0, 0, 0, 0))
    draw = ImageDraw.Draw(hi)

    # Local coordinates in supersampled space
    lx, ly = (le[0] - bx0) * ss, (le[1] - by0) * ss
    rx, ry = (re[0] - bx0) * ss, (re[1] - by0) * ss
    mx, my = (mo[0] - bx0) * ss, (mo[1] - by0) * ss
    rs = r * ss
    stroke = max(2, int(round(max(2.6, r * 0.13) * ss)))
    thin_stroke = max(2, int(round(stroke * 0.72)))
    brow_w = max(3, int(round(stroke * 1.45)))

    ew = rs * 1.16
    eh = rs * 1.28

    # --- 1. EYES ---
    for idx_e, (ex, ey) in enumerate([(lx, ly), (rx, ry)]):
        is_left = idx_e == 0
        if blink:
            draw.arc(
                [ex - ew * 0.95, ey - eh * 0.35, ex + ew * 0.95, ey + eh * 0.45],
                start=15,
                end=165,
                fill=INK,
                width=int(stroke * 1.25),
            )
            continue

        if mood in ("panic", "worried"):
            pts = _ellipse_poly(ex, ey, ew * 1.12, eh * 1.18, tilt_top=(-0.24 if is_left else 0.24))
            _draw_poly_with_outline(draw, pts, WHITE, INK, stroke)
        elif mood == "shocked":
            pts = _ellipse_poly(ex, ey, ew * 1.25, eh * 1.30)
            _draw_poly_with_outline(draw, pts, WHITE, INK, stroke)
        elif mood in ("angry", "furious"):
            slope = 0.48 if is_left else -0.48
            drop = -eh * (0.18 if mood == "furious" else 0.30)
            pts = _ellipse_poly(ex, ey, ew * 1.08, eh * 1.02, clip_top_fn=lambda px, s=slope, d=drop: d + s * px)
            _draw_poly_with_outline(draw, pts, WHITE, INK, stroke)
        elif mood == "deadpan":
            pts = _ellipse_poly(ex, ey, ew * 1.06, eh * 0.96, clip_top_fn=lambda _px: -eh * 0.14)
            _draw_poly_with_outline(draw, pts, WHITE, INK, stroke)
        elif mood == "scheming":
            slope = 0.26 if is_left else -0.26
            pts = _ellipse_poly(ex, ey, ew * 1.06, eh * 0.92, clip_top_fn=lambda px, s=slope: -eh * 0.18 + s * px)
            _draw_poly_with_outline(draw, pts, WHITE, INK, stroke)
        elif mood == "smug":
            sc = 1.08 if not is_left else 0.92
            pts = _ellipse_poly(ex, ey, ew * sc, eh * 0.96 * sc, clip_top_fn=(lambda _px: -eh * 0.22) if is_left else None)
            _draw_poly_with_outline(draw, pts, WHITE, INK, stroke)
        elif mood == "confused":
            sc = 1.14 if is_left else 0.86
            pts = _ellipse_poly(ex, ey, ew * sc, eh * sc)
            _draw_poly_with_outline(draw, pts, WHITE, INK, stroke)
        elif mood == "crying":
            pts = _ellipse_poly(ex, ey, ew * 1.08, eh * 1.12, tilt_top=(-0.28 if is_left else 0.28))
            _draw_poly_with_outline(draw, pts, WHITE, INK, stroke)
            # Glossy pooled tear crescent at lower rim
            draw.chord(
                [ex - ew * 0.85, ey + eh * 0.30, ex + ew * 0.85, ey + eh * 1.08],
                start=0,
                end=180,
                fill=SWEAT_BLUE,
                outline=SWEAT_RIM,
                width=thin_stroke,
            )
        else:
            # neutral, laugh, impressed, whisper
            sc_y = 1.12 if mood == "impressed" else 1.0
            pts = _ellipse_poly(ex, ey, ew, eh * sc_y)
            _draw_poly_with_outline(draw, pts, WHITE, INK, stroke)

        # Pupils (tiny panicked dots vs normal crisp cartoon dots + subtle shine)
        if mood in ("panic", "shocked", "furious"):
            pr = max(2.5 * ss, rs * 0.21)
        elif mood == "worried":
            pr = max(2.5 * ss, rs * 0.24)
        elif mood in ("impressed", "crying"):
            pr = max(3.0 * ss, rs * 0.36)
        else:
            pr = max(2.8 * ss, rs * 0.29)

        px = ex + look_dx * ew * 0.36
        py = ey + look_dy * eh * 0.34 + (rs * 0.14 if mood in ("deadpan", "scheming") else 0.0)
        draw.ellipse([px - pr, py - pr, px + pr, py + pr], fill=INK)
        if pr >= 5.0 * ss * 0.55 and mood in ("laugh", "impressed", "crying", "neutral", "smug"):
            gl = pr * 0.30
            draw.ellipse([px - pr * 0.48, py - pr * 0.50, px - pr * 0.48 + gl, py - pr * 0.50 + gl], fill=WHITE)

        # --- 2. OPTIONAL FLOATING INK EYEBROWS (ZERO SKIN BOXES!) ---
        if eyebrows and mood not in ("neutral",):
            by = ey - eh * 1.28
            bw_half = ew * 0.92
            if mood in ("angry", "furious"):
                dy_in = rs * (0.48 if mood == "furious" else 0.34)
                p0 = (ex - bw_half, by - (0.0 if is_left else -dy_in))
                p1 = (ex + bw_half, by + (dy_in if is_left else 0.0))
                if not is_left:
                    p0 = (ex - bw_half, by + dy_in)
                    p1 = (ex + bw_half, by)
                draw.line([p0, p1], fill=INK, width=brow_w)
            elif mood in ("panic", "worried", "crying"):
                dy_out = rs * 0.34
                p0 = (ex - bw_half, by + (dy_out if is_left else -rs * 0.15))
                p1 = (ex + bw_half, by + (-rs * 0.15 if is_left else dy_out))
                draw.line([p0, p1], fill=INK, width=int(brow_w * 0.85))
            elif mood in ("smug", "scheming"):
                if not is_left:
                    draw.arc([ex - bw_half, by - rs * 0.55, ex + bw_half, by + rs * 0.35], 190, 350, fill=INK, width=brow_w)
                else:
                    draw.line([(ex - bw_half, by + rs * 0.08), (ex + bw_half, by + rs * 0.18)], fill=INK, width=brow_w)
            elif mood == "confused":
                if is_left:
                    draw.arc([ex - bw_half, by - rs * 0.55, ex + bw_half, by + rs * 0.35], 195, 345, fill=INK, width=brow_w)
                else:
                    draw.line([(ex - bw_half, by + rs * 0.25), (ex + bw_half, by + rs * 0.05)], fill=INK, width=brow_w)
            elif mood in ("shocked", "impressed"):
                draw.arc([ex - bw_half, by - rs * 0.72, ex + bw_half, by + rs * 0.22], 195, 345, fill=INK, width=int(brow_w * 0.9))
            elif mood == "deadpan":
                draw.line([(ex - bw_half, by + rs * 0.22), (ex + bw_half, by + rs * 0.22)], fill=INK, width=int(brow_w * 0.9))

    # --- 3. MOUTH (DIALOGUE-ONLY LIP-SYNC OR MOOD EXPRESSION) ---
    mw = rs * 1.56
    if speaking:
        open_clamped = max(0.05, min(1.0, float(mouth_open)))
        if open_clamped < 0.18:
            # Quick closed-consonant / small talking oval
            mh = rs * 0.36
            draw.ellipse([mx - mw * 0.55, my - mh, mx + mw * 0.55, my + mh], fill=MOUTH_DARK, outline=INK, width=stroke)
        elif viseme % 3 == 1 and open_clamped < 0.65:
            # Rounded "O" syllable shape
            ow = mw * (0.58 + 0.18 * open_clamped)
            oh = rs * (0.62 + 0.55 * open_clamped)
            draw.ellipse([mx - ow, my - oh, mx + ow, my + oh], fill=MOUTH_DARK, outline=INK, width=stroke)
            draw.chord([mx - ow * 0.55, my + oh * 0.18, mx + ow * 0.55, my + oh * 0.92], 180, 360, fill=TONGUE, outline=INK, width=thin_stroke)
        else:
            # Expressive wide open dialogue mouth with crisp white top teeth + coral tongue
            mh = rs * (0.56 + 0.98 * open_clamped)
            w_eff = mw * (0.92 + 0.16 * open_clamped)
            draw.rounded_rectangle(
                [mx - w_eff, my - mh * 0.72, mx + w_eff, my + mh * 0.86],
                radius=mh * 0.62,
                fill=MOUTH_DARK,
                outline=INK,
                width=stroke,
            )
            tw, th = w_eff * 0.56, max(3.5 * ss, mh * 0.38)
            draw.rectangle([mx - tw, my - mh * 0.68, mx + tw, my - mh * 0.68 + th], fill=WHITE, outline=INK, width=thin_stroke)
            draw.line([(mx, my - mh * 0.68), (mx, my - mh * 0.68 + th)], fill=INK, width=thin_stroke)
            draw.chord([mx - w_eff * 0.56, my + mh * 0.14, mx + w_eff * 0.56, my + mh * 0.84], 180, 360, fill=TONGUE, outline=INK, width=thin_stroke)
    elif mood == "laugh":
        mh = rs * 1.28
        top_arc = _quad_bezier((mx - mw, my - mh * 0.24), (mx, my - mh * 0.02), (mx + mw, my - mh * 0.30), steps=10)
        bot_arc = _quad_bezier((mx + mw, my - mh * 0.30), (mx, my + mh * 1.48), (mx - mw, my - mh * 0.24), steps=14)
        pts = top_arc + bot_arc[1:-1]
        _draw_poly_with_outline(draw, pts, MOUTH_DARK, INK, stroke)
        draw.chord([mx - mw * 0.50, my + mh * 0.32, mx + mw * 0.52, my + mh * 0.94], 180, 360, fill=TONGUE, outline=INK, width=thin_stroke)
    elif mood in ("smug", "scheming"):
        mh = rs * 0.90
        if mood == "smug":
            top_arc = _quad_bezier((mx - mw * 0.88, my - mh * 0.08), (mx + mw * 0.12, my + mh * 0.04), (mx + mw * 1.02, my - mh * 0.45), steps=10)
            bot_arc = _quad_bezier((mx + mw * 1.02, my - mh * 0.45), (mx + mw * 0.18, my + mh * 1.18), (mx - mw * 0.88, my - mh * 0.08), steps=12)
            pts = top_arc + bot_arc[1:-1]
            _draw_poly_with_outline(draw, pts, MOUTH_DARK, INK, stroke)
            draw.chord([mx - mw * 0.32, my + mh * 0.26, mx + mw * 0.54, my + mh * 0.82], 180, 360, fill=TONGUE, outline=INK, width=thin_stroke)
        else:
            # Sly crooked grin line
            pts = _quad_bezier((mx - mw * 0.78, my + mh * 0.16), (mx + mw * 0.15, my + mh * 0.30), (mx + mw * 0.96, my - mh * 0.42), steps=12)
            draw.line(pts, fill=INK, width=int(stroke * 1.25), joint="curve")
    elif mood in ("panic", "worried"):
        mh = rs * (1.22 if mood == "panic" else 0.96)
        arch = _quad_bezier((mx - mw, my + mh * 0.62), (mx, my - mh * 2.10), (mx + mw, my + mh * 0.62), steps=18)
        flat_bot = _quad_bezier((mx + mw, my + mh * 0.62), (mx, my + mh * 0.52), (mx - mw, my + mh * 0.62), steps=8)
        pts = arch + flat_bot[1:-1]
        _draw_poly_with_outline(draw, pts, MOUTH_DARK, INK, stroke)
        tw, th = mw * 0.34, max(4.0 * ss, mh * 0.36)
        teeth_top = my - mh * 0.54
        draw.rectangle([mx - tw, teeth_top, mx + tw, teeth_top + th], fill=WHITE, outline=INK, width=thin_stroke)
        draw.line([(mx, teeth_top), (mx, teeth_top + th)], fill=INK, width=thin_stroke)
        draw.chord([mx - mw * 0.44, my + mh * 0.16, mx + mw * 0.44, my + mh * 0.64], 180, 360, fill=TONGUE, outline=INK, width=thin_stroke)
    elif mood in ("angry", "furious"):
        mh = rs * (1.05 if mood == "furious" else 0.84)
        draw.rounded_rectangle(
            [mx - mw, my - mh * 0.52, mx + mw, my + mh * 0.56],
            radius=mh * 0.30,
            fill=WHITE,
            outline=INK,
            width=stroke,
        )
        draw.line([(mx - mw, my + mh * 0.02), (mx + mw, my + mh * 0.02)], fill=INK, width=thin_stroke)
        for frac in (-0.52, 0.0, 0.52):
            gx = mx + mw * frac
            draw.line([(gx, my - mh * 0.50), (gx, my + mh * 0.54)], fill=INK, width=thin_stroke)
    elif mood == "shocked":
        ow, oh = mw * 0.54, rs * 1.15
        draw.ellipse([mx - ow, my - oh, mx + ow, my + oh], fill=MOUTH_DARK, outline=INK, width=stroke)
        draw.chord([mx - ow * 0.56, my + oh * 0.24, mx + ow * 0.56, my + oh * 0.96], 180, 360, fill=TONGUE, outline=INK, width=thin_stroke)
    elif mood == "crying":
        mh = rs * 0.95
        pts = [
            (mx - mw * 0.85, my + mh * 0.45),
            (mx - mw * 0.40, my - mh * 0.22),
            (mx, my + mh * 0.05),
            (mx + mw * 0.40, my - mh * 0.22),
            (mx + mw * 0.85, my + mh * 0.45),
        ]
        draw.line(pts, fill=INK, width=int(stroke * 1.2), joint="curve")
    elif mood == "confused":
        mh = rs * 0.35
        pts = [
            (mx - mw * 0.68, my + mh * 0.4),
            (mx - mw * 0.22, my - mh * 0.4),
            (mx + mw * 0.22, my + mh * 0.4),
            (mx + mw * 0.68, my - mh * 0.35),
        ]
        draw.line(pts, fill=INK, width=int(stroke * 1.2), joint="curve")
    elif mood == "impressed":
        draw.arc([mx - mw * 0.72, my - rs * 0.60, mx + mw * 0.72, my + rs * 0.65], 15, 165, fill=INK, width=int(stroke * 1.25))
    elif mood == "whisper":
        ow, oh = rs * 0.46, rs * 0.48
        draw.ellipse([mx - ow, my - oh, mx + ow, my + oh], fill=MOUTH_DARK, outline=INK, width=stroke)
    else:
        # neutral / deadpan
        draw.line([(mx - mw * 0.65, my), (mx + mw * 0.65, my)], fill=INK, width=int(stroke * 1.25))

    # Downsample cleanly with LANCZOS for crisp anti-aliased vector quality
    lo = hi.resize((bw, bh), Image.Resampling.LANCZOS)
    if abs(angle) > 0.1:
        lo = lo.rotate(-angle, resample=Image.Resampling.BICUBIC, expand=False)

    out = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    out.paste(lo, (bx0, by0), lo)
    return out


def composite_cartoon_face(
    base_rgba: Image.Image,
    face_spec: dict,
    mood: str = "neutral",
    speaking: bool = False,
    mouth_open: float = 0.0,
    viseme: int = 0,
    blink: bool = False,
    look_dx: float = 0.0,
    look_dy: float = 0.0,
    eyebrows: bool = True,
) -> Image.Image:
    layer = render_cartoon_face_layer(
        base_rgba.size,
        face_spec,
        mood=mood,
        speaking=speaking,
        mouth_open=mouth_open,
        viseme=viseme,
        blink=blink,
        look_dx=look_dx,
        look_dy=look_dy,
        eyebrows=eyebrows,
    )
    return Image.alpha_composite(base_rgba, layer)


def draw_comic_fx(
    canvas: Image.Image,
    fx_type: str,
    x: float,
    y: float,
    scale: float = 1.0,
    t_local: float = 0.0,
) -> None:
    """Draw animated hand-drawn comic reaction FX directly onto an RGBA canvas (in-place)."""
    ss = 2
    box = int(max(120, 180 * scale))
    hi = Image.new("RGBA", (box * ss, box * ss), (0, 0, 0, 0))
    draw = ImageDraw.Draw(hi)
    cx, cy = box * ss * 0.5, box * ss * 0.5
    s = scale * ss
    sw = max(3, int(round(4.0 * s)))

    if fx_type == "sweat_drop":
        drop_dy = min(22.0, t_local * 26.0) * s
        cy_d = cy + drop_dy
        pts = [
            (cx, cy_d - 34 * s),
            (cx + 16 * s, cy_d - 2 * s),
            (cx + 22 * s, cy_d + 16 * s),
            (cx + 12 * s, cy_d + 30 * s),
            (cx, cy_d + 34 * s),
            (cx - 12 * s, cy_d + 30 * s),
            (cx - 22 * s, cy_d + 16 * s),
            (cx - 16 * s, cy_d - 2 * s),
        ]
        _draw_poly_with_outline(draw, pts, SWEAT_BLUE, INK, sw)
        draw.ellipse([cx - 10 * s, cy_d + 4 * s, cx - 2 * s, cy_d + 18 * s], fill=WHITE)

    elif fx_type == "shock_lines":
        pulse = 1.0 + 0.08 * math.sin(t_local * 24.0)
        for deg in (-150, -125, -95, -65, -35, -10):
            rad = math.radians(deg)
            r0 = 42 * s * pulse
            r1 = (78 if deg % 20 == 0 else 68) * s * pulse
            p0 = (cx + math.cos(rad) * r0, cy + math.sin(rad) * r0)
            p1 = (cx + math.cos(rad) * r1, cy + math.sin(rad) * r1)
            draw.line([p0, p1], fill=INK, width=int(sw * 2.1))
            draw.line([p0, p1], fill=GOLD, width=int(sw * 1.1))

    elif fx_type == "anger_vein":
        pulse = 1.0 + 0.14 * math.sin(t_local * 18.0)
        off = 12 * s * pulse
        arm = 24 * s * pulse
        for sx, sy in ((-1, -1), (1, -1), (-1, 1), (1, 1)):
            pts = [
                (cx + sx * (off + arm), cy + sy * off),
                (cx + sx * off, cy + sy * off),
                (cx + sx * off, cy + sy * (off + arm)),
            ]
            draw.line(pts, fill=INK, width=int(sw * 2.2), joint="curve")
            draw.line(pts, fill=RED, width=int(sw * 1.15), joint="curve")

    elif fx_type == "exclamation":
        pop = min(1.0, t_local * 7.0)
        bounce = 1.0 + 0.18 * math.exp(-t_local * 8.0) * math.sin(t_local * 22.0)
        sc = s * pop * bounce
        pts = [(cx - 12 * sc, cy - 48 * sc), (cx + 12 * sc, cy - 48 * sc), (cx + 7 * sc, cy + 12 * sc), (cx - 7 * sc, cy + 12 * sc)]
        _draw_poly_with_outline(draw, pts, RED, INK, sw)
        draw.ellipse([cx - 10 * sc, cy + 22 * sc, cx + 10 * sc, cy + 42 * sc], fill=RED, outline=INK, width=sw)

    elif fx_type == "question":
        pop = min(1.0, t_local * 6.0)
        sc = s * pop
        draw.arc([cx - 24 * sc, cy - 46 * sc, cx + 24 * sc, cy - 2 * sc], 190, 45, fill=INK, width=int(sw * 3.0))
        draw.arc([cx - 24 * sc, cy - 46 * sc, cx + 24 * sc, cy - 2 * sc], 190, 45, fill=GOLD, width=int(sw * 1.6))
        draw.line([(cx + 14 * sc, cy - 8 * sc), (cx, cy + 12 * sc)], fill=INK, width=int(sw * 3.0))
        draw.line([(cx + 14 * sc, cy - 8 * sc), (cx, cy + 12 * sc)], fill=GOLD, width=int(sw * 1.6))
        draw.ellipse([cx - 10 * sc, cy + 22 * sc, cx + 10 * sc, cy + 42 * sc], fill=GOLD, outline=INK, width=sw)

    elif fx_type == "lightbulb":
        glow = 1.0 + 0.10 * math.sin(t_local * 14.0)
        draw.ellipse([cx - 26 * s, cy - 38 * s, cx + 26 * s, cy + 14 * s], fill=GOLD, outline=INK, width=sw)
        draw.rectangle([cx - 12 * s, cy + 12 * s, cx + 12 * s, cy + 30 * s], fill=(190, 195, 205, 255), outline=INK, width=sw)
        for deg in range(-150, 30, 36):
            rad = math.radians(deg)
            p0 = (cx + math.cos(rad) * 34 * s * glow, cy - 12 * s + math.sin(rad) * 34 * s * glow)
            p1 = (cx + math.cos(rad) * 52 * s * glow, cy - 12 * s + math.sin(rad) * 52 * s * glow)
            draw.line([p0, p1], fill=GOLD, width=int(sw * 1.2))

    elif fx_type == "sparkles":
        for idx, (ox, oy, sz) in enumerate([(-34, -22, 18), (28, -30, 24), (18, 22, 14)]):
            tw = 0.65 + 0.35 * math.sin(t_local * 10.0 + idx * 2.1)
            sx, sy = cx + ox * s, cy + oy * s
            r_out, r_in = sz * s * tw, sz * s * 0.28 * tw
            pts = []
            for k in range(8):
                a = math.radians(k * 45)
                rad = r_out if k % 2 == 0 else r_in
                pts.append((sx + math.cos(a) * rad, sy + math.sin(a) * rad))
            _draw_poly_with_outline(draw, pts, GOLD, INK, max(2, sw // 2))

    elif fx_type == "tear_stream":
        wave = math.sin(t_local * 18.0) * 4 * s
        pts = [
            (cx - 8 * s, cy - 36 * s),
            (cx + 8 * s, cy - 36 * s),
            (cx + 14 * s + wave, cy + 46 * s),
            (cx - 14 * s + wave, cy + 46 * s),
        ]
        _draw_poly_with_outline(draw, pts, SWEAT_BLUE, SWEAT_RIM, max(2, sw // 2))

    lo = hi.resize((box, box), Image.Resampling.LANCZOS)
    _paste_rgba(canvas, lo, int(x - box / 2), int(y - box / 2))


def draw_speech_bubble(
    canvas: Image.Image,
    text: str,
    x: float,
    y: float,
    tail_dir: str = "down-left",
    font: ImageFont.FreeTypeFont | ImageFont.ImageFont | None = None,
    max_width: int = 440,
    bg_color: tuple[int, int, int, int] = (255, 255, 252, 248),
    text_color: tuple[int, int, int, int] = (18, 16, 20, 255),
) -> None:
    """Draw a crisp comic speech bubble inside a tight local RGBA box (fast!)."""
    if not text:
        return
    dummy = ImageDraw.Draw(canvas)
    words = text.split()
    lines: list[str] = []
    cur = ""
    for wd in words:
        test = (cur + " " + wd).strip()
        bbox = dummy.textbbox((0, 0), test, font=font)
        if bbox[2] - bbox[0] > max_width - 48 and cur:
            lines.append(cur)
            cur = wd
        else:
            cur = test
    if cur:
        lines.append(cur)

    line_heights = []
    line_widths = []
    for ln in lines:
        bb = dummy.textbbox((0, 0), ln, font=font)
        line_widths.append(bb[2] - bb[0])
        line_heights.append(max(24, bb[3] - bb[1]))

    bw = max(140, max(line_widths) + 56)
    lh = max(line_heights) + 8
    bh = max(72, lh * len(lines) + 40)

    pad = 44
    box_w, box_h = bw + pad * 2, bh + pad * 2
    overlay = Image.new("RGBA", (box_w, box_h), (0, 0, 0, 0))
    od = ImageDraw.Draw(overlay)
    bx0, by0 = pad, pad
    bx1, by1 = bx0 + bw, by0 + bh

    # Drop shadow
    od.rounded_rectangle([bx0 + 6, by0 + 8, bx1 + 6, by1 + 8], radius=26, fill=(0, 0, 0, 95))

    if tail_dir == "down-left":
        tail = [(bx0 + 36, by1 - 6), (bx0 + 74, by1 - 6), (bx0 + 18, by1 + 34)]
    elif tail_dir == "down-right":
        tail = [(bx1 - 74, by1 - 6), (bx1 - 36, by1 - 6), (bx1 - 18, by1 + 34)]
    elif tail_dir == "up-left":
        tail = [(bx0 + 36, by0 + 6), (bx0 + 74, by0 + 6), (bx0 + 18, by0 - 34)]
    else:
        tail = [(bx1 - 74, by0 + 6), (bx1 - 36, by0 + 6), (bx1 - 18, by0 - 34)]

    od.polygon(tail, fill=bg_color)
    od.line(tail + [tail[0]], fill=INK, width=5, joint="curve")
    od.rounded_rectangle([bx0, by0, bx1, by1], radius=26, fill=bg_color, outline=INK, width=5)
    od.rounded_rectangle([bx0 + 4, by0 + 4, bx1 - 4, by1 - 4], radius=22, fill=bg_color)

    ty = by0 + (bh - lh * len(lines)) // 2
    for ln, lw in zip(lines, line_widths):
        tx = bx0 + (bw - lw) // 2
        od.text((tx, ty), ln, font=font, fill=text_color)
        ty += lh

    _paste_rgba(canvas, overlay, int(x - box_w / 2), int(y - box_h / 2))
