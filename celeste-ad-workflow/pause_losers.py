"""Pause every LIVE ad set that fails any of three gates, unless it has
purchases.

  FAIL if  add-to-carts == 0
       or  CPC > $3.00
       or  CTR < 5%
  EXEMPT   purchases > 0   (overrides all three)

Window is LIFETIME, not today. Seventeen of these ad sets were switched on
today and have only hours of data; judging them on today alone would pause an
ad set for failing a test it has not yet had the chance to sit. Lifetime is the
whole evidence each ad set has produced.

Metric definition: the API fields literally named ctr and cpc - clicks (all) /
impressions, and spend / clicks (all). The link-click variants
(inline_link_click_ctr, cost_per_inline_link_click) are printed alongside so the
difference is visible, but they are NOT what the rule is applied to. A 5% floor
on link CTR would be a near-total shutdown of any normal account; on clicks-all
it is a real discriminator, and this account's lifetime clicks-all CTR is 4.14%.

Only status is written. No budget, no targeting, no creative. Every prior status
is recorded to pause_losers_undo.json so the whole operation reverses.

Run with --go to write.
"""
import io
import json
import sys
import time
from datetime import datetime
from pathlib import Path

import requests

HERE = Path(__file__).parent
ROOT = Path(r"C:\Users\keita\OneDrive\Desktop\BrandSearch-pipeline")
env = {}
for line in (ROOT / ".env").read_text(encoding="utf-8-sig").splitlines():
    line = line.strip()
    if line and not line.startswith("#") and "=" in line:
        k, v = line.split("=", 1)
        env[k.strip()] = v.strip().strip('"').strip("'")
T = env["META_ACCESS_TOKEN"]
ACCT = "act_" + env["META_AD_ACCOUNT_ID"].replace("act_", "")
B = f"https://graph.facebook.com/{env.get('GRAPH_VERSION', 'v21.0')}"

MIN_CTR = 5.00
MAX_CPC = 3.00
DRY = "--go" not in sys.argv

# --link applies the gates to inline_link_click_ctr / cost_per_inline_link_click
# instead of the clicks-all ctr / cpc. Stricter: a link click is a click that
# actually reached the site, so the same 5% / $3.00 thresholds cut deeper.
LINK = "--link" in sys.argv
CTRK, CPCK = ("lctr", "lcpc") if LINK else ("ctr", "cpc")
OCTR, OCPC = ("ctr", "cpc") if LINK else ("lctr", "lcpc")
LBL = "link CTR / cost-per-link-click" if LINK else "CTR (all) / CPC (all)"
UNDO = "pause_losers_undo_link.json" if LINK else "pause_losers_undo.json"


def sa(x):
    return str(x).encode("ascii", "replace").decode("ascii")


def get(path, params=None, url=None):
    last = None
    for a in range(10):
        p = dict(params or {})
        p["access_token"] = T
        j = requests.get(url or f"{B}/{path}", params=p, timeout=300).json()
        if "error" not in j:
            return j
        last = j
        if j["error"].get("code") in (17, 80004, 4, 1, 2):
            time.sleep(30 * (a + 1))
            continue
        break
    raise RuntimeError("GET " + str(url or path) + ": " + json.dumps(last)[:260])


def get_all(path, params):
    out, url, pr = [], None, dict(params)
    while True:
        j = get(path, pr, url=url)
        out += j.get("data", [])
        url = (j.get("paging") or {}).get("next")
        if not url:
            return out
        pr = None


def post(path, **data):
    data["access_token"] = T
    last = None
    for a in range(6):
        r = requests.post(f"{B}/{path}", data=data, timeout=300)
        j = r.json()
        if r.status_code == 200 and "error" not in j:
            return j
        last = j
        if (j.get("error") or {}).get("code") in (17, 80004, 4, 1, 2):
            time.sleep(25 * (a + 1))
            continue
        break
    raise RuntimeError("POST " + str(path) + ": " + json.dumps(last)[:300])


ATC = ("add_to_cart", "omni_add_to_cart",
       "offsite_conversion.fb_pixel_add_to_cart")
PUR = ("purchase", "omni_purchase", "offsite_conversion.fb_pixel_purchase")


def first(acts, names):
    """FIRST match only. These action_types are aliases of ONE conversion;
    summing them multiplies the count."""
    m = {}
    for a in (acts or []):
        m.setdefault(a.get("action_type"), float(a.get("value") or 0))
    for n in names:
        if n in m:
            return m[n]
    return 0.0


stamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S local")
sets = get_all(f"{ACCT}/adsets",
               {"fields": "name,status,effective_status,daily_budget,"
                          "created_time", "limit": 500,
                "effective_status": json.dumps(["ACTIVE", "IN_PROCESS",
                                                "WITH_ISSUES"])})
live = {s["id"]: s for s in sets if s.get("status") == "ACTIVE"}
if not live:
    raise SystemExit("ABORT: 0 live ad sets - refusing to act on an empty read")
live_budget = sum(int(s.get("daily_budget") or 0) / 100 for s in live.values())

rows = get_all(f"{ACCT}/insights",
               {"level": "adset", "date_preset": "maximum",
                "fields": "adset_id,spend,impressions,clicks,ctr,cpc,"
                          "inline_link_clicks,inline_link_click_ctr,"
                          "cost_per_inline_link_click,actions", "limit": 500})
