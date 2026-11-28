"""What will this account spend today if every live ad set runs to midnight?

The naive answer - sum the daily budgets - is wrong here, and wrong in a
specific direction. A daily budget is a cap on the ad set's whole day, not on
the time remaining. Nineteen ad sets were cut from $15 to $5 earlier today, and
several had ALREADY spent more than $5 before the cut. Those spend nothing more
today. Summing budgets would count money that cannot now be spent.

So, per ad set:   today_total = max(spend_so_far, daily_budget)
                  still_to_come = max(0, daily_budget - spend_so_far)

"Turned on" is reported two ways, because they differ:
  - status == ACTIVE          the toggle the user flipped
  - effective_status == ACTIVE  actually able to deliver (a live ad set inside a
                                paused campaign reads CAMPAIGN_PAUSED and spends
                                nothing)
An ad set with no ACTIVE ad also spends nothing however its own toggle reads, so
ads are counted per ad set.

CBO campaigns hold the budget themselves; their ad sets' budgets do not apply,
so those are rolled up at campaign level instead. Lifetime-budget ad sets pace
over a date range rather than a day and are reported separately rather than
guessed at.

Read-only. Writes nothing.
"""
import json
import time
from datetime import datetime, timezone, timedelta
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

# Meta allows a daily budget to overshoot on any one day and balances across the
# week. 25% is the figure Meta publishes.
OVERSHOOT = 1.25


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


acct = get(ACCT, {"fields": "name,currency,timezone_name,timezone_offset_hours_utc,"
                            "spend_cap,amount_spent,balance,account_status"})
tzoff = float(acct.get("timezone_offset_hours_utc") or 0)
now_acct = datetime.now(timezone.utc) + timedelta(hours=tzoff)
frac = (now_acct.hour * 60 + now_acct.minute) / 1440.0

print("=" * 86)
print(f"{sa(acct.get('name'))}   {acct.get('currency')}   "
      f"{acct.get('timezone_name')} (UTC{tzoff:+g})")
print(f"account clock: {now_acct.strftime('%Y-%m-%d %H:%M')}   "
      f"{frac*100:.0f}% of the day gone, {(1-frac)*100:.0f}% left")
cap = int(acct.get("spend_cap") or 0) / 100
spent_life = int(acct.get("amount_spent") or 0) / 100
print(f"spend cap: " + (f"${cap:,.2f} (lifetime ${spent_life:,.2f} against it)"
                        if cap else "none set"))
print("=" * 86)

camps = {c["id"]: c for c in get_all(
    f"{ACCT}/campaigns",
    {"fields": "name,status,effective_status,daily_budget,lifetime_budget",
     "limit": 300,
     "effective_status": json.dumps(["ACTIVE", "PAUSED", "IN_PROCESS",
                                     "WITH_ISSUES"])})}

sets = get_all(f"{ACCT}/adsets",
               {"fields": "name,status,effective_status,daily_budget,"
                          "lifetime_budget,campaign_id,end_time", "limit": 400,
                "effective_status": json.dumps(
                    ["ACTIVE", "PAUSED", "CAMPAIGN_PAUSED", "IN_PROCESS",
                     "WITH_ISSUES"])})
if not sets:
    raise SystemExit("ABORT: 0 ad sets returned - refusing to report from an "
                     "empty read")

# an ad set with no ACTIVE ad cannot spend, whatever its own toggle says
ads = get_all(f"{ACCT}/ads",
              {"fields": "adset_id,effective_status", "limit": 500,
               "effective_status": json.dumps(["ACTIVE", "PENDING_REVIEW",
                                               "WITH_ISSUES", "PREAPPROVED"])})
nads = {}
for a in ads:
    nads[a.get("adset_id")] = nads.get(a.get("adset_id"), 0) + 1

rows = get_all(f"{ACCT}/insights",
               {"level": "adset", "date_preset": "today",
                "fields": "adset_id,spend", "limit": 500})
spent = {r["adset_id"]: float(r.get("spend") or 0) for r in rows}
yrows = get_all(f"{ACCT}/insights",
                {"level": "adset", "date_preset": "yesterday",
                 "fields": "adset_id,spend", "limit": 500})
yspent = {r["adset_id"]: float(r.get("spend") or 0) for r in yrows}

toggled = [s for s in sets if s.get("status") == "ACTIVE"]
delivering, blocked, noads, lifetime, cbo = [], [], [], [], []
for s in toggled:
    c = camps.get(s.get("campaign_id")) or {}
    rec = {"id": s["id"], "name": s.get("name"),
           "eff": s.get("effective_status"),
           "camp": c.get("name"), "camp_id": s.get("campaign_id"),
           "daily": int(s.get("daily_budget") or 0) / 100,
           "life": int(s.get("lifetime_budget") or 0) / 100,
           "spent": spent.get(s["id"], 0.0),
           "yday": yspent.get(s["id"], 0.0),
           "ads": nads.get(s["id"], 0)}
    # Deliverability is checked BEFORE the budget shape. Testing CBO first put
    # ad sets from a PAUSED CBO campaign into the spending bucket and counted a
    # budget that cannot be spent.
    if s.get("effective_status") != "ACTIVE":
        blocked.append(rec)
    elif rec["ads"] == 0:
        noads.append(rec)
    elif int(c.get("daily_budget") or 0) or int(c.get("lifetime_budget") or 0):
        cbo.append(rec)
    elif rec["life"] > 0 and rec["daily"] == 0:
        lifetime.append(rec)
    else:
        delivering.append(rec)

