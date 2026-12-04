# -*- coding: utf-8 -*-
import io, os, re, subprocess, sys
import render_plan as R
import page1, page2, page3

CHROME = r"C:\Program Files\Google\Chrome\Application\chrome.exe"


def html():
    body = []
    for i, mod in enumerate((page1, page2, page3), start=1):
        pg = mod.build()
        pg = pg.replace("</div>", R.foot(i) + "</div>", 1) if False else pg
        # append footer just before the page's closing div
        k = pg.rfind("</div>")
        pg = pg[:k] + R.foot(i) + pg[k:]
        body.append(pg)
    return ("<!DOCTYPE html><html><head><meta charset='utf-8'>"
            "<title>The Build-and-Own Plan</title><style>%s</style></head>"
            "<body>%s</body></html>" % (R.CSS, "\n".join(body)))


def write(path="ai-plan.html"):
    io.open(path, "w", encoding="utf-8").write(html())
    return os.path.abspath(path)


def pdf(src="ai-plan.html", dst="The-AI-Plan.pdf"):
    s, d = os.path.abspath(src), os.path.abspath(dst)
    if os.path.exists(d):
        os.remove(d)
    subprocess.run([CHROME, "--headless", "--disable-gpu",
                    "--no-pdf-header-footer", "--print-to-pdf=" + d, s],
                   capture_output=True, timeout=180)
    return d


def measure(path="The-AI-Plan.pdf"):
    import fitz
    doc = fitz.open(path)
    rows = []
    for i, pg in enumerate(doc, 1):
        top, bot = pg.rect.height, 0.0
        for b in pg.get_text("blocks"):
            top, bot = min(top, b[1]), max(bot, b[3])
        rows.append((i, round(bot - top, 1), round(pg.rect.height, 1),
                     round(100.0 * (bot - top) / pg.rect.height, 1)))
    n = doc.page_count
    txt = "".join(p.get_text() for p in doc)
    doc.close()
    return n, rows, txt


if __name__ == "__main__":
    write()
    p = pdf()
    n, rows, txt = measure(p)
    print("pages:", n)
    for i, used, h, pct in rows:
        print("  p%d  ink %6.1fpt of %.0f  (%.1f%% fill)" % (i, used, h, pct))
    bad = [m for m in re.findall(r"(\d+) / (\d+)", txt) if m[1] != "3"]
    foots = re.findall(r"(\d) / 3", txt)
    print("footers:", foots, "unexpected:", bad)
