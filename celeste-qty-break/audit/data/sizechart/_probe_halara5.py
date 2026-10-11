"""Does Halara render a Size Guide (fit matrix) on product 163228 - the straight UltraSculpt
training legging that matches Celeste's straight pack? Direct API for every length group, plus the
rendered modal. halara.com is not a Celeste host -> no CelesteQAbot tag."""
import asyncio, json, os, gzip, urllib.request, urllib.parse

OUT = os.path.dirname(os.path.abspath(__file__))
UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) "
      "Chrome/141.0.0.0 Safari/537.36")
PIDS = {"straight_163228": 163228, "plus_187337": 187337, "bootcut_303582": 303582}
GROUPS = {163228: ["7/8 Length", "Full Length", "undefined", ""],
          187337: ["7/8 Length", "Full Length", "undefined"],
          303582: ["Regular", "undefined"]}


def api(pid, grp):
    u = ("https://api-proxy.halara.com/mall-goods-rest/api/v1/sizeChart?productId=%d"
         "&bodyInseam=%s&productInseam=%s" % (pid, urllib.parse.quote(grp), urllib.parse.quote(grp)))
    req = urllib.request.Request(u, headers={"User-Agent": UA, "Accept": "application/json",
                                             "Accept-Encoding": "gzip", "Origin": "https://www.halara.com",
                                             "Referer": "https://www.halara.com/"})
    with urllib.request.urlopen(req, timeout=40) as r:
        raw = r.read()
        if r.headers.get("Content-Encoding") == "gzip":
            raw = gzip.decompress(raw)
        j = json.loads(raw.decode("utf-8", "replace"))
    d = j.get("data")
    if isinstance(d, dict) and "data" in d:
        d = d["data"]
    return u, d


async def modal_dom(url):
    from playwright.async_api import async_playwright
    async with async_playwright() as pw:
        b = await pw.chromium.launch(headless=True)
        ctx = await b.new_context(viewport={"width": 1440, "height": 900})
        pg = await ctx.new_page()
        await pg.goto(url, wait_until="domcontentloaded", timeout=120000)
        await pg.wait_for_timeout(8000)
        opened = False
        for sel in ["button:has-text('Size Chart')", "text=Size Chart"]:
            try:
                await pg.locator(sel).first.click(timeout=6000)
                opened = True
                break
            except Exception:
                pass
        await pg.wait_for_timeout(4000)
        out = await pg.evaluate("""() => {
            const heads = [...document.querySelectorAll('div,h2,h3,span,p')]
              .map(e => (e.childElementCount === 0 ? (e.textContent||'').trim() : ''))
              .filter(t => t && t.length < 40);
            const uniq = [...new Set(heads)];
            const tables = [...document.querySelectorAll('table')].map(t => ({
              rows: t.rows.length,
              header: [...(t.rows[0]?.cells||[])].map(c => c.textContent.trim()),
              header2: [...(t.rows[1]?.cells||[])].map(c => c.textContent.trim()).slice(0,13),
              first: [...(t.rows[1]?.cells||[])].map(c => c.textContent.trim()).slice(0,13)
            }));
            return {sections: uniq.filter(t => /Size Guide|Body Measurements|Product Measurements|Model Fit|How To Measure/i.test(t)), tables};
        }""")
        await b.close()
        return {"opened": opened, **out}


async def main():
    res = {"_source": "halara.com 2026-10-08. Not a Celeste host, so no CelesteQAbot tag applies.",
           "api": {}, "modal": {}}
    for name, pid in PIDS.items():
        res["api"][name] = []
        for grp in GROUPS[pid]:
            try:
                u, d = api(pid, grp)
            except Exception as e:
                res["api"][name].append({"group": grp, "error": repr(e)[:200]})
                continue
            res["api"][name].append({
                "group": grp, "url": u, "sizeGuideType": d.get("sizeGuideType"),
                "sizeGroup": d.get("sizeGroup"),
                "bodySizeGuide_rows": len(d.get("bodySizeGuide") or []),
                "bodySizeGuide": d.get("bodySizeGuide"),
                "inBodySizeGuideSort": d.get("inBodySizeGuideSort"),
                "cmBodySizeGuideSort": d.get("cmBodySizeGuideSort"),
            })
    res["modal"]["straight_163228"] = await modal_dom(
        "https://www.halara.com/products/everyday-leggings-high-rise-full-length-side-pocket")
    with open(os.path.join(OUT, "halara_matrix_probe.json"), "w", encoding="utf-8") as f:
        json.dump(res, f, indent=1, ensure_ascii=False)
    for name, rows in res["api"].items():
        for r in rows:
            print(name, "| group=%r" % r.get("group"), "| type=", r.get("sizeGuideType"),
                  "| matrix rows=", r.get("bodySizeGuide_rows"), r.get("error", ""))
    print("MODAL straight:", json.dumps(res["modal"]["straight_163228"], ensure_ascii=False)[:2500])


asyncio.run(main())
