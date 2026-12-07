#!/usr/bin/env python3
"""
STICKMAN EXPLAINER — Free Local Character Background Remover & Preparer
Converts any character image (built-in or user-uploaded) into a clean,
transparent-background, foot-anchored PNG ready for the motion engine.

Uses 100% free local Python libraries (Pillow + numpy + scipy).
If `rembg` is installed and `--rembg` is passed, uses neural matting for complex photos.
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


def sample_border_colors(rgb: np.ndarray, margin: int = 8) -> np.ndarray:
    h, w, _ = rgb.shape
    m = max(1, min(margin, h // 10, w // 10))
    strips = [
        rgb[:m, :, :].reshape(-1, 3),
        rgb[-m:, :, :].reshape(-1, 3),
        rgb[:, :m, :].reshape(-1, 3),
        rgb[:, -m:, :].reshape(-1, 3),
    ]
    return np.concatenate(strips, axis=0)


def is_green_screen(border_rgb: np.ndarray) -> bool:
    med = np.median(border_rgb, axis=0)
    r, g, b = float(med[0]), float(med[1]), float(med[2])
    return g > 110 and (g - r) > 35 and (g - b) > 35


def remove_background_flood(
    img: Image.Image,
    tolerance: float = 34.0,
    step_tol: float = 16.0,
    green_key: bool | None = None,
    extra_seeds: list[tuple[float, float]] | None = None,
    feather: float = 1.0,
    despill_green: bool = False,
    seed_bottom: bool = True,
) -> Image.Image:
    rgba = img.convert("RGBA")
    arr = np.array(rgba, dtype=np.float32)
    rgb = arr[:, :, :3]
    h, w, _ = rgb.shape

    border = sample_border_colors(rgb)
    med_bg = np.median(border, axis=0)
    p90_spread = float(np.percentile(np.linalg.norm(border - med_bg, axis=1), 90))
    auto_green = is_green_screen(border) if green_key is None else green_key

    # Adaptive global tolerance from border variance (disabled when step_tol <= 0 for strict pure-bg keying)
    eff_tol = tolerance if step_tol <= 0 else max(tolerance, min(95.0, p90_spread * 2.2 + 22.0))

    bg_mask = np.zeros((h, w), dtype=bool)
    visited = np.zeros((h, w), dtype=bool)

    if auto_green:
        # Chroma-green removal handles both exterior and interior loops (e.g. under arms)
        r, g, b = rgb[:, :, 0], rgb[:, :, 1], rgb[:, :, 2]
        green_dom = g - np.maximum(r, b)
        dist = np.linalg.norm(rgb - med_bg, axis=2)
        bg_mask = (green_dom > 24.0) | ((dist < eff_tol) & (green_dom > 10.0))
        # Expand slightly into thin anti-aliased green fringe
        fringe = ndimage.binary_dilation(bg_mask, iterations=2) & (~bg_mask)
        fringe_green = fringe & ((g - np.maximum(r, b)) > 6.0)
        bg_mask = bg_mask | fringe_green
        despill_green = True
    else:
        # Gradient-aware BFS flood-fill from image borders (+ optional interior seed points)
        q: collections.deque[tuple[int, int]] = collections.deque()

        def try_seed(y: int, x: int, force: bool = False) -> None:
            if 0 <= y < h and 0 <= x < w and not visited[y, x]:
                if force or np.linalg.norm(rgb[y, x] - med_bg) <= eff_tol * 1.15:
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
                sx = int(round(fx * (w - 1)))
                sy = int(round(fy * (h - 1)))
                try_seed(sy, sx, force=True)

        # Precompute distance to median background color for fast BFS
        dist_med = np.linalg.norm(rgb - med_bg, axis=2)
        max_grad_dist = max(eff_tol * 1.45, 95.0) if step_tol > 0 else eff_tol
        dirs = ((-1, 0), (1, 0), (0, -1), (0, 1))

        while q:
            cy, cx = q.popleft()
            c_col = rgb[cy, cx]
            for dy, dx in dirs:
                ny, nx = cy + dy, cx + dx
                if 0 <= ny < h and 0 <= nx < w and not visited[ny, nx]:
                    d_med = dist_med[ny, nx]
                    if d_med <= eff_tol:
                        visited[ny, nx] = True
                        bg_mask[ny, nx] = True
                        q.append((ny, nx))
                    elif step_tol > 0 and d_med <= max_grad_dist:
                        d_step = float(np.linalg.norm(rgb[ny, nx] - c_col))
                        if d_step <= step_tol:
                            visited[ny, nx] = True
                            bg_mask[ny, nx] = True
                            q.append((ny, nx))

    # Build smooth alpha channel
    fg_mask = ~bg_mask
    # Remove tiny isolated speckle noise in background
    labeled, n_comp = ndimage.label(fg_mask)
    if n_comp > 1:
        sizes = ndimage.sum(fg_mask, labeled, range(1, n_comp + 1))
        min_area = max(16, int(h * w * 0.00015))
        keep = np.zeros(n_comp + 1, dtype=bool)
        for idx, sz in enumerate(sizes, start=1):
            if sz >= min_area:
                keep[idx] = True
        fg_mask = keep[labeled]

    alpha = fg_mask.astype(np.float32) * 255.0

    # Soft anti-aliased edge transition on immediate border pixels
    if feather > 0:
        edge_band = ndimage.binary_dilation(~fg_mask, iterations=1) & fg_mask
        if np.any(edge_band):
            # Attenuate edge pixels whose color is very close to bg
            d_edge = np.linalg.norm(rgb - med_bg, axis=2)
            soft = np.clip((d_edge - eff_tol * 0.4) / max(1.0, eff_tol * 0.9), 0.15, 1.0)
            alpha = np.where(edge_band, alpha * soft, alpha)
            alpha = ndimage.gaussian_filter(alpha, sigma=feather * 0.45)
            # Keep solid interior fully opaque
            solid_interior = ndimage.binary_erosion(fg_mask, iterations=2)
            alpha = np.where(solid_interior, 255.0, alpha)
            alpha = np.where(bg_mask, 0.0, alpha)

    out_rgb = rgb.copy()
    if despill_green:
        # Remove green halo spill on foreground boundary
        near_bg = ndimage.binary_dilation(bg_mask, iterations=4) & fg_mask
        r, g, b = out_rgb[:, :, 0], out_rgb[:, :, 1], out_rgb[:, :, 2]
        cap = np.maximum(r, b)
        out_rgb[:, :, 1] = np.where(near_bg & (g > cap), cap, g)

    out = np.zeros((h, w, 4), dtype=np.uint8)
    out[:, :, :3] = np.clip(out_rgb, 0, 255).astype(np.uint8)
    out[:, :, 3] = np.clip(alpha, 0, 255).astype(np.uint8)
    return Image.fromarray(out, mode="RGBA")


def crop_and_anchor(img: Image.Image, max_height: int = 1024, pad: int = 12) -> Image.Image:
    alpha = np.array(img.split()[-1])
    ys, xs = np.where(alpha > 20)
    if len(xs) == 0 or len(ys) == 0:
        return img
    x0, x1 = max(0, int(xs.min()) - pad), min(img.width, int(xs.max()) + 1 + pad)
    y0, y1 = max(0, int(ys.min()) - pad), min(img.height, int(ys.max()) + 1 + pad)
    cropped = img.crop((x0, y0, x1, y1))

    if cropped.height > max_height:
        scale = max_height / cropped.height
        new_w = max(1, int(round(cropped.width * scale)))
        cropped = cropped.resize((new_w, max_height), Image.Resampling.LANCZOS)
    return cropped


def try_rembg(img: Image.Image) -> Image.Image | None:
    try:
        from rembg import remove  # type: ignore
        return remove(img).convert("RGBA")
    except Exception:
        return None


def main() -> int:
    p = argparse.ArgumentParser(description="Prepare transparent PNG cutout for STICKMAN EXPLAINER.")
    p.add_argument("input", help="Input image path (JPG/PNG/WEBP)")
    p.add_argument("-o", "--output", required=True, help="Output transparent PNG path")
    p.add_argument("--tolerance", type=float, default=34.0, help="Color distance tolerance (default: 34)")
    p.add_argument("--step-tol", type=float, default=16.0, help="Gradient neighbor step tolerance (default: 16)")
    p.add_argument("--green", action="store_true", help="Force chroma green-screen keying")
    p.add_argument("--no-green", action="store_true", help="Disable auto green-screen keying")
    p.add_argument("--seed", action="append", default=[], help="Extra normalized bg seed x,y (e.g. 0.35,0.52)")
    p.add_argument("--no-bottom-seed", action="store_true", help="Do not flood-fill from bottom edge (for waist-cropped characters)")
    p.add_argument("--rembg", action="store_true", help="Use rembg neural matting if installed")
    p.add_argument("--max-height", type=int, default=1024, help="Max output height in pixels")
    p.add_argument("--keep-bg", action="store_true", help="Skip bg removal (just convert & resize)")
    args = p.parse_args()

    inp = Path(args.input)
    out = Path(args.output)
    out.parent.mkdir(parents=True, exist_ok=True)

    img = Image.open(inp)
    if args.keep_bg:
        res = img.convert("RGBA")
    elif args.rembg:
        res = try_rembg(img)
        if res is None:
            print("[warn] rembg not installed; falling back to local flood-fill keying.", file=sys.stderr)
            res = remove_background_flood(img, tolerance=args.tolerance, step_tol=args.step_tol, seed_bottom=not args.no_bottom_seed)
    else:
        extra = []
        for s in args.seed:
            parts = s.split(",")
            extra.append((float(parts[0]), float(parts[1])))
        green_flag = True if args.green else (False if args.no_green else None)
        res = remove_background_flood(
            img,
            tolerance=args.tolerance,
            step_tol=args.step_tol,
            green_key=green_flag,
            extra_seeds=extra,
            seed_bottom=not args.no_bottom_seed,
        )

    res = crop_and_anchor(res, max_height=args.max_height)
    res.save(out, format="PNG")
    print(json.dumps({"input": str(inp), "output": str(out), "width": res.width, "height": res.height}))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
