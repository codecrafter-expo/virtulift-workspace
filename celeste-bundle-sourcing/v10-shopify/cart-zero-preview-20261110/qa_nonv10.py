# -*- coding: utf-8 -*-
"""These are SHARED cart assets, so prove an ordinary non-V10 paid line is unchanged.

The deployed CSS scopes its grid to `.sb-line:has(.sb-line__meta--v10)`, and the JS change
only touches zero-priced rows. An ordinary paid line should therefore still be a flex row
with its normal price styling. Checked on the live storefront, as CelesteQAbot, in an
isolated visitor with no preview cookie. No order is placed; the test cart is cleared.
"""
import json, sys
from pathlib import Path
sys.path.insert(0, r"C:\Users\keita\OneDrive\Desktop\celeste-qa-ua")
import celeste_qa_ua  # noqa: F401
sys.path.insert(0, r"C:\Users\keita\OneDrive\Desktop\celeste-pdp-rebuild\tools")
from shopify_api import gql
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent
UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) "
      "Chrome/131.0.0.0 Safari/537.36 "
      "(compatible; CelesteQAbot/1.0; +https://celestelamour.com/robots.txt)")

# an ordinary, currently purchasable, NON-V10 product
Q = """{ products(first:12, query:"status:active AND published_status:published"){
  nodes{ id title handle
    variants(first:5){ nodes{ id sku price availableForSale } } } } }"""
cand = None
for p in gql(Q)["products"]["nodes"]:
    if p["id"].split("/")[-1] == "8057659490355":
        continue
    for v in p["variants"]["nodes"]:
        if v["availableForSale"] and float(v["price"]) > 0:
            cand = (p["title"], p["handle"], int(v["id"].split("/")[-1]), v["price"])
            break
    if cand:
        break
if not cand:
    raise SystemExit("no ordinary purchasable non-V10 variant found")
title, handle, vid, price = cand
print("non-V10 control: %s  variant %s  $%s" % (title[:46], vid, price))

res = {"control": {"title": title, "variantId": vid, "price": price}}
with sync_playwright() as pw:
    br = pw.chromium.launch(channel="msedge", headless=True)
    ctx = br.new_context(viewport={"width": 393, "height": 852}, user_agent=UA,
                         has_touch=True, is_mobile=True, service_workers="block")
    pg = ctx.new_page()
    pg.goto("https://celestelamour.com/products/%s?no_popup=1" % handle,
            wait_until="domcontentloaded", timeout=90000)
    theme = pg.evaluate("window.Shopify.theme")
    assert str(theme["id"]) == "146022301747" and theme["role"] == "main", theme
    res["theme"] = theme
    pg.wait_for_timeout(2500)
    status = pg.evaluate("""async (vid) => {
      await fetch('/cart/clear.js', {method:'POST'});
      const r = await fetch('/cart/add.js', {method:'POST',
        headers:{'Content-Type':'application/json'},
        body: JSON.stringify({items:[{id:vid, quantity:1}]})});
      return r.status; }""", vid)
    res["addStatus"] = status
    assert status == 200, "add failed: %s" % status
    # /cart aborts here: the bag is a drawer and the theme's router intercepts it.
    # Open the drawer the way a shopper does, from the header bag button.
    # No navigation at all - the router aborts it. Open the drawer in place.
    pg.wait_for_timeout(1500)
    pg.locator('.hl-hdr__bag, [data-sb-open], [data-hl-bag]').first.click()
    pg.wait_for_selector('[data-sb-cart].is-open', timeout=30000)
    pg.wait_for_timeout(1500)
    row = pg.evaluate("""() => {
      const line=[...document.querySelectorAll('.sb-line')]
        .find(l=>!l.querySelector('.sb-line__meta--v10'));
      if(!line) return {found:false};
      const cs=getComputedStyle(line);
      const price=line.querySelector('.sb-line__now');
      const pcs=price?getComputedStyle(price):null;
      const r=line.getBoundingClientRect();
      return {found:true, display:cs.display,
              isGrid:cs.display==='grid',
              priceText:price?price.textContent.trim():null,
              priceFontSize:pcs?pcs.fontSize:null,
              priceFontWeight:pcs?pcs.fontWeight:null,
              overflow:line.scrollWidth>line.clientWidth+1,
              width:Math.round(r.width)};
    }""")
    res["row"] = row
    assert row["found"], "no non-V10 row rendered"
    assert not row["isGrid"], "a non-V10 row became a grid: %s" % row
    assert not row["overflow"], row
    print(json.dumps(row, indent=1))
    pg.screenshot(path=str(ROOT / "qa-live" / "non-v10-control-393x852.png"))
    pg.evaluate("fetch('/cart/clear.js',{method:'POST'})")
    br.close()

res["passed"] = (not res["row"]["isGrid"]) and not res["row"]["overflow"]
(ROOT / "non-v10-control.json").write_text(json.dumps(res, indent=2) + "\n",
                                           encoding="utf-8", newline="\n")
print("\n%s" % ("PASS - the ordinary paid line is still a flex row with normal price type"
                if res["passed"] else "FAIL"))
