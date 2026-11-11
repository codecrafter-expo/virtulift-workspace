# -*- coding: utf-8 -*-
"""Measure the thumbnail in a real bag: box ratio, image ratio, and any letterbox."""
import json, sys, time
sys.path.insert(0, r"C:\Users\keita\OneDrive\Desktop\celeste-qa-ua")
import celeste_qa_ua  # noqa: F401
sys.path.insert(0, r"C:\Users\keita\OneDrive\Desktop\celeste-pdp-rebuild\tools")
from shopify_api import gql
from playwright.sync_api import sync_playwright

GID, HANDLE = "gid://shopify/Product/8057659490355", \
    "ultrasculpt-high-waisted-tummy-control-leggings-v10-0"
BASE = "https://celestelamour.com"
V = """query($id:ID!){ product(id:$id){ variants(first:30){ nodes{ id availableForSale
  selectedOptions{ name value } } } } }"""
vs = gql(V, {"id": GID})["product"]["variants"]["nodes"]
opt = lambda v, n: next((o["value"] for o in v["selectedOptions"] if o["name"] == n), "")
pool = [v for v in vs if v["availableForSale"] and opt(v, "Color") == "Black"
        and opt(v, "Length") == "7/8 Length"]
with sync_playwright() as p:
    br = p.chromium.launch()
    ctx = br.new_context(viewport={"width": 390, "height": 844}, is_mobile=True,
                         has_touch=True, device_scale_factor=2)
    pg = ctx.new_page()
    pg.goto(BASE + "/products/" + HANDLE + "?no_popup=1",
            wait_until="domcontentloaded", timeout=90000)
    pg.wait_for_timeout(3000)
    bid = "thumb-%d" % int(time.time() * 1000)
    items = [{"id": int(v["id"].split("/")[-1]), "quantity": 1, "properties": {
        "_clx_v10_bundle": bid, "_clx_v10_tier": "1", "_clx_v10_slot": str(s),
        "_sb_set": bid, "_sb_pair": str(s + 1), "_sb_name": "UltraSculpt Leggings",
        "_sb_cmp": "6495"}} for s, v in enumerate([pool[j % len(pool)] for j in range(2)])]
    st = pg.evaluate("""async (items)=>{ await fetch('/cart/clear.js',{method:'POST'});
      const r=await fetch('/cart/add.js',{method:'POST',
        headers:{'Content-Type':'application/json'},body:JSON.stringify({items})});
      return r.status; }""", items)
    pg.goto(BASE + "/cart?no_popup=1", wait_until="domcontentloaded", timeout=90000)
    pg.wait_for_timeout(5000)
    out = pg.evaluate("""()=>[...document.querySelectorAll('.sb-line__img')].map(im=>{
      const b=im.getBoundingClientRect(), cs=getComputedStyle(im);
      const boxR=b.width/b.height, imgR=im.naturalWidth/im.naturalHeight;
      let band=0;
      if(cs.objectFit==='contain') band = imgR>boxR
        ? Math.round((b.height-(b.width/imgR))/2) : 0;
      return {box:Math.round(b.width)+'x'+Math.round(b.height),
              boxRatio:+boxR.toFixed(3), imgRatio:+imgR.toFixed(3),
              fit:cs.objectFit, bandTopBottomPx:band};});""")
    print("add=%s  thumbnails found=%d" % (st, len(out)))
    for i, o in enumerate(out, 1):
        print("  #%d box=%-9s boxRatio=%-6s imgRatio=%-6s fit=%-8s band=%dpx"
              % (i, o["box"], o["boxRatio"], o["imgRatio"], o["fit"],
                 o["bandTopBottomPx"]))
    ok = bool(out) and all(o["fit"] == "cover" and o["bandTopBottomPx"] == 0 for o in out)
    print("\n%s" % ("PASS - no letterbox" if ok else
                    ("FAIL" if out else "NO RESULT (add=%s, cart empty)" % st)))
    if out:
        pg.screenshot(path="thumb-after.png")
    pg.evaluate("fetch('/cart/clear.js',{method:'POST'})")
    br.close()
