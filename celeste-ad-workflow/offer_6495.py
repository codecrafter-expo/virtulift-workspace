"""What does a $64.95 order actually ship, and what does it really cost?

The first pass averaged unitCost across every variant priced at $64.95 and got
$4.67, which is not any real order's COGS - it blended two different products.
And a price is not an order: if $64.95 is a multi-pack or carries a B2G1F
discount, the order ships 2 or 3 garments and COGS multiplies.

So: read actual orders, count actual units, sum actual unitCost per order.

Also computes a TRUE blended CPA from Shopify's own order count rather than
Meta's reported purchases, because this pixel is known to over-report (two Meta
senders plus internal traffic). Test and Trybe gift orders are excluded by tag.

Read-only.
"""
import json
import math
import time
from pathlib import Path

import requests

SROOT = Path(r"C:\Users\keita\OneDrive\Desktop\Claude Code\halara-pipeline")
senv = {}
for line in (SROOT / ".env").read_text(encoding="utf-8-sig").splitlines():
    line = line.strip()
    if line and not line.startswith("#") and "=" in line:
        k, v = line.split("=", 1)
        senv[k.strip()] = v.strip().strip('"').strip("'")
SHOP = senv["SHOPIFY_SHOP"].replace("https://", "").replace("/", "")
SURL = f"https://{SHOP}/admin/api/{senv.get('SHOPIFY_API_VERSION','2024-10')}/graphql.json"
SH = {"X-Shopify-Access-Token": senv["SHOPIFY_ADMIN_TOKEN"],
      "Content-Type": "application/json"}

MROOT = Path(r"C:\Users\keita\OneDrive\Desktop\BrandSearch-pipeline")
menv = {}
for line in (MROOT / ".env").read_text(encoding="utf-8-sig").splitlines():
    line = line.strip()
    if line and not line.startswith("#") and "=" in line:
        k, v = line.split("=", 1)
        menv[k.strip()] = v.strip().strip('"').strip("'")
MT = menv["META_ACCESS_TOKEN"]
MACCT = "act_" + menv["META_AD_ACCOUNT_ID"].replace("act_", "")
MB = f"https://graph.facebook.com/{menv.get('GRAPH_VERSION','v21.0')}"

RATE, FLAT = 0.0257, 0.30      # measured from transactions.fees[]
TARGET = 100.0


def sa(x):
    return str(x).encode("ascii", "replace").decode("ascii")


def gql(q, v=None):
    last = None
    for a in range(6):
        r = requests.post(SURL, headers=SH,
                          json={"query": q, "variables": v or {}}, timeout=120)
        j = r.json()
        if "errors" not in j and j.get("data") is not None:
            return j["data"]
        last = j
        if "THROTTLED" in json.dumps(j)[:300] or r.status_code == 429:
            time.sleep(8 * (a + 1))
            continue
        break
    raise RuntimeError("GQL: " + json.dumps(last)[:400])


def mget(path, params=None):
    last = None
    for a in range(8):
        p = dict(params or {})
        p["access_token"] = MT
        j = requests.get(f"{MB}/{path}", params=p, timeout=300).json()
        if "error" not in j:
            return j
        last = j
        if j["error"].get("code") in (17, 80004, 4, 1, 2):
            time.sleep(25 * (a + 1))
            continue
        break
    raise RuntimeError("META " + path + ": " + json.dumps(last)[:260])


print("=" * 88)
print("WHICH PRODUCTS HAVE A $64.95 VARIANT")
print("=" * 88)
Q = """
{
  productVariants(first: 100, query: "price:64.95") {
    edges { node {
      title price
      product { title handle status }
      inventoryItem { unitCost { amount } }
    } }
  }
}
"""
byprod = {}
for e in gql(Q)["productVariants"]["edges"]:
    n = e["node"]
    p = n["product"]
    uc = ((n.get("inventoryItem") or {}).get("unitCost") or {}).get("amount")
    k = (p["title"], p["handle"], p["status"])
    byprod.setdefault(k, []).append(float(uc) if uc else None)
for (t, h, st), cs in byprod.items():
    real = [c for c in cs if c is not None]
    rng = (f"${min(real):.2f}" if real and min(real) == max(real)
           else f"${min(real):.2f}-${max(real):.2f}" if real else "NOT SET")
    print(f"  {st:<8} {len(cs):>3} variants  unitCost {rng:<14} "
          f"{sa(t)[:40]}")
    print(f"           /products/{sa(h)}")

