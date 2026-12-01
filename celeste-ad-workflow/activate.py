"""Switch on Creative/Interest Testing: 100 ads, 10 ad sets, then the campaign.

Order is ads -> ad sets -> campaign. The campaign is the last switch thrown, so
nothing can deliver while the layers beneath it are still half-configured. The
reverse order would briefly expose a live campaign over ad sets that are not
ready.

Pre-flight refuses to proceed unless the account can actually spend and the
campaign is in the state this session left it in.

Run with --go to write.
"""
import json
import sys
import time
from collections import Counter
from datetime import datetime, timedelta, timezone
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

CAMP = "120251059785370073"
NAME = "Creative/Interest Testing"
EXPECT_BUDGET = 500
DRY = "--go" not in sys.argv
ST = json.dumps(["ACTIVE", "PAUSED", "ADSET_PAUSED", "CAMPAIGN_PAUSED",
                 "PENDING_REVIEW", "WITH_ISSUES", "DISAPPROVED",
                 "PREAPPROVED"])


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


# ---------------------------------------------------------------- pre-flight
print("=" * 88)
print("PRE-FLIGHT")
print("=" * 88)
stop = []
a = get(ACCT, {"fields": "account_status,timezone_name,"
                         "timezone_offset_hours_utc,balance"})
if a.get("account_status") != 1:
    stop.append(f"account_status is {a.get('account_status')}, not 1 (ACTIVE)")
off = float(a.get("timezone_offset_hours_utc") or 0)
now = (datetime.now(timezone.utc) + timedelta(hours=off)).replace(tzinfo=None)
print(f"  account   : status {a.get('account_status')} (1=ACTIVE), "
      f"{a.get('timezone_name')}, now {now:%Y-%m-%d %H:%M:%S}")

c = get(CAMP, {"fields": "name,status,daily_budget,lifetime_budget"})
if c.get("name") != NAME:
    stop.append(f"campaign is named {sa(c.get('name'))}, not {NAME}")
print(f"  campaign  : {sa(c.get('name'))}  {c.get('status')}")

sets = get_all(f"{CAMP}/adsets",
               {"fields": "name,status,daily_budget,start_time", "limit": 100,
                "effective_status": json.dumps(
                    ["ACTIVE", "PAUSED", "CAMPAIGN_PAUSED", "IN_PROCESS",
                     "WITH_ISSUES"])})
if len(sets) != 10:
    stop.append(f"{len(sets)} ad sets, expected 10")
odd = [s for s in sets if int(s.get("daily_budget") or 0) != EXPECT_BUDGET]
if odd:
    stop.append(f"{len(odd)} ad set(s) not at $5.00/day")
tot = sum(int(s.get("daily_budget") or 0) / 100 for s in sets)
starts = sorted({s.get("start_time") for s in sets})
print(f"  ad sets   : {len(sets)}, ${tot:.2f}/day total, start {starts}")

ads = get_all(f"{CAMP}/ads", {"fields": "name,status", "limit": 100,
                              "effective_status": ST})
if len(ads) != 100:
    stop.append(f"{len(ads)} ads, expected 100")
print(f"  ads       : {len(ads)}  {dict(Counter(x.get('status') for x in ads))}")

st = datetime.strptime(starts[0][:19], "%Y-%m-%dT%H:%M:%S") if starts else None
if st:
    if st <= now:
        print(f"\n  NOTE: scheduled start has passed - delivery begins "
              f"IMMEDIATELY on switch-on")
    else:
        print(f"\n  delivery begins {st:%Y-%m-%d %H:%M} account time, in "
              f"{st - now}")

if stop:
    print("\nABORT:")
    for s in stop:
        print("  - " + s)
    raise SystemExit(1)
print("\n  pre-flight OK")

if DRY:
    print(f"\n[DRY] would switch on {len(ads)} ads, {len(sets)} ad sets, then "
          f"the campaign. Nothing changed.")
    raise SystemExit(0)

# ------------------------------------------------------------------ 1. ads
print("\n" + "=" * 88)
print(f"1. ADS ({len(ads)})")
print("=" * 88)
n = 0
for x in ads:
    if x.get("status") != "ACTIVE":
        post(x["id"], status="ACTIVE")
    n += 1
    if n % 25 == 0 or n == len(ads):
        print(f"  {n}/{len(ads)}", flush=True)
    time.sleep(0.25)

# -------------------------------------------------------------- 2. ad sets
print("\n" + "=" * 88)
print(f"2. AD SETS ({len(sets)})")
print("=" * 88)
for s in sorted(sets, key=lambda x: x.get("name") or ""):
    if s.get("status") != "ACTIVE":
        post(s["id"], status="ACTIVE")
    print(f"  ON  ${int(s.get('daily_budget') or 0)/100:>5.2f}/day  "
          f"{sa(s.get('name'))[:52]}")
    time.sleep(0.4)

# ------------------------------------------------------------- 3. campaign
print("\n" + "=" * 88)
print("3. CAMPAIGN  (last switch)")
print("=" * 88)
post(CAMP, status="ACTIVE")
print(f"  ON  {sa(NAME)}")

# ----------------------------------------------------------------- verify
print("\n" + "=" * 88)
print("VERIFY")
print("=" * 88)
time.sleep(4)
c = get(CAMP, {"fields": "name,status,effective_status"})
print(f"  campaign : {c.get('status')} / {c.get('effective_status')}")
sets2 = get_all(f"{CAMP}/adsets",
                {"fields": "name,status,effective_status,daily_budget,"
                           "start_time", "limit": 100,
                 "effective_status": json.dumps(
                     ["ACTIVE", "PAUSED", "CAMPAIGN_PAUSED", "IN_PROCESS",
                      "WITH_ISSUES"])})
print(f"  ad sets  : {dict(Counter(s.get('status') for s in sets2))}  "
      f"effective {dict(Counter(s.get('effective_status') for s in sets2))}")
ads2 = get_all(f"{CAMP}/ads", {"fields": "name,status,effective_status",
                               "limit": 100, "effective_status": ST})
print(f"  ads      : {dict(Counter(x.get('status') for x in ads2))}")
print(f"  ads eff  : {dict(Counter(x.get('effective_status') for x in ads2))}")

bad = []
if c.get("status") != "ACTIVE":
    bad.append("campaign not ACTIVE")
if not all(s.get("status") == "ACTIVE" for s in sets2):
    bad.append("not every ad set ACTIVE")
if not all(x.get("status") == "ACTIVE" for x in ads2):
    bad.append("not every ad ACTIVE")
if bad:
    print("\nPROBLEMS:")
    for b in bad:
        print("  - " + b)
    raise SystemExit(1)
print(f"\nall live: campaign + {len(sets2)} ad sets + {len(ads2)} ads, "
      f"${tot:.2f}/day, delivery from {starts[0]}")
