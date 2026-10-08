"""Pure-logic unit tests — no network, no browser. Run: python -m pytest tests/

These exercise the deterministic core: env parsing, hashing, color/length
parsing, and token normalization (the fidelity layer). The Playwright/Supabase
paths are integration-only and exercised by the verify run.
"""

from __future__ import annotations

import os
from collections import Counter

from competitor_capture import colorutil as cu
from competitor_capture import token_scale as ts
from competitor_capture import tokens as tok
from competitor_capture.hashing import content_hash, sha256_bytes, struct_hash
from competitor_capture.models import CssLayers, SectionCapture


# --- env -------------------------------------------------------------------
def test_env_parser_and_require(tmp_path):
    from competitor_capture import env

    p = tmp_path / ".env"
    p.write_text('FOO=bar\nexport BAZ="q u x"\n# comment\nWITH=val # inline\n', encoding="utf-8")
    # ensure clean
    for k in ("FOO", "BAZ", "WITH"):
        os.environ.pop(k, None)
    env.load_env(p)
    assert os.environ["FOO"] == "bar"
    assert os.environ["BAZ"] == "q u x"
    assert os.environ["WITH"] == "val"
    assert env.require("FOO") == "bar"

    try:
        env.require("DEFINITELY_MISSING_VAR_XYZ")
    except env.MissingEnvVar as exc:
        assert "DEFINITELY_MISSING_VAR_XYZ" in str(exc)
    else:
        raise AssertionError("expected MissingEnvVar")


# --- hashing ---------------------------------------------------------------
def test_sha256_stable():
    assert sha256_bytes(b"abc") == sha256_bytes(b"abc")
    assert sha256_bytes(b"abc") != sha256_bytes(b"abd")


def test_struct_hash_ignores_text_and_attrs():
    a = '<section class="x"><h2>Hello</h2><img src="a.jpg"></section>'
    b = '<section class="y"><h2>Goodbye</h2><img src="b.png"></section>'
    assert struct_hash(a) == struct_hash(b)  # same skeleton
    c = '<section><h2>Hi</h2><p>extra</p></section>'
    assert struct_hash(a) != struct_hash(c)  # different skeleton


def test_content_hash_tracks_text_and_assets():
    html = "<section><h2>Price 20</h2></section>"
    h1 = content_hash(html, ["sha1"])
    h2 = content_hash("<section><h2>Price 30</h2></section>", ["sha1"])
    h3 = content_hash(html, ["sha2"])
    assert h1 != h2  # copy change
    assert h1 != h3  # asset change


# --- color parsing ---------------------------------------------------------
def test_color_equivalents_collapse():
    a = cu.canonical_color(cu.parse_color("#ffffff"))
    b = cu.canonical_color(cu.parse_color("white"))
    c = cu.canonical_color(cu.parse_color("rgb(255, 255, 255)"))
    assert a == b == c == "rgb(255, 255, 255)"


def test_neutral_vs_chromatic():
    assert cu.is_neutral(cu.parse_color("#f4f4f4"))
    assert not cu.is_neutral(cu.parse_color("#c8102e"))  # a red


def test_length_parsing():
    assert cu.to_px("16px") == 16
    assert cu.to_px("1rem") == 16
    assert cu.to_px("auto") is None
    assert cu.to_ratio("1.5") == 1.5
    assert cu.to_ratio("24px") is None
    assert cu.shadow_blur_px("0 2px 8px rgba(0,0,0,.1)") == 8


# --- token normalization (the fidelity layer) ------------------------------
def test_numeric_snaps_to_our_scale():
    m = tok._map_numeric(Counter({"16px": 3, "1rem": 1, "15px": 1}), "spacing")
    assert m["16px"] == "space.200"
    assert m["1rem"] == "space.200"   # 1rem == 16px collapses to same token
    assert m["15px"] == "space.200"   # nearest


def test_colors_map_to_neutral_ramp_and_brand_slots():
    raw = Counter({"#ffffff": 10, "white": 3, "#000000": 8, "#c8102e": 5, "#0a4d8c": 2})
    m = tok._map_colors(raw)
    assert m["#ffffff"] == "color.neutral.0"
    assert m["white"] == "color.neutral.0"
    assert m["#000000"] == "color.neutral.1000"
    # most frequent chromatic gets primary slot
    assert m["#c8102e"] == "color.brand.primary"
    assert m["#0a4d8c"] == "color.brand.secondary"


def test_apply_to_section_populates_our_tokens():
    sec = SectionCapture(
        section_index=0,
        cap_id="sec-0",
        html="<section></section>",
        css=CssLayers(
            computed="",
            authored="",
            raw_values={"color": ["#ffffff", "#c8102e"], "spacing": ["16px"], "radius": ["8px"]},
        ),
    )
    brand_map = tok.build_brand_token_map(tok.aggregate_raw([sec]))
    tok.apply_to_section(sec, brand_map)
    assert sec.token_map["#ffffff"] == "color.neutral.0"
    assert "space.200" in sec.our_tokens
    assert "radius.md" in sec.our_tokens
    # no raw hexes/px leaked into our_tokens
    assert all(not t.startswith("#") and "px" not in t for t in sec.our_tokens)


def test_token_scales_are_sane():
    assert ts.SPACING_SCALE["space.200"] == 16
    assert ts.RADIUS_SCALE["radius.md"] == 8
    assert ts.NEUTRAL_RAMP["color.neutral.0"] == 100
