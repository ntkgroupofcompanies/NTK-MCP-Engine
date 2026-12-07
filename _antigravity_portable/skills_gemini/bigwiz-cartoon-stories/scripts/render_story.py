#!/usr/bin/env python3
"""
BIGWIZ CARTOON STORIES — Reusable JSON-Storyboard 2.5D Video Render Engine
Pure Pillow + NumPy + SciPy + FFmpeg (zero OpenCV / pydub required).

Supports:
  - 9:16 Vertical Shorts (1080x1920) & 16:9 YouTube (1920x1080), plus --4k and --draft
  - True 3-plane 2.5D parallax (bg -> grounded cutouts with contact shadow & tint -> blurred fg occlusion)
  - 4x-supersampled transparent hand-drawn cartoon faces (14 moods, floating brows, comic FX)
  - Strict dialogue-only lip-sync (never during narration, never on animals)
  - Animated tactical maps, vintage newspapers, count-up stat cards, comic speech bubbles
  - Multi-style viral captions (bigwiz_pop, classic_word, karaoke_pill, subtle_doc) rendered LAST
  - Fast iteration: --stills, --beat, --draft, --contact-sheet, --thumbnail
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

from audio_fx import build_sfx_track, mix_master_audio, synth_music_bed, write_wav  # noqa: E402
from cartoon_faces import composite_cartoon_face, draw_comic_fx, draw_speech_bubble  # noqa: E402

CHANNEL_PRESETS = {
    "clean_9x16": {"format": "9x16", "caption_style": "bigwiz_pop", "caption_y": 0.72},
    "clean_16x9": {"format": "16x9", "caption_style": "subtle_doc", "caption_y": 0.87},
    "nyarkowiz_9x16": {"format": "9x16", "caption_style": "bigwiz_pop", "caption_y": 0.71, "brand_name": "NYARKOWIZ"},
    "bigwiz_media_16x9": {"format": "16x9", "caption_style": "subtle_doc", "caption_y": 0.87, "brand_name": "BIGWIZ MEDIA"},
    "bigwiz_tv_16x9": {"format": "16x9", "caption_style": "karaoke_pill", "caption_y": 0.84, "brand_name": "BIGWIZ TV"},
}


# ---------------------------------------------------------------------------
# Cross-platform Font Discovery & Helpers
# ---------------------------------------------------------------------------
_FONT_CACHE: dict[tuple[str, int], ImageFont.ImageFont] = {}


def resolve_font_path(role: str = "bold") -> str | None:
    pools = {
        "impact": [
            r"C:\Windows\Fonts\impact.ttf",
            "/System/Library/Fonts/Supplemental/Impact.ttf",
            "/Library/Fonts/Impact.ttf",
            r"C:\Windows\Fonts\arialbd.ttf",
            "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
        ],
        "bold": [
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
        ],
    }
    for p in pools.get(role, pools["bold"]):
        if Path(p).exists():
            return p
    return None


def get_font(role: str, size: int, custom_path: str | None = None) -> ImageFont.ImageFont:
    path = custom_path if (custom_path and Path(custom_path).exists()) else resolve_font_path(role)
    key = (path or "__default__", max(8, int(size)))
    if key not in _FONT_CACHE:
        if path:
            try:
                _FONT_CACHE[key] = ImageFont.truetype(path, key[1])
            except Exception:
                _FONT_CACHE[key] = ImageFont.load_default()
        else:
            _FONT_CACHE[key] = ImageFont.load_default()
    return _FONT_CACHE[key]


def hex_to_rgba(hex_str: str, alpha: int = 255) -> tuple[int, int, int, int]:
    h = hex_str.strip().lstrip("#")
    if len(h) == 3:
        h = "".join(c * 2 for c in h)
    if len(h) != 6:
        return (255, 212, 0, alpha)
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), alpha)


def ease_out_cubic(x: float) -> float:
    x = max(0.0, min(1.0, x))
    return 1.0 - (1.0 - x) ** 3


def ease_in_out(x: float) -> float:
    x = max(0.0, min(1.0, x))
    return x * x * (3.0 - 2.0 * x)


def ease_out_back(x: float, overshoot: float = 1.7) -> float:
    x = max(0.0, min(1.0, x))
    c3 = overshoot + 1.0
    return 1.0 + c3 * ((x - 1.0) ** 3) + overshoot * ((x - 1.0) ** 2)


# ---------------------------------------------------------------------------
# Image Processing: Tint, Contact Shadows, Parallax Transform, Transitions
# ---------------------------------------------------------------------------
def tint_rgba(img: Image.Image, tint: dict | None) -> Image.Image:
    if not tint:
        return img
    warm = float(tint.get("warm", 0.0))
    cool = float(tint.get("cool", 0.0))
    dark = float(tint.get("dark", 0.0))
    desat = float(tint.get("desat", 0.0))
    if warm == 0 and cool == 0 and dark == 0 and desat == 0:
        return img

    arr = np.array(img, dtype=np.float32)
    rgb = arr[:, :, :3]
    if desat > 0:
        luma = (0.299 * rgb[:, :, 0] + 0.587 * rgb[:, :, 1] + 0.114 * rgb[:, :, 2])[:, :, None]
        rgb = rgb * (1.0 - desat) + luma * desat
    if warm > 0:
        rgb[:, :, 0] *= (1.0 + 0.22 * warm)
        rgb[:, :, 1] *= (1.0 + 0.06 * warm)
        rgb[:, :, 2] *= (1.0 - 0.18 * warm)
    if cool > 0:
        rgb[:, :, 2] *= (1.0 + 0.20 * cool)
        rgb[:, :, 1] *= (1.0 + 0.04 * cool)
        rgb[:, :, 0] *= (1.0 - 0.16 * cool)
    if dark > 0:
        rgb *= (1.0 - min(0.85, dark))
    arr[:, :, :3] = np.clip(rgb, 0, 255)
    return Image.fromarray(arr.astype(np.uint8), mode="RGBA")


def cover_resize(img: Image.Image, target_w: int, target_h: int) -> Image.Image:
    sw, sh = img.size
    scale = max(target_w / max(1, sw), target_h / max(1, sh))
    nw, nh = int(math.ceil(sw * scale)), int(math.ceil(sh * scale))
    rs = img.resize((nw, nh), Image.Resampling.LANCZOS)
    x0 = (nw - target_w) // 2
    y0 = (nh - target_h) // 2
    return rs.crop((x0, y0, x0 + target_w, y0 + target_h))


def transform_plate(
    plate_rgb: Image.Image,
    out_w: int,
    out_h: int,
    scale: float = 1.0,
    dx: float = 0.0,
    dy: float = 0.0,
    angle_deg: float = 0.0,
) -> Image.Image:
    """Fast SIMD box-crop+resize camera transform (falls back to affine only when rotated)."""
    pw, ph = plate_rgb.size
    inv_s = 1.0 / max(0.05, scale)
    if abs(angle_deg) < 0.05:
        crop_w = out_w * inv_s
        crop_h = out_h * inv_s
        cx_src = pw * 0.5 - dx * inv_s
        cy_src = ph * 0.5 - dy * inv_s
        x0 = max(0.0, min(pw - crop_w, cx_src - crop_w * 0.5))
        y0 = max(0.0, min(ph - crop_h, cy_src - crop_h * 0.5))
        x1 = min(float(pw), x0 + crop_w)
        y1 = min(float(ph), y0 + crop_h)
        return plate_rgb.resize((out_w, out_h), Image.Resampling.BILINEAR, box=(x0, y0, x1, y1))

    cx_src, cy_src = pw * 0.5, ph * 0.5
    cx_dst, cy_dst = out_w * 0.5 + dx, out_h * 0.5 + dy
    rad = math.radians(-angle_deg)
    ca, sa = math.cos(rad) * inv_s, math.sin(rad) * inv_s
    a, b = ca, -sa
    c = cx_src - (a * cx_dst + b * cy_dst)
    d, e = sa, ca
    f = cy_src - (d * cx_dst + e * cy_dst)
    return plate_rgb.transform((out_w, out_h), Image.Transform.AFFINE, (a, b, c, d, e, f), resample=Image.Resampling.BILINEAR)


_SHADOW_CACHE: dict[tuple[int, int, float], Image.Image] = {}


def _get_contact_shadow(ew: int, eh: int, shadow_alpha: float) -> Image.Image:
    ew_q = max(20, (ew // 8) * 8)
    eh_q = max(10, (eh // 4) * 4)
    key = (ew_q, eh_q, round(shadow_alpha, 2))
    if key not in _SHADOW_CACHE:
        if len(_SHADOW_CACHE) > 64:
            _SHADOW_CACHE.clear()
        sh_im = Image.new("RGBA", (ew_q + 32, eh_q + 32), (0, 0, 0, 0))
        sd = ImageDraw.Draw(sh_im)
        sd.ellipse([16, 16, 16 + ew_q, 16 + eh_q], fill=(8, 6, 10, int(255 * shadow_alpha)))
        _SHADOW_CACHE[key] = sh_im.filter(ImageFilter.GaussianBlur(radius=9))
    return _SHADOW_CACHE[key]


def _paste_rgba_fast(canvas: Image.Image, fg: Image.Image, x0: int, y0: int) -> None:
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


def paste_rgba_centered(
    canvas: Image.Image,
    fg: Image.Image,
    cx: float,
    cy: float,
    scale_x: float = 1.0,
    scale_y: float | None = None,
    angle_deg: float = 0.0,
    flip_x: bool = False,
    opacity: float = 1.0,
    add_shadow: bool = False,
    shadow_alpha: float = 0.36,
) -> None:
    if opacity <= 0.01:
        return
    sy = scale_x if scale_y is None else scale_y
    im = fg.transpose(Image.Transpose.FLIP_LEFT_RIGHT) if flip_x else fg
    nw = max(2, int(round(im.width * scale_x)))
    nh = max(2, int(round(im.height * sy)))
    if nw != im.width or nh != im.height:
        im = im.resize((nw, nh), Image.Resampling.BILINEAR)
    if abs(angle_deg) > 0.1:
        im = im.rotate(-angle_deg, resample=Image.Resampling.BILINEAR, expand=True)
    if opacity < 0.99:
        arr = np.array(im, dtype=np.float32)
        arr[:, :, 3] *= max(0.0, min(1.0, opacity))
        im = Image.fromarray(arr.astype(np.uint8), mode="RGBA")

    x0 = int(round(cx - im.width * 0.5))
    y0 = int(round(cy - im.height * 0.5))

    if add_shadow:
        sh_im = _get_contact_shadow(int(nw * 0.56), int(nw * 0.56 * 0.22), shadow_alpha)
        _paste_rgba_fast(
            canvas,
            sh_im,
            int(round(cx - sh_im.width * 0.5)),
            int(round(cy + im.height * 0.44 - sh_im.height * 0.5)),
        )

    _paste_rgba_fast(canvas, im, x0, y0)


def radial_zoom_blur(img: Image.Image, strength: float = 0.14, steps: int = 6) -> Image.Image:
    w, h = img.size
    acc = np.zeros((h, w, 3), dtype=np.float32)
    base = img.convert("RGB")
    for i in range(steps):
        s = 1.0 + strength * (i / max(1, steps - 1))
        step_im = transform_plate(base, w, h, scale=s)
        acc += np.array(step_im, dtype=np.float32)
    return Image.fromarray(np.clip(acc / steps, 0, 255).astype(np.uint8), mode="RGB")


def whip_blur(img: Image.Image, direction: str = "left", strength: int = 28) -> Image.Image:
    arr = np.array(img.convert("RGB"), dtype=np.float32)
    acc = np.zeros_like(arr)
    sign = -1 if direction == "left" else 1
    samples = 7
    for i in range(samples):
        shift = int(round(sign * strength * (i / max(1, samples - 1))))
        acc += np.roll(arr, shift, axis=1)
    return Image.fromarray(np.clip(acc / samples, 0, 255).astype(np.uint8), mode="RGB")


def build_vignette_mask(w: int, h: int, strength: float = 0.52) -> np.ndarray:
    yg, xg = np.ogrid[:h, :w]
    dist = np.sqrt(((xg - w * 0.5) / (w * 0.62)) ** 2 + ((yg - h * 0.5) / (h * 0.58)) ** 2)
    return np.clip(1.0 - strength * (dist ** 2.15), 0.34, 1.0).astype(np.float32)[:, :, None]


_GRAIN_POOL_CACHE: dict[tuple[int, int, float], list[Image.Image]] = {}


def _get_grain_img(w: int, h: int, grain: float, frame_idx: int) -> Image.Image:
    key = (w, h, round(grain, 3))
    if key not in _GRAIN_POOL_CACHE:
        if len(_GRAIN_POOL_CACHE) > 4:
            _GRAIN_POOL_CACHE.clear()
        pool = []
        amp = min(28.0, 255.0 * grain * 1.35)
        for k in range(6):
            rng = np.random.default_rng(7919 * (k + 1) + 17)
            half = np.clip(128.0 + rng.normal(0.0, amp, size=(h // 2 + 1, w // 2 + 1)), 0, 255).astype(np.uint8)
            g_im = Image.fromarray(half, mode="L").resize((w, h), Image.Resampling.NEAREST).convert("RGB")
            pool.append(g_im)
        _GRAIN_POOL_CACHE[key] = pool
    return _GRAIN_POOL_CACHE[key][frame_idx % 6]


def apply_cinematic_grade(
    frame_rgb: Image.Image,
    grade: dict | None,
    vignette_cache: dict[tuple, Image.Image],
    frame_idx: int,
) -> Image.Image:
    """SIMD uint8 Pillow grading: sepia blend + cached warm/cool/vignette multiply + soft grain."""
    g = grade or {}
    sepia = float(g.get("sepia", 0.0))
    warm = float(g.get("warm", 0.0))
    cool = float(g.get("cool", 0.0))
    vignette = float(g.get("vignette", 0.48))
    grain = float(g.get("grain", 0.025))
    if sepia == 0 and warm == 0 and cool == 0 and vignette == 0 and grain == 0:
        return frame_rgb

    out = frame_rgb
    w, h = out.size

    if sepia > 0:
        gray = out.convert("L")
        sep_rgb = Image.merge(
            "RGB",
            (
                gray.point(lambda v: min(255, int(v * 1.08))),
                gray.point(lambda v: int(v * 0.95)),
                gray.point(lambda v: int(v * 0.80)),
            ),
        )
        out = Image.blend(out, sep_rgb, alpha=min(1.0, sepia))

    if vignette > 0 or warm > 0 or cool > 0:
        mk = (w, h, round(vignette, 2), round(warm, 2), round(cool, 2))
        if mk not in vignette_cache:
            if len(vignette_cache) > 16:
                vignette_cache.clear()
            mult = build_vignette_mask(w, h, strength=mk[2]) if vignette > 0 else np.ones((h, w, 1), dtype=np.float32)
            # Keep color shift within uint8 multiply range by normalizing gently
            r_m = (1.0 + 0.08 * warm) * (1.0 - 0.12 * cool)
            g_m = 1.0 - 0.02 * (warm + cool)
            b_m = (1.0 - 0.14 * warm) * (1.0 + 0.08 * cool)
            top = max(1.0, r_m, g_m, b_m)
            c_vec = np.array([r_m / top, g_m / top, b_m / top], dtype=np.float32).reshape((1, 1, 3))
            m_u8 = np.clip(mult * c_vec * 255.0, 0, 255).astype(np.uint8)
            vignette_cache[mk] = Image.fromarray(m_u8, mode="RGB")
        out = ImageChops.multiply(out, vignette_cache[mk])

    if grain > 0:
        out = ImageChops.soft_light(out, _get_grain_img(w, h, grain, frame_idx))

    return out


# ---------------------------------------------------------------------------
# Animated Storytelling Inserts (Tactical Maps, Newspapers, Stat Cards, Lower Thirds)
# ---------------------------------------------------------------------------
def draw_tactical_map_insert(canvas: Image.Image, ins: dict, t_local: float, w: int, h: int) -> None:
    overlay = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    od = ImageDraw.Draw(overlay)
    scale_u = min(w, h) / 1080.0

    # 1. Animated Routes (curved/polyline arrows with dashed option)
    for rt in ins.get("routes", []):
        rt_t = float(rt.get("t", 0.2))
        rt_dur = max(0.15, float(rt.get("dur", 1.0)))
        if t_local < rt_t:
            continue
        prog = ease_out_cubic((t_local - rt_t) / rt_dur)
        raw_pts = [(p[0] * w, p[1] * h) for p in rt.get("points", [])]
        if len(raw_pts) < 2:
            continue

        # Dense resample along segments
        dense = []
        seg_lens = []
        total_len = 0.0
        for p0, p1 in zip(raw_pts[:-1], raw_pts[1:]):
            L = math.hypot(p1[0] - p0[0], p1[1] - p0[1])
            seg_lens.append(L)
            total_len += L
        steps_total = max(24, int(total_len / (8.0 * scale_u)))
        for p0, p1, L in zip(raw_pts[:-1], raw_pts[1:], seg_lens):
            n_sub = max(2, int(round(steps_total * (L / max(1.0, total_len)))))
            for k in range(n_sub):
                f = k / n_sub
                dense.append((p0[0] + (p1[0] - p0[0]) * f, p0[1] + (p1[1] - p0[1]) * f))
        dense.append(raw_pts[-1])

        cutoff = max(2, int(round(len(dense) * prog)))
        vis = dense[:cutoff]

        col_name = str(rt.get("color", "red")).lower()
        col = (210, 34, 34, 245) if col_name == "red" else ((25, 92, 200, 245) if col_name == "blue" else hex_to_rgba(col_name, 245))
        lw = max(5, int(round(10 * scale_u)))
        if rt.get("dashed", True):
            dash_step = 4
            for i in range(0, len(vis) - 2, dash_step * 2):
                seg = vis[i : min(len(vis), i + dash_step + 1)]
                if len(seg) >= 2:
                    od.line([(x + 3, y + 4) for x, y in seg], fill=(20, 15, 10, 110), width=lw + 2, joint="curve")
                    od.line(seg, fill=col, width=lw, joint="curve")
        else:
            od.line([(x + 3, y + 4) for x, y in vis], fill=(20, 15, 10, 110), width=lw + 2, joint="curve")
            od.line(vis, fill=col, width=lw, joint="curve")

        # Arrowhead at tip
        if len(vis) >= 2:
            x1, y1 = vis[-1]
            x0, y0 = vis[max(0, len(vis) - 4)]
            ang = math.atan2(y1 - y0, x1 - x0)
            sz = 26 * scale_u
            tip = (x1 + math.cos(ang) * sz * 0.4, y1 + math.sin(ang) * sz * 0.4)
            left = (x1 - math.cos(ang - 0.55) * sz, y1 - math.sin(ang - 0.55) * sz)
            right = (x1 - math.cos(ang + 0.55) * sz, y1 - math.sin(ang + 0.55) * sz)
            od.polygon([tip, left, right], fill=col, outline=(25, 18, 12, 240))

    # 2. Bouncing 3D Map Pins & Parchment Labels
    pin_font = get_font("bold", int(26 * scale_u))
    for pin in ins.get("pins", []):
        pt = float(pin.get("t", 0.0))
        if t_local < pt:
            continue
        dt = t_local - pt
        drop = max(0.0, 1.0 - dt / 0.28)
        bounce = abs(math.sin(dt * 12.0)) * math.exp(-dt * 5.0) * 18.0 * scale_u if dt > 0.25 else 0.0
        px = pin["x"] * w
        py = pin["y"] * h
        py_cur = py - (drop ** 2) * 145.0 * scale_u - bounce

        # Ground shadow
        sh_s = 1.0 - 0.4 * drop
        od.ellipse([px - 18 * scale_u * sh_s, py - 8 * scale_u * sh_s, px + 26 * scale_u * sh_s, py + 12 * scale_u * sh_s], fill=(20, 14, 10, 130))
        # Metal needle
        od.line([(px, py_cur), (px, py_cur - 34 * scale_u)], fill=(195, 200, 210, 255), width=max(3, int(5 * scale_u)))
        # Pin head
        pcol = str(pin.get("color", "red")).lower()
        head_c = (218, 34, 34, 255) if pcol == "red" else ((255, 205, 0, 255) if pcol == "gold" else hex_to_rgba(pcol))
        r_head = 24 * scale_u
        od.ellipse([px - r_head, py_cur - 34 * scale_u - r_head, px + r_head, py_cur - 34 * scale_u + r_head], fill=head_c, outline=(28, 16, 12, 255), width=max(2, int(3 * scale_u)))
        od.ellipse([px - r_head * 0.45, py_cur - 34 * scale_u - r_head * 0.48, px - r_head * 0.05, py_cur - 34 * scale_u - r_head * 0.08], fill=(255, 235, 235, 220))

        # Parchment label tag
        label = pin.get("label")
        if label:
            bb = od.textbbox((0, 0), label, font=pin_font)
            tw, th = bb[2] - bb[0], bb[3] - bb[1]
            lx0 = int(px - tw / 2 - 14 * scale_u)
            ly0 = int(py + 16 * scale_u)
            od.rounded_rectangle([lx0, ly0, lx0 + tw + 28 * scale_u, ly0 + th + 16 * scale_u], radius=10, fill=(248, 236, 206, 240), outline=(45, 32, 20, 255), width=3)
            od.text((lx0 + 14 * scale_u, ly0 + 6 * scale_u), label, font=pin_font, fill=(28, 18, 12, 255))

    # 3. Slamming Ink Stamps (e.g. "FAILED!", "BANNED!", "VICTORY")
    for st in ins.get("stamps", []):
        st_t = float(st.get("t", 0.5))
        if t_local < st_t:
            continue
        dt = t_local - st_t
        slam = max(1.0, 2.2 - 1.2 * ease_out_cubic(dt / 0.18))
        scol = str(st.get("color", "red")).lower()
        c_rgba = (210, 28, 28, 230) if scol == "red" else ((24, 148, 72, 230) if scol == "green" else hex_to_rgba(scol, 230))
        sfont = get_font("impact", int(64 * scale_u * slam))
        txt = str(st.get("text", "CONFIRMED")).upper()
        bb = od.textbbox((0, 0), txt, font=sfont)
        tw, th = bb[2] - bb[0], bb[3] - bb[1]
        pad_x, pad_y = int(24 * scale_u * slam), int(14 * scale_u * slam)
        stamp_im = Image.new("RGBA", (tw + pad_x * 2 + 24, th + pad_y * 2 + 24), (0, 0, 0, 0))
        sd = ImageDraw.Draw(stamp_im)
        sd.rounded_rectangle([8, 8, stamp_im.width - 8, stamp_im.height - 8], radius=12, outline=c_rgba, width=max(5, int(7 * scale_u)))
        sd.text((pad_x + 12, pad_y + 8), txt, font=sfont, fill=c_rgba)
        stamp_im = stamp_im.rotate(float(st.get("angle", -14.0)), resample=Image.Resampling.BICUBIC, expand=True)
        paste_rgba_centered(overlay, stamp_im, st["x"] * w, st["y"] * h)

    _paste_rgba_fast(canvas, overlay, 0, 0)


def draw_newspaper_insert(canvas: Image.Image, ins: dict, t_local: float, w: int, h: int) -> None:
    st_t = float(ins.get("t", 0.0))
    if t_local < st_t:
        return
    dt = t_local - st_t
    prog = ease_out_back(dt / 0.42, overshoot=1.2)
    scale_u = min(w, h) / 1080.0
    cw = int(min(w * 0.86, 860 * scale_u))
    ch = int(cw * 0.56)

    card = Image.new("RGBA", (cw, ch), (242, 232, 206, 250))
    cd = ImageDraw.Draw(card)
    cd.rectangle([10, 10, cw - 10, ch - 10], outline=(38, 30, 22, 255), width=4)
    cd.rectangle([18, 18, cw - 18, ch - 18], outline=(38, 30, 22, 180), width=2)

    paper_name = str(ins.get("masthead", "THE HISTORICAL CHRONICLE")).upper()
    year_str = str(ins.get("date", "EXTRA EDITION")).upper()
    headline = str(ins.get("headline", "UNBELIEVABLE EVENT ROCKS NATION")).upper()
    subhead = str(ins.get("subhead", ""))

    f_mast = get_font("serif", int(30 * scale_u))
    f_date = get_font("bold", int(18 * scale_u))
    f_head = get_font("impact", int(58 * scale_u))
    f_sub = get_font("serif", int(24 * scale_u))

    bb_m = cd.textbbox((0, 0), paper_name, font=f_mast)
    cd.text(((cw - (bb_m[2] - bb_m[0])) // 2, int(28 * scale_u)), paper_name, font=f_mast, fill=(28, 22, 16, 255))
    cd.line([(28, int(74 * scale_u)), (cw - 28, int(74 * scale_u))], fill=(38, 30, 22, 255), width=3)
    bb_d = cd.textbbox((0, 0), year_str, font=f_date)
    cd.text(((cw - (bb_d[2] - bb_d[0])) // 2, int(82 * scale_u)), year_str, font=f_date, fill=(95, 72, 48, 255))
    cd.line([(28, int(112 * scale_u)), (cw - 28, int(112 * scale_u))], fill=(38, 30, 22, 255), width=2)

    # Word-wrap headline
    words = headline.split()
    lines, cur = [], ""
    for wd in words:
        test = (cur + " " + wd).strip()
        if cd.textbbox((0, 0), test, font=f_head)[2] > cw - 80 and cur:
            lines.append(cur)
            cur = wd
        else:
            cur = test
    if cur:
        lines.append(cur)

    ty = int(134 * scale_u)
    for ln in lines[:3]:
        bb = cd.textbbox((0, 0), ln, font=f_head)
        cd.text(((cw - (bb[2] - bb[0])) // 2, ty), ln, font=f_head, fill=(22, 18, 16, 255))
        ty += int(66 * scale_u)

    if subhead:
        bb_s = cd.textbbox((0, 0), subhead, font=f_sub)
        cd.text(((cw - (bb_s[2] - bb_s[0])) // 2, min(ch - int(54 * scale_u), ty + int(10 * scale_u))), subhead, font=f_sub, fill=(75, 58, 42, 255))

    ang = float(ins.get("angle", -3.5)) + (1.0 - min(1.0, dt / 0.42)) * 22.0
    paste_rgba_centered(canvas, card, ins.get("x", 0.5) * w, ins.get("y", 0.42) * h, scale_x=max(0.1, prog), angle_deg=ang, add_shadow=False)


def draw_stat_card_insert(canvas: Image.Image, ins: dict, t_local: float, w: int, h: int) -> None:
    st_t = float(ins.get("t", 0.0))
    if t_local < st_t:
        return
    dt = t_local - st_t
    enter_p = ease_out_back(dt / 0.35, overshoot=1.3)
    count_dur = max(0.2, float(ins.get("count_dur", 1.0)))
    count_p = ease_out_cubic(dt / count_dur)

    scale_u = min(w, h) / 1080.0
    val_from = float(ins.get("from", 0.0))
    val_to = float(ins.get("to", 100.0))
    cur_v = val_from + (val_to - val_from) * count_p
    prefix = str(ins.get("prefix", ""))
    suffix = str(ins.get("suffix", ""))
    decimals = int(ins.get("decimals", 0))
    num_str = f"{prefix}{cur_v:,.{decimals}f}{suffix}" if decimals > 0 else f"{prefix}{int(round(cur_v)):,}{suffix}"
    label = str(ins.get("label", "")).upper()

    f_num = get_font("impact", int(92 * scale_u))
    f_lbl = get_font("bold", int(26 * scale_u))
    dummy = ImageDraw.Draw(canvas)
    bb_n = dummy.textbbox((0, 0), num_str, font=f_num)
    bb_l = dummy.textbbox((0, 0), label, font=f_lbl) if label else (0, 0, 0, 0)
    cw = max(bb_n[2] - bb_n[0], bb_l[2] - bb_l[0]) + int(90 * scale_u)
    ch = (bb_n[3] - bb_n[1]) + (bb_l[3] - bb_l[1]) + int(76 * scale_u)

    accent = hex_to_rgba(str(ins.get("accent", "#FFD400")))
    card = Image.new("RGBA", (cw, ch), (14, 18, 34, 232))
    cd = ImageDraw.Draw(card)
    cd.rounded_rectangle([3, 3, cw - 4, ch - 4], radius=22, fill=(14, 18, 34, 235), outline=accent, width=5)
    cd.text(((cw - (bb_n[2] - bb_n[0])) // 2, int(20 * scale_u)), num_str, font=f_num, fill=accent)
    if label:
        cd.text(((cw - (bb_l[2] - bb_l[0])) // 2, int(28 * scale_u) + (bb_n[3] - bb_n[1]) + int(12 * scale_u)), label, font=f_lbl, fill=(245, 247, 255, 240))

    paste_rgba_centered(canvas, card, ins.get("x", 0.5) * w, ins.get("y", 0.25) * h, scale_x=max(0.1, enter_p))


def draw_lower_third_insert(canvas: Image.Image, ins: dict, t_local: float, w: int, h: int) -> None:
    st_t = float(ins.get("t", 0.1))
    dur = float(ins.get("dur", 2.6))
    if t_local < st_t or t_local > st_t + dur:
        return
    dt = t_local - st_t
    p_in = ease_out_cubic(dt / 0.30)
    p_out = ease_out_cubic((st_t + dur - t_local) / 0.25)
    alpha_f = min(p_in, p_out)

    scale_u = min(w, h) / 1080.0
    name = str(ins.get("name", "")).upper()
    role = str(ins.get("role", ""))
    f_n = get_font("impact", int(44 * scale_u))
    f_r = get_font("bold", int(24 * scale_u))
    dummy = ImageDraw.Draw(canvas)
    bb_n = dummy.textbbox((0, 0), name, font=f_n)
    bb_r = dummy.textbbox((0, 0), role, font=f_r) if role else (0, 0, 0, 0)

    bw = max(bb_n[2] - bb_n[0], bb_r[2] - bb_r[0]) + int(56 * scale_u)
    bh = (bb_n[3] - bb_n[1]) + (bb_r[3] - bb_r[1]) + int(44 * scale_u)
    box = Image.new("RGBA", (bw, bh), (0, 0, 0, 0))
    bd = ImageDraw.Draw(box)
    bd.rounded_rectangle([0, 0, bw, bh], radius=14, fill=(12, 16, 28, 224))
    bd.rectangle([0, 0, int(10 * scale_u), bh], fill=(255, 212, 0, 255))
    bd.text((int(26 * scale_u), int(12 * scale_u)), name, font=f_n, fill=(255, 255, 255, 255))
    if role:
        bd.text((int(26 * scale_u), int(20 * scale_u) + (bb_n[3] - bb_n[1])), role, font=f_r, fill=(255, 212, 0, 255))

    slide_x = (1.0 - p_in) * (-120.0 * scale_u)
    cx = ins.get("x", 0.28 if w > h else 0.50) * w + slide_x
    cy = ins.get("y", 0.80 if w > h else 0.20) * h
    paste_rgba_centered(canvas, box, cx, cy, opacity=alpha_f)


# ---------------------------------------------------------------------------
# Multi-Style Viral Captions (Drawn LAST above blur/vignette/grain!)
# ---------------------------------------------------------------------------
def build_caption_groups(words: list[dict], style: str) -> list[dict]:
    if not words:
        return []
    if style in ("classic_word", "bigwiz_pop"):
        return [{"start": w["start"], "end": w["end"], "words": [w]} for w in words]

    max_w = 3 if style == "karaoke_pill" else 6
    groups = []
    buf = []
    for w in words:
        buf.append(w)
        ends_sent = str(w["text"]).endswith((".", "!", "?", ","))
        if len(buf) >= max_w or ends_sent:
            groups.append({"start": buf[0]["start"], "end": buf[-1]["end"], "words": buf})
            buf = []
    if buf:
        groups.append({"start": buf[0]["start"], "end": buf[-1]["end"], "words": buf})
    return groups


def draw_captions(
    frame_rgb: Image.Image,
    t_global: float,
    groups: list[dict],
    cap_cfg: dict,
    highlight_set: set[str],
) -> Image.Image:
    if not cap_cfg.get("enabled", True) or not groups:
        return frame_rgb

    active = None
    for g in groups:
        if g["start"] - 0.02 <= t_global <= g["end"] + 0.06:
            active = g
            break
    if active is None:
        return frame_rgb

    w, h = frame_rgb.size
    style = str(cap_cfg.get("style", "bigwiz_pop"))
    y_frac = float(cap_cfg.get("y_frac", 0.72 if h > w else 0.86))
    accent_rgba = hex_to_rgba(str(cap_cfg.get("accent_color", "#FFD400")))
    red_rgba = (255, 62, 58, 255)
    scale_u = min(w, h) / 1080.0
    custom_font = cap_cfg.get("font_path")
    dummy = ImageDraw.Draw(frame_rgb)

    if style in ("classic_word", "bigwiz_pop"):
        wd = active["words"][0]
        raw_txt = str(wd["text"]).strip()
        if not raw_txt:
            return frame_rgb
        clean_key = "".join(ch for ch in raw_txt if ch.isalnum()).upper()
        progress = max(0.0, t_global - wd["start"])
        pop = 1.0 + 0.16 * math.exp(-progress * 12.0)
        base_sz = int((88 if h > w else 74) * scale_u * pop)
        font = get_font("impact" if style == "bigwiz_pop" else "bold", base_sz, custom_font)
        display_txt = raw_txt.upper() if style == "bigwiz_pop" else raw_txt

        fill_col = (255, 255, 255, 255)
        if style == "bigwiz_pop":
            if raw_txt.endswith("!") or clean_key in ("NO", "NEVER", "DEAD", "WAR", "CRASH", "FAIL", "FAILED", "BANNED", "STOP", "FIRE"):
                fill_col = red_rgba
            elif clean_key in highlight_set or any(ch.isdigit() for ch in raw_txt):
                fill_col = accent_rgba

        bb = dummy.textbbox((0, 0), display_txt, font=font)
        tw, th = bb[2] - bb[0], bb[3] - bb[1]
        sw = max(4, int(round(9 * scale_u)))
        pad = sw * 2 + int(16 * scale_u)
        box = Image.new("RGBA", (tw + pad * 2, th + pad * 2), (0, 0, 0, 0))
        od = ImageDraw.Draw(box)
        lx, ly = pad - bb[0], pad - bb[1]
        od.text((lx + int(4 * scale_u), ly + int(6 * scale_u)), display_txt, font=font, fill=(0, 0, 0, 210), stroke_width=sw + 2, stroke_fill=(0, 0, 0, 210))
        od.text((lx, ly), display_txt, font=font, fill=fill_col, stroke_width=sw, stroke_fill=(12, 12, 14, 255))
        _paste_rgba_fast(frame_rgb, box, (w - box.width) // 2, int(h * y_frac) - box.height // 2)

    elif style == "karaoke_pill":
        font = get_font("bold", int((58 if h > w else 52) * scale_u), custom_font)
        parts = active["words"]
        texts = [str(x["text"]).upper() for x in parts]
        space_w = int(16 * scale_u)
        widths = [dummy.textbbox((0, 0), tx, font=font)[2] for tx in texts]
        total_w = sum(widths) + space_w * max(0, len(texts) - 1)
        th = int(68 * scale_u)
        pad_x, pad_y = int(36 * scale_u), int(18 * scale_u)
        box = Image.new("RGBA", (total_w + pad_x * 2, th + pad_y * 2), (0, 0, 0, 0))
        od = ImageDraw.Draw(box)
        od.rounded_rectangle([0, 0, box.width - 1, box.height - 1], radius=int(28 * scale_u), fill=(10, 12, 22, 196), outline=(255, 255, 255, 55), width=2)
        cx = pad_x
        for wd, tx, ww in zip(parts, texts, widths):
            is_now = wd["start"] - 0.02 <= t_global <= wd["end"] + 0.05
            col = accent_rgba if is_now else (245, 245, 248, 255)
            od.text((cx, pad_y), tx, font=font, fill=col, stroke_width=max(2, int(4 * scale_u)), stroke_fill=(0, 0, 0, 220))
            cx += ww + space_w
        _paste_rgba_fast(frame_rgb, box, (w - box.width) // 2, int(h * y_frac) - box.height // 2)

    else:  # subtle_doc (editorial 16:9 bottom-third)
        font = get_font("bold", int(44 * scale_u), custom_font)
        line = " ".join(str(x["text"]) for x in active["words"])
        bb = dummy.textbbox((0, 0), line, font=font)
        tw, th = bb[2] - bb[0], bb[3] - bb[1]
        pad_x, pad_y = int(28 * scale_u), int(14 * scale_u)
        box = Image.new("RGBA", (tw + pad_x * 2, th + pad_y * 2), (0, 0, 0, 0))
        od = ImageDraw.Draw(box)
        od.rounded_rectangle([0, 0, box.width - 1, box.height - 1], radius=int(14 * scale_u), fill=(8, 10, 18, 200))
        od.text((pad_x - bb[0], pad_y - bb[1]), line, font=font, fill=(252, 252, 252, 255))
        _paste_rgba_fast(frame_rgb, box, (w - box.width) // 2, int(h * y_frac) - box.height // 2)

    return frame_rgb


def draw_optional_branding(frame_rgb: Image.Image, branding: dict, t_global: float, total_dur: float) -> Image.Image:
    if not branding:
        return frame_rgb
    intro = branding.get("intro_badge")
    end_card = branding.get("end_card")
    if not intro and not end_card:
        return frame_rgb
    w, h = frame_rgb.size
    scale_u = min(w, h) / 1080.0
    dummy = ImageDraw.Draw(frame_rgb)

    if intro and t_global < float(intro.get("dur", 2.4)):
        dt = t_global
        dur = float(intro.get("dur", 2.4))
        alpha_f = min(ease_out_cubic(dt / 0.25), ease_out_cubic((dur - dt) / 0.30))
        txt = str(intro.get("text", "BIGWIZ MEDIA")).upper()
        font = get_font("impact", int(30 * scale_u))
        bb = dummy.textbbox((0, 0), txt, font=font)
        tw, th = bb[2] - bb[0], bb[3] - bb[1]
        bw, bh = tw + int(42 * scale_u), th + int(22 * scale_u)
        box = Image.new("RGBA", (bw, bh), (0, 0, 0, 0))
        od = ImageDraw.Draw(box)
        od.rounded_rectangle([0, 0, bw - 1, bh - 1], radius=12, fill=(10, 18, 48, int(220 * alpha_f)), outline=(255, 212, 0, int(240 * alpha_f)), width=3)
        od.text((int(21 * scale_u) - bb[0], int(10 * scale_u) - bb[1]), txt, font=font, fill=(255, 212, 0, int(255 * alpha_f)))
        _paste_rgba_fast(frame_rgb, box, int(42 * scale_u), int(56 * scale_u))

    if end_card and t_global >= max(0.0, total_dur - float(end_card.get("dur", 2.2))):
        dt = t_global - max(0.0, total_dur - float(end_card.get("dur", 2.2)))
        p = ease_out_cubic(dt / 0.35)
        txt = str(end_card.get("text", "SUBSCRIBE TO BIGWIZ MEDIA")).upper()
        font = get_font("impact", int(42 * scale_u))
        bb = dummy.textbbox((0, 0), txt, font=font)
        tw, th = bb[2] - bb[0], bb[3] - bb[1]
        bw, bh = tw + int(68 * scale_u), th + int(32 * scale_u)
        box = Image.new("RGBA", (bw, bh), (0, 0, 0, 0))
        od = ImageDraw.Draw(box)
        od.rounded_rectangle([0, 0, bw - 1, bh - 1], radius=99, fill=(10, 18, 52, int(235 * p)), outline=(255, 212, 0, int(255 * p)), width=4)
        od.text((int(34 * scale_u) - bb[0], int(15 * scale_u) - bb[1]), txt, font=font, fill=(255, 212, 0, int(255 * p)))
        _paste_rgba_fast(frame_rgb, box, (w - bw) // 2, int(h * 0.86) - bh // 2)

    return frame_rgb


# ---------------------------------------------------------------------------
# Main Story Renderer Engine
# ---------------------------------------------------------------------------
class StoryRenderer:
    def __init__(self, storyboard_path: Path, format_override: str | None = None, fps_override: int | None = None, draft: bool = False, uhd: bool = False):
        self.sb_path = storyboard_path.resolve()
        self.base_dir = self.sb_path.parent
        self.sb = json.loads(self.sb_path.read_text(encoding="utf-8"))

        channel = str(self.sb.get("channel", "clean_9x16"))
        preset = CHANNEL_PRESETS.get(channel, CHANNEL_PRESETS["clean_9x16"])
        fmt = format_override or self.sb.get("format") or preset["format"]
        if fmt == "16x9":
            base_w, base_h = (3840, 2160) if uhd else (1920, 1080)
        else:
            base_w, base_h = (2160, 3840) if uhd else (1080, 1920)
        if draft:
            base_w, base_h = base_w // 2, base_h // 2

        self.w = base_w
        self.h = base_h
        self.fps = int(fps_override or self.sb.get("fps", 24))
        self.scale_u = min(self.w, self.h) / 1080.0

        # Load voiceover metadata if specified
        self.vo_meta: dict = {}
        self.vo_wav: Path | None = None
        vo_ref = self.sb.get("voiceover")
        if vo_ref:
            vp = self._resolve(vo_ref)
            if vp.suffix.lower() == ".json" and vp.exists():
                self.vo_meta = json.loads(vp.read_text(encoding="utf-8"))
                if self.vo_meta.get("audio_wav"):
                    cand = Path(self.vo_meta["audio_wav"])
                    self.vo_wav = cand if cand.exists() else (vp.parent / cand.name)
            elif vp.exists():
                self.vo_wav = vp

        self.words: list[dict] = self.vo_meta.get("words", [])
        self.rms_env: list[float] = self.vo_meta.get("envelope", [])
        self.env_fps: float = float(self.vo_meta.get("envelope_fps", 24))

        # Dialogue spans (storyboard overrides or merges with voiceover.json)
        self.dialogue_spans: list[dict] = self.sb.get("dialogue_spans") or self.vo_meta.get("dialogue_spans", [])

        # Duration: max of voiceover duration and last beat end
        beats = self.sb.get("beats", [])
        beats_end = max((float(b.get("end", 0.0)) for b in beats), default=5.0)
        vo_dur = float(self.vo_meta.get("duration", 0.0))
        self.duration = max(beats_end, vo_dur)
        self.total_frames = max(1, int(math.ceil(self.duration * self.fps)))

        # Caption config
        cap_default = {"enabled": True, "style": preset["caption_style"], "y_frac": preset["caption_y"], "accent_color": "#FFD400"}
        self.cap_cfg = {**cap_default, **(self.sb.get("captions") or {})}
        self.highlight_set = {str(x).upper() for x in self.cap_cfg.get("highlight_words", [])}
        self.caption_groups = build_caption_groups(self.words, str(self.cap_cfg.get("style", "bigwiz_pop")))

        # Caches
        self._bg_cache: dict[str, Image.Image] = {}
        self._cutout_cache: dict[str, Image.Image] = {}
        self._tinted_cache: dict[tuple, Image.Image] = {}
        self._face_cache: dict[tuple, Image.Image] = {}
        self._occ_cache: dict[tuple, Image.Image] = {}
        self._vignette_cache: dict[tuple[int, int, float], np.ndarray] = {}

    def _resolve(self, p: str) -> Path:
        pp = Path(p)
        return pp if pp.is_absolute() else (self.base_dir / pp).resolve()

    def _get_rms(self, t: float) -> float:
        if not self.rms_env:
            return 0.0
        idx = int(round(t * self.env_fps))
        idx = max(0, min(len(self.rms_env) - 1, idx))
        return float(self.rms_env[idx])

    def _is_actor_speaking(self, actor_id: str, asset_key: str, t_global: float, is_animal: bool) -> tuple[bool, float]:
        if is_animal:
            return False, 0.0
        matched = False
        for sp in self.dialogue_spans:
            sp_char = str(sp.get("char", "")).lower()
            if sp_char in (actor_id.lower(), asset_key.lower()) or (sp_char and sp_char in actor_id.lower()):
                if float(sp["start"]) - 0.03 <= t_global <= float(sp["end"]) + 0.04:
                    matched = True
                    break
        if not matched:
            return False, 0.0
        rms = self._get_rms(t_global)
        if rms <= 0.06:
            return False, 0.0
        return True, min(1.0, rms * 1.25)

    def _load_bg(self, beat: dict) -> Image.Image:
        bg_path = beat.get("bg")
        if bg_path:
            rp = self._resolve(bg_path)
            ck = str(rp)
            if ck not in self._bg_cache:
                im = Image.open(rp).convert("RGB")
                # Pre-fit with 1.18x overscan so camera push/pan never exposes edges
                self._bg_cache[ck] = cover_resize(im, int(self.w * 1.18), int(self.h * 1.18))
            return self._bg_cache[ck]

        col = tuple(beat.get("bg_color", [26, 24, 30]))
        ck = f"solid:{col}"
        if ck not in self._bg_cache:
            self._bg_cache[ck] = Image.new("RGB", (int(self.w * 1.18), int(self.h * 1.18)), col)
        return self._bg_cache[ck]

    def _load_cutout(self, path_str: str) -> Image.Image:
        rp = self._resolve(path_str)
        ck = str(rp)
        if ck not in self._cutout_cache:
            self._cutout_cache[ck] = Image.open(rp).convert("RGBA")
        return self._cutout_cache[ck]

    def _get_actor_image(
        self,
        asset_key: str,
        tint: dict | None,
        mood: str,
        speaking: bool,
        mouth_open: float,
        viseme: int,
        blink: bool,
        look_dx: float,
        look_dy: float,
    ) -> Image.Image:
        chars = self.sb.get("characters", {})
        cdef = chars.get(asset_key, {})
        img_path = cdef.get("image") or asset_key
        base = self._load_cutout(img_path)

        # Cache tinted base
        tk = (img_path, json.dumps(tint or {}, sort_keys=True))
        if tk not in self._tinted_cache:
            self._tinted_cache[tk] = tint_rgba(base, tint)
        tinted = self._tinted_cache[tk]

        face_spec = cdef.get("face")
        if not face_spec:
            return tinted

        # Quantize mouth openness (6 steps) and gaze (5 steps) for huge cache hit rate!
        mq = int(round(mouth_open * 5)) if speaking else 0
        ldx_q = round(look_dx * 2) / 2.0
        ldy_q = round(look_dy * 2) / 2.0
        v_q = (viseme % 3) if speaking else 0
        eyebrows = bool(cdef.get("eyebrows", True))

        fk = (tk, mood, speaking, mq, v_q, blink, ldx_q, ldy_q, eyebrows)
        if fk not in self._face_cache:
            if len(self._face_cache) > 160:
                self._face_cache.clear()
            self._face_cache[fk] = composite_cartoon_face(
                tinted,
                face_spec,
                mood=mood,
                speaking=speaking,
                mouth_open=mq / 5.0,
                viseme=v_q,
                blink=blink,
                look_dx=ldx_q,
                look_dy=ldy_q,
                eyebrows=eyebrows,
            )
        return self._face_cache[fk]

    def _find_beat(self, t_global: float) -> tuple[int, dict]:
        beats = self.sb.get("beats", [])
        for idx, b in enumerate(beats):
            if float(b["start"]) <= t_global < float(b["end"]):
                return idx, b
        return len(beats) - 1, beats[-1]

    def render_frame(self, frame_idx: int) -> Image.Image:
        t_global = frame_idx / float(self.fps)
        beat_idx, beat = self._find_beat(t_global)
        b_start = float(beat["start"])
        b_end = float(beat["end"])
        b_dur = max(0.05, b_end - b_start)
        t_local = max(0.0, t_global - b_start)
        b_prog = min(1.0, t_local / b_dur)

        # --- CAMERA RIG (Parallax + Smooth Easing + Subtle Impact Micro-Shake) ---
        cam = beat.get("camera") or {}
        move = str(cam.get("move", "push_in"))
        s0 = float(cam.get("start_scale", 1.02 if move == "push_in" else (1.12 if move == "pull_out" else 1.06)))
        s1 = float(cam.get("end_scale", 1.11 if move == "push_in" else (1.02 if move == "pull_out" else 1.06)))
        ease_p = ease_in_out(b_prog) if move in ("pan_left", "pan_right") else b_prog
        cam_scale = s0 + (s1 - s0) * ease_p

        pan_x = float(cam.get("pan_x", -0.05 if move == "pan_right" else (0.05 if move == "pan_left" else 0.0)))
        pan_y = float(cam.get("pan_y", 0.0))
        cam_dx = (ease_p - 0.5) * pan_x * self.w
        cam_dy = (ease_p - 0.5) * pan_y * self.h
        cam_ang = float(cam.get("angle", 0.0))
        if move == "drift":
            cam_dx += math.sin(t_local * 1.4) * 14.0 * self.scale_u
            cam_dy += math.cos(t_local * 1.1) * 9.0 * self.scale_u
        elif move == "snap_zoom":
            cam_scale = s0 + (s1 - s0) * ease_out_cubic(min(1.0, t_local / 0.28))

        # Subtle tasteful micro-shake ONLY on explicit peak impact moments (clamped 3..10px)
        shake_dx, shake_dy = 0.0, 0.0
        for sh in cam.get("shake", []):
            st = float(sh.get("t", 0.0))
            sd = max(0.05, float(sh.get("dur", 0.24)))
            amp = min(10.0, max(2.0, float(sh.get("amp", 5.5)))) * self.scale_u
            if st <= t_local <= st + sd:
                decay = 1.0 - (t_local - st) / sd
                shake_dx += math.sin(t_local * 72.0) * amp * decay
                shake_dy += math.cos(t_local * 88.0) * amp * decay * 0.8

        # --- PLANE 0: BACKGROUND PLATE (stays RGB for 5x faster masked pasting!) ---
        bg_plate = self._load_bg(beat)
        frame = transform_plate(
            bg_plate,
            self.w,
            self.h,
            scale=cam_scale,
            dx=cam_dx + shake_dx,
            dy=cam_dy + shake_dy,
            angle_deg=cam_ang,
        )

        # --- PLANE 1A: MIDGROUND PROPS ---
        mid_dx = (cam_dx + shake_dx) * 1.15
        mid_dy = (cam_dy + shake_dy) * 1.15
        for prop in beat.get("props", []):
            pt = float(prop.get("t", 0.0))
            if t_local < pt:
                continue
            dt = t_local - pt
            pim = self._load_cutout(prop["image"])
            if prop.get("tint"):
                pim = tint_rgba(pim, prop.get("tint"))
            ent = str(prop.get("enter", "none"))
            ent_dur = max(0.1, float(prop.get("enter_dur", 0.28)))
            ep = min(1.0, dt / ent_dur)
            sx = float(prop.get("scale", 0.5)) * (self.h / max(1, pim.height)) * 0.55
            sy = sx
            ox, oy = 0.0, 0.0
            if ent == "pop_in":
                mult = max(0.05, ease_out_back(ep, 1.8))
                sx *= mult
                sy *= mult
            elif ent == "drop_in":
                oy = -(1.0 - ease_out_cubic(ep)) * self.h * 0.35
            px = prop.get("x", 0.5) * self.w + mid_dx + ox
            py = prop.get("y", 0.65) * self.h + mid_dy + oy
            paste_rgba_centered(
                frame, pim, px, py, scale_x=sx, scale_y=sy,
                angle_deg=float(prop.get("angle", 0.0)),
                flip_x=bool(prop.get("flip_x", False)),
                add_shadow=bool(prop.get("shadow", True)),
            )

        # --- PLANE 1B: CHARACTER ACTORS (with 2.5D Puppet Motion + Dialogue-Only Lip-Sync) ---
        chars_dict = self.sb.get("characters", {})
        for actor in beat.get("actors", []):
            a_start = float(actor.get("t", 0.0))
            if t_local < a_start:
                continue
            if "t_end" in actor and t_local > float(actor["t_end"]):
                continue
            dt = t_local - a_start
            actor_id = str(actor.get("id", actor.get("asset", "actor")))
            asset_key = str(actor.get("asset", actor_id))

            # Optional mid-beat pose swap!
            for sw in actor.get("asset_swaps", []):
                if t_local >= float(sw.get("t", 0.0)):
                    asset_key = str(sw["asset"])

            mood = str(actor.get("mood", "neutral"))
            for mc in actor.get("mood_changes", []):
                if t_local >= float(mc.get("t", 0.0)):
                    mood = str(mc["mood"])

            cdef = chars_dict.get(asset_key, {})
            is_animal = bool(actor.get("is_animal", cdef.get("is_animal", False)))
            speaking, mouth_open = self._is_actor_speaking(actor_id, asset_key, t_global, is_animal)
            viseme = int(t_global * 9.0)

            # Natural deterministic blink every ~3.4s for 0.12s
            seed_val = int(hashlib.md5(actor_id.encode("utf-8")).hexdigest()[:6], 16) % 100
            blink_period = 3.1 + (seed_val % 15) * 0.08
            blink_phase = (t_global + seed_val * 0.07) % blink_period
            blink = (blink_phase < 0.11) and (mood not in ("panic", "shocked", "furious"))

            actor_im = self._get_actor_image(
                asset_key=asset_key,
                tint=actor.get("tint"),
                mood=mood,
                speaking=speaking,
                mouth_open=mouth_open,
                viseme=viseme,
                blink=blink,
                look_dx=float(actor.get("look_dx", 0.0)),
                look_dy=float(actor.get("look_dy", 0.0)),
            )

            # Position interpolation (x -> x_end, y -> y_end)
            ax0 = float(actor.get("x", 0.5))
            ay0 = float(actor.get("y", 0.62))
            ax1 = float(actor.get("x_end", ax0))
            ay1 = float(actor.get("y_end", ay0))
            cx = (ax0 + (ax1 - ax0) * ease_in_out(b_prog)) * self.w + mid_dx
            cy = (ay0 + (ay1 - ay0) * ease_in_out(b_prog)) * self.h + mid_dy

            # Normalize scale so scale=1.0 is ~68% of canvas height (consistent across 9:16 & 16:9!)
            target_h_px = self.h * (0.66 if self.h > self.w else 0.78) * float(actor.get("scale", 1.0))
            base_s = target_h_px / max(1.0, float(actor_im.height))
            sx, sy = base_s, base_s
            ang = float(actor.get("angle", 0.0))

            # Entrance puppet choreography
            ent = str(actor.get("enter", "none"))
            ent_dur = max(0.12, float(actor.get("enter_dur", 0.34)))
            ep = min(1.0, dt / ent_dur)
            if ep < 1.0 and ent != "none":
                if ent == "hop_in":
                    hop = math.sin(ep * math.pi)
                    cy -= hop * 72.0 * self.scale_u
                    cy += (1.0 - ease_out_cubic(ep)) * 120.0 * self.scale_u
                    sx *= 1.0 - 0.08 * hop
                    sy *= 1.0 + 0.09 * hop
                elif ent == "pop_in":
                    m = max(0.08, ease_out_back(ep, 1.9))
                    sx *= m
                    sy *= m
                elif ent == "slide_left":
                    cx -= (1.0 - ease_out_cubic(ep)) * self.w * 0.45
                elif ent == "slide_right":
                    cx += (1.0 - ease_out_cubic(ep)) * self.w * 0.45
                elif ent == "rise_up":
                    cy += (1.0 - ease_out_cubic(ep)) * self.h * 0.38

            # Organic idle breathing + dialogue talk-bounce
            if actor.get("idle", True):
                breath = math.sin(t_global * 2.8 + seed_val) * 0.012
                sy *= (1.0 + breath)
                sx *= (1.0 - breath * 0.5)
                ang += math.sin(t_global * 1.7 + seed_val) * 0.7
            if speaking:
                tb = mouth_open * 0.032
                sy *= (1.0 + tb)
                sx *= (1.0 - tb * 0.45)
                cy -= mouth_open * 10.0 * self.scale_u
            if mood in ("panic", "furious"):
                cx += math.sin(t_global * 42.0) * 3.5 * self.scale_u

            paste_rgba_centered(
                frame,
                actor_im,
                cx,
                cy,
                scale_x=sx,
                scale_y=sy,
                angle_deg=ang,
                flip_x=bool(actor.get("flip_x", False)),
                add_shadow=bool(actor.get("shadow", True)),
            )

            # Actor-anchored comic FX (sweat_drop, shock_lines, anger_vein, exclamation, etc.)
            actor_h_drawn = actor_im.height * sy
            actor_w_drawn = actor_im.width * sx
            for cfx in actor.get("comic_fx", []):
                ft = float(cfx.get("t", 0.0))
                fdur = float(cfx.get("dur", b_dur))
                if ft <= t_local <= ft + fdur:
                    fx_x = cx + float(cfx.get("ox", 0.22)) * actor_w_drawn
                    fx_y = cy + float(cfx.get("oy", -0.34)) * actor_h_drawn
                    draw_comic_fx(frame, str(cfx["type"]), fx_x, fx_y, scale=float(cfx.get("scale", 1.0)) * self.scale_u, t_local=t_local - ft)

            # Optional comic speech bubble attached to actor
            sb_cfg = actor.get("speech_bubble")
            if sb_cfg:
                sbt = float(sb_cfg.get("t", 0.0))
                sbd = float(sb_cfg.get("dur", b_dur))
                if sbt <= t_local <= sbt + sbd:
                    bx = cx + float(sb_cfg.get("ox", 0.0)) * actor_w_drawn
                    by = cy + float(sb_cfg.get("oy", -0.44)) * actor_h_drawn
                    draw_speech_bubble(
                        frame,
                        str(sb_cfg["text"]),
                        bx,
                        by,
                        tail_dir=str(sb_cfg.get("tail", "down-left")),
                        font=get_font("bold", int(32 * self.scale_u)),
                        max_width=int(460 * self.scale_u),
                    )

        # --- PLANE 1C: ANIMATED INSERTS (Maps, Newspapers, Stats, Lower Thirds) ---
        for ins in beat.get("inserts", []):
            itype = str(ins.get("type", ""))
            if itype == "tactical_map":
                draw_tactical_map_insert(frame, ins, t_local, self.w, self.h)
            elif itype == "newspaper":
                draw_newspaper_insert(frame, ins, t_local, self.w, self.h)
            elif itype == "stat_card":
                draw_stat_card_insert(frame, ins, t_local, self.w, self.h)
            elif itype == "lower_third":
                draw_lower_third_insert(frame, ins, t_local, self.w, self.h)

        # --- PLANE 2: FOREGROUND BLURRED OCCLUSION (3rd Depth Plane) ---
        for occ in beat.get("occlusion", []):
            o_path = occ["image"]
            blur_r = int(occ.get("blur", 14))
            dark = float(occ.get("dark", 0.45))
            ok = (o_path, blur_r, dark)
            if ok not in self._occ_cache:
                oim = self._load_cutout(o_path)
                oim = tint_rgba(oim, {"dark": dark})
                oim = oim.filter(ImageFilter.GaussianBlur(radius=max(1, int(blur_r * self.scale_u))))
                self._occ_cache[ok] = oim
            oim = self._occ_cache[ok]
            px_mult = float(occ.get("parallax", 1.58))
            ox = float(occ.get("x", 0.1)) * self.w + (cam_dx + shake_dx) * px_mult
            oy = float(occ.get("y", 0.88)) * self.h + (cam_dy + shake_dy) * px_mult
            osc = float(occ.get("scale", 0.8)) * (self.h / max(1, oim.height)) * 0.55
            paste_rgba_centered(frame, oim, ox, oy, scale_x=osc, flip_x=bool(occ.get("flip_x", False)), add_shadow=False)

        rgb = frame

        # --- TRANSITIONS (Radial Zoom Blur / Whip Pan / Flash / Fade) ---
        tr = beat.get("transition_in") or {}
        tr_type = str(tr.get("type", "cut"))
        tr_dur = float(tr.get("duration", 0.18 if tr_type != "cut" else 0.0))
        if tr_dur > 0 and t_local < tr_dur and beat_idx >= 0:
            p_tr = 1.0 - (t_local / tr_dur)  # 1 -> 0
            if tr_type == "radial_zoom_blur":
                rgb = radial_zoom_blur(rgb, strength=0.18 * p_tr, steps=6)
            elif tr_type in ("whip_left", "whip_right"):
                rgb = whip_blur(rgb, direction="left" if tr_type == "whip_left" else "right", strength=int(36 * p_tr * self.scale_u))
            elif tr_type == "flash_white":
                white = Image.new("RGB", rgb.size, (255, 255, 255))
                rgb = Image.blend(rgb, white, alpha=min(0.85, p_tr * 0.85))
            elif tr_type == "fade_black":
                black = Image.new("RGB", rgb.size, (0, 0, 0))
                rgb = Image.blend(rgb, black, alpha=min(1.0, p_tr))

        # --- CINEMATIC GRADE + VIGNETTE + SUBTLE GRAIN (BEFORE CAPTIONS!) ---
        rgb = apply_cinematic_grade(rgb, beat.get("grade"), self._vignette_cache, frame_idx)

        # --- OPTIONAL BRANDING BADGE / CTA ---
        rgb = draw_optional_branding(rgb, self.sb.get("branding") or {}, t_global, self.duration)

        # --- VIRAL CAPTIONS LAST (ALWAYS RAZOR SHARP!) ---
        rgb = draw_captions(rgb, t_global, self.caption_groups, self.cap_cfg, self.highlight_set)
        return rgb

    def render_stills(self, timestamps: list[float], out_dir: Path) -> list[str]:
        out_dir.mkdir(parents=True, exist_ok=True)
        paths = []
        for ts in timestamps:
            fidx = max(0, min(self.total_frames - 1, int(round(ts * self.fps))))
            im = self.render_frame(fidx)
            fp = out_dir / f"still_{ts:06.2f}s.png"
            im.save(fp, format="PNG")
            paths.append(str(fp))
        return paths

    def render_contact_sheet(self, out_path: Path, cols: int = 3, rows: int = 3) -> str:
        count = cols * rows
        ts_list = [self.duration * ((i + 0.5) / count) for i in range(count)]
        tw = 420 if self.w > self.h else 320
        th = int(round(tw * (self.h / float(self.w))))
        sheet = Image.new("RGB", (tw * cols, th * rows), (12, 14, 20))
        font = get_font("bold", 20)
        for i, ts in enumerate(ts_list):
            fidx = max(0, min(self.total_frames - 1, int(round(ts * self.fps))))
            tile = self.render_frame(fidx).resize((tw, th), Image.Resampling.LANCZOS)
            td = ImageDraw.Draw(tile)
            td.rectangle([8, 8, 92, 36], fill=(0, 0, 0))
            td.text((14, 12), f"{ts:05.2f}s", font=font, fill=(255, 212, 0))
            sheet.paste(tile, ((i % cols) * tw, (i // cols) * th))
        out_path.parent.mkdir(parents=True, exist_ok=True)
        sheet.save(out_path, format="JPEG", quality=92)
        return str(out_path)

    def render_mp4(self, out_mp4: Path, beat_only: int | None = None, crf: int = 19, preset: str = "medium", workers: int = 4) -> dict:
        out_mp4.parent.mkdir(parents=True, exist_ok=True)
        if beat_only is not None:
            beats = self.sb.get("beats", [])
            b = beats[max(0, min(len(beats) - 1, beat_only))]
            f_start = int(round(float(b["start"]) * self.fps))
            f_end = int(round(float(b["end"]) * self.fps))
        else:
            f_start, f_end = 0, self.total_frames

        seg_dur = max(0.2, (f_end - f_start) / float(self.fps))

        with tempfile.TemporaryDirectory(prefix="bigwiz_story_") as td:
            td_p = Path(td)
            master_wav: Path | None = None

            # Build master audio mix (VO + ducked music + selective diegetic SFX)
            audio_cfg = self.sb.get("audio") or {}
            sfx_cues = list(self.sb.get("sfx") or [])
            # Collect any beat-local SFX cues too
            for b in self.sb.get("beats", []):
                b0 = float(b.get("start", 0.0))
                for sc in b.get("sfx", []):
                    sfx_cues.append({**sc, "t": b0 + float(sc.get("t", 0.0))})

            sfx_wav: Path | None = None
            if sfx_cues:
                sfx_arr = build_sfx_track(sfx_cues, self.duration)
                sfx_wav = td_p / "sfx.wav"
                write_wav(sfx_wav, sfx_arr)

            music_path: Path | None = None
            if audio_cfg.get("music_file"):
                cand = self._resolve(str(audio_cfg["music_file"]))
                if cand.exists():
                    music_path = cand
            elif audio_cfg.get("music") and str(audio_cfg["music"]).lower() not in ("none", "off", "false"):
                mus_arr = synth_music_bed(self.duration, mood=str(audio_cfg["music"]))
                music_path = td_p / "music.wav"
                write_wav(music_path, mus_arr)

            if self.vo_wav and self.vo_wav.exists():
                master_wav = td_p / "master.wav"
                mix_master_audio(
                    vo_wav=self.vo_wav,
                    out_wav=master_wav,
                    duration=self.duration,
                    sfx_wav=sfx_wav,
                    music_path=music_path,
                    music_gain_db=float(audio_cfg.get("music_gain_db", -17.0)),
                    sfx_gain_db=float(audio_cfg.get("sfx_gain_db", -2.0)),
                    duck_music=bool(audio_cfg.get("duck_music", True)),
                )
            elif music_path or sfx_wav:
                # Silent-VO fallback (music/SFX only)
                silent_vo = td_p / "silent.wav"
                write_wav(silent_vo, np.zeros(int(44100 * self.duration), dtype=np.float64))
                master_wav = td_p / "master.wav"
                mix_master_audio(
                    vo_wav=silent_vo,
                    out_wav=master_wav,
                    duration=self.duration,
                    sfx_wav=sfx_wav,
                    music_path=music_path,
                    music_gain_db=float(audio_cfg.get("music_gain_db", -14.0)),
                    sfx_gain_db=float(audio_cfg.get("sfx_gain_db", -2.0)),
                    duck_music=False,
                )

            cmd = [
                "ffmpeg", "-y", "-hide_banner", "-loglevel", "error",
                "-f", "rawvideo", "-vcodec", "rawvideo",
                "-pix_fmt", "rgb24", "-s", f"{self.w}x{self.h}", "-r", str(self.fps),
                "-i", "-",
            ]
            if master_wav and master_wav.exists():
                if beat_only is not None:
                    cmd += ["-ss", f"{f_start / self.fps:.3f}", "-t", f"{seg_dur:.3f}"]
                cmd += ["-i", str(master_wav), "-map", "0:v:0", "-map", "1:a:0", "-c:a", "aac", "-b:a", "192k", "-shortest"]
            else:
                cmd += ["-an"]

            cmd += [
                "-c:v", "libx264", "-preset", preset, "-crf", str(crf),
                "-pix_fmt", "yuv420p", "-movflags", "+faststart",
                str(out_mp4),
            ]

            proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
            assert proc.stdin is not None
            try:
                if workers > 1 and (f_end - f_start) > 12:
                    # Pre-warm caches on first frame of each beat sequentially to avoid thread races
                    for b in self.sb.get("beats", []):
                        bf = max(f_start, min(f_end - 1, int(round(float(b["start"]) * self.fps))))
                        self.render_frame(bf)
                    batch_size = workers * 4
                    with ThreadPoolExecutor(max_workers=workers) as ex:
                        for b0 in range(f_start, f_end, batch_size):
                            b1 = min(f_end, b0 + batch_size)
                            frames_bytes = list(ex.map(lambda fi: self.render_frame(fi).tobytes(), range(b0, b1)))
                            for fb in frames_bytes:
                                proc.stdin.write(fb)
                else:
                    for fidx in range(f_start, f_end):
                        proc.stdin.write(self.render_frame(fidx).tobytes())
            finally:
                proc.stdin.close()
                rc = proc.wait()
            if rc != 0:
                raise RuntimeError(f"ffmpeg exited with code {rc}")

        return {
            "output": str(out_mp4),
            "resolution": f"{self.w}x{self.h}",
            "fps": self.fps,
            "frames": f_end - f_start,
            "duration_sec": round(seg_dur, 3),
            "beat_count": len(self.sb.get("beats", [])),
        }


def main() -> int:
    p = argparse.ArgumentParser(description="Render a BigWiz Cartoon Stories JSON storyboard.")
    p.add_argument("storyboard", help="Path to storyboard.json")
    p.add_argument("-o", "--output", help="Output MP4 path")
    p.add_argument("--format", choices=["9x16", "16x9"], help="Override canvas aspect ratio")
    p.add_argument("--fps", type=int, help="Override FPS (default from storyboard or 24)")
    p.add_argument("--draft", action="store_true", help="Half-resolution fast draft render")
    p.add_argument("--4k", dest="uhd", action="store_true", help="Render in 4K UHD")
    p.add_argument("--crf", type=int, default=19, help="H.264 quality CRF (default: 19)")
    p.add_argument("--preset", default="veryfast", help="x264 preset (veryfast/medium/slow)")
    p.add_argument("--workers", type=int, default=4, help="Parallel frame rendering threads (default: 4)")
    p.add_argument("--beat", type=int, help="Render only a single beat index (0-based)")
    p.add_argument("--stills", help="Comma-separated timestamps in seconds to export PNG stills (e.g. 0.8,3.2,6.5)")
    p.add_argument("--stills-dir", help="Directory for --stills PNG outputs")
    p.add_argument("--contact-sheet", action="store_true", help="Generate a 3x3 QA contact sheet JPG next to output")
    p.add_argument("--thumbnail-at", type=float, help="Export a clean full-res thumbnail PNG at this timestamp")
    args = p.parse_args()

    sb_path = Path(args.storyboard)
    renderer = StoryRenderer(sb_path, format_override=args.format, fps_override=args.fps, draft=args.draft, uhd=args.uhd)
    result: dict = {"storyboard": str(sb_path), "resolution": f"{renderer.w}x{renderer.h}", "fps": renderer.fps, "duration": round(renderer.duration, 3)}

    if args.stills:
        ts_list = [float(x.strip()) for x in args.stills.split(",") if x.strip()]
        sdir = Path(args.stills_dir) if args.stills_dir else (sb_path.parent / "qc_stills")
        result["stills"] = renderer.render_stills(ts_list, sdir)

    if args.thumbnail_at is not None:
        t_idx = max(0, min(renderer.total_frames - 1, int(round(args.thumbnail_at * renderer.fps))))
        t_im = renderer.render_frame(t_idx)
        t_out = (Path(args.output).with_name(Path(args.output).stem + "_thumb.png") if args.output else sb_path.parent / "thumbnail.png")
        t_im.save(t_out, format="PNG")
        result["thumbnail"] = str(t_out)

    if args.output:
        out_p = Path(args.output)
        mp4_info = renderer.render_mp4(out_p, beat_only=args.beat, crf=args.crf, preset=args.preset, workers=args.workers)
        result.update(mp4_info)
        if args.contact_sheet:
            cs_path = out_p.with_name(out_p.stem + "_sheet.jpg")
            result["contact_sheet"] = renderer.render_contact_sheet(cs_path)
    elif args.contact_sheet:
        cs_path = sb_path.parent / "contact_sheet.jpg"
        result["contact_sheet"] = renderer.render_contact_sheet(cs_path)

    print(json.dumps(result, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
