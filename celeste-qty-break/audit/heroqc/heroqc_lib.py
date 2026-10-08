"""Shared helpers for the pack-hero image QC (read-only: reads the kit + Downloads, writes only into audit/heroqc/)."""
import json, os
import numpy as np
from PIL import Image

KIT = r"C:/Users/keita/OneDrive/Desktop/celeste-pack-hero-kit"
DL = r"C:/Users/keita/Downloads"
HERE = os.path.dirname(os.path.abspath(__file__))
BG_TARGET_HEX = "#DEDDDB"


def hex_rgb(h):
    h = h.lstrip("#"); return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


_V = np.arange(256) / 255.0
_LUT = np.where(_V <= 0.04045, _V / 12.92, ((_V + 0.055) / 1.055) ** 2.4)


def srgb_to_lab(rgb):
    """rgb: (...,3) uint8 or float 0-255 -> Lab (D65)."""
    arr = np.asarray(rgb)
    if arr.dtype == np.uint8:
        lin = _LUT[arr]
    else:
        a = arr.astype(np.float64) / 255.0
        lin = np.where(a <= 0.04045, a / 12.92, ((a + 0.055) / 1.055) ** 2.4)
    M = np.array([[0.4124564, 0.3575761, 0.1804375],
                  [0.2126729, 0.7151522, 0.0721750],
                  [0.0193339, 0.1191920, 0.9503041]])
    xyz = lin @ M.T
    xyz = xyz / np.array([0.95047, 1.0, 1.08883])
    e = 216 / 24389; k = 24389 / 27
    f = np.where(xyz > e, np.cbrt(xyz), (k * xyz + 16) / 116)
    L = 116 * f[..., 1] - 16
    A = 500 * (f[..., 0] - f[..., 1])
    B = 200 * (f[..., 1] - f[..., 2])
    return np.stack([L, A, B], axis=-1)


def lab_to_srgb(lab):
    lab = np.asarray(lab, dtype=np.float64)
    L, A, B = lab[..., 0], lab[..., 1], lab[..., 2]
    fy = (L + 16) / 116; fx = fy + A / 500; fz = fy - B / 200
    e = 216 / 24389; k = 24389 / 27
    def finv(t):
        t3 = t ** 3
        return np.where(t3 > e, t3, (116 * t - 16) / k)
    xyz = np.stack([finv(fx), np.where(L > k * e, fy ** 3, L / k), finv(fz)], axis=-1) * np.array([0.95047, 1.0, 1.08883])
    Minv = np.linalg.inv(np.array([[0.4124564, 0.3575761, 0.1804375],
                                   [0.2126729, 0.7151522, 0.0721750],
                                   [0.0193339, 0.1191920, 0.9503041]]))
    lin = xyz @ Minv.T
    lin = np.clip(lin, 0, 1)
    s = np.where(lin <= 0.0031308, 12.92 * lin, 1.055 * lin ** (1 / 2.4) - 0.055)
    return np.clip(np.round(s * 255), 0, 255).astype(np.uint8)


def de2000(lab1, lab2):
    """CIEDE2000, broadcasting over (...,3)."""
    L1, a1, b1 = [np.asarray(lab1, float)[..., i] for i in range(3)]
    L2, a2, b2 = [np.asarray(lab2, float)[..., i] for i in range(3)]
    C1 = np.hypot(a1, b1); C2 = np.hypot(a2, b2)
    Cb = (C1 + C2) / 2
    G = 0.5 * (1 - np.sqrt(Cb ** 7 / (Cb ** 7 + 25 ** 7)))
    a1p = (1 + G) * a1; a2p = (1 + G) * a2
    C1p = np.hypot(a1p, b1); C2p = np.hypot(a2p, b2)
    h1p = np.degrees(np.arctan2(b1, a1p)) % 360
    h2p = np.degrees(np.arctan2(b2, a2p)) % 360
    dLp = L2 - L1
    dCp = C2p - C1p
    dhp = h2p - h1p
    dhp = np.where(dhp > 180, dhp - 360, dhp)
    dhp = np.where(dhp < -180, dhp + 360, dhp)
    dhp = np.where(C1p * C2p == 0, 0, dhp)
    dHp = 2 * np.sqrt(C1p * C2p) * np.sin(np.radians(dhp) / 2)
    Lbp = (L1 + L2) / 2
    Cbp = (C1p + C2p) / 2
    hsum = h1p + h2p
    hbp = np.where(np.abs(h1p - h2p) > 180, (hsum + 360) / 2, hsum / 2)
    hbp = np.where(hsum >= 360, np.where(np.abs(h1p - h2p) > 180, (hsum - 360) / 2, hbp), hbp)
    hbp = np.where(C1p * C2p == 0, hsum, hbp)
    T = (1 - 0.17 * np.cos(np.radians(hbp - 30)) + 0.24 * np.cos(np.radians(2 * hbp))
         + 0.32 * np.cos(np.radians(3 * hbp + 6)) - 0.20 * np.cos(np.radians(4 * hbp - 63)))
    dtheta = 30 * np.exp(-((hbp - 275) / 25) ** 2)
    Rc = 2 * np.sqrt(Cbp ** 7 / (Cbp ** 7 + 25 ** 7))
    Sl = 1 + 0.015 * (Lbp - 50) ** 2 / np.sqrt(20 + (Lbp - 50) ** 2)
    Sc = 1 + 0.045 * Cbp
    Sh = 1 + 0.015 * Cbp * T
    Rt = -np.sin(np.radians(2 * dtheta)) * Rc
    return np.sqrt((dLp / Sl) ** 2 + (dCp / Sc) ** 2 + (dHp / Sh) ** 2 + Rt * (dCp / Sc) * (dHp / Sh))


def lch(lab):
    lab = np.asarray(lab, float)
    return lab[..., 0], np.hypot(lab[..., 1], lab[..., 2]), np.degrees(np.arctan2(lab[..., 2], lab[..., 1])) % 360


def load_jobs():
    j = json.load(open(os.path.join(KIT, "jobs.json"), encoding="utf-8"))
    return [x for x in j["jobs"] if x.get("phase") == 1]


def load_rgb(path):
    return np.asarray(Image.open(path).convert("RGB"))
