"""What the STOREFRONT says about availability, not just the Admin API.

/products/<handle>.js is the storefront's own view of each variant, including
`available`, which is what the buy button and the cart honour. It is a GET, so it
gets through when /cart/add.js is answering this bot label with 429.
"""
import json
import sys
from pathlib import Path

import celeste_qa_ua  # noqa: F401
from playwright.sync_api import sync_playwright

sys.path.insert(0, r"C:\Users\keita\AppData\Local\Temp\claude\becbb8ec49427274"
                   r"\9b549e8a-fd92-4a4f-9d2a-8b2363dec80e\scratchpad")
import mr_lib  # noqa: E402

ROOT = Path(__file__).resolve().parent
ORIGIN = "https://5k20rb-1r.myshopify.com"
UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) "
      "Chrome/131.0.0.0 Safari/537.36 (compatible; CelesteQAbot/1.0; "
      "+https://celestelamour.com/robots.txt)")
WAS_DEAD = ["7989623783475", "7988999585843", "7847410466867",
            "7844806590515", "7988999553075"]
Q = """query($ids:[ID!]!){ nodes(ids:$ids){ ... on Product { legacyResourceId title handle } } }"""
prods = mr_lib.gql(Q, {"ids": ["gid://shopify/Product/%s" % i for i in WAS_DEAD]})["nodes"]
FETCH = """async (handle) => {
  const r = await fetch('/products/' + handle + '.js', {headers:{Accept:'application/json'}});
  if (!r.ok) return {status: r.status};
  const p = await r.json();
  return {status: r.status, title: p.title, available: p.available,
          variants: p.variants.length,
          availableVariants: p.variants.filter(v => v.available).length};
}"""
out = {"origin": ORIGIN, "botLabel": "CelesteQAbot", "products": []}
with sync_playwright() as p:
    b = p.chromium.launch(channel="msedge", headless=True)
    ctx = b.new_context(user_agent=UA, viewport={"width": 393, "height": 852},
                        service_workers="block")
    page = ctx.new_page()
    page.set_default_timeout(60000)
    page.goto(ORIGIN + "/", wait_until="domcontentloaded", timeout=120000)
    for pr in prods:
        res = None
        for attempt in range(4):
            if attempt:
                page.wait_for_timeout(12000)
            res = page.evaluate(FETCH, pr["handle"])
            if res.get("status") == 200:
                break
        res["productId"] = pr["legacyResourceId"]
        out["products"].append(res)
        print("%-44s HTTP %-4s product.available=%-6s variants available %s/%s"
              % ((res.get("title") or pr["title"])[:44], res.get("status"), res.get("available"),
                 res.get("availableVariants"), res.get("variants")))
        page.wait_for_timeout(6000)
    b.close()
ok = [r for r in out["products"] if r.get("status") == 200]
out["passed"] = bool(ok) and all(r["available"] and r["availableVariants"] == r["variants"] for r in ok)
out["reached"] = len(ok)
(ROOT / "storefront-available.json").write_text(json.dumps(out, indent=2) + "\n",
                                                encoding="utf-8", newline="\n")
print("")
print("reached %d of %d; PASS" % (len(ok), len(out["products"])) if out["passed"]
      else "reached %d of %d - inconclusive or failing" % (len(ok), len(out["products"])))
sys.exit(0 if out["passed"] else 1)
