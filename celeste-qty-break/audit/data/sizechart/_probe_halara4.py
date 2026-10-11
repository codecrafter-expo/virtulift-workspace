"""Pull the Halara size-chart payloads (incl. the Height x Weight fit matrix) for the garments that
match Celeste's two pack pages. halara.com is not a Celeste host -> no CelesteQAbot tag.

Writes audit/data/sizechart/halara_matrix_raw.json
"""
import asyncio, json, os

OUT = os.path.dirname(os.path.abspath(__file__))
PDPS = {
    # candidate for Celeste STRAIGHT pack (donor handle ultrasculpt-everyday-legging-b2g1f-49-95)
    "straight_candidate": "https://www.halara.com/products/everyday-leggings-high-rise-full-length-side-pocket",
    # the plus donor's Halara original (productId 187337 per the earlier teardown)
    "plus": "https://www.halara.com/products/High-Waisted-Side-Pocket-Plus-Size-Shaping-Training-7-8-Leggings",
    # control: the bootcut, already known to ship a 5-row matrix
    "bootcut_control": "https://www.halara.com/products/SoCinched-High-Waisted-Tummy-Control-Side-Pocket-Shaping-Yoga-UltraSculpt-Slight-Flare-Leggings-10-642",
}


def unwrap(j):
    d = j.get("data") if isinstance(j, dict) else None
    if isinstance(d, dict) and "data" in d:
        return d["data"]
    return d


async def one(pg, url):
    got = {}

    async def on_resp(r):
        u = r.url
        if "api-proxy.halara.com" not in u:
            return
        for tag in ("api/v1/sizeChart", "sizeMeasurements", "rec/sizeChart"):
            if tag in u:
                try:
                    got.setdefault(tag, []).append({"url": u.split("&hash=")[0], "body": unwrap(await r.json())})
                except Exception as e:
                    got.setdefault(tag, []).append({"url": u.split("&hash=")[0], "error": repr(e)[:160]})

    pg.on("response", on_resp)
    await pg.goto(url, wait_until="domcontentloaded", timeout=120000)
    await pg.wait_for_timeout(9000)
    title = await pg.title()
    h1 = await pg.evaluate("() => { const h = document.querySelector('h1'); return h ? h.innerText.trim() : null; }")
    return {"url": url, "title": title, "h1": h1, "api": got}


async def main():
    from playwright.async_api import async_playwright
    res = {"_source": "halara.com, headless Chromium, captured %s" % "2026-10-08",
           "_note": "halara.com is not a Celeste host, so the CelesteQAbot UA rule does not apply.",
           "products": {}}
    async with async_playwright() as pw:
        b = await pw.chromium.launch(headless=True)
        for key, url in PDPS.items():
            ctx = await b.new_context(viewport={"width": 1440, "height": 900})
            pg = await ctx.new_page()
            try:
                res["products"][key] = await one(pg, url)
            except Exception as e:
                res["products"][key] = {"url": url, "error": repr(e)[:300]}
            await ctx.close()
        await b.close()
    with open(os.path.join(OUT, "halara_matrix_raw.json"), "w", encoding="utf-8") as f:
        json.dump(res, f, indent=1, ensure_ascii=False)
    for k, v in res["products"].items():
        print("=====", k, "|", v.get("h1"), "|", v.get("error", ""))
        for tag, calls in (v.get("api") or {}).items():
            for c in calls:
                body = c.get("body")
                if tag == "api/v1/sizeChart" and isinstance(body, dict):
                    print("  ", tag, c["url"][-90:])
                    print("     keys:", sorted(body.keys()))
                    print("     sizeGuideType:", body.get("sizeGuideType"))
                    fm = body.get("sizeGuide") or body.get("fitMatrix") or body.get("recommendSize")
                    print("     guide-ish keys:", [x for x in body if "uide" in x or "atrix" in x or "ecommend" in x])
                else:
                    print("  ", tag, c["url"][-70:], "->", (sorted(body.keys()) if isinstance(body, dict) else type(body).__name__))


asyncio.run(main())
