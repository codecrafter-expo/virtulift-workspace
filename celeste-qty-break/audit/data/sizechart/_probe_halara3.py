"""From the known Halara bootcut PDP, find the STRAIGHT UltraSculpt sibling (its series / related
products) and record every api-proxy endpoint the page calls. halara.com: no CelesteQAbot tag."""
import asyncio, json, os, re

OUT = os.path.dirname(os.path.abspath(__file__))
BOOT = "https://www.halara.com/products/SoCinched-High-Waisted-Tummy-Control-Side-Pocket-Shaping-Yoga-UltraSculpt-Slight-Flare-Leggings-10-642"


async def main():
    from playwright.async_api import async_playwright
    res = {"_source": "halara.com headless Chromium, no QA UA tag (not a Celeste host)."}
    async with async_playwright() as pw:
        b = await pw.chromium.launch(headless=True)
        ctx = await b.new_context(viewport={"width": 1440, "height": 900})
        pg = await ctx.new_page()
        api = []
        pg.on("request", lambda r: api.append(r.url) if "api-proxy.halara.com" in r.url else None)
        await pg.goto(BOOT, wait_until="domcontentloaded", timeout=120000)
        await pg.wait_for_timeout(9000)
        res["api_calls"] = sorted(set(api))
        res["links"] = await pg.evaluate("""() => [...document.querySelectorAll('a[href*="/products/"]')]
            .map(a => ({href: a.getAttribute('href'), text: (a.innerText||'').trim().slice(0,120)}))
            .filter((v,i,arr)=>arr.findIndex(x=>x.href===v.href)===i).slice(0,80)""")
        # the page's own embedded JSON: look for productId / seriesList / goodsList
        res["next_keys"] = await pg.evaluate("""() => {
            const el = document.getElementById('__NEXT_DATA__');
            if (!el) return null;
            try { const j = JSON.parse(el.textContent); return Object.keys(j.props?.pageProps || {}); } catch(e){ return 'parse-fail'; }
        }""")
        res["series"] = await pg.evaluate("""() => {
            const el = document.getElementById('__NEXT_DATA__');
            if (!el) return null;
            let j; try { j = JSON.parse(el.textContent); } catch(e){ return 'parse-fail'; }
            const out = [];
            const walk = (o, path) => {
              if (!o || typeof o !== 'object' || path.length > 7) return;
              if (Array.isArray(o)) { o.slice(0,40).forEach((v,i)=>walk(v, path.concat(i))); return; }
              if (o.productId && (o.productName || o.goodsName || o.title)) {
                out.push({path: path.join('.'), productId: o.productId, name: o.productName || o.goodsName || o.title, url: o.productUrl || o.url || o.seoUrl || null});
              }
              for (const k of Object.keys(o)) walk(o[k], path.concat(k));
            };
            walk(j, []);
            const seen = new Set(); return out.filter(r => { const k = r.productId + '|' + r.name; if (seen.has(k)) return false; seen.add(k); return true; }).slice(0, 120);
        }""")
        await b.close()
    with open(os.path.join(OUT, "_probe_halara3.json"), "w", encoding="utf-8") as f:
        json.dump(res, f, indent=1, ensure_ascii=False)
    print(json.dumps({k: v for k, v in res.items() if k != "links"}, indent=1, ensure_ascii=False)[:7000])
    print("LINKS sample:", json.dumps(res["links"][:25], indent=1, ensure_ascii=False)[:3000])


asyncio.run(main())