if not rows:
    raise SystemExit("ABORT: insights returned nothing")
ins = {}
for r in rows:
    acts = r.get("actions")
    ins[r["adset_id"]] = {
        "spend": float(r.get("spend") or 0),
        "imp": int(r.get("impressions") or 0),
        "clk": int(r.get("clicks") or 0),
        "ctr": float(r.get("ctr") or 0),
        "cpc": float(r.get("cpc") or 0),
        "lctr": float(r.get("inline_link_click_ctr") or 0),
        "lcpc": float(r.get("cost_per_inline_link_click") or 0),
        "atc": first(acts, ATC),
        "pur": first(acts, PUR),
    }

Z = {"spend": 0, "imp": 0, "clk": 0, "ctr": 0, "cpc": 0, "lctr": 0, "lcpc": 0,
     "atc": 0, "pur": 0}
kill, keep, exempt, nodata = [], [], [], []
for sid, s in live.items():
    m = ins.get(sid)
    rec = {"id": sid, "name": s.get("name"),
           "budget": int(s.get("daily_budget") or 0) / 100,
           "prior_status": s.get("status"),
           "created": (s.get("created_time") or "")[:10], "m": m or dict(Z)}
    if m is None or m["imp"] == 0:
        # Never delivered. It has failed no test because it has sat none.
        nodata.append(rec)
        continue
    if m["pur"] > 0:
        rec["why"] = f"{m['pur']:.0f} purchase(s)"
        exempt.append(rec)
        continue
    why = []
    if m["atc"] == 0:
        why.append("0 ATC")
    if m[CPCK] > MAX_CPC:
        why.append(f"CPC ${m[CPCK]:.2f}")
    if m[CTRK] < MIN_CTR:
        why.append(f"CTR {m[CTRK]:.2f}%")
    rec["why"] = " + ".join(why)
    if why:
        kill.append(rec)
    else:
        keep.append(rec)

alt = [r for r in keep
       if r["m"][OCTR] < MIN_CTR or r["m"][OCPC] > MAX_CPC]


def table(t, rows_):
    print(f"\n{t} ({len(rows_)})")
    if not rows_:
        print("  none")
        return
    print(f"  {'budget':>7} {'spend':>8} {'CTR':>6} {'CPC':>6} {'ATC':>4} "
          f"{'PUR':>4} {'ctrLink':>8} {'cpcLink':>8}  reason / name")
    for r in sorted(rows_, key=lambda x: -x["m"]["spend"]):
        m = r["m"]
        print(f"  ${r['budget']:>6.2f} ${m['spend']:>7.2f} {m['ctr']:>5.2f}% "
              f"${m['cpc']:>5.2f} {m['atc']:>4.0f} {m['pur']:>4.0f} "
              f"{m['lctr']:>7.2f}% ${m['lcpc']:>7.2f}  "
              f"{r.get('why', ''):<22} {sa(r['name'])[:46]}")


print(f"read at {stamp}   window LIFETIME   {len(live)} live ad sets")
print(f"rule: pause if ATC == 0 or CPC > ${MAX_CPC:.2f} or CTR < "
      f"{MIN_CTR:.2f}%   |   exempt if purchases > 0")
print(f"gates read against: {LBL}")
table("PAUSE", kill)
table("KEEP - passes all three gates", keep)
table("KEEP - exempt, has purchases", exempt)
table("KEEP - never delivered, no data to judge", nodata)

saved = sum(r["budget"] for r in kill)
print(f"\n{len(kill)} to pause, -${saved:.2f}/day of ${live_budget:.2f}/day "
      f"currently live")
if alt:
    other = "clicks-all CTR / CPC" if LINK else "link CTR / cost-per-link-click"
    print(f"\nFOOTNOTE: {len(alt)} more would also fail if the rule were read "
          f"against {other} instead:")
    for r in alt:
        m = r["m"]
        print(f"  ${r['budget']:>6.2f}/day  CTR {m[OCTR]:.2f}%  "
              f"CPC ${m[OCPC]:.2f}  {sa(r['name'])[:48]}")

if DRY:
    print("\n[DRY] nothing changed. Re-run with --go.")
    raise SystemExit(0)

json.dump(kill, io.open(HERE / UNDO, "w", encoding="utf-8"), indent=1)
print(f"\nwrote {UNDO} ({len(kill)} ad sets, prior status recorded) - "
      f"reversal is one status=ACTIVE post per id")

print("\nPAUSING")
for r in sorted(kill, key=lambda x: -x["m"]["spend"]):
    post(r["id"], status="PAUSED")
    print(f"  OFF  ${r['budget']:>6.2f}/day  {r['why']:<22} "
          f"{sa(r['name'])[:48]}")
    time.sleep(0.4)

print("\nVERIFY")
bad = []
for r in kill:
    s = get(r["id"], {"fields": "name,status,effective_status"})
    ok = s.get("status") == "PAUSED"
    if not ok:
        bad.append(f"{sa(r['name'])}: {s.get('status')}")
    print(f"  {'OK  ' if ok else 'FAIL'} {s.get('status'):<8} "
          f"{sa(s.get('name'))[:52]}")
    time.sleep(0.3)
if bad:
    print(f"\n{len(bad)} FAILED:")
    for x in bad:
        print("  " + x)
    raise SystemExit(1)
print(f"\nall {len(kill)} paused, -${saved:.2f}/day")
