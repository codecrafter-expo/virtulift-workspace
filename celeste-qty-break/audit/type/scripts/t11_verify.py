"""Verify the recommended @font-face compensation in my OWN page (no TC/Shopify loads):
widths vs TC for all 93 strings, baseline placement vs TC for 18 size/line-height combos, specimen panels."""
import celeste_qa_ua  # noqa: F401  -- tags store requests as CelesteQAbot so Shopify files test runs as bots
import asyncio, json, os, re, sys, urllib.request
import numpy as np
from playwright.async_api import async_playwright
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from metrics_js import METRICS_JS, GLYPHS, REF, PANGRAM
from specimen import panel_html, PANEL_JS, BASELINE_JS, COMBOS

HERE = os.path.dirname(os.path.abspath(__file__))
D = r"C:/Users/keita/OneDrive/Desktop/celeste-qty-break/audit/data/type"
SH = r"C:/Users/keita/OneDrive/Desktop/celeste-qty-break/audit/shots/type"
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/141.0.0.0 Safari/537.36"

tc = json.load(open(os.path.join(D, "tc_font_metrics.json"), encoding="utf-8"))
R = json.load(open(os.path.join(D, "font_ranking.json"), encoding="utf-8"))
cands = {c["name"]: c for c in json.load(open(os.path.join(D, "cand_metrics.json"), encoding="utf-8")) if "alias" in c}
specs = json.load(open(os.path.join(D, "tc_specs.json"), encoding="utf-8"))
use = [s for s in specs if len(re.sub(r"\s", "", s["text"])) >= 3]

# Sk-Modernist vertical metrics (hhea == OS/2 win values; read from the served font's tables)
TC_V = {400: (1974 / 2048, 441 / 2048), 700: (2048 / 2048, 591 / 2048)}


def gf_faces(query):
    css = urllib.request.urlopen(urllib.request.Request("https://fonts.googleapis.com/css2?family=" + query + "&display=swap",
                                                         headers={"User-Agent": UA}), timeout=30).read().decode()
    return {sub: (re.search(r"url\((.*?)\)", b).group(1), re.search(r"unicode-range: (.*?);", b).group(1))
            for sub, b in re.findall(r"/\* ([\w-]+) \*/\s*@font-face \{(.*?)\}", css, re.S)}


def face_css(family, url, urange, weight, sa=None, asc=None, desc=None):
    extra = ""
    if sa: extra += " size-adjust: %.2f%%;" % sa
    if asc is not None: extra += " ascent-override: %.2f%%; descent-override: %.2f%%; line-gap-override: 0%%;" % (asc * 100, desc * 100)
    return ("@font-face { font-family: '%s'; font-style: normal; font-weight: %d; font-display: block; src: url(%s) format('woff2'); unicode-range: %s;%s }"
            % (family, weight, url, urange, extra))


async def main():
    fig = gf_faces("Figtree:wght@300..900")
    url, ur = fig["latin"]
    json.dump(fig, open(os.path.join(D, "figtree_gstatic.json"), "w"), indent=1)
    fr = [r for r in R["ranking"] if r["name"] == "Figtree"][0]
    sa4, sa7 = fr["size_adjust"]["400"]["size_adjust"], fr["size_adjust"]["700"]["size_adjust"]
    variants = {
        "Fig": [],
        "FigSA": [(400, 101.0, None, None), (700, 101.0, None, None)],
        "FigA": [(400, 101.0, *TC_V[400]), (700, 101.0, *TC_V[700])],                       # overrides as-is
        "FigB": [(400, 101.0, TC_V[400][0] / 1.01, TC_V[400][1] / 1.01), (700, 101.0, TC_V[700][0] / 1.01, TC_V[700][1] / 1.01)],  # overrides / size-adjust
        "FigO": [(400, None, *TC_V[400]), (700, None, *TC_V[700])],                       # overrides, no size-adjust
    }
    css = []
    for fam, faces in variants.items():
        if not faces:
            css += [face_css(fam, url, ur, w) for w in (400, 700)]
        for (w, sa, a, d) in faces:
            css.append(face_css(fam, url, ur, w, sa, a, d))
    for name in ("DM Sans", "Albert Sans", "Overpass", "Funnel Sans"):
        css += cands[name]["faces_css"]
    html = "<!doctype html><html><head><meta charset=utf-8><style>%s body{margin:0;background:#fff}</style></head><body></body></html>" % "\n".join(css)
    run = [dict({k: s[k] for k in ("text", "fs", "fw", "ffs", "fvn", "kern")}, id=s["id"], ls=s["ls"]) for s in use]
    out = {"figtree_gstatic": fig, "size_adjust_minimax": [sa4, sa7], "variants": {}}
    async with async_playwright() as pw:
        b = await pw.chromium.launch(headless=True)
        ctx = await b.new_context(viewport={"width": 1440, "height": 1400}, device_scale_factor=2, user_agent=UA)
        pg = await ctx.new_page()
        await pg.set_content(html, wait_until="load")
        fams = list(variants) + [cands[n]["alias"] for n in ("DM Sans", "Albert Sans", "Overpass", "Funnel Sans")]
        for fam in fams:
            m = await pg.evaluate(METRICS_JS, [fam, [400, 700], run, GLYPHS, REF, PANGRAM, {"strip": False, "precise": False}])
            bl = await pg.evaluate(BASELINE_JS, [fam, COMBOS])
            errs = np.array([m["specs"][s["id"]] / tc["specs"][s["id"]] - 1 for s in use]) * 100
            bdiff = {k: bl[k] - tc["baselines"][k] for k in bl}
            out["variants"][fam] = {"mean": float(np.mean(np.abs(errs))), "p90": float(np.percentile(np.abs(errs), 90)), "max": float(np.max(np.abs(errs))),
                                    "within15": float(np.mean(np.abs(errs) <= 1.5) * 100), "bias": float(np.mean(errs)),
                                    "baseline_diff": bdiff, "baseline_exact": sum(1 for v in bdiff.values() if abs(v) < 0.5),
                                    "errs": {s["id"]: round(float(e), 2) for s, e in zip(use, errs)}}
            print("%-12s mean %.2f p90 %.2f max %.1f within1.5 %3.0f%% bias %+.2f | baselines equal %d/%d %s" % (
                fam, out["variants"][fam]["mean"], out["variants"][fam]["p90"], out["variants"][fam]["max"], out["variants"][fam]["within15"],
                out["variants"][fam]["bias"], out["variants"][fam]["baseline_exact"], len(bdiff), {k: v for k, v in bdiff.items() if abs(v) >= 0.5}))
        # specimen panels
        for fam, title in (("Fig", "Figtree 400/700 (rank 1)"), (cands["Albert Sans"]["alias"], "Albert Sans 400/700 (rank 2)"),
                           (cands["DM Sans"]["alias"], "DM Sans as served now (rank 3)"), ("FigO", "Figtree + recommended @font-face")):
            await pg.evaluate(PANEL_JS, panel_html(fam, title))
            await pg.wait_for_timeout(300)
            await pg.locator("#clx-type-panel").screenshot(path=os.path.join(SH, "specimen_%s.png" % fam))
        await b.close()
    json.dump(out, open(os.path.join(D, "verify_compensation.json"), "w", encoding="utf-8"), indent=1)

asyncio.run(main())