print("\n" + "=" * 88)
print("REAL ORDERS NEAR $64.95 - what actually shipped")
print("=" * 88)
QO = """
{
  orders(first: 120, sortKey: CREATED_AT, reverse: true,
         query: "financial_status:paid") {
    edges { node {
      name createdAt test tags
      currentTotalPriceSet { shopMoney { amount } }
      currentSubtotalPriceSet { shopMoney { amount } }
      totalShippingPriceSet { shopMoney { amount } }
      totalDiscountsSet { shopMoney { amount } }
      lineItems(first: 25) { edges { node {
        quantity title
        originalTotalSet { shopMoney { amount } }
        discountedTotalSet { shopMoney { amount } }
        variant { price inventoryItem { unitCost { amount } } }
      } } }
    } }
  }
}
"""
orders = [e["node"] for e in gql(QO)["orders"]["edges"]]
EXCL = ("trybe", "test", "gift")
clean = []
for o in orders:
    if o.get("test"):
        continue
    tg = " ".join(o.get("tags") or []).lower()
    if any(x in tg for x in EXCL):
        continue
    clean.append(o)

near = []
for o in clean:
    tot = float(o["currentTotalPriceSet"]["shopMoney"]["amount"])
    if 60.0 <= tot <= 72.0:
        near.append(o)

print(f"{len(orders)} orders read, {len(clean)} after removing test/Trybe, "
      f"{len(near)} between $60 and $72\n")
for o in near[:12]:
    tot = float(o["currentTotalPriceSet"]["shopMoney"]["amount"])
    ship = float(o["totalShippingPriceSet"]["shopMoney"]["amount"])
    disc = float(o["totalDiscountsSet"]["shopMoney"]["amount"])
    units = sum(e["node"]["quantity"] for e in o["lineItems"]["edges"])
    cogs = 0.0
    miss = False
    for e in o["lineItems"]["edges"]:
        n = e["node"]
        uc = (((n.get("variant") or {}).get("inventoryItem") or {})
              .get("unitCost") or {}).get("amount")
        if uc is None:
            miss = True
        else:
            cogs += float(uc) * n["quantity"]
    print(f"  {o['name']}  ${tot:>7.2f}  ship ${ship:>5.2f}  disc ${disc:>6.2f}"
          f"  {units:>2} unit(s)  COGS "
          f"{'INCOMPLETE' if miss else f'${cogs:>6.2f}'}")
    for e in o["lineItems"]["edges"]:
        n = e["node"]
        uc = (((n.get("variant") or {}).get("inventoryItem") or {})
              .get("unitCost") or {}).get("amount")
        print(f"      {n['quantity']}x ${float(n['discountedTotalSet']['shopMoney']['amount']):>7.2f}"
              f"  cost {('$'+format(float(uc),'.2f')) if uc else 'NOT SET':<9} "
              f"{sa(n['title'])[:44]}")

if near:
    us = []
    cs = []
    for o in near:
        u = sum(e["node"]["quantity"] for e in o["lineItems"]["edges"])
        us.append(u)
        c, ok = 0.0, True
        for e in o["lineItems"]["edges"]:
            uc = (((e["node"].get("variant") or {}).get("inventoryItem") or {})
                  .get("unitCost") or {}).get("amount")
            if uc is None:
                ok = False
            else:
                c += float(uc) * e["node"]["quantity"]
        if ok:
            cs.append(c)
    print(f"\n  units per order in this band: min {min(us)} max {max(us)} "
          f"median {sorted(us)[len(us)//2]}")
    if cs:
        print(f"  COGS per order: ${min(cs):.2f}-${max(cs):.2f}  "
              f"median ${sorted(cs)[len(cs)//2]:.2f}")

print("\n" + "=" * 88)
print("TRUE BLENDED CPA - Meta spend over SHOPIFY orders")
print("=" * 88)
for lbl, dp, sq in (("last 7d", "last_7d", "created_at:>=2026-11-21"),
                    ("last 30d", "last_30d", "created_at:>=2026-10-29")):
    d = mget(f"{MACCT}/insights", {"date_preset": dp, "level": "account",
                                   "fields": "spend"})
    sp = float((d.get("data") or [{}])[0].get("spend") or 0)
    QC = """
    query($q: String!) { orders(first: 250, query: $q) {
      edges { node { test tags
        currentTotalPriceSet { shopMoney { amount } } } } } }
    """
    os_ = [e["node"] for e in gql(QC, {"q": sq})["orders"]["edges"]]
    keep = [o for o in os_ if not o.get("test") and not any(
        x in " ".join(o.get("tags") or []).lower() for x in EXCL)]
    rev = sum(float(o["currentTotalPriceSet"]["shopMoney"]["amount"])
              for o in keep)
    n = len(keep)
    print(f"  {lbl:<9} Meta spend ${sp:>9,.2f}   Shopify orders {n:>4}   "
          f"revenue ${rev:>9,.2f}")
    if n:
        print(f"            true blended CPA ${sp/n:>8,.2f}   "
              f"true AOV ${rev/n:>7.2f}   true ROAS {rev/sp:.2f}")
