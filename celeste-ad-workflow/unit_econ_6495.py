"""Unit economics of a $64.95 order, from real records only.

Every input is read from Shopify or Meta. Where a number cannot be read it is
printed as UNKNOWN rather than filled in with a plausible guess, because the
answer to "how many sales for $100 profit" is extremely sensitive to the inputs
and a guessed COGS or fee rate produces a confident wrong number.

Processing fees come from transactions.fees[], which carries the actual rate and
flat fee per leg - never estimated at 2.9% + 30c.

Read-only. Touches the Admin API, not the storefront, so no storefront UA
applies.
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
STOK = senv["SHOPIFY_ADMIN_TOKEN"]
SVER = senv.get("SHOPIFY_API_VERSION", "2024-10")
SURL = f"https://{SHOP}/admin/api/{SVER}/graphql.json"
SH = {"X-Shopify-Access-Token": STOK, "Content-Type": "application/json"}

MROOT = Path(r"C:\Users\keita\OneDrive\Desktop\BrandSearch-pipeline")
menv = {}
for line in (MROOT / ".env").read_text(encoding="utf-8-sig").splitlines():
    line = line.strip()
    if line and not line.startswith("#") and "=" in line:
        k, v = line.split("=", 1)
        menv[k.strip()] = v.strip().strip('"').strip("'")
MT = menv["META_ACCESS_TOKEN"]
MACCT = "act_" + menv["META_AD_ACCOUNT_ID"].replace("act_", "")
MB = f"https://graph.facebook.com/{menv.get('GRAPH_VERSION', 'v21.0')}"

PRICE = 64.95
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


print("=" * 84)
print("1. WHAT IS A $64.95 ORDER?")
print("=" * 84)
Q = """
query($q: String!) {
  productVariants(first: 50, query: $q) {
    edges { node {
      id title price sku displayName
      product { title handle status }
      inventoryItem { unitCost { amount } }
    } }
  }
}
"""
vs = [e["node"] for e in
      gql(Q, {"q": f"price:{PRICE}"})["productVariants"]["edges"]]
print(f"variants priced at ${PRICE:.2f}: {len(vs)}")
costs = []
for v in vs:
    uc = ((v.get("inventoryItem") or {}).get("unitCost") or {}).get("amount")
    if uc:
        costs.append(float(uc))
    print(f"  {sa(v['product']['title'])[:44]:<46} {sa(v['title'])[:16]:<18} "
          f"unitCost " + (f"${float(uc):.2f}" if uc else "NOT SET"))

print("\n" + "=" * 84)
print("2. ACTUAL PROCESSING FEES, from transactions.fees[]")
print("=" * 84)
QO = """
{
  orders(first: 60, sortKey: CREATED_AT, reverse: true,
         query: "financial_status:paid") {
    edges { node {
      name createdAt test
      currentTotalPriceSet { shopMoney { amount } }
      totalShippingPriceSet { shopMoney { amount } }
      currentSubtotalPriceSet { shopMoney { amount } }
      currentTotalTaxSet { shopMoney { amount } }
      lineItems(first: 20) { edges { node {
        quantity title
        variant { price inventoryItem { unitCost { amount } } }
      } } }
      transactions(first: 5) {
        kind status
        amountSet { shopMoney { amount } }
        fees { rate rateName amount { amount } flatFee { amount } }
      }
    } }
  }
}
"""
orders = [e["node"] for e in gql(QO)["orders"]["edges"] if not e["node"]["test"]]
rates, flats, feeobs = [], [], 0
unitcosts, qtys = [], []
for o in orders:
    for t in (o.get("transactions") or []):
        if t.get("kind") not in ("SALE", "CAPTURE") or t.get("status") != "SUCCESS":
            continue
        for f in (t.get("fees") or []):
            feeobs += 1
            if f.get("rate") is not None:
                rates.append(float(f["rate"]))
            ff = (f.get("flatFee") or {}).get("amount")
            if ff is not None:
                flats.append(float(ff))
    for e in o["lineItems"]["edges"]:
        n = e["node"]
        qtys.append(n["quantity"])
        uc = (((n.get("variant") or {}).get("inventoryItem") or {})
              .get("unitCost") or {}).get("amount")
        if uc:
            unitcosts.append(float(uc))

print(f"{len(orders)} paid non-test orders read, {feeobs} fee record(s)")
if rates:
    rate = sum(rates) / len(rates)
    flat = (sum(flats) / len(flats)) if flats else 0.0
    print(f"  effective rate : {rate*100:.2f}%  (from {len(rates)} legs, "
          f"range {min(rates)*100:.2f}-{max(rates)*100:.2f}%)")
    print(f"  flat fee       : ${flat:.2f}")
else:
    rate, flat = None, None
    print("  UNKNOWN - no fee records on recent orders (fees may post later)")

print("\n" + "=" * 84)
print("3. COGS")
print("=" * 84)
if costs:
    print(f"  unitCost on the ${PRICE:.2f} variant(s): "
          f"${min(costs):.2f}-${max(costs):.2f}")
if unitcosts:
    print(f"  unitCost seen on recent order lines: ${min(unitcosts):.2f}-"
          f"${max(unitcosts):.2f}  (n={len(unitcosts)})")
if not costs and not unitcosts:
    print("  UNKNOWN - no unitCost set in Shopify on any relevant variant")

print("\n" + "=" * 84)
print("4. CURRENT CPA, from Meta")
print("=" * 84)
PUR = ("purchase", "omni_purchase", "offsite_conversion.fb_pixel_purchase")


def first_action(acts, names):
    m = {}
    for a in (acts or []):
        m.setdefault(a.get("action_type"), float(a.get("value") or 0))
    for n in names:
        if n in m:
            return m[n]
    return 0.0


cpas = {}
for lbl, dp in (("lifetime", "maximum"), ("last 30d", "last_30d"),
                ("last 7d", "last_7d")):
    d = mget(f"{MACCT}/insights",
             {"date_preset": dp, "level": "account",
              "fields": "spend,actions,action_values"})
    row = (d.get("data") or [{}])[0]
    sp = float(row.get("spend") or 0)
    pur = first_action(row.get("actions"), PUR)
    val = first_action(row.get("action_values"), PUR)
    cpa = (sp / pur) if pur else None
    cpas[lbl] = cpa
    print(f"  {lbl:<10} spend ${sp:>10,.2f}  purchases {pur:>6.0f}  "
          f"CPA " + (f"${cpa:>8.2f}" if cpa else "n/a     ")
          + f"  reported revenue ${val:>9,.2f}"
          + (f"  ROAS {val/sp:.2f}" if sp else ""))

print("\n" + "=" * 84)
print(f"5. HOW MANY ${PRICE:.2f} ORDERS FOR ${TARGET:.0f} PROFIT?")
print("=" * 84)

if rate is None or (not costs and not unitcosts):
    print("Cannot compute a trustworthy answer: " +
          ("fee rate UNKNOWN. " if rate is None else "") +
          ("COGS UNKNOWN. " if not costs and not unitcosts else ""))
    print("The missing input has to come from the real records, not an "
          "assumption - see above.")
    raise SystemExit(0)

cogs = (sum(costs) / len(costs)) if costs else (sum(unitcosts) / len(unitcosts))
fee = PRICE * rate + flat
gross = PRICE - cogs - fee

print(f"  revenue                 ${PRICE:>8.2f}")
print(f"  COGS                   -${cogs:>8.2f}")
print(f"  processing fee         -${fee:>8.2f}   ({rate*100:.2f}% + ${flat:.2f})")
print(f"  {'-'*44}")
print(f"  GROSS per order         ${gross:>8.2f}   (before ads, before "
      f"shipping cost)")
print()
if gross > 0:
    n = math.ceil(TARGET / gross)
    print(f"  -> BEFORE ADS: {n} orders  ({n} x ${gross:.2f} = "
          f"${n*gross:.2f})")
else:
    print(f"  -> BEFORE ADS: never. Each order loses ${-gross:.2f}.")

print("\n  WITH AD COST - the number that actually matters:")
for lbl, cpa in cpas.items():
    if not cpa:
        continue
    net = gross - cpa
    if net > 0:
        n = math.ceil(TARGET / net)
        print(f"    {lbl:<10} CPA ${cpa:>7.2f}  net ${net:>8.2f}/order  "
              f"-> {n} orders")
    else:
        print(f"    {lbl:<10} CPA ${cpa:>7.2f}  net ${net:>8.2f}/order  "
              f"-> IMPOSSIBLE, every order loses ${-net:.2f}")

print(f"\n  BREAK-EVEN CPA (where an order earns $0): ${gross:.2f}")
for n in (5, 10, 20, 50):
    need = gross - TARGET / n
    print(f"    to clear ${TARGET:.0f} on {n:>2} orders, CPA must be at or "
          f"below ${need:.2f}")
