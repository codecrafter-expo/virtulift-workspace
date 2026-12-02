"""Why does Meta report 2 purchases today when Shopify has 3?

Pulls both sides and lines them up:
  - Shopify orders created today, with their customerJourney UTMs
  - Meta purchases today at ad set level, for the new campaign and account-wide

Two things that matter when reading this:

  * A UTM proves where the CLICK came from. Meta attributes on its own click
    identity (fbclid -> _fbc / _fbp, or advanced matching on the CAPI event),
    not on the UTM. An order can carry a perfect utm_term and still be invisible
    to Meta if the Purchase event arrived without a matching identifier.
  * Meta reports a conversion against the day of the AD INTERACTION, not the day
    of the purchase. An order placed just after midnight can land on the
    previous day's row.

action_type aliases are ONE conversion - first match only, never summed.
Read-only.
"""
import io
import json
import time
from datetime import datetime, timedelta, timezone
from pathlib import Path

import requests

HERE = Path(__file__).parent
MROOT = Path(r"C:\Users\keita\OneDrive\Desktop\BrandSearch-pipeline")
menv = {}
for line in (MROOT / ".env").read_text(encoding="utf-8-sig").splitlines():
    line = line.strip()
    if line and not line.startswith("#") and "=" in line:
        k, v = line.split("=", 1)
        menv[k.strip()] = v.strip().strip('"').strip("'")
MT = menv["META_ACCESS_TOKEN"]
ACCT = "act_" + menv["META_AD_ACCOUNT_ID"].replace("act_", "")
MB = f"https://graph.facebook.com/{menv.get('GRAPH_VERSION', 'v21.0')}"

SROOT = Path(r"C:\Users\keita\OneDrive\Desktop\Claude Code\halara-pipeline")
senv = {}
for line in (SROOT / ".env").read_text(encoding="utf-8-sig").splitlines():
    line = line.strip()
    if line and not line.startswith("#") and "=" in line:
        k, v = line.split("=", 1)
        senv[k.strip()] = v.strip().strip('"').strip("'")
SHOP = senv["SHOPIFY_SHOP"].replace("https://", "").replace("/", "")
SURL = (f"https://{SHOP}/admin/api/"
        f"{senv.get('SHOPIFY_API_VERSION','2024-10')}/graphql.json")
SH = {"X-Shopify-Access-Token": senv["SHOPIFY_ADMIN_TOKEN"],
      "Content-Type": "application/json"}
CAMP = "120251059785370073"


def sa(x):
    return str(x).encode("ascii", "replace").decode("ascii")


def mget(path, params=None):
    last = None
    for a in range(10):
        p = dict(params or {})
        p["access_token"] = MT
        j = requests.get(f"{MB}/{path}", params=p, timeout=300).json()
        if "error" not in j:
            return j
        last = j
        if j["error"].get("code") in (17, 80004, 4, 1, 2):
            time.sleep(30 * (a + 1))
            continue
        break
    raise RuntimeError("META " + path + ": " + json.dumps(last)[:260])


def gql(q, v=None):
    last = None
    for a in range(6):
        r = requests.post(SURL, headers=SH,
                          json={"query": q, "variables": v or {}}, timeout=120)
        j = r.json()
        if "errors" not in j and j.get("data") is not None:
            return j["data"]
        last = j
        if "THROTTLED" in json.dumps(j)[:300]:
            time.sleep(8 * (a + 1))
            continue
        break
    raise RuntimeError("GQL: " + json.dumps(last)[:400])


PUR = ("purchase", "omni_purchase", "offsite_conversion.fb_pixel_purchase")


def first(acts, names):
    m = {}
    for a in (acts or []):
        m.setdefault(a.get("action_type"), float(a.get("value") or 0))
    for n in names:
        if n in m:
            return m[n]
    return 0.0


shop = gql("{ shop { ianaTimezone } }")["shop"]
a = mget(ACCT, {"fields": "timezone_name,timezone_offset_hours_utc"})
off = float(a.get("timezone_offset_hours_utc") or 0)
now = (datetime.now(timezone.utc) + timedelta(hours=off)).replace(tzinfo=None)
print("=" * 92)
print(f"Shopify tz {shop['ianaTimezone']}   |   Meta account tz "
      f"{a.get('timezone_name')}   |   Meta clock now {now:%Y-%m-%d %H:%M}")
