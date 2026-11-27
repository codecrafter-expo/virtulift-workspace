"""Where did today's Shopify orders actually come from?

Reads each order's customerJourneySummary - first visit and last visit, with
source, referrer and UTM parameters - which is the only record of how the
buyer arrived. Meta's own reporting cannot answer this: it only counts what it
can claim inside its attribution window.

Read-only. Prints no credential.
"""
import io
import json
import time
from pathlib import Path

import requests

ROOT = Path(r"C:\Users\keita\OneDrive\Desktop\Claude Code\halara-pipeline")
env = {}
for line in (ROOT / ".env").read_text(encoding="utf-8-sig").splitlines():
    line = line.strip()
    if line and not line.startswith("#") and "=" in line:
        k, v = line.split("=", 1)
        env[k.strip()] = v.strip().strip('"').strip("'")
SHOP = env["SHOPIFY_SHOP"].replace("https://", "").replace("/", "")
TOK = env["SHOPIFY_ADMIN_TOKEN"]
VER = env.get("SHOPIFY_API_VERSION", "2024-10")
URL = f"https://{SHOP}/admin/api/{VER}/graphql.json"
H = {"X-Shopify-Access-Token": TOK, "Content-Type": "application/json"}


def sa(x):
    return str(x).encode("ascii", "replace").decode("ascii")


def gql(q, v=None):
    last = None
    for a in range(6):
        r = requests.post(URL, headers=H,
                          json={"query": q, "variables": v or {}}, timeout=120)
        j = r.json()
        if "errors" not in j and not (j.get("data") is None):
            return j["data"]
        last = j
        msg = json.dumps(j)[:200]
        if "THROTTLED" in msg or r.status_code == 429:
            time.sleep(8 * (a + 1))
            continue
        break
    raise RuntimeError("GQL: " + json.dumps(last)[:400])


shop = gql("{ shop { name ianaTimezone currencyCode } }")["shop"]
print(f"shop: {sa(shop['name'])}   tz {shop['ianaTimezone']}   "
      f"{shop['currencyCode']}")

Q = """
query($q: String!) {
  orders(first: 50, query: $q, sortKey: CREATED_AT, reverse: true) {
    edges { node {
      name createdAt displayFinancialStatus test tags
      currentTotalPriceSet { shopMoney { amount } }
      customerJourneySummary {
        ready momentsCount { count } daysToConversion customerOrderIndex
        firstVisit { occurredAt source sourceType referrerUrl landingPage
                     utmParameters { source medium campaign content term } }
        lastVisit  { occurredAt source sourceType referrerUrl landingPage
                     utmParameters { source medium campaign content term } }
      }
      lineItems(first: 5) { edges { node { title quantity } } }
    } }
  }
}
"""
# Shopify interprets a bare date in SHOP time, which is what "today" means here
data = gql(Q, {"q": "created_at:>=2026-11-27"})
orders = [e["node"] for e in data["orders"]["edges"]]
print(f"\n{len(orders)} orders created today (shop time)\n")
print("=" * 78)

tot = 0.0
real = 0
for o in orders:
    amt = float(o["currentTotalPriceSet"]["shopMoney"]["amount"])
    cj = o.get("customerJourneySummary") or {}
    fv = cj.get("firstVisit") or {}
    lv = cj.get("lastVisit") or {}
    flag = []
    if o.get("test"):
        flag.append("TEST ORDER")
    if o.get("tags"):
        flag.append("tags=" + ",".join(o["tags"]))
    print(f"\n{o['name']}   ${amt:,.2f}   {o['createdAt'][:19]}   "
          f"{o['displayFinancialStatus']}"
          + ("   [" + " | ".join(flag) + "]" if flag else ""))
    items = [f"{e['node']['quantity']}x {e['node']['title'][:38]}"
             for e in o["lineItems"]["edges"]]
    print(f"   {sa('; '.join(items))[:96]}")
    if not cj.get("ready"):
        print("   journey: not ready yet (Shopify still assembling it)")
    for lbl, v in (("FIRST", fv), ("LAST ", lv)):
        if not v:
            print(f"   {lbl}: (none recorded)")
            continue
        u = v.get("utmParameters") or {}
        utm = ", ".join(f"{k}={v2}" for k, v2 in u.items()
                        if v2 and k != "__typename")
        print(f"   {lbl}: source={sa(v.get('source'))}  "
              f"type={v.get('sourceType')}  {v.get('occurredAt','')[:19]}")
        if v.get("referrerUrl"):
            print(f"          referrer={sa(v['referrerUrl'])[:88]}")
        if v.get("landingPage"):
            print(f"          landing ={sa(v['landingPage'])[:88]}")
        if utm:
            print(f"          utm     ={sa(utm)[:140]}")
    print(f"   moments={(cj.get("momentsCount") or {}).get("count")}  "
          f"daysToConversion={cj.get('daysToConversion')}  "
          f"orderIndexForCustomer={cj.get('customerOrderIndex')}")
    if not o.get("test"):
        tot += amt
        real += 1

print("\n" + "=" * 78)
print(f"{real} non-test orders, ${tot:,.2f}")
PYEOF_MARKER = None
