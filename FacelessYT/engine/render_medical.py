"""
Rasteriser for the medical scene library — SVG string -> PNG via headless Chromium.

Same reasoning as render.py: Chromium is the only renderer here that gets SVG
filters (feTurbulence / feDiffuseLighting / feSpecularLighting) right, and those
filters are what give flat vector anatomy its 3D read.
"""
from __future__ import annotations

import base64
from pathlib import Path

from playwright.sync_api import sync_playwright

from scenes_medical import H, SCENES, W

ROOT = Path(__file__).parent.parent
FONT_DIR = ROOT / "style" / "fonts"


def _font_css() -> str:
    out = []
    for p in FONT_DIR.glob("*.ttf"):
        b64 = base64.b64encode(p.read_bytes()).decode()
        out.append(f"@font-face{{font-family:'{p.stem}';"
                   f"src:url(data:font/ttf;base64,{b64}) format('truetype');"
                   f"font-weight:100 900;font-display:block;}}")
    return "".join(out)


PAGE = """<!doctype html><meta charset="utf-8"><style>
{fonts}
*{{margin:0;padding:0}}
html,body{{width:{w}px;height:{h}px;background:#000;overflow:hidden}}
svg{{display:block;width:{w}px;height:{h}px}}
</style>{svg}"""


def render(names: list[str], out_dir: Path, scale: int = 2) -> dict[str, Path]:
    """Rasterise each named scene once. scale=2 -> 2160x3840 master."""
    out_dir.mkdir(parents=True, exist_ok=True)
    fonts = _font_css()
    made: dict[str, Path] = {}
    with sync_playwright() as p:
        browser = p.chromium.launch(args=["--force-color-profile=srgb",
                                          "--disable-lcd-text"])
        page = browser.new_page(viewport={"width": W, "height": H},
                                device_scale_factor=scale)
        for name in names:
            if name not in SCENES:
                raise KeyError(f"unknown scene '{name}' (have: {', '.join(sorted(SCENES))})")
            dest = out_dir / f"{name}.png"
            page.set_content(PAGE.format(fonts=fonts, w=W, h=H, svg=SCENES[name]()),
                             wait_until="load")
            page.wait_for_timeout(90)          # let filter chains settle
            page.screenshot(path=str(dest), type="png")
            made[name] = dest
            print(f"[render] {name} -> {dest.name}")
        browser.close()
    return made


if __name__ == "__main__":
    import sys
    names = sys.argv[2:] or sorted(SCENES)
    render(names, Path(sys.argv[1]), scale=int(__import__("os").environ.get("SCALE", 2)))
