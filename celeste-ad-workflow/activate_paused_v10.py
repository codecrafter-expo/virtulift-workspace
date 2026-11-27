"""Repoint, rename and switch on the 17 paused ad sets in Interest Testing.

254 ads, 137 distinct creatives. Creatives are immutable, so each link change
means a new creative plus an ad repoint; one new creative per source creative,
reused wherever that creative appears.

Order is deliberate: creatives and renames FIRST, ad set activation LAST, so no
ad set is ever live while still pointing at the old page.

Only the product PATH is swapped. Query strings are preserved, so the 35 ads
carrying ?trybe=<hash> creator-attribution codes keep them.

Handles video_data, link_data (the 60 image ads) and carousel child_attachments
alike - an image ad's link lives somewhere different from a video ad's, and
missing one would leave ads silently on the old page.

Fully resumable: the checkpoint records every creative and every repoint, so a
rate-limit death mid-run picks up where it stopped instead of duplicating work.

Run with --go to write.
"""
import copy
import io
import json
import sys
import time
from pathlib import Path
from urllib.parse import urlsplit, urlunsplit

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

CAMP = "120250331347530073"
V10_PATH = "/products/ultrasculpt-high-waisted-tummy-control-leggings-v10-0"
DRY = "--go" not in sys.argv
ST = json.dumps(["ACTIVE", "PAUSED", "ADSET_PAUSED", "CAMPAIGN_PAUSED",
                 "PENDING_REVIEW", "WITH_ISSUES", "DISAPPROVED",
                 "PREAPPROVED"])

CK = HERE / "activate_paused_v10.json"
state = json.load(io.open(CK, encoding="utf-8")) if CK.exists() else {
    "creatives": {}, "ads": {}, "renamed": {}, "activated": {},
    "orig_links": {}}


def save():
    json.dump(state, io.open(CK, "w", encoding="utf-8"), indent=1)


def sa(x):
    return str(x).encode("ascii", "replace").decode("ascii")


def get(path, params=None, url=None):
    last = None
    for a in range(8):
        p = dict(params or {})
        p["access_token"] = T
        j = requests.get(url or f"{B}/{path}", params=p, timeout=300).json()
        if "error" not in j:
            return j
        last = j
        if j["error"].get("code") in (17, 80004, 4, 1, 2):
            time.sleep(20 * (a + 1))
            continue
        break
    raise RuntimeError("GET " + str(url or path) + ": " + json.dumps(last)[:300])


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
            time.sleep(20 * (a + 1))
            continue
        break
    raise RuntimeError("POST " + str(path) + ": " + json.dumps(last)[:340])


def to_v10(old):
    """Swap the product path, keep scheme/host/query/fragment."""
    p = urlsplit(old)
    return urlunsplit((p.scheme, p.netloc, V10_PATH, p.query, p.fragment))


# Meta RETURNS these on read but REJECTS them on write when the hash is also
# present ("ObjectStorySpecRedundant", 100/1443051). They are derived views of
# image_hash, so carrying a spec straight back from a read fails.
DERIVED = ("image_url", "picture", "image_crops")


def strip_derived(b):
    """Drop read-only mirrors of image_hash from one media block."""
    if not isinstance(b, dict):
        return
    if b.get("image_hash"):
        for k in DERIVED:
            b.pop(k, None)
    for ch in (b.get("child_attachments") or []):
        if isinstance(ch, dict) and ch.get("image_hash"):
            for k in DERIVED:
                ch.pop(k, None)


def swap_links(oss):
    """Rewrite every destination link in an object_story_spec, whatever the
    creative shape. Returns (new_spec, [links_found])."""
    spec = copy.deepcopy(oss)
    found = []

    def fix(d, key):
        if isinstance(d, dict) and d.get(key):
            found.append(d[key])
            d[key] = to_v10(d[key])

    for block in ("video_data", "link_data", "photo_data"):
        b = spec.get(block)
        if not isinstance(b, dict):
            continue
        strip_derived(b)
        fix(b, "link")
        cta = b.get("call_to_action")
        if isinstance(cta, dict):
            fix(cta.get("value") or {}, "link")
        for ch in (b.get("child_attachments") or []):
            fix(ch, "link")
            c2 = ch.get("call_to_action")
            if isinstance(c2, dict):
                fix(c2.get("value") or {}, "link")
    return spec, found


# ---------------------------------------------------------------- pre-flight
plan = json.load(io.open(HERE / "paused_plan.json", encoding="utf-8"))
ids = {r["id"]: r for r in plan}
if len(plan) != 17:
    raise SystemExit(f"ABORT: plan holds {len(plan)} ad sets, expected 17")

print("=" * 78)
print("PRE-FLIGHT")
print("=" * 78)
ads = [a for a in get_all(f"{CAMP}/ads",
                          {"fields": "name,status,effective_status,adset_id,"
                                     "creative{id,object_story_spec,"
                                     "asset_feed_spec,url_tags,"
                                     "contextual_multi_ads,name}",
                           "limit": 50, "effective_status": ST})
       if a.get("adset_id") in ids]
print(f"  {len(ads)} ads across {len(plan)} ad sets")

