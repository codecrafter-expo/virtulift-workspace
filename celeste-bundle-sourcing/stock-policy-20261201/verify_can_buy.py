"""Add a previously-unbuyable variant to a real cart, then take it out again.

availableForSale in the Admin API is a claim; the storefront accepting the line
is the evidence. Runs as CelesteQAbot against the myshopify origin, which is the
one that answers cart calls for this label. No order is placed.
"""
import glob
import json
import sys
from pathlib import Path

import celeste_qa_ua  # noqa: F401
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent
ORIGIN = "https://5k20rb-1r.myshopify.com"
UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) "
      "Chrome/131.0.0.0 Safari/537.36 (compatible; CelesteQAbot/1.0; "
      "+https://celestelamour.com/robots.txt)")
snap = json.load(open(sorted(glob.glob("policy-rollback-*.json"))[-1], encoding="utf-8"))
# One variant from each product that had nothing buyable at all.
WAS_BLOCKED = ["7989623783475", "7988999585843", "7847410466867",
               "7844806590515", "7988999553075"]
picks = []
for p in snap["products"]:
    if p["legacyResourceId"] in WAS_BLOCKED:
        v = p["variants"][0]
        picks.append({"product": p["title"], "productId": p["legacyResourceId"],
                      "variantId": v["legacyResourceId"],
                      "wasPolicy": v["inventoryPolicy"], "qty": v["inventoryQuantity"]})
out = {"origin": ORIGIN, "botLabel": "CelesteQAbot", "orderPlaced": False, "tried": []}
ADD = """async (vid) => {
  const r = await fetch('/cart/add.js', {method:'POST',
      headers:{'Content-Type':'application/json', Accept:'application/json'},
      body: JSON.stringify({items:[{id: Number(vid), quantity: 1}]})});
  let body = null; try { body = await r.json(); } catch (e) { body = {parse:'not json'}; }
  return {status: r.status, ok: r.ok, description: body && body.description,
          added: body && body.items ? body.items.length : 0,
          key: body && body.items && body.items[0] ? body.items[0].key : null};
}"""
REMOVE = """async (key) => {
  const r = await fetch('/cart/change.js', {method:'POST',
      headers:{'Content-Type':'application/json', Accept:'application/json'},
      body: JSON.stringify({id: key, quantity: 0})});
  return r.status;
}"""
with sync_playwright() as p:
    b = p.chromium.launch(channel="msedge", headless=True)
    ctx = b.new_context(user_agent=UA, viewport={"width": 393, "height": 852},
                        service_workers="block")
    page = ctx.new_page()
    page.set_default_timeout(60000)
    page.goto(ORIGIN + "/", wait_until="domcontentloaded", timeout=120000)
    for pick in picks:
        # The storefront rate-limits this bot label on /cart/add.js, and a 429 is
        # a gate, not a refusal - so pace the attempts and retry those. A 422 right
        # after the policy change can also be a stale storefront cache.
        res = None
        for attempt in range(4):
            if attempt:
                page.wait_for_timeout(15000)
            res = page.evaluate(ADD, pick["variantId"])
            if res.get("status") not in (429, 422):
                break
        pick["add"] = res
        pick["attempts"] = attempt + 1
        if res.get("key"):
            pick["removeStatus"] = page.evaluate(REMOVE, res["key"])
        pick["bought"] = bool(res.get("ok") and res.get("added") == 1)
        page.wait_for_timeout(8000)
        out["tried"].append(pick)
        print("%-44s variant %-15s -> HTTP %s  %s"
              % (pick["product"][:44], pick["variantId"], res.get("status"),
                 "ADDED" if pick["bought"] else "REFUSED: %s" % res.get("description")))
    b.close()
out["passed"] = bool(out["tried"]) and all(t["bought"] for t in out["tried"])
(ROOT / "can-buy.json").write_text(json.dumps(out, indent=2) + "\n", encoding="utf-8", newline="\n")
print("")
print("PASS: every previously-blocked product can be bought" if out["passed"] else "FAIL")
sys.exit(0 if out["passed"] else 1)
