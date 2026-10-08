"""
Renderer — turns a scene spec into a PNG frame sequence via headless Chromium.

Why a browser: the art is SVG, and Chromium is the only renderer here that gets
web fonts, stroke geometry and CSS animation exactly right. We drive the clock
ourselves (Web Animations API) instead of sleeping, so output is deterministic
and identical on every re-run.

Cost model: we only render the *burst* — the second or so where things actually
move — then hold the final frame for the rest of the scene. A 10-minute video
is ~170 scenes but only ~4,600 rendered frames, not 18,000.
"""
from __future__ import annotations

import base64
import json
from pathlib import Path

from playwright.sync_api import sync_playwright

from scenes import LOOP_TYPES, THEME, W, H, render_scene

ROOT = Path(__file__).parent.parent
FONT_DIR = ROOT / "style" / "fonts"

# One full cycle of the infinite idle animations. Every looping keyframe's
# duration divides this, so frame(t) == frame(t + LOOP_T) once the finite
# entrances have settled — which is what lets assembly tile the cycle.
LOOP_T = 2.0


def _font_face(name: str) -> str:
    p = FONT_DIR / f"{name}.ttf"
    b64 = base64.b64encode(p.read_bytes()).decode()
    return (f"@font-face{{font-family:'{name}';src:url(data:font/ttf;base64,{b64}) format('truetype');"
            f"font-weight:100 900;font-display:block;}}")


_FONT_CSS = None


def font_css() -> str:
    global _FONT_CSS
    if _FONT_CSS is None:
        _FONT_CSS = "".join(_font_face(n) for n in {THEME["fonts"]["display"], THEME["fonts"]["caption"]})
    return _FONT_CSS


PAGE = """<!doctype html><meta charset="utf-8"><style>
{fonts}
*{{margin:0;padding:0}}
html,body{{width:{w}px;height:{h}px;background:{bg};overflow:hidden}}
svg{{display:block;width:{w}px;height:{h}px}}

@keyframes pop  {{ from{{opacity:0;scale:{ps};translate:0 {dy}px}} to{{opacity:1;scale:1;translate:0 0}} }}
@keyframes grow {{ from{{scale:1 0}} to{{scale:1 1}} }}
@keyframes draw {{ from{{stroke-dashoffset:1}} to{{stroke-dashoffset:0}} }}

/* finite entrance for story scenes: slide in from --fx, settle at rest */
@keyframes walkin  {{ from{{translate:var(--fx,-600px) 0}} to{{translate:0 0}} }}

/* infinite idle motion. Every duration here MUST divide the 2s loop cycle
   that render.py captures — assembly tiles that cycle, and any other period
   jumps at the seam. */
@keyframes bounce  {{ 0%,100%{{translate:0 0}} 50%{{translate:0 -20px}} }}
@keyframes sway    {{ 0%,100%{{rotate:-3.5deg}} 50%{{rotate:3.5deg}} }}
@keyframes breathe {{ 0%,100%{{scale:1}} 50%{{scale:1.055}} }}
@keyframes floaty  {{ 0%,100%{{translate:0 0}} 50%{{translate:0 -12px}} }}
@keyframes twinkle {{ 0%,100%{{opacity:1}} 50%{{opacity:0.4}} }}
@keyframes drift   {{ 0%,100%{{translate:-14px 0}} 50%{{translate:14px 0}} }}

.pop {{ transform-box:fill-box; transform-origin:50% 50%;
        animation:pop .58s {ease} both; animation-delay:var(--d,0s); }}
.grow{{ transform-box:fill-box; transform-origin:50% 100%;
        animation:grow .52s {ease} both; animation-delay:var(--d,0s); }}
.draw{{ stroke-dasharray:1; animation:draw .95s cubic-bezier(.4,0,.2,1) both;
        animation-delay:var(--d,0s); }}
.walkin {{ animation:walkin 1.4s cubic-bezier(.25,.6,.35,1) both;
           animation-delay:var(--d,0s); }}
.bounce {{ transform-box:fill-box; transform-origin:50% 100%;
           animation:bounce 1s ease-in-out infinite; }}
.sway   {{ transform-box:fill-box; transform-origin:50% 100%;
           animation:sway 2s ease-in-out infinite; }}
.breathe{{ transform-box:fill-box; transform-origin:50% 50%;
           animation:breathe 2s ease-in-out infinite; }}
.floaty {{ animation:floaty 2s ease-in-out infinite; }}
.twinkle{{ animation:twinkle 1s ease-in-out infinite; }}
.drift  {{ animation:drift 2s ease-in-out infinite; }}
</style>
<svg viewBox="0 0 {w} {h}" xmlns="http://www.w3.org/2000/svg">
<rect width="{w}" height="{h}" fill="{bg}"/>
{body}
</svg>"""


