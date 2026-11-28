"""Every ad set at exactly $15.00/day in the campaign named "Interest Testing"
-> $5.00/day.

The selector is the budget, not the status, so paused ad sets are included: a
paused ad set at $15 would come back on at $15. Live and paused are reported
separately because only the live ones change today's spend.

The campaign is resolved BY NAME and the match must be unique - acting on a
hardcoded id would silently write to the wrong campaign if the account were
reorganised.

Ad sets inside a CBO campaign hold no budget of their own; if that is the shape
here the script says so and writes nothing, because the budget lives on the
campaign.

Only daily_budget is written. No status, no targeting, no creative. Prior
budgets are recorded to budget_15_to_5_undo.json.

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

CAMPAIGN_NAME = "Interest Testing"
FROM_CENTS = 1500          # exactly $15.00/day
TO_CENTS = 500             # $5.00/day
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

camps = get_all(f"{ACCT}/campaigns",
                {"fields": "name,status,effective_status,daily_budget,"
                           "lifetime_budget", "limit": 200,
                 "effective_status": json.dumps(
                     ["ACTIVE", "PAUSED", "IN_PROCESS", "WITH_ISSUES"])})
match = [c for c in camps
         if (c.get("name") or "").strip().lower() == CAMPAIGN_NAME.lower()]
if not match:
    near = [sa(c.get("name")) for c in camps
            if CAMPAIGN_NAME.lower() in (c.get("name") or "").lower()]
    raise SystemExit(f"ABORT: no campaign named exactly '{CAMPAIGN_NAME}'. "
                     f"Close names: {near}")
if len(match) > 1:
    # Two campaigns share this name. Disambiguate on evidence rather than on a
    # hardcoded id: keep only the ones that actually contain an ad set at the
    # budget being changed. A campaign with none is not what the request means,
    # whatever it is called.
    print(f"NOTE: {len(match)} campaigns named '{CAMPAIGN_NAME}'. Narrowing to "
          f"the ones holding an ad set at ${FROM_CENTS/100:.2f}/day:")
    kept = []
    for c in match:
        n = len([s for s in get_all(
            f"{c['id']}/adsets",
            {"fields": "daily_budget", "limit": 300,
             "effective_status": json.dumps(
                 ["ACTIVE", "PAUSED", "CAMPAIGN_PAUSED", "IN_PROCESS",
                  "WITH_ISSUES"])})
            if int(s.get("daily_budget") or 0) == FROM_CENTS])
        sp = get_all(f"{c['id']}/insights",
                     {"date_preset": "maximum", "level": "campaign",
                      "fields": "spend"})
        spend = float((sp[0] if sp else {}).get("spend") or 0)
        print(f"  {c['id']}  {c.get('status'):<7} lifetime ${spend:>10,.2f}  "
              f"{n} ad set(s) at ${FROM_CENTS/100:.2f}/day")
        if n:
            kept.append(c)
    if len(kept) != 1:
        raise SystemExit(f"ABORT: narrowing left {len(kept)} candidates - "
                         f"refusing to guess: "
                         f"{[(c['id'], sa(c['name'])) for c in kept]}")
    match = kept
    print(f"  -> acting on {match[0]['id']} only\n")
camp = match[0]
cbo = bool(camp.get("daily_budget") or camp.get("lifetime_budget"))
print(f"read at {stamp}")
print(f"campaign: {sa(camp['name'])}  id {camp['id']}  {camp.get('status')}")
if cbo:
    raise SystemExit("ABORT: this campaign holds the budget (CBO). Ad sets "
                     "inside it have no budget of their own; the change would "
                     "belong on the campaign, which is not what was asked.")
print("budget shape: ABO - each ad set holds its own daily_budget")

sets = get_all(f"{camp['id']}/adsets",
               {"fields": "name,status,effective_status,daily_budget,"
                          "lifetime_budget", "limit": 300,
                "effective_status": json.dumps(
                    ["ACTIVE", "PAUSED", "CAMPAIGN_PAUSED", "IN_PROCESS",
                     "WITH_ISSUES"])})
if not sets:
    raise SystemExit("ABORT: campaign returned 0 ad sets - refusing to act on "
                     "an empty read")

hit, near, other = [], [], []
for s in sets:
    c = int(s.get("daily_budget") or 0)
    rec = {"id": s["id"], "name": s.get("name"), "status": s.get("status"),
           "prior_cents": c, "prior": c / 100}
    if c == FROM_CENTS:
        hit.append(rec)
    elif int(s.get("lifetime_budget") or 0) > 0:
        # Meta returns the string "0" here, which is truthy - testing the raw
        # value tagged every ad set as lifetime-budgeted and swallowed the
        # near-miss check below.
        rec["note"] = f"  <- lifetime budget " \
                      f"${int(s['lifetime_budget'])/100:.2f}, no daily"
        other.append(rec)
    elif abs(c - FROM_CENTS) <= 100 and c:
        near.append(rec)
    else:
        other.append(rec)

print(f"\n{len(sets)} ad sets in the campaign\n")
print(f"AT EXACTLY ${FROM_CENTS/100:.2f}/DAY -> ${TO_CENTS/100:.2f}/DAY "
      f"({len(hit)})")
if not hit:
    print("  none")
on = [r for r in hit if r["status"] == "ACTIVE"]
off = [r for r in hit if r["status"] != "ACTIVE"]
for lbl, group in (("LIVE - changes today's spend", on),
                   ("PAUSED - no spend effect until reactivated", off)):
    if not group:
        continue
    print(f"\n  {lbl} ({len(group)})")
    for r in sorted(group, key=lambda x: x["name"] or ""):
        print(f"    ${r['prior']:>6.2f} -> ${TO_CENTS/100:>5.2f}   "
              f"{r['status']:<7} {sa(r['name'])[:56]}")

if near:
    print(f"\nNEAR ${FROM_CENTS/100:.2f} BUT NOT EXACT - not touched "
          f"({len(near)})")
    for r in sorted(near, key=lambda x: -x["prior"]):
        print(f"  ${r['prior']:>7.2f}  {r['status']:<7} {sa(r['name'])[:56]}")

if other:
    print(f"\nEVERY OTHER AD SET IN THE CAMPAIGN - not touched ({len(other)})")
    for r in sorted(other, key=lambda x: -x["prior"]):
        print(f"  ${r['prior']:>7.2f}  {r['status']:<7} "
              f"{sa(r['name'])[:52]} {r.get('note', '')}")

live_delta = sum(TO_CENTS / 100 - r["prior"] for r in on)
all_delta = sum(TO_CENTS / 100 - r["prior"] for r in hit)
print(f"\n{len(hit)} ad set(s) to change ({len(on)} live, {len(off)} paused)")
print(f"effect on today's live budget: ${live_delta:+,.2f}/day")
print(f"effect if every one were running: ${all_delta:+,.2f}/day")

if DRY:
    print("\n[DRY] nothing changed. Re-run with --go.")
    raise SystemExit(0)

if not hit:
    raise SystemExit("nothing to do")

json.dump(hit, io.open(HERE / "budget_15_to_5_undo.json", "w",
                       encoding="utf-8"), indent=1)
print(f"\nwrote budget_15_to_5_undo.json ({len(hit)} ad sets, prior budget "
      f"recorded)")

print("\nWRITING")
for r in hit:
    post(r["id"], daily_budget=TO_CENTS)
    print(f"  ${r['prior']:.2f} -> ${TO_CENTS/100:.2f}   {r['status']:<7} "
          f"{sa(r['name'])[:52]}")
    time.sleep(0.4)

print("\nVERIFY")
bad = []
for r in hit:
    s = get(r["id"], {"fields": "name,status,daily_budget"})
    b = int(s.get("daily_budget") or 0) / 100
    ok = abs(b - TO_CENTS / 100) < 0.001
    if not ok:
        bad.append(f"{sa(r['name'])}: ${b:.2f}")
    print(f"  {'OK  ' if ok else 'FAIL'} ${b:>5.2f}/day  "
          f"{s.get('status'):<7} {sa(s.get('name'))[:52]}")
    time.sleep(0.3)
if bad:
    print(f"\n{len(bad)} FAILED:")
    for x in bad:
        print("  " + x)
    raise SystemExit(1)
print(f"\nall {len(hit)} ad set(s) now at ${TO_CENTS/100:.2f}/day")
