# -*- coding: utf-8 -*-
"""Render one logical page at a time and report page count + spill in points."""
import io, os, subprocess, sys
import pymupdf
import render_plan as R
import page1, page2, page3

CHROME = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
MODS = {1: page1, 2: page2, 3: page3}
TMP = os.environ.get("TEMP", ".")


def one(n):
    pg = MODS[n].build()
    k = pg.rfind("</div>")
    pg = pg[:k] + R.foot(n) + pg[k:]
    doc = ("<!DOCTYPE html><html><head><meta charset='utf-8'><title>t</title>"
           "<style>%s</style></head><body>%s</body></html>" % (R.CSS, pg))
    h = os.path.join(os.path.abspath("."), "_p%d.html" % n)
    io.open(h, "w", encoding="utf-8").write(doc)
    d = os.path.join(TMP, "_p%d.pdf" % n)
    if os.path.exists(d):
        os.remove(d)
    subprocess.run([CHROME, "--headless", "--disable-gpu", "--no-pdf-header-footer",
                    "--print-to-pdf=" + d, h], capture_output=True, timeout=180)
    pdf = pymupdf.open(d)
    cnt = pdf.page_count
    # ink extent on page 1, and spill on any continuation page
    def ink(p):
        top, bot = p.rect.height, 0.0
        for b in p.get_text("blocks"):
            top, bot = min(top, b[1]), max(bot, b[3])
        return (bot - top) if bot > 0 else 0.0
    first = ink(pdf[0])
    rest = sum(ink(pdf[i]) for i in range(1, cnt))
    H = pdf[0].rect.height
    pdf.close()
    os.remove(h)
    return cnt, round(first, 1), round(rest, 1), round(100.0 * first / H, 1)


if __name__ == "__main__":
    which = [int(x) for x in sys.argv[1:]] or [1, 2, 3]
    for n in which:
        cnt, first, rest, pct = one(n)
        flag = "OK" if cnt == 1 else "SPILL %.0fpt onto %d more" % (rest, cnt - 1)
        print("page %d: %d pdf page(s)  fill %.1f%%  %s" % (n, cnt, pct, flag))
