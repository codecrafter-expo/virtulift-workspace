"""ADVERSARIAL re-check of the length-aware inseam claim. Read-only."""
import celeste_qa_ua  # noqa: F401
import asyncio, json, os, sys
from playwright.async_api import async_playwright

QA = "(compatible; CelesteQAbot/1.0; +https://celestelamour.com/robots.txt)"
UA_D = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/141.0.0.0 Safari/537.36 " + QA)
UA_M = ("Mozilla/5.0 (iPhone; CPU iPhone OS 17_5 like Mac OS X) AppleWebKit/605.1.15 "
        "(KHTML, like Gecko) Version/17.5 Mobile/15E148 Safari/604.1 " + QA)
PAGES = {
 "pack_live": "https://celestelamour.com/products/ultrasculpt-high-rise-pocket-legging-packs?no_popup=1",
 "plus_live": "https://celestelamour.com/products/hl-high-waisted-side-pocket-plus-size-shaping-training-7-8-leggings?no_popup=1",
 "boot_live": "https://celestelamour.com/products/celeste-socinched-high-waisted-tummy-control-side-pocket-shaping-yoga-ultrasculpt-slight-flare-leggings-10-642?no_popup=1",
}
EXTRACT = r"""() => {
  const out = {theme: window.Shopify && Shopify.theme && {id:Shopify.theme.id, role:Shopify.theme.role}};
  // 1. any JSON script tag that looks like a size chart
  out.json_scripts = [];
  for (const s of document.querySelectorAll('script[type="application/json"]')) {
    const t = (s.textContent||'');
    if (/inseam|outseam|size_chart|body_measurements/i.test(t)) {
      out.json_scripts.push({id:s.id, cls:s.className, bytes:t.length, text:t});
    }
  }
  // 2. visible occurrences of inseam/outseam numbers in rendered text
  out.inseam_text_nodes = [];
  const w = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
  let n; while ((n = w.nextNode())) {
    const t = (n.nodeValue||'').trim();
    if (/inseam|outseam/i.test(t) && t.length < 400) {
      const el = n.parentElement;
      out.inseam_text_nodes.push({text:t, tag:el&&el.tagName, cls:el&&el.className,
        visible: !!(el && el.offsetParent)});
    }
  }
  // 3. length / size toggles present in DOM
  const grab = sel => Array.from(document.querySelectorAll(sel)).map(e=>({
     tag:e.tagName, cls:String(e.className).slice(0,120),
     txt:(e.textContent||'').trim().slice(0,80), vis:!!e.offsetParent}));
  out.length_controls = grab("[data-length], [class*='length'], [name*='Length'], [data-option-name='Length']").slice(0,40);
  out.sizechart_triggers = grab("[class*='size-chart'],[id*='size-chart'],[class*='sizechart'],[data-size-chart]").slice(0,40);
  // 4. any element mentioning "2\"" / compare-popup copy
  out.compare_copy = [];
  for (const e of document.querySelectorAll('*')) {
    const t=(e.childElementCount===0)?(e.textContent||'').trim():'';
    if (t && /\b2\s*(in|")\s*(shorter|longer)|shorter|longer\b/i.test(t) && t.length<220)
      out.compare_copy.push({txt:t, cls:String(e.className).slice(0,100), vis:!!e.offsetParent});
  }
  return out;
}"""

async def main():
    res = {}
    async with async_playwright() as pw:
        b = await pw.chromium.launch(headless=True)
        for key, url in PAGES.items():
            for vpname, vp in (("d", dict(viewport={"width":1440,"height":900}, user_agent=UA_D)),
                               ("m", dict(viewport={"width":390,"height":844}, device_scale_factor=2,
                                          is_mobile=True, has_touch=True, user_agent=UA_M))):
                ctx = await b.new_context(**vp); pg = await ctx.new_page()
                try:
                    await pg.goto(url, wait_until="domcontentloaded", timeout=90000)
                    await pg.wait_for_timeout(6000)
                    d = await pg.evaluate(EXTRACT)
                    d["url"] = url
                    res[key + "_" + vpname] = d
                    th = d.get("theme")
                    print(key, vpname, "theme", th, "json_scripts", len(d["json_scripts"]),
                          "inseam_nodes", len(d["inseam_text_nodes"]),
                          "len_ctrls", len(d["length_controls"]),
                          "sc_triggers", len(d["sizechart_triggers"]))
                except Exception as e:
                    res[key+"_"+vpname] = {"error": repr(e)[:300]}
                    print(key, vpname, "ERROR", repr(e)[:200])
                await ctx.close()
        await b.close()
    dest = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data","research","adv_sizechart_probe.json")
    json.dump(res, open(dest,"w",encoding="utf-8"), indent=1)
    print("WROTE", dest)
asyncio.run(main())