print(f"\n{len(sets)} ad sets read   |   {len(toggled)} toggled ON   |   "
      f"{len(delivering)} of those can actually spend today\n")

print("WILL SPEND TODAY (daily budget, delivering)")
print(f"  {'spent':>8} {'budget':>8} {'to come':>8} {'day tot':>8} "
      f"{'yday':>8} {'ads':>4}  name")
f_floor = f_exp = f_high = 0.0
done = []
for r in sorted(delivering, key=lambda x: -x["daily"]):
    s_, b = r["spent"], r["daily"]
    tocome = max(0.0, b - s_)
    daytot = max(s_, b)
    f_floor += s_
    f_exp += daytot
    f_high += max(s_, b * OVERSHOOT)
    flag = ""
    if tocome <= 0.005:
        flag = "  <- already at/over budget, stops here"
        done.append(r)
    print(f"  ${s_:>7.2f} ${b:>7.2f} ${tocome:>7.2f} ${daytot:>7.2f} "
          f"${r['yday']:>7.2f} {r['ads']:>4}  {sa(r['name'])[:40]}{flag}")

print(f"\n  ${f_floor:>7.2f} already spent by these {len(delivering)}")
print(f"  ${f_exp - f_floor:>7.2f} still to come if each reaches its budget")
print(f"  ${f_exp:>7.2f} EXPECTED full-day total")
print(f"  ${f_high:>7.2f} upper bound if Meta uses its 25% daily overshoot")

if cbo:
    print(f"\nIN CBO CAMPAIGNS - budget is on the campaign ({len(cbo)} ad sets)")
    seen = {}
    for r in cbo:
        seen.setdefault(r["camp_id"], []).append(r)
    for cid, group in seen.items():
        c = camps.get(cid) or {}
        cb = int(c.get("daily_budget") or 0) / 100
        clb = int(c.get("lifetime_budget") or 0) / 100
        sp = sum(x["spent"] for x in group)
        print(f"  campaign {sa(c.get('name'))[:38]}  {c.get('status')}  "
              f"budget ${cb:.2f}/day" + (f" (lifetime ${clb:.2f})" if clb else "")
              + f"  spent ${sp:.2f}  {len(group)} ad set(s)")
        if not cb:
            print("    lifetime-budget campaign - paced over a range, not "
                  "counted in the day total")
            f_floor += sp
            f_exp += 0.0
            f_high += 0.0
            continue
        f_floor += sp
        f_exp += max(sp, cb)
        f_high += max(sp, cb * OVERSHOOT)

if lifetime:
    print(f"\nLIFETIME BUDGET - paced over a range, not a day ({len(lifetime)})")
    for r in lifetime:
        print(f"  ${r['spent']:>7.2f} today, lifetime budget ${r['life']:.2f}  "
              f"{sa(r['name'])[:44]}")

if blocked:
    print(f"\nTOGGLED ON BUT CANNOT DELIVER ({len(blocked)}) - $0 today")
    for r in blocked:
        print(f"  ${r['daily']:>7.2f}/day  {r['eff']:<16} "
              f"campaign {sa(r['camp'])[:24]}  {sa(r['name'])[:34]}")

if noads:
    print(f"\nTOGGLED ON BUT NO ACTIVE ADS ({len(noads)}) - $0 today")
    for r in noads:
        print(f"  ${r['daily']:>7.2f}/day  {sa(r['name'])[:52]}")

acc = get_all(f"{ACCT}/insights", {"date_preset": "today", "level": "account",
                                   "fields": "spend"})
acct_today = float((acc[0] if acc else {}).get("spend") or 0)
accy = get_all(f"{ACCT}/insights", {"date_preset": "yesterday",
                                    "level": "account", "fields": "spend"})
acct_yday = float((accy[0] if accy else {}).get("spend") or 0)

print("\n" + "=" * 86)
print(f"account spend today so far : ${acct_today:,.2f}   "
      f"(ad-set rows sum to ${f_floor:,.2f})")
print(f"account spend yesterday    : ${acct_yday:,.2f}")
print(f"EXPECTED TOTAL FOR TODAY   : ${f_exp:,.2f}")
print(f"  still to come            : ${max(0.0, f_exp - acct_today):,.2f}")
print(f"  upper bound (25% over)   : ${f_high:,.2f}")
print(f"{len(done)} ad set(s) are already at or past budget and stop here")
print("=" * 86)