print("=" * 92)

print("\nSHOPIFY ORDERS TODAY")
Q = """
query($q: String!) {
  orders(first: 50, query: $q, sortKey: CREATED_AT) {
    edges { node {
      name createdAt test tags
      currentTotalPriceSet { shopMoney { amount } }
      customerJourneySummary {
        ready momentsCount { count } daysToConversion
        firstVisit { occurredAt source sourceType referrerUrl
                     utmParameters { source medium campaign content term } }
        lastVisit  { occurredAt source sourceType referrerUrl
                     utmParameters { source medium campaign content term } }
      }
    } }
  }
}
"""
orders = [e["node"] for e in
          gql(Q, {"q": "created_at:>=2026-12-01"})["orders"]["edges"]
          if not e["node"].get("test")]
for o in orders:
    cj = o.get("customerJourneySummary") or {}
    lv = cj.get("lastVisit") or {}
    fv = cj.get("firstVisit") or {}
    u = (lv.get("utmParameters") or fv.get("utmParameters") or {})
    print(f"\n  {o['name']}  "
          f"${float(o['currentTotalPriceSet']['shopMoney']['amount']):.2f}  "
          f"{o['createdAt'][:19]}")
    print(f"    visit     : {sa((lv or fv).get('occurredAt'))[:19]}  "
          f"source={sa((lv or fv).get('source'))}")
    print(f"    campaign  : {sa(u.get('campaign'))}")
    print(f"    term      : {sa(u.get('term'))}")
    print(f"    content   : {sa(u.get('content'))}")
    print(f"    journey ready={cj.get('ready')} moments="
          f"{(cj.get('momentsCount') or {}).get('count')} "
          f"daysToConversion={cj.get('daysToConversion')}")

print("\n" + "=" * 92)
print("META - NEW CAMPAIGN, PER AD SET, TODAY")
print("=" * 92)
rows = mget(f"{CAMP}/insights",
            {"date_preset": "today", "level": "adset",
             "fields": "adset_name,spend,impressions,clicks,actions",
             "limit": 100}).get("data", [])
tp = 0.0
print(f"  {'spend':>8} {'imp':>7} {'clk':>5} {'PUR':>4}  ad set")
for r in sorted(rows, key=lambda x: -float(x.get("spend") or 0)):
    p = first(r.get("actions"), PUR)
    tp += p
    print(f"  ${float(r.get('spend') or 0):>7.2f} "
          f"{int(r.get('impressions') or 0):>7,} "
          f"{int(r.get('clicks') or 0):>5} {p:>4.0f}  "
          f"{sa(r.get('adset_name'))[:50]}")
print(f"\n  {tp:.0f} purchase(s) attributed inside the new campaign today")

print("\n" + "=" * 92)
print("META - ACCOUNT WIDE, TODAY vs YESTERDAY")
print("=" * 92)
for lbl, dp in (("today", "today"), ("yesterday", "yesterday")):
    d = mget(f"{ACCT}/insights", {"date_preset": dp, "level": "account",
                                  "fields": "spend,actions,action_values"})
    r = (d.get("data") or [{}])[0]
    print(f"  {lbl:<10} spend ${float(r.get('spend') or 0):>8.2f}   "
          f"purchases {first(r.get('actions'), PUR):>4.0f}   "
          f"value ${first(r.get('action_values'), PUR):>9.2f}")

print("\n" + "=" * 92)
print("META - PURCHASES BY CONVERSION DAY (action_report_time)")
print("=" * 92)
for art in ("impression", "conversion"):
    d = mget(f"{ACCT}/insights",
             {"date_preset": "today", "level": "account",
              "action_report_time": art, "fields": "spend,actions"})
    r = (d.get("data") or [{}])[0]
    print(f"  action_report_time={art:<11} purchases "
          f"{first(r.get('actions'), PUR):.0f}")
