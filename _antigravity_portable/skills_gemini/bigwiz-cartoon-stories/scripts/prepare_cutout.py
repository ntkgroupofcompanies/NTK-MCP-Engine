#!/usr/bin/env python3
"""
BIGWIZ CARTOON STORIES — Hybrid Cutout Keying & Background Remover
Turns green-screen (#00FF00), magenta-screen (#FF00FF — for green costumes/foliage),
or clean solid/studio background character & prop images into crisp transparent PNGs.

Uses pure Pillow + NumPy + SciPy (zero OpenCV required). Supports optional `rembg`.
Features border-seeded chroma propagation + interior hole protection so white shirts,
wigs, armor glints, and fur NEVER tear.
"""
from __future__ import annotations

import argparse
import collections
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage


def sample_border(rgb: np.ndarray, margin: int = 10) -> np.ndarray:
    h, w, _ = rgb.shape
    m = max(2, min(margin, h // 10, w // 10))
    return np.concatenate(
        [
            rgb[:m, :, :].reshape(-1, 3),
            rgb[-m:, :, :].reshape(-1, 3),
            rgb[:, :m, :].reshape(-1, 3),
            rgb[:, -m:, :].reshape(-1, 3),
        ],
        axis=0,
    )


def detect_screen_mode(border_rgb: np.ndarray) -> str:
    med = np.median(border_rgb, axis=0)
    r, g, b = float(med[0]), float(med[1]), float(med[2])
    if g > 115 and (g - r) > 40 and (g - b) > 40:
        return "green"
    if r > 125 and b > 125 and (r - g) > 45 and (b - g) > 45:
        return "magenta"
    return "flood"


def rgb_to_hsv_np(rgb: np.ndarray) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Fast vectorized RGB (0..255 float) -> HSV (H: 0..360, S: 0..1, V: 0..1)."""
    rf = rgb[:, :, 0] / 255.0
    gf = rgb[:, :, 1] / 255.0
    bf = rgb[:, :, 2] / 255.0
    cmax = np.maximum(np.maximum(rf, gf), bf)
    cmin = np.minimum(np.minimum(rf, gf), bf)
    delta = cmax - cmin

    h = np.zeros_like(cmax)
    nz = delta > 1e-6
    rmask = nz & (cmax == rf)
    gmask = nz & (cmax == gf)
    bmask = nz & (cmax == bf)
    h[rmask] = (60.0 * (((gf[rmask] - bf[rmask]) / delta[rmask]) % 6.0))
    h[gmask] = (60.0 * (((bf[gmask] - rf[gmask]) / delta[gmask]) + 2.0))
    h[bmask] = (60.0 * (((rf[bmask] - gf[bmask]) / delta[bmask]) + 4.0))

    s = np.where(cmax > 1e-6, delta / np.maximum(cmax, 1e-6), 0.0)
    return h, s, cmax


def key_chroma(
    rgb: np.ndarray,
    screen: str = "green",
    strict: bool = False,
    allow_interior_holes: bool = True,
    despill_strength: float = 0.92,
) -> tuple[np.ndarray, np.ndarray]:
    """Border-seeded chroma key with optional clean interior-gap keying (e.g. between arms)."""
    h_img, w_img, _ = rgb.shape
    r, g, b = rgb[:, :, 0], rgb[:, :, 1], rgb[:, :, 2]
    hue, sat, val = rgb_to_hsv_np(rgb)

    if screen == "green":
        dom = g - np.maximum(r, b)
        if strict:
            raw_key = (hue >= 85) & (hue <= 155) & (sat >= 0.42) & (val >= 0.35) & (dom > 45.0)
        else:
            raw_key = (hue >= 74) & (hue <= 165) & (sat >= 0.26) & (val >= 0.22) & (dom > 24.0)
        pure_interior = (hue >= 92) & (hue <= 148) & (sat >= 0.55) & (val >= 0.42) & (dom > 62.0)
    else:  # magenta (#FF00FF)
        dom = np.minimum(r, b) - g
        if strict:
            raw_key = (hue >= 278) & (hue <= 325) & (sat >= 0.42) & (val >= 0.35) & (dom > 45.0)
        else:
            raw_key = (hue >= 268) & (hue <= 335) & (sat >= 0.26) & (val >= 0.22) & (dom > 24.0)
        pure_interior = (hue >= 285) & (hue <= 318) & (sat >= 0.55) & (val >= 0.42) & (dom > 62.0)

    # Border-seeded propagation so enclosed interior clothing/highlights stay intact
    seed = np.zeros((h_img, w_img), dtype=bool)
    seed[0, :] = raw_key[0, :]
    seed[-1, :] = raw_key[-1, :]
    seed[:, 0] = raw_key[:, 0]
    seed[:, -1] = raw_key[:, -1]
    bg_mask = ndimage.binary_propagation(seed, mask=raw_key)

    if allow_interior_holes:
        # Punch only unmistakably pure chroma pockets (like gaps between bent arms & torso)
        interior_pockets = pure_interior & (~bg_mask)
        if np.any(interior_pockets):
            bg_mask = bg_mask | ndimage.binary_propagation(interior_pockets, mask=raw_key)
        fg_bool = ~bg_mask
    else:
        fg_bool = ndimage.binary_fill_holes(~bg_mask)

    # Clean tiny background speckles
    labeled, n_comp = ndimage.label(fg_bool)
    if n_comp > 1:
        sizes = ndimage.sum(fg_bool, labeled, range(1, n_comp + 1))
        min_area = max(24, int(h_img * w_img * 0.0002))
        keep = np.zeros(n_comp + 1, dtype=bool)
        for idx, sz in enumerate(sizes, start=1):
            if sz >= min_area:
                keep[idx] = True
        fg_bool = keep[labeled]

    # Soft anti-aliased edge mask (1px erode + smooth feather)
    eroded = ndimage.binary_erosion(fg_bool, iterations=1)
    alpha = eroded.astype(np.float32) * 255.0
    alpha = ndimage.gaussian_filter(alpha, sigma=0.85)
    inner_solid = ndimage.binary_erosion(fg_bool, iterations=2)
    alpha = np.where(inner_solid, 255.0, alpha)
    alpha = np.where(~fg_bool, 0.0, alpha)

    # Edge color despill (remove green or magenta fringe cleanly)
    out_rgb = rgb.copy()
    near_edge = ndimage.binary_dilation(~fg_bool, iterations=5) & fg_bool
    if screen == "green":
        spill = np.clip(g - np.maximum(r, b), 0.0, 255.0)
        # Stronger despill on border halo, gentle despill everywhere else
        factor = np.where(near_edge, despill_strength, despill_strength * 0.45)
        out_rgb[:, :, 1] = np.clip(g - factor * spill, 0.0, 255.0)
    else:
        spill = np.clip(np.minimum(r, b) - g, 0.0, 255.0)
        factor = np.where(near_edge, despill_strength, despill_strength * 0.45)
        out_rgb[:, :, 0] = np.clip(r - factor * spill * 0.8, 0.0, 255.0)
        out_rgb[:, :, 2] = np.clip(b - factor * spill * 0.8, 0.0, 255.0)

    return out_rgb, alpha


def key_flood(
    rgb: np.ndarray,
    tolerance: float = 34.0,
    step_tol: float = 16.0,
    seed_bottom: bool = True,
    extra_seeds: list[tuple[float, float]] | None = None,
) -> tuple[np.ndarray, np.ndarray]:
    h, w, _ = rgb.shape
    border = sample_border(rgb)
    med_bg = np.median(border, axis=0)
    p90_spread = float(np.percentile(np.linalg.norm(border - med_bg, axis=1), 90))
    eff_tol = tolerance if step_tol <= 0 else max(tolerance, min(90.0, p90_spread * 2.1 + 20.0))

    bg_mask = np.zeros((h, w), dtype=bool)
    visited = np.zeros((h, w), dtype=bool)
    dist_med = np.linalg.norm(rgb - med_bg, axis=2)
    q: collections.deque[tuple[int, int]] = collections.deque()

    def try_seed(y: int, x: int, force: bool = False) -> None:
        if 0 <= y < h and 0 <= x < w and not visited[y, x]:
            if force or dist_med[y, x] <= eff_tol * 1.15:
                visited[y, x] = True
                bg_mask[y, x] = True
                q.append((y, x))

    for x in range(w):
        try_seed(0, x)
        if seed_bottom:
            try_seed(h - 1, x)
    for y in range(h):
        try_seed(y, 0)
        try_seed(y, w - 1)
    if extra_seeds:
        for fx, fy in extra_seeds:
            try_seed(int(round(fy * (h - 1))), int(round(fx * (w - 1))), force=True)

    max_grad = max(eff_tol * 1.4, 90.0) if step_tol > 0 else eff_tol
    dirs = ((-1, 0), (1, 0), (0, -1), (0, 1))
    while q:
        cy, cx = q.popleft()
        cc = rgb[cy, cx]
        for dy, dx in dirs:
            ny, nx = cy + dy, cx + dx
            if 0 <= ny < h and 0 <= nx < w and not visited[ny, nx]:
                dm = dist_med[ny, nx]
                if dm <= eff_tol or (step_tol > 0 and dm <= max_grad and float(np.linalg.norm(rgb[ny, nx] - cc)) <= step_tol):
                    visited[ny, nx] = True
                    bg_mask[ny, nx] = True
                    q.append((ny, nx))

    fg_bool = ~bg_mask
    labeled, n_comp = ndimage.label(fg_bool)
    if n_comp > 1:
        sizes = ndimage.sum(fg_bool, labeled, range(1, n_comp + 1))
        min_area = max(24, int(h * w * 0.0002))
        keep = np.zeros(n_comp + 1, dtype=bool)
        for idx, sz in enumerate(sizes, start=1):
            if sz >= min_area:
                keep[idx] = True
        fg_bool = keep[labeled]

    alpha = fg_bool.astype(np.float32) * 255.0
    edge_band = ndimage.binary_dilation(~fg_bool, iterations=1) & fg_bool
    if np.any(edge_band):
        soft = np.clip((dist_med - eff_tol * 0.35) / max(1.0, eff_tol * 0.9), 0.15, 1.0)
        alpha = np.where(edge_band, alpha * soft, alpha)
        alpha = ndimage.gaussian_filter(alpha, sigma=0.55)
        solid = ndimage.binary_erosion(fg_bool, iterations=2)
        alpha = np.where(solid, 255.0, alpha)
        alpha = np.where(~fg_bool, 0.0, alpha)
    return rgb.copy(), alpha


def crop_rgba(img: Image.Image, pad: int = 16, max_height: int = 1600) -> tuple[Image.Image, list[int]]:
    alpha = np.array(img.split()[-1])
    ys, xs = np.where(alpha > 20)
    if len(xs) == 0 or len(ys) == 0:
        return img, [0, 0, img.width, img.height]
    x0 = max(0, int(xs.min()) - pad)
    y0 = max(0, int(ys.min()) - pad)
    x1 = min(img.width, int(xs.max()) + 1 + pad)
    y1 = min(img.height, int(ys.max()) + 1 + pad)
    cropped = img.crop((x0, y0, x1, y1))
    if max_height > 0 and cropped.height > max_height:
        scale = max_height / float(cropped.height)
        cropped = cropped.resize((max(2, int(round(cropped.width * scale))), max_height), Image.Resampling.LANCZOS)
    return cropped, [x0, y0, x1, y1]


def main() -> int:
    p = argparse.ArgumentParser(description="Hybrid cutout keying for BigWiz Cartoon Stories.")
    p.add_argument("input", help="Source image (PNG/JPG/WEBP)")
    p.add_argument("-o", "--output", required=True, help="Output transparent PNG path")
    p.add_argument("--mode", choices=["auto", "green", "magenta", "flood", "rembg", "keep"], default="auto")
    p.add_argument("--strict", action="store_true", help="Tighter chroma range for studio #00FF00/#FF00FF plates")
    p.add_argument("--fill-all-holes", action="store_true", help="Fill all interior holes (no gaps punched between arms)")
    p.add_argument("--tolerance", type=float, default=34.0, help="Flood-fill tolerance")
    p.add_argument("--step-tol", type=float, default=16.0, help="Flood-fill gradient step tolerance")
    p.add_argument("--no-bottom-seed", action="store_true", help="Do not seed flood-fill from bottom edge")
    p.add_argument("--seed", action="append", default=[], help="Extra normalized seed x,y (e.g. 0.45,0.5)")
    p.add_argument("--pad", type=int, default=16, help="Transparent padding around cropped cutout")
    p.add_argument("--max-height", type=int, default=1600, help="Max output pixel height (0 = no resize)")
    p.add_argument("--no-crop", action="store_true", help="Keep original canvas dimensions")
    args = p.parse_args()

    inp = Path(args.input)
    out = Path(args.output)
    out.parent.mkdir(parents=True, exist_ok=True)

    img = Image.open(inp).convert("RGBA")
    arr = np.array(img, dtype=np.float32)
    rgb = arr[:, :, :3]

    mode_used = args.mode
    if args.mode == "keep":
        result = img
    elif args.mode == "rembg":
        try:
            from rembg import remove  # type: ignore
            result = remove(img).convert("RGBA")
        except Exception:
            print("[warn] rembg not installed; falling back to auto keying.", file=sys.stderr)
            mode_used = detect_screen_mode(sample_border(rgb))
            if mode_used in ("green", "magenta"):
                out_rgb, alpha = key_chroma(rgb, screen=mode_used, strict=args.strict, allow_interior_holes=not args.fill_all_holes)
            else:
                out_rgb, alpha = key_flood(rgb, args.tolerance, args.step_tol, not args.no_bottom_seed)
            rgba_out = np.dstack([np.clip(out_rgb, 0, 255), np.clip(alpha, 0, 255)]).astype(np.uint8)
            result = Image.fromarray(rgba_out, mode="RGBA")
    else:
        if mode_used == "auto":
            # Respect existing transparency if image is already cleanly keyed
            alpha_orig = arr[:, :, 3]
            if float(np.mean(alpha_orig < 20)) > 0.12:
                mode_used = "already-transparent"
                result = img
            else:
                mode_used = detect_screen_mode(sample_border(rgb))

        if mode_used in ("green", "magenta"):
            out_rgb, alpha = key_chroma(
                rgb,
                screen=mode_used,
                strict=args.strict,
                allow_interior_holes=not args.fill_all_holes,
            )
            rgba_out = np.dstack([np.clip(out_rgb, 0, 255), np.clip(alpha, 0, 255)]).astype(np.uint8)
            result = Image.fromarray(rgba_out, mode="RGBA")
        elif mode_used == "flood":
            extra = [tuple(float(v) for v in s.split(",")) for s in args.seed]
            out_rgb, alpha = key_flood(rgb, args.tolerance, args.step_tol, not args.no_bottom_seed, extra)
            rgba_out = np.dstack([np.clip(out_rgb, 0, 255), np.clip(alpha, 0, 255)]).astype(np.uint8)
            result = Image.fromarray(rgba_out, mode="RGBA")

    bbox = [0, 0, result.width, result.height]
    if not args.no_crop:
        result, bbox = crop_rgba(result, pad=args.pad, max_height=args.max_height)

    result.save(out, format="PNG")
    print(json.dumps({
        "input": str(inp),
        "output": str(out),
        "mode_used": mode_used,
        "width": result.width,
        "height": result.height,
        "crop_bbox": bbox,
    }, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
