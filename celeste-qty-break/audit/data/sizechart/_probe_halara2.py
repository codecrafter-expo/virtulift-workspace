"""Find the Halara straight UltraSculpt legging product id, then pull its size chart.
halara.com is not a Celeste host -> no CelesteQAbot tag (global instruction)."""
import asyncio, json, os, re, sys

OUT = os.path.dirname(os.path.abspath(__file__))
TERMS = ["UltraSculpt Leggings", "UltraSculpt"]


async def main():
    from playwright.async_api import async_playwright
    res = {"_source": "halara.com via headless Chromium. Not a Celeste host, no QA UA tag.",
           "searches": [], "api_calls": []}
    async with async_playwright() as pw:
        b = await pw.chromium.launch(headless=True)
        ctx = await b.new_context(viewport={"width": 1440, "height": 900})
        pg = await ctx.new_page()
        seen = []
        pg.on("request", lambda r: seen.append(r.url) if "api-proxy.halara.com" in r.url else None)
        for t in TERMS:
            url = "https://www.halara.com/search?keyword=" + t.replace(" ", "%20")
            try:
                await pg.goto(url, wait_until="domcontentloaded", timeout=90000)
                await pg.wait_for_timeout(6000)
                hits = await pg.evaluate("""() => [...document.querySelectorAll('a[href*="/products/"]')]
                    .map(a => ({href: a.getAttribute('href'), text: (a.innerText||'').trim().slice(0,160)}))
                    .filter((v,i,arr) => arr.findIndex(x=>x.href===v.href)===i).slice(0,40)""")
            except Exception as e:
                hits = [{"error": repr(e)[:200]}]
            res["searches"].append({"term": t, "url": url, "hits": hits})
        res["api_calls"] = sorted(set(seen))[:60]
        await b.close()
    with open(os.path.join(OUT, "_probe_halara2.json"), "w", encoding="utf-8") as f:
        json.dump(res, f, indent=1, ensure_ascii=False)
    print(json.dumps(res, indent=1, ensure_ascii=False)[:6000])


asyncio.run(main())
