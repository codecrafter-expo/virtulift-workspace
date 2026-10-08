"""Before / after sheet for the 2026-10-08 pack-page fixes.

    python audit/shot_sheet_v11.py            # dev  -> pack-page-v11-dev.png
    python audit/shot_sheet_v11.py --live     # live -> pack-page-v11-live.png

Panels: desktop top (fresh load), desktop after a size + length click (the price must still read $159.95),
desktop scrolled 1400 (the gallery stays), phone Size / Length rows.
"""
import celeste_qa_ua  # noqa: F401
import asyncio, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import harness as H  # noqa: E402
from PIL import Image, ImageDraw, ImageFont  # noqa: E402

LIVE = "--live" in sys.argv
PK = "pk_live" if LIVE else "pk"
ROOT = os.path.dirname(HERE)
OUT = os.path.join(ROOT, "pack-page-v11-%s.png" % ("live" if LIVE else "dev"))


def font(sz, bold=False):
    for n in (("seguisb.ttf", "segoeui.ttf") if bold else ("segoeui.ttf",)):
        p = os.path.join(os.environ.get("WINDIR", r"C:\Windows"), "Fonts", n)
        if os.path.exists(p):
            return ImageFont.truetype(p, sz)
    return ImageFont.load_default()


async def main():
    shots = []
    async with H.session() as s:
        pg = await s.open(PK, "d", wait_ms=7000)
        await pg.evaluate("() => window.scrollTo(0, 0)"); await pg.wait_for_timeout(600)
        shots.append(("Desktop, as it loads \u2014 one row of sizes, TC headings, full-width column",
                      await H.page_shot(pg, "v11/d_top")))
        await pg.click('.pdp-size-option-block .pdp-size-btn:not(.bsc-family__tile) >> nth=2'); await pg.wait_for_timeout(1500)
        await pg.click('.pdp-length-option-block .pdp-size-btn >> nth=1'); await pg.wait_for_timeout(2000)
        await pg.evaluate("() => window.scrollTo(0, 0)"); await pg.wait_for_timeout(500)
        shots.append(("After picking size M and Full Length \u2014 the price still reads $159.95",
                      await H.page_shot(pg, "v11/d_clicked")))
        await pg.evaluate("() => window.scrollTo(0, 1500)"); await pg.wait_for_timeout(900)
        shots.append(("Scrolled down \u2014 the photo stays with you instead of leaving a blank half-page",
                      await H.page_shot(pg, "v11/d_scrolled")))
        pg = await s.open(PK, "m", wait_ms=7000)
        await pg.click('.pdp-size-option-block .pdp-size-btn:not(.bsc-family__tile) >> nth=1'); await pg.wait_for_timeout(1500)
        await H.to(pg, ".pdp-length-option-block")
        shots.append(("Phone \u2014 Size and Length in True Classic's shape",
                      await H.page_shot(pg, "v11/m_opts")))

    ims = [Image.open(p).convert("RGB") for _, p in shots]
    W, PAD, CAP = 1180, 26, 42
    scaled, caps = [], [c for c, _ in shots]
    for im in ims:
        w = W if im.width > W else im.width
        scaled.append(im.resize((w, round(im.height * w / im.width)), Image.LANCZOS))
    sheetW = W + PAD * 2
    sheetH = PAD + sum(CAP + im.height + PAD for im in scaled)
    sheet = Image.new("RGB", (sheetW, sheetH), "white")
    d = ImageDraw.Draw(sheet)
    f = font(19, True)
    y = PAD
    for cap, im in zip(caps, scaled):
        d.text((PAD, y + 8), cap, fill="#111", font=f)
        y += CAP
        sheet.paste(im, (PAD + (W - im.width) // 2, y))
        d.rectangle([PAD + (W - im.width) // 2, y, PAD + (W - im.width) // 2 + im.width - 1, y + im.height - 1], outline="#DDD")
        y += im.height + PAD
    sheet.save(OUT)
    print("wrote", OUT, sheet.size)


asyncio.run(main())