def build_html(spec: dict) -> str:
    m = THEME["motion"]
    return PAGE.format(fonts=font_css(), w=W, h=H, bg=THEME["bg"], body=render_scene(spec),
                       ease=m["ease"], ps=m["pop_scale_from"], dy=m["drift_px"])


class Renderer:
    """Keeps one Chromium instance warm across all scenes."""

    def __init__(self, scale: float = 1.0):
        self._pw = sync_playwright().start()
        self.browser = self._pw.chromium.launch(args=["--force-color-profile=srgb",
                                                      "--disable-lcd-text"])
        self.page = self.browser.new_page(
            viewport={"width": W, "height": H}, device_scale_factor=scale)

    def close(self):
        self.browser.close()
        self._pw.stop()

    def scene_frames(self, spec: dict, out_dir: Path, burst_s: float | None = None,
                     fps: int | None = None) -> int:
        """Render one scene to PNGs. Returns the frame count.

        Two capture modes:
          * burst (default): the entrance animation, then assembly holds the
            last frame for the rest of the beat.
          * loop (spec type in LOOP_TYPES): the entrance PLUS one full LOOP_T
            cycle of the infinite idle motion, with a meta.json telling
            assembly where the cycle starts so it can tile it.
        """
        m = THEME["motion"]
        fps = fps or m["fps"]
        burst_s = m["burst_seconds"] if burst_s is None else burst_s
        # A scene's own delays can push its last element past the default burst.
        burst_s = max(burst_s, _needed_burst(spec))

        looping = spec.get("type") in LOOP_TYPES
        if looping:
            # walkin runs 1.4s vs the 1.05s pad _needed_burst assumes, and the
            # cycle must start only after every finite entrance has settled —
            # a mid-flight pop at the tile point would jump at every seam.
            burst_s += 0.45

        out_dir.mkdir(parents=True, exist_ok=True)
        self.page.set_content(build_html(spec), wait_until="load")
        self.page.evaluate("document.fonts.ready")
        self.page.evaluate("document.getAnimations().forEach(a=>a.pause())")

        n_intro = max(1, int(round(burst_s * fps)))
        n_loop = int(round(LOOP_T * fps)) if looping else 0
        n = n_intro + n_loop
        for i in range(n):
            t = i / fps * 1000
            self.page.evaluate("t=>document.getAnimations().forEach(a=>{a.currentTime=t})", t)
            # NOT animations="disabled": that option fast-forwards every finite
            # CSS animation to its end state before capturing, which silently
            # overrode the currentTime set above and made all N frames of a
            # burst byte-identical. We pause the animations ourselves and drive
            # the clock, so the default ("allow") is what captures the pose.
            self.page.screenshot(path=str(out_dir / f"f{i:05d}.png"))
        if looping:
            (out_dir / "meta.json").write_text(
                json.dumps({"intro": n_intro, "loop": n_loop}), encoding="utf-8")
        return n


def _needed_burst(spec: dict) -> float:
    """Longest animation-delay in the markup, plus the animation's own duration."""
    html = render_scene(spec)
    delays = []
    for chunk in html.split("--d:")[1:]:
        try:
            delays.append(float(chunk.split("s")[0]))
        except ValueError:
            pass
    return round((max(delays) if delays else 0.0) + 1.05, 2)


if __name__ == "__main__":
    import sys
    spec = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8")) if len(sys.argv) > 1 else \
        {"type": "title", "text": "IT WORKS"}
    r = Renderer()
    out = ROOT / "out" / "_preview"
    n = r.scene_frames(spec, out)
    r.close()
    print(f"rendered {n} frames -> {out}")
