"""Set daily budget to $15 on every ad set whose spend TODAY is >= $8 and
< $15.

Spend accrues while this runs, so the selection is a snapshot: the script
prints the exact timestamp of the read it acted on. An ad set at $7.95 when
read may cross $8 a minute later - that is a property of the rule, not a bug,
and a re-run picks it up.

Only daily_budget is written. No status, no targeting, no creative.

Ad sets inside a CBO campaign hold no budget of their own and are reported
rather than written, since the budget lives on the campaign there.

Run with --go to write.
"""
import json
import sys
import time
from datetime import datetime
from pathlib import Path

import requests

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

LO, HI = 8.00, 15.00      # spend >= LO and < HI
TARGET = 1500             # $15.00 in cents
DRY = "--go" not in sys.argv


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


stamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S local")
spend = {r["adset_id"]: (float(r.get("spend") or 0), r.get("adset_name"))
         for r in get_all(f"{ACCT}/insights",
                          {"date_preset": "today", "level": "adset",
                           "fields": "adset_id,adset_name,spend",
                           "limit": 500})}
sets = {s["id"]: s for s in get_all(
    f"{ACCT}/adsets",
    {"fields": "name,status,daily_budget,campaign{id,name,daily_budget,"
               "lifetime_budget}", "limit": 500,
     "effective_status": json.dumps(["ACTIVE", "PAUSED", "CAMPAIGN_PAUSED",
                                     "IN_PROCESS", "WITH_ISSUES"])})}
if not spend:
    raise SystemExit("ABORT: insights returned nothing - refusing to act on "
                     "an empty read")

hit, near, cbo = [], [], []
for sid, (sp, nm) in spend.items():
    s = sets.get(sid)
    if not s:
        continue
    camp = s.get("campaign") or {}
    if camp.get("daily_budget") or camp.get("lifetime_budget"):
        if LO <= sp < HI:
            cbo.append((sid, nm, sp, camp.get("name")))
        continue
    cur = int(s.get("daily_budget") or 0) / 100
    if LO <= sp < HI:
        hit.append((sid, s.get("name") or nm, sp, cur, s.get("status")))
    elif HI > sp >= LO - 2 or (HI <= sp < HI + 2):
        near.append((sid, s.get("name") or nm, sp, cur))

print(f"read at {stamp}   rule: spend today >= ${LO:.2f} and < ${HI:.2f}"
      f"  ->  daily_budget = ${TARGET/100:.2f}")
print(f"{len(spend)} ad sets delivered today\n")

print(f"QUALIFYING ({len(hit)})")
if not hit:
    print("  none right now")
for sid, nm, sp, cur, st in sorted(hit, key=lambda x: -x[2]):
    mark = "" if abs(cur - TARGET / 100) > 0.001 else "   (already $15, skip)"
    print(f"  spent ${sp:>6.2f}   ${cur:>6.2f}/day -> $15.00   {st:<7} "
          f"{sa(nm)[:48]}{mark}")

if near:
    print(f"\nJUST OUTSIDE THE BAND ({len(near)}) - not touched")
    for sid, nm, sp, cur in sorted(near, key=lambda x: -x[2]):
        why = "below $8" if sp < LO else "at/over $15"
        print(f"  spent ${sp:>6.2f}   ${cur:>6.2f}/day   {why:<12} "
              f"{sa(nm)[:44]}")

if cbo:
    print(f"\nIN A CBO CAMPAIGN ({len(cbo)}) - budget lives on the campaign, "
          f"not written")
    for sid, nm, sp, cn in cbo:
        print(f"  spent ${sp:>6.2f}   {sa(nm)[:40]}  (campaign {sa(cn)})")

todo = [h for h in hit if abs(h[3] - TARGET / 100) > 0.001]
delta = sum(TARGET / 100 - h[3] for h in todo)
print(f"\n{len(todo)} ad set(s) to change, +${delta:.2f}/day")

if DRY:
    print("\n[DRY] nothing changed. Re-run with --go.")
    raise SystemExit(0)

print("\nWRITING")
for sid, nm, sp, cur, st in todo:
    post(sid, daily_budget=TARGET)
    print(f"  ${cur:.2f} -> $15.00   {sa(nm)[:52]}")
    time.sleep(0.5)

print("\nVERIFY")
bad = []
for sid, nm, sp, cur, st in todo:
    s = get(sid, {"fields": "name,status,daily_budget"})
    b = int(s.get("daily_budget") or 0) / 100
    ok = abs(b - 15.0) < 0.001
    if not ok:
        bad.append(f"{sa(nm)}: ${b:.2f}")
    print(f"  {'OK  ' if ok else 'FAIL'} ${b:>6.2f}/day  {s.get('status'):<7} "
          f"{sa(s.get('name'))[:48]}")
    time.sleep(0.3)
if bad:
    print(f"\n{len(bad)} FAILED:")
    for x in bad:
        print("  " + x)
    raise SystemExit(1)
print(f"\nall {len(todo)} ad set(s) now at $15.00/day")
