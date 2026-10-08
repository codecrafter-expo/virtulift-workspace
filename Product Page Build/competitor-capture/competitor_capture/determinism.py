"""Determinism controls applied on EVERY capture (non-negotiable, spec §DETERMINISM).

Two layers:
  1. Context-level (set at browser-context creation): viewport, device scale, UA,
     locale, timezone, prefers-reduced-motion.  -> apply_context_options()
  2. Page-level init script (runs before any page script, via add_init_script):
     seeded Math.random, fixed Date/now, seeded crypto.getRandomValues, motion
     freeze CSS, GIF/video pause, and navigator.webdriver removal (stealth-lite).

A fixed epoch + seeded PRNGs mean two runs of the same page produce the same JS
state, which is what keeps screenshots and hashes comparable run-to-run.
"""

from __future__ import annotations

from typing import Any

# Fixed epoch: 2024-01-01T00:00:00Z. Pinning the clock removes time-based variance.
FIXED_EPOCH_MS = 1_704_067_200_000
PRNG_SEED = 0x9E3779B9  # any constant; identical across runs is all that matters

# Injected before the page's own scripts. Pure JS, no external deps.
INIT_SCRIPT = f"""
(() => {{
  // --- stealth-lite: hide the automation flag ----------------------------
  try {{
    Object.defineProperty(navigator, 'webdriver', {{ get: () => undefined }});
  }} catch (e) {{}}

  // --- seeded PRNG (mulberry32) ------------------------------------------
  let _seed = {PRNG_SEED} >>> 0;
  function _rand() {{
    _seed |= 0; _seed = (_seed + 0x6D2B79F5) | 0;
    let t = Math.imul(_seed ^ (_seed >>> 15), 1 | _seed);
    t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  }}
  Math.random = _rand;

  // --- seeded crypto.getRandomValues -------------------------------------
  try {{
    const _grv = (arr) => {{
      for (let i = 0; i < arr.length; i++) arr[i] = Math.floor(_rand() * 256);
      return arr;
    }};
    if (window.crypto) window.crypto.getRandomValues = _grv;
  }} catch (e) {{}}

  // --- frozen clock ------------------------------------------------------
  const _EPOCH = {FIXED_EPOCH_MS};
  const _RealDate = Date;
  function _FrozenDate(...args) {{
    if (args.length === 0) return new _RealDate(_EPOCH);
    return new _RealDate(...args);
  }}
  _FrozenDate.prototype = _RealDate.prototype;
  _FrozenDate.now = () => _EPOCH;
  _FrozenDate.parse = _RealDate.parse;
  _FrozenDate.UTC = _RealDate.UTC;
  // eslint-disable-next-line no-global-assign
  Date = _FrozenDate;
  try {{ performance.now = () => 0; }} catch (e) {{}}

  // --- freeze motion (also covers content injected after load) -----------
  const _freezeCss = `*,*::before,*::after{{animation:none !important;`
    + `transition:none !important;animation-duration:0s !important;`
    + `transition-duration:0s !important;scroll-behavior:auto !important;`
    + `caret-color:transparent !important;}}`;
  function _injectFreeze() {{
    try {{
      const s = document.createElement('style');
      s.setAttribute('data-cap-freeze', '1');
      s.textContent = _freezeCss;
      (document.head || document.documentElement).appendChild(s);
    }} catch (e) {{}}
  }}
  if (document.head || document.documentElement) _injectFreeze();
  document.addEventListener('DOMContentLoaded', _injectFreeze);

  // --- pause GIFs / video -----------------------------------------------
  function _pauseMedia() {{
    try {{
      document.querySelectorAll('video,audio').forEach((m) => {{
        try {{ m.pause(); m.autoplay = false; m.removeAttribute('autoplay'); m.currentTime = 0; }} catch (e) {{}}
      }});
    }} catch (e) {{}}
  }}
  document.addEventListener('DOMContentLoaded', _pauseMedia);
  window.addEventListener('load', _pauseMedia);
}})();
"""


def apply_context_options(
    *,
    width: int,
    device_scale: int,
    user_agent: str,
    locale: str,
    timezone: str,
    height: int = 2400,
) -> dict[str, Any]:
    """Build the kwargs dict for browser.new_context() pinning all context-level knobs.

    height is a tall default so above-fold rendering is consistent before scroll;
    section screenshots are clipped per-element anyway.
    """
    return {
        "viewport": {"width": width, "height": height},
        "device_scale_factor": device_scale,
        "user_agent": user_agent,
        "locale": locale,
        "timezone_id": timezone,
        "reduced_motion": "reduce",
        "color_scheme": "light",
    }
