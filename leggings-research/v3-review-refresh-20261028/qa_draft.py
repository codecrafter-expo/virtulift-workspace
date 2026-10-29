# -*- coding: utf-8 -*-
"""Verify the REAL draft theme in a browser, against the real live theme.

    python qa_draft.py

The package's qa.py patches the response locally and never loads a theme, so it cannot
tell you the draft works. This loads the draft by preview_theme_id and compares it with
the published theme loaded the same way.
"""
import json, io, os, sys
sys.path.insert(0, r"C:\Users\keita\OneDrive\Desktop\celeste-qa-ua")
import celeste_qa_ua  # noqa: F401  - every store request goes out as CelesteQAbot
from playwright.sync_api import sync_playwright

ROOT = os.path.dirname(os.path.abspath(__file__))
DRAFT, LIVE = "146796412979", "146022301747"
HANDLE = "ultrasculpt-high-waisted-tummy-control-leggings-v3-0"
ORIGINS = ["https://celestelamour.com", "https://5k20rb-1r.myshopify.com"]

selected = json.load(io.open(os.path.join(ROOT, "selected-reviews.json"),
                             encoding="utf-8"))
EXPECTED = [r["review_id"] for r in selected]
EXPECTED_IMGS = sum(1 for r in selected for k in r if k.startswith("image_"))

CARDS = """() => [...document.querySelectorAll('[data-cr-review]')].map(e => ({
  id: e.dataset.reviewId, date: e.dataset.date,
  text: (e.querySelector('.cr-body') || {}).textContent || '',
  imgs: [...e.querySelectorAll('img')].map(i => i.currentSrc || i.src)
}))"""


def grab(ctx, origin, theme, width):
    pg = ctx.new_page()
    url = "%s/products/%s?preview_theme_id=%s&no_popup=1" % (origin, HANDLE, theme)
    last = None
    for _ in range(3):
        try:
            pg.goto(url, wait_until="domcontentloaded", timeout=90000)
            pg.wait_for_function(
                "document.querySelectorAll('[data-cr-review]').length >= 300",
                timeout=60000)
            break
        except Exception as e:
            last = e
    else:
        raise RuntimeError("could not load %s: %s" % (url, type(last).__name__))
    served = pg.evaluate("() => (window.Shopify && Shopify.theme) "
                         "? String(Shopify.theme.id) : null")
    return pg, served


def main():
    out = {"draftThemeId": DRAFT, "liveThemeId": LIVE,
           "expectedFirstTen": EXPECTED, "expectedPhotoCount": EXPECTED_IMGS}
    shots = os.path.join(ROOT, "qa-draft")
    os.makedirs(shots, exist_ok=True)
    ok = True

    with sync_playwright() as p:
        br = p.chromium.launch()

        # which origin will serve us at all?
        origin = None
        for o in ORIGINS:
            try:
                ctx = br.new_context(viewport={"width": 1440, "height": 1000})
                pg, served = grab(ctx, o, DRAFT, 1440)
                origin = o
                print("origin %s -> served theme %s" % (o, served))
                pg.close(); ctx.close()
                break
            except Exception as e:
                print("origin %s unusable: %s" % (o, e))
                try: ctx.close()
                except Exception: pass
        if not origin:
            raise SystemExit("no origin would serve the preview")
        out["origin"] = origin

        # baseline: the published theme
        ctx = br.new_context(viewport={"width": 1440, "height": 1000})
        pg, served_live = grab(ctx, origin, LIVE, 1440)
        base = pg.evaluate(CARDS)
        pg.close(); ctx.close()
        out["liveServedThemeId"] = served_live
        print("baseline from live: %d cards" % len(base))
        base_by_id = {r["id"]: r for r in base}

        for label, w, h in [("desktop", 1440, 1000), ("mobile", 390, 844)]:
            ctx = br.new_context(viewport={"width": w, "height": h},
                                 is_mobile=(w < 768), has_touch=(w < 768))
            pg, served = grab(ctx, origin, DRAFT, w)
            data = pg.evaluate(CARDS)
            r = {"servedThemeId": served, "count": len(data)}

            first = [c["id"] for c in data[:10]]
            r["firstTenMatches"] = first == EXPECTED
            r["firstTen"] = first
            r["allDates2026"] = all((c["date"] or "").startswith("2026-")
                                    for c in data[:10])
            r["dates"] = [c["date"] for c in data[:10]]

            retained = [c for c in data if c["id"] not in EXPECTED]
            r["retainedCount"] = len(retained)
            drifted = [c["id"] for c in retained
                       if c["id"] in base_by_id and c != base_by_id[c["id"]]]
            r["retainedUnchanged"] = not drifted
            r["retainedDrifted"] = drifted[:5]

            # images: they are lazy, so force the first ten eager and wait
            pg.evaluate("() => [...document.querySelectorAll('[data-cr-review]')]"
                        ".slice(0,10).forEach(e => e.querySelectorAll('img')"
                        ".forEach(i => { i.loading = 'eager'; }))")
            pg.evaluate("() => document.querySelector('.section-celeste-product-reviews')"
                        "?.scrollIntoView()")
            pg.wait_for_timeout(5000)
            img = pg.evaluate("""() => {
              const els = [...document.querySelectorAll('[data-cr-review]')].slice(0,10);
              const imgs = els.flatMap(e => [...e.querySelectorAll('img')]);
              return {total: imgs.length,
                      loaded: imgs.filter(i => i.complete && i.naturalWidth > 0).length,
                      broken: imgs.filter(i => i.complete && i.naturalWidth === 0)
                                .map(i => i.currentSrc || i.src).slice(0, 6)};
            }""")
            r["photos"] = img
            r["allPhotosLoaded"] = img["total"] > 0 and img["loaded"] == img["total"]
            r["noAmazonLinks"] = pg.locator('a[href*="amazon"]').count() == 0
            r["noOverflow"] = not pg.evaluate(
                "document.documentElement.scrollWidth > window.innerWidth + 1")

            good = all([r["firstTenMatches"], r["allDates2026"],
                        r["retainedCount"] == 290, r["retainedUnchanged"],
                        r["allPhotosLoaded"], r["noAmazonLinks"], r["noOverflow"],
                        str(served) == DRAFT])
            if not good:
                ok = False
            r["pass"] = good
            out[label] = r

            pg.screenshot(path=os.path.join(shots, "%s.png" % label), full_page=False)
            print("\n%s %s  served=%s cards=%d first10=%s dates2026=%s "
                  "retained=%d unchanged=%s photos=%d/%d amazonLinks=%s overflow=%s"
                  % ("OK  " if good else "FAIL", label, served, len(data),
                     r["firstTenMatches"], r["allDates2026"], r["retainedCount"],
                     r["retainedUnchanged"], img["loaded"], img["total"],
                     not r["noAmazonLinks"], not r["noOverflow"]))
            if img["broken"]:
                print("     broken images: %s" % img["broken"])
            pg.close(); ctx.close()
        br.close()

    out["pass"] = ok
    io.open(os.path.join(shots, "results.json"), "w", encoding="utf-8",
            newline="\n").write(json.dumps(out, indent=2, ensure_ascii=False) + "\n")
    print("\n%s" % ("PASS" if ok else "FAIL"))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
