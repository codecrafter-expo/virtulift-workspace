# -*- coding: utf-8 -*-
"""Does the bag now read right? Measured, not assumed.

Checks the two things the owner reported, on a phone-sized viewport matching their
screenshot: the line name no longer carries the offer, and the badge and "Remove bundle"
sit on ONE line - which is a geometry question, so it compares their boxes rather than
just finding both in the DOM.
"""
import json, os, sys, time

sys.path.insert(0, r"C:\Users\keita\OneDrive\Desktop\celeste-qa-ua")
import celeste_qa_ua  # noqa: F401
sys.path.insert(0, r"C:\Users\keita\OneDrive\Desktop\celeste-pdp-rebuild\tools")
from shopify_api import gql
from playwright.sync_api import sync_playwright

GID = "gid://shopify/Product/8057659490355"
HANDLE = "ultrasculpt-high-waisted-tummy-control-leggings-v10-0"
BASE = "https://5k20rb-1r.myshopify.com"
V = """query($id:ID!,$cur:String){ product(id:$id){ variants(first:100, after:$cur){
  nodes{ id availableForSale selectedOptions{ name value } }
  pageInfo{ hasNextPage endCursor } } } }"""
vs, cur = [], None
while True:
    d = gql(V, {"id": GID, "cur": cur})["product"]["variants"]
    vs += d["nodes"]
    if not d["pageInfo"]["hasNextPage"]:
        break
    cur = d["pageInfo"]["endCursor"]
opt = lambda v, n: next((o["value"] for o in v["selectedOptions"] if o["name"] == n), "")
pool = [v for v in vs if v["availableForSale"]
        and opt(v, "Color") == "Black" and opt(v, "Length") == "7/8 Length"]

out = []
with sync_playwright() as p:
    br = p.chromium.launch()
    for tier in (2,):
        ctx = br.new_context(viewport={"width": 390, "height": 844},
                             is_mobile=True, has_touch=True, device_scale_factor=2)
        pg = ctx.new_page()
        pg.goto(BASE + "/products/" + HANDLE + "?no_popup=1",
                wait_until="domcontentloaded", timeout=90000)
        pg.wait_for_timeout(3500)
        bid = "rowchk-%d-%d" % (tier, int(time.time() * 1000))
        items = [{"id": int(v["id"].split("/")[-1]), "quantity": 1, "properties": {
            "_clx_v10_bundle": bid, "_clx_v10_tier": str(tier), "_clx_v10_slot": str(s),
            "_sb_set": bid, "_sb_pair": str(s + 1),
            "_sb_name": "UltraSculpt Leggings", "_sb_cmp": "6495"}}
            for s, v in enumerate([pool[j % len(pool)] for j in range(tier * 2)])]
        status = pg.evaluate("""async (items) => {
          await fetch('/cart/clear.js', {method:'POST'});
          const r = await fetch('/cart/add.js', {method:'POST',
            headers:{'Content-Type':'application/json'}, body: JSON.stringify({items})});
          return r.status; }""", items)
        pg.goto(BASE + "/cart?no_popup=1", wait_until="domcontentloaded", timeout=90000)
        pg.wait_for_timeout(5000)
        info = pg.evaluate("""() => {
          const rows=[...document.querySelectorAll('.sb-line')];
          const seen=rows.map(row=>{
            const t=row.querySelector('.sb-line__tag');
            const rm=row.querySelector('.sb-line__rm');
            const nm=row.querySelector('.sb-line__title, .sb-line__name, h3, h4');
            const box=e=>{const b=e.getBoundingClientRect();
                          return {t:Math.round(b.top),b:Math.round(b.bottom),
                                  l:Math.round(b.left),r:Math.round(b.right)};};
            return {
              name:(nm?nm.textContent:'').replace(/\s+/g,' ').trim().slice(0,70),
              free: row.classList.contains('sb-line--free'),
              tag: t?t.textContent.trim():null,
              tagBox: t?box(t):null, rmBox: rm?box(rm):null,
              rmText: rm?rm.textContent.trim():null};});
          return {rows:seen,
                  anySuffix: seen.some(r=>/Buy\s*\d+\s*,\s*Get/i.test(r.name))};
        }""")
        for r in info["rows"]:
            if r["tagBox"] and r["rmBox"]:
                # same line = their vertical centres agree within a few px
                tc = (r["tagBox"]["t"] + r["tagBox"]["b"]) / 2
                rc = (r["rmBox"]["t"] + r["rmBox"]["b"]) / 2
                r["sameLine"] = abs(tc - rc) <= 6
                r["rmIsRight"] = r["rmBox"]["l"] >= r["tagBox"]["r"] - 1
        free = [r for r in info["rows"] if r.get("tag")]
        good = (status == 200 and not info["anySuffix"] and free
                and all(r.get("sameLine") and r.get("rmIsRight") for r in free))
        print("\ntier %d   add=%s   rows=%d   offer-suffix-in-name=%s"
              % (tier, status, len(info["rows"]), info["anySuffix"]))
        for r in info["rows"]:
            print("   %-28s free=%-5s tag=%-20s %s"
                  % (r["name"][:28], r["free"], r["tag"] or "-",
                     ("sameLine=%s rightOfTag=%s" % (r.get("sameLine"), r.get("rmIsRight")))
                     if r.get("tag") else ("rm=%s" % r["rmText"])))
        print("   => %s" % ("PASS" if good else "FAIL"))
        out.append({"tier": tier, "add": status, "pass": bool(good), "rows": info["rows"]})
        pg.screenshot(path="bagrow-tier%d.png" % tier, full_page=False)
        pg.evaluate("fetch('/cart/clear.js',{method:'POST'})")
        ctx.close()
        time.sleep(20)
    br.close()
with open("bagrow-verify.json", "w", encoding="utf-8", newline="\n") as f:
    f.write(json.dumps(out, indent=2) + "\n")
print("\nVERDICT: %s" % ("PASS" if out and all(o["pass"] for o in out) else "see above"))
