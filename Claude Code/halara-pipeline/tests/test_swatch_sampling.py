"""Tests for the swatch sampling stage.

Offline by default (synthetic images + fixtures, no network).
Live integration is gated behind `-m live`.

Run offline:  python -m pytest tests/test_swatch_sampling.py -m "not live"
Run live:     python -m pytest tests/test_swatch_sampling.py -m live
"""
import os
import sys
import glob
import colorsys

import pytest
from PIL import Image

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import sample_swatch_hex as sx           # noqa: E402
import resolve_swatch_map as rs          # noqa: E402


# --------------------------------------------------------------------------- #
# helpers
# --------------------------------------------------------------------------- #
def hx_to_rgb(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def close(a_hex, b_rgb, tol=42):
    a = hx_to_rgb(a_hex)
    return all(abs(a[i] - b_rgb[i]) <= tol for i in range(3))


def solid(rgb, size=200):
    return Image.new("RGB", (size, size), rgb)


# --------------------------------------------------------------------------- #
# Unit -- extractor (offline, deterministic)
# --------------------------------------------------------------------------- #
def test_solid_fabric_ignores_bg_and_skin():
    # teal fabric on white bg, with a skin-tone corner (outside center crop AND
    # skin-filtered) -> dominant ~ teal, high confidence.
    img = solid((255, 255, 255))
    img.paste((0, 130, 128), (25, 25, 175, 175))      # teal center 150x150
    img.paste((241, 194, 167), (0, 0, 24, 24))        # skin corner
    hexv, conf, _ = sx.dominant_hex(img, "center")
    assert close(hexv, (0, 130, 128)), hexv
    assert conf == "high", conf


def test_dark_wine_swatch():
    hexv, conf, _ = sx.dominant_hex(solid((92, 42, 55)), "center")
    assert hexv != "#000000"
    assert close(hexv, (92, 42, 55)), hexv


def test_busy_multicolor_is_low():
    # 10 saturated vertical stripes -> center crop still spans many -> no single
    # color exceeds the 0.25 'med' threshold -> low confidence.
    img = Image.new("RGB", (200, 200))
    px = img.load()
    for x in range(200):
        band = int(x / 20)                            # 10 bands
        r, g, b = colorsys.hsv_to_rgb((band / 10.0), 0.9, 0.8)
        for y in range(200):
            px[x, y] = (int(r * 255), int(g * 255), int(b * 255))
    _hexv, conf, _ = sx.dominant_hex(img, "center")
    assert conf == "low", conf


def test_all_white_no_crash():
    # pure white (no fabric color): must not crash and must return a valid hex.
    hexv, conf, _ = sx.dominant_hex(solid((255, 255, 255)), "center")
    assert hexv.startswith("#") and len(hexv) == 7
    assert conf in ("high", "med", "low")


# --------------------------------------------------------------------------- #
# Unit -- resolver precedence (fixtures, no network)
# --------------------------------------------------------------------------- #
def test_override_beats_high_sample():
    sampled = {"X": {"hex": "#111111", "confidence": "high"}}
    interp = {"X": "#222222"}
    overrides = {"X": "#333333"}
    resolved, report, _q = rs.resolve_maps(sampled, interp, overrides, {"X"})
    assert resolved["X"] == "#333333"
    assert report[0][2] == "override"


def test_high_med_sample_beats_interpreted():
    for conf in ("high", "med"):
        sampled = {"X": {"hex": "#111111", "confidence": conf}}
        interp = {"X": "#222222"}
        resolved, report, _q = rs.resolve_maps(sampled, interp, {}, {"X"})
        assert resolved["X"] == "#111111", conf
        assert report[0][2] == "sampled-%s" % conf


def test_interpreted_beats_low_sample():
    sampled = {"X": {"hex": "#111111", "confidence": "low"}}
    interp = {"X": "#222222"}
    resolved, report, _q = rs.resolve_maps(sampled, interp, {}, {"X"})
    assert resolved["X"] == "#222222"
    assert report[0][2] == "interpreted"


def test_low_sample_used_when_no_interpretation():
    sampled = {"X": {"hex": "#111111", "confidence": "low"}}
    resolved, report, queue = rs.resolve_maps(sampled, {}, {}, {"X"})
    assert resolved["X"] == "#111111"
    assert report[0][2] == "sampled-low"
    assert any(r[0] == "X" for r in queue)            # low -> review queue


def test_none_omitted_and_queued():
    sampled = {"X": {"hex": "", "confidence": "ERROR", "error": "boom"}}
    resolved, report, queue = rs.resolve_maps(sampled, {}, {}, {"X"})
    assert "X" not in resolved                         # omitted -> Liquid fallback
    assert report[0][2] == "none"
    assert any(r[0] == "X" for r in queue)


# --------------------------------------------------------------------------- #
# Integration -- live (network). Threshold read from this run, not hardcoded.
# --------------------------------------------------------------------------- #
def test_failure_mode_degrades_to_interpreted(tmp_path, monkeypatch):
    # Total fetch failure must NOT hard-fail: every sample errors -> each label
    # falls back to the interpreted map (or omitted), warning, no exception.
    monkeypatch.setattr(rs, "OUTDIR", tmp_path)
    monkeypatch.setattr(rs, "CACHE", tmp_path / "cache")
    def boom(url):
        raise RuntimeError("network down")
    monkeypatch.setattr(sx, "fetch", boom)           # resolver uses sampler.fetch
    summary = rs.run(do_sample=True, workers=4)       # must not raise
    assert summary["degraded"] is True
    interp = rs.load_interpreted()
    resolved = __import__("json").load(open(tmp_path / "pdp_swatch_hex_map.json", encoding="utf-8"))
    resolved = {k: v for k, v in resolved.items() if not k.startswith("_")}
    # nothing measured survived; every resolved hex came from the interpreted map
    assert resolved, "expected interpreted fallback entries"
    assert all(interp.get(k) == v for k, v in resolved.items())


@pytest.mark.live
def test_live_sampling_and_cache(tmp_path):
    srcs = rs.source_files()                          # the 15 PDP-batch products
    assert srcs, "no source next_data.json found"
    cache = tmp_path / "cache"
    r1 = sx.sample_products(srcs, cache_dir=str(cache), workers=8)
    assert r1, "no colors sampled"
    # every value is a valid result dict
    for d in r1.values():
        assert d["confidence"] in ("high", "med", "low", "ERROR")
    # second run must hit cache for everything -> 0 fresh downloads
    r2 = sx.sample_products(srcs, cache_dir=str(cache), workers=8)
    assert all(d.get("cached") for d in r2.values()), "second run refetched"
    hm = sum(1 for d in r1.values() if d["confidence"] in ("high", "med"))
    rate = hm / len(r1)
    thresh = float(os.environ.get("SWATCH_HM_THRESHOLD", "0.0"))
    assert rate >= thresh, "high/med rate %.2f < threshold %.2f" % (rate, thresh)
