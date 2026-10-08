"""Pure-logic tests for the verify harness — no browser, no network.

Covers token resolution, CSS token substitution, unmapped-value counting,
diff scoring (SSIM/MAE on synthetic images), and target parsing.
"""

from __future__ import annotations

import numpy as np

from competitor_capture.verify import diffscore, token_resolve
from competitor_capture.verify.reconstruct import count_unmapped_values, substitute_tokens
from competitor_capture.verify.targets import parse_target as _parse_target


# --- token_resolve ---------------------------------------------------------
def test_resolve_numeric_and_neutral_and_brand():
    assert token_resolve.resolve("space.200") == "16px"
    assert token_resolve.resolve("radius.full") == "9999px"
    assert token_resolve.resolve("font.size.400") == "16px"
    assert token_resolve.resolve("font.lineHeight.normal") == "1.5"
    assert token_resolve.resolve("color.neutral.0") == "rgb(255, 255, 255)"
    assert token_resolve.resolve("color.neutral.1000") == "rgb(0, 0, 0)"
    assert token_resolve.resolve("color.brand.primary") == token_resolve.OUR_BRAND_PALETTE["color.brand.primary"]
    assert token_resolve.resolve("shadow.md") is None  # can't reconstruct a full shadow


# --- CSS token substitution ------------------------------------------------
def test_substitute_tokens_swaps_mapped_values():
    css = '[data-cap-section="sec-0"]{color:rgb(255, 255, 255);padding-top:16px;border-radius:8px}'
    token_map = {"rgb(255, 255, 255)": "color.neutral.0", "16px": "space.200", "8px": "radius.md"}
    out = substitute_tokens(css, token_map)
    assert "rgb(255, 255, 255)" in out  # neutral.0 resolves back to white
    assert "16px" in out                # space.200 == 16px
    assert "8px" in out                 # radius.md == 8px
    # a tinted neutral should change visibly
    css2 = "a{color:rgb(244, 244, 244)}"
    out2 = substitute_tokens(css2, {"rgb(244, 244, 244)": "color.neutral.100"})
    assert "rgb(244, 244, 244)" not in out2  # collapsed to clean neutral


def test_substitute_does_not_match_substrings():
    css = "a{width:116px}"
    out = substitute_tokens(css, {"16px": "space.200"})
    assert out == css  # must not corrupt 116px


def test_count_unmapped_values():
    css = "a{color:#ff0000;padding:24px;margin:13px}"
    # only #ff0000 mapped; 24px and 13px unmapped (0px-style ignorables excluded)
    n = count_unmapped_values(css, {"#ff0000": "color.brand.primary"})
    assert n == 2


# --- diffscore -------------------------------------------------------------
def _png(arr: np.ndarray) -> bytes:
    import io

    from PIL import Image

    buf = io.BytesIO()
    Image.fromarray(arr.astype("uint8"), "RGB").save(buf, format="PNG")
    return buf.getvalue()


def test_ssim_identical_is_one():
    img = (np.random.default_rng(0).integers(0, 255, (64, 64, 3))).astype("uint8")
    s, m, _, _ = diffscore.score_pair(_png(img), _png(img), 0)
    assert s > 0.999
    assert m < 0.001


def test_ssim_drops_and_mae_rises_on_difference():
    black = np.zeros((64, 64, 3), dtype="uint8")
    white = np.full((64, 64, 3), 255, dtype="uint8")
    s, m, _, _ = diffscore.score_pair(_png(black), _png(white), 0)
    assert s < 0.5      # structurally dissimilar
    assert m > 0.9      # near-maximal pixel error


def test_aa_tolerance_reduces_mae_on_shift():
    base = np.zeros((40, 40, 3), dtype="uint8")
    base[10:30, 10:30] = 255          # white square
    shifted = np.zeros_like(base)
    shifted[11:31, 11:31] = 255       # same square shifted 1px
    _, m0, _, _ = diffscore.score_pair(_png(base), _png(shifted), 0)
    _, m2, _, _ = diffscore.score_pair(_png(base), _png(shifted), 2)
    assert m2 < m0  # tolerance forgives the 1px shift


# --- target parsing --------------------------------------------------------
def test_parse_target_forms():
    assert _parse_target(None, allow_id=True) == (None, None, None)
    assert _parse_target("skims.com", allow_id=True) == ("skims.com", None, None)
    assert _parse_target("skims.com:homepage", allow_id=True) == ("skims.com", "homepage", None)
    assert _parse_target("1234", allow_id=True) == (None, None, 1234)
    try:
        _parse_target("1234", allow_id=False)
    except SystemExit:
        pass
    else:
        raise AssertionError("numeric target with local source should error")