# confirm every ad set is still paused and still at the budget we recorded
drift = []
for r in plan:
    s = get(r["id"], {"fields": "name,status,daily_budget"})
    if s.get("status") == "ACTIVE":
        drift.append(f"{sa(r['name'])} is already ACTIVE")
    b = int(s.get("daily_budget") or 0) / 100
    if abs(b - r["budget"]) > 0.001:
        drift.append(f"{sa(r['name'])} budget ${b} != recorded ${r['budget']}")
    if s.get("name") != r["name"]:
        drift.append(f"{r['id']} renamed to {sa(s.get('name'))}")
if drift:
    print("\nABORT: the account moved since the plan was written:")
    for d in drift:
        print("   " + d)
    raise SystemExit(1)

by_cre, links = {}, {}
for a in ads:
    c = a.get("creative") or {}
    by_cre.setdefault(c.get("id"), c)
    _, found = swap_links(c.get("object_story_spec") or {})
    for f in found:
        links[f] = links.get(f, 0) + 1
    if not found:
        print(f"  NOTE no link found on {sa(a['name'])[:44]} "
              f"(creative {c.get('id')})")

print(f"  {len(by_cre)} distinct creatives -> {len(by_cre)} new creatives")
print(f"\n  CURRENT DESTINATIONS")
for l, n in sorted(links.items(), key=lambda x: -x[1]):
    note = ""
    if "trybe=" in l:
        note = "  (query kept)"
    if "v3-0" not in l and "v10-0" not in l:
        note = "  <-- DIFFERENT PRODUCT"
    print(f"    x{n:<4} {sa(l)}{note}")

tot = sum(r["budget"] for r in plan)
print(f"\n  RENAMES: {sum(1 for r in plan if r['new'] != r['name'])} of "
      f"{len(plan)}")
print(f"  BUDGET:  +${tot:.2f}/day once activated")

if DRY:
    print(f"\n[DRY] would create {len(by_cre)} creatives, repoint {len(ads)} "
          f"ads, rename {len(plan)} ad sets and activate them. "
          f"Nothing changed.")
    raise SystemExit(0)

# ------------------------------------------------------- 1. new creatives
print("\n" + "=" * 78)
print(f"1. NEW CREATIVES ON v10  ({len(by_cre)})")
print("=" * 78)
n = 0
for cid, c in by_cre.items():
    n += 1
    if cid in state["creatives"]:
        continue
    oss = c.get("object_story_spec") or {}
    nspec, found = swap_links(oss)
    if not found:
        print(f"  !! creative {cid} has no link; left alone")
        state["creatives"][cid] = cid          # repoint becomes a no-op
        save()
        continue
    state["orig_links"][cid] = found
    kw = dict(name=(c.get("name") or "creative")[:88] + " v10LP",
              object_story_spec=json.dumps(nspec))
    afs = c.get("asset_feed_spec")
    if afs:
        kw["asset_feed_spec"] = json.dumps(dict(afs))
    if c.get("url_tags"):
        kw["url_tags"] = c["url_tags"]
    if c.get("contextual_multi_ads"):
        kw["contextual_multi_ads"] = json.dumps(c["contextual_multi_ads"])
    nc = post(f"{ACCT}/adcreatives", **kw)
    state["creatives"][cid] = nc["id"]
    save()
    if n % 10 == 0 or n == len(by_cre):
        print(f"  {len(state['creatives'])}/{len(by_cre)}", flush=True)
    time.sleep(0.3)

# ----------------------------------------------------------- 2. repoint ads
print("\n" + "=" * 78)
print(f"2. REPOINT ADS  ({len(ads)})")
print("=" * 78)
n = 0
for a in ads:
    n += 1
    if a["id"] in state["ads"]:
        continue
    old = (a.get("creative") or {}).get("id")
    new = state["creatives"].get(old)
    if new and new != old:
        post(a["id"], creative=json.dumps({"creative_id": new}))
    if a.get("status") != "ACTIVE":
        post(a["id"], status="ACTIVE")
    state["ads"][a["id"]] = new
    save()
    if n % 25 == 0 or n == len(ads):
        print(f"  {len(state['ads'])}/{len(ads)}", flush=True)
    time.sleep(0.3)

# -------------------------------------------------------------- 3. renames
print("\n" + "=" * 78)
print("3. RENAME AD SETS")
print("=" * 78)
for r in plan:
    if state["renamed"].get(r["id"]):
        continue
    if r["new"] != r["name"]:
        post(r["id"], name=r["new"])
    state["renamed"][r["id"]] = r["new"]
    save()
    print(f"  {sa(r['new'])}")
    time.sleep(0.4)

# ------------------------------------------------------------ 4. activate
print("\n" + "=" * 78)
print("4. ACTIVATE AD SETS")
print("=" * 78)
for r in plan:
    if state["activated"].get(r["id"]):
        continue
    post(r["id"], status="ACTIVE")
    state["activated"][r["id"]] = True
    save()
    print(f"  ON  ${r['budget']:>6.2f}/day  {sa(r['new'])}")
    time.sleep(0.4)

print(f"\ndone: {len(state['ads'])} ads on v10, {len(plan)} ad sets renamed "
      f"and ACTIVE (+${tot:.2f}/day)")
