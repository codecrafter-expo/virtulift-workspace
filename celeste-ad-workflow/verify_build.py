"""Independent read-back of the new campaign. Reads the API, not the
checkpoint - a checkpoint only records what the script believed it did.

Asserts, and prints a FAIL line for each that does not hold:
  - campaign named exactly "Creative/Interest Testing", PAUSED, ABO
  - exactly 10 ad sets and no more
  - every ad set $5.00/day, PAUSED, start_time 2026-12-01T00:00:00-0600
  - the 10 names match the 10 that were selected
  - 100 ads, every one PAUSED
  - every destination link is the v10 page
  - no stale offer language survives anywhere
  - the SOURCE ad sets were not modified
"""
import io
import json
import re
import time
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
B = f"https://graph.facebook.com/{env.get('GRAPH_VERSION', 'v21.0')}"

CAMP = "120251059785370073"
NEW_NAME = "Creative/Interest Testing"
V10_PATH = "/products/ultrasculpt-high-waisted-tummy-control-leggings-v10-0"
START = "2026-12-01T00:00:00-0600"
ST = json.dumps(["ACTIVE", "PAUSED", "ADSET_PAUSED", "CAMPAIGN_PAUSED",
                 "PENDING_REVIEW", "WITH_ISSUES", "DISAPPROVED",
                 "PREAPPROVED"])
fails = []


def sa(x):
    return str(x).encode("ascii", "replace").decode("ascii")


def ck(cond, msg):
    if not cond:
        fails.append(msg)
    print(f"  {'OK  ' if cond else 'FAIL'} {msg}")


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


print("=" * 90)
print("CAMPAIGN")
print("=" * 90)
c = get(CAMP, {"fields": "name,status,effective_status,objective,"
                         "daily_budget,lifetime_budget,created_time"})
print(f"  {CAMP}  {sa(c.get('name'))}")
ck(c.get("name") == NEW_NAME, f"name is exactly '{NEW_NAME}'")
ck(c.get("status") == "PAUSED", f"campaign is PAUSED (is {c.get('status')})")
ck(not (c.get("daily_budget") or c.get("lifetime_budget")),
   "campaign holds no budget (ABO, budgets live on the ad sets)")

print("\n" + "=" * 90)
print("AD SETS")
print("=" * 90)
sets = get_all(f"{CAMP}/adsets",
               {"fields": "name,status,effective_status,daily_budget,"
                          "start_time,end_time", "limit": 200,
                "effective_status": json.dumps(
                    ["ACTIVE", "PAUSED", "CAMPAIGN_PAUSED", "IN_PROCESS",
                     "WITH_ISSUES"])})
print(f"  {'budget':>8} {'status':<8} {'start_time':<26} name")
for s in sorted(sets, key=lambda x: x.get("name") or ""):
    print(f"  ${int(s.get('daily_budget') or 0)/100:>7.2f} "
          f"{s.get('status'):<8} {sa(s.get('start_time')):<26} "
          f"{sa(s.get('name'))[:44]}")
print()
ck(len(sets) == 10, f"exactly 10 ad sets in the campaign (found {len(sets)})")
ck(all(int(s.get("daily_budget") or 0) == 500 for s in sets),
   "every ad set is $5.00/day")
ck(all(s.get("status") == "PAUSED" for s in sets),
   "every ad set is PAUSED")
ck(all(str(s.get("start_time", "")).startswith("2026-12-01T00:00") for s in sets),
   "every ad set starts 2026-12-01 00:00 CT (= 01:00 ET)")

plan = json.load(io.open(HERE / "the10.json", encoding="utf-8"))
want = {r["name"] for r in plan}
got = {s.get("name") for s in sets}
ck(want == got, "the 10 names match the 10 that were selected")
for n in (want - got):
    print(f"       missing: {sa(n)}")
for n in (got - want):
    print(f"       unexpected: {sa(n)}")

print("\n" + "=" * 90)
print("ADS")
print("=" * 90)
ads = get_all(f"{CAMP}/ads",
              {"fields": "name,status,effective_status,adset_id,"
                         "creative{id,object_story_spec,asset_feed_spec}",
               "limit": 50, "effective_status": ST})
per = {}
for a in ads:
    per[a.get("adset_id")] = per.get(a.get("adset_id"), 0) + 1
byid = {s["id"]: s.get("name") for s in sets}
for sid, n in sorted(per.items(), key=lambda x: -x[1]):
    print(f"  {n:>3} ads   {sa(byid.get(sid))[:52]}")
print()
ck(len(ads) == 100, f"100 ads in the campaign (found {len(ads)})")
ck(all(a.get("status") == "PAUSED" for a in ads), "every ad is PAUSED")

print("\n" + "=" * 90)
print("LINKS AND COPY")
print("=" * 90)
STALE = re.compile(
    r"(\d+\s*for\s*\$\d+|up\s*to\s*\d{2}\s*%\s*off|\$\s?49\.95|"
    r"buy\s*2,?\s*get\s*1|black\s+friday|buy\s*more,?\s*save\s*more)", re.I)
URL = re.compile(r"https?://[^\s\"'\\<>)\]]+")
links, stale_hits = {}, []
for a in ads:
    c2 = a.get("creative") or {}
    blob = (json.dumps(c2.get("object_story_spec") or {}, ensure_ascii=False)
            + json.dumps(c2.get("asset_feed_spec") or {}, ensure_ascii=False))
    for u in URL.findall(blob):
        if "celestelamour.com" in u:
            links[u] = links.get(u, 0) + 1
    for m in set(STALE.findall(blob)):
        stale_hits.append((a["id"], m if isinstance(m, str) else m[0]))
off = {u: n for u, n in links.items() if V10_PATH not in u}
print(f"  {len(links)} distinct celestelamour link(s) across the ads")
for u, n in sorted(links.items(), key=lambda x: -x[1])[:6]:
    print(f"    x{n:<4} {sa(u)[:94]}")
print()
ck(not off, f"every destination link is the v10 page "
            f"({len(off)} off-page link(s))")
for u, n in list(off.items())[:6]:
    print(f"       x{n} {sa(u)[:90]}")
ck(not stale_hits, f"no stale offer language survives "
                   f"({len(stale_hits)} hit(s))")
for aid, m in stale_hits[:8]:
    print(f"       ad {aid}: {sa(m)[:60]}")

print("\n" + "=" * 90)
print("SOURCES UNTOUCHED")
print("=" * 90)
drift = []
for r in plan:
    s = get(r["id"], {"fields": "name,status,campaign_id,daily_budget"})
    if s.get("campaign_id") == CAMP:
        drift.append(f"{sa(r['name'])} MOVED into the new campaign")
    if s.get("name") != r["name"]:
        drift.append(f"{sa(r['name'])} renamed to {sa(s.get('name'))}")
ck(not drift, "the 10 source ad sets are still in their own campaigns, "
              "unrenamed")
for d in drift:
    print(f"       {d}")

print("\n" + "=" * 90)
if fails:
    print(f"{len(fails)} CHECK(S) FAILED")
    for f in fails:
        print("  - " + f)
    raise SystemExit(1)
print("ALL CHECKS PASSED")
print("=" * 90)
