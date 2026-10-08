"""STEP 4 — pixel diff + scoring. Pure Pillow + numpy.

SSIM (windowed, box filter via integral image) is the default gate metric: it
measures structural similarity, so the TOKEN rebuild differing in color/spacing
ON PURPOSE doesn't tank it the way MAE would. MAE (mean absolute error, 0-1) is
reported alongside so you can tell "different on purpose" from "broken".

IGNORE_AA_PX gives sub-pixel/anti-alias tolerance: a pixel only counts as changed
if it differs from the WHOLE (2r+1)x(2r+1) neighborhood in the other image.

Both images are aligned to the ORIGINAL's dimensions (rebuild resized to match),
then capped to <=1024px on the long side for speed/stability.
"""

from __future__ import annotations

import io
from pathlib import Path

import numpy as np
from PIL import Image

_C1 = (0.01 * 255) ** 2
_C2 = (0.03 * 255) ** 2
_MAX_DIM = 1024


def _load(data: bytes) -> Image.Image:
    return Image.open(io.BytesIO(data)).convert("RGB")


def _align(original: Image.Image, rebuilt: Image.Image) -> tuple[np.ndarray, np.ndarray]:
    rebuilt = rebuilt.resize(original.size, Image.BILINEAR)
    w, h = original.size
    scale = min(1.0, _MAX_DIM / max(w, h))
    if scale < 1.0:
        size = (max(1, int(w * scale)), max(1, int(h * scale)))
        original = original.resize(size, Image.BILINEAR)
        rebuilt = rebuilt.resize(size, Image.BILINEAR)
    return np.asarray(original, dtype=np.float64), np.asarray(rebuilt, dtype=np.float64)


def _box_filter(img: np.ndarray, r: int) -> np.ndarray:
    """Mean over a (2r+1) square window via an integral image (pure numpy)."""
    pad = np.pad(img, ((r + 1, r), (r + 1, r)), mode="edge")
    integral = pad.cumsum(0).cumsum(1)
    size = 2 * r + 1
    h, w = img.shape
    s = (
        integral[size:size + h, size:size + w]
        - integral[0:h, size:size + w]
        - integral[size:size + h, 0:w]
        + integral[0:h, 0:w]
    )
    return s / (size * size)


def ssim(a_rgb: np.ndarray, b_rgb: np.ndarray, win: int = 7) -> float:
    a = a_rgb.mean(axis=2)
    b = b_rgb.mean(axis=2)
    r = win // 2
    mu_a, mu_b = _box_filter(a, r), _box_filter(b, r)
    mu_a2, mu_b2, mu_ab = mu_a**2, mu_b**2, mu_a * mu_b
    sa = _box_filter(a * a, r) - mu_a2
    sb = _box_filter(b * b, r) - mu_b2
    sab = _box_filter(a * b, r) - mu_ab
    smap = ((2 * mu_ab + _C1) * (2 * sab + _C2)) / ((mu_a2 + mu_b2 + _C1) * (sa + sb + _C2))
    return float(np.clip(smap.mean(), -1.0, 1.0))


def _tolerant_absdiff_gray(a: np.ndarray, b: np.ndarray, r: int) -> np.ndarray:
    if r <= 0:
        return np.abs(a - b)
    bp = np.pad(b, r, mode="edge")
    h, w = a.shape
    best = np.full_like(a, 255.0)
    for dy in range(2 * r + 1):
        for dx in range(2 * r + 1):
            shifted = bp[dy:dy + h, dx:dx + w]
            best = np.minimum(best, np.abs(a - shifted))
    return best


def mae(a_rgb: np.ndarray, b_rgb: np.ndarray, ignore_aa_px: int) -> float:
    a, b = a_rgb.mean(axis=2), b_rgb.mean(axis=2)
    diff = _tolerant_absdiff_gray(a, b, ignore_aa_px)
    return float(diff.mean() / 255.0)


def write_heatmap(a_rgb: np.ndarray, b_rgb: np.ndarray, ignore_aa_px: int, out_path: Path) -> None:
    a, b = a_rgb.mean(axis=2), b_rgb.mean(axis=2)
    diff = _tolerant_absdiff_gray(a, b, ignore_aa_px)
    norm = np.clip(diff / 255.0, 0, 1)
    base = (a_rgb * 0.35).astype(np.uint8)        # dimmed original
    overlay = base.copy()
    overlay[..., 0] = np.clip(base[..., 0] + norm * 255, 0, 255).astype(np.uint8)  # red where changed
    overlay[..., 1] = (base[..., 1] * (1 - norm)).astype(np.uint8)
    overlay[..., 2] = (base[..., 2] * (1 - norm)).astype(np.uint8)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    Image.fromarray(overlay, "RGB").save(out_path)


def score_pair(original_png: bytes, rebuilt_png: bytes, ignore_aa_px: int) -> tuple[float, float, np.ndarray, np.ndarray]:
    """Returns (ssim, mae, original_aligned, rebuilt_aligned)."""
    a, b = _align(_load(original_png), _load(rebuilt_png))
    return ssim(a, b), mae(a, b, ignore_aa_px), a, b


def save_png(data: bytes, out_path: Path) -> None:
    out_path.parent.mkdir(parents=True, exist_ok=True)
    _load(data).save(out_path)
