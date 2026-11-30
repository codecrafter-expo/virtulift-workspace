"""Read-only. Resolve the 10 selected ad sets, count their ads, and dump every
piece of ad copy with its destination link, flagging stale offer language.

The 10 are identified by (ad set name, campaign name) read off the Ads Manager
screenshot. Matching on BOTH is deliberate: ad set names repeat across campaigns
in this account, and a name-only match would silently pull the wrong object into
a new campaign.

Nothing is created or changed here.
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
ACCT = "act_" + env["META_AD_ACCOUNT_ID"].replace("act_", "")
B = f"https://graph.facebook.com/{env.get('GRAPH_VERSION', 'v21.0')}"

# (ad set name fragment, campaign name fragment) from the screenshot
WANT = [
    ("Fabletics - v3LP @catshrank (3)", "Interest Testing"),
    ("Athleisure + Streetwear - v3LP @catshrank batch#66", "Interest Testing"),
    ("Athleisure + Streetwear - v3LP (winner", "Interest Testing"),
    ("Athleisure + Streetwear - v3LP @catshrank (3)", "Interest Testing"),
    ("Gymshark (sporting goods)", "Interest Testing - Chase Method"),
    ("Broad - Bronny", "Creative Testing - Bronny Method"),
    ("Lulu", "Interest Testing - Chase Method"),
    ("Fabletics - v10LP", "Interest Testing"),
    # Three ad sets matched the truncated screenshot label. This one was
    # confirmed against the row's own numbers: $40.00/day, $496.72 spent, 8,030
    # impressions, 291 link clicks, CTR 4.67%, 9 purchases. The other two are
    # "PDP: Gym ..." ($50/day, $124.75) and "PDP: GymShark ..." ($10/day, $0).
    ("PDP Template | Creatives: Halara Inspiration Creatives | "
     "Ad Text: Halara Inspiration",
     "Landing Page Testing | Broad Winning CTR"),
    ("Fabletics - v3LP @catshrank batch#66 (6)", "Interest Testing"),
]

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


camps = {c["id"]: c for c in get_all(
    f"{ACCT}/campaigns",
    {"fields": "name,status,objective,daily_budget,lifetime_budget,"
               "bid_strategy,special_ad_categories,buying_type", "limit": 300,
     "effective_status": json.dumps(["ACTIVE", "PAUSED", "IN_PROCESS",
                                     "WITH_ISSUES"])})}
sets = get_all(f"{ACCT}/adsets",
               {"fields": "name,status,effective_status,campaign_id,"
                          "daily_budget,lifetime_budget,start_time,end_time,"
                          "optimization_goal,billing_event,bid_strategy,"
                          "destination_type,promoted_object", "limit": 500,
                "effective_status": json.dumps(
                    ["ACTIVE", "PAUSED", "CAMPAIGN_PAUSED", "IN_PROCESS",
                     "WITH_ISSUES"])})

print("=" * 90)
print("RESOLVING THE 10 SELECTED AD SETS")
print("=" * 90)
chosen, problems = [], []
for an, cn in WANT:
    hits = []
    for s in sets:
        c = camps.get(s.get("campaign_id")) or {}
        if (an.lower() in (s.get("name") or "").lower()
                and cn.lower() in (c.get("name") or "").lower()):
            hits.append((s, c))
    # prefer an exact name match when a fragment matches several
    exact = [h for h in hits if (h[0].get("name") or "").strip().lower()
             == an.strip().lower()]
    if len(hits) > 1 and len(exact) == 1:
        hits = exact
    if len(hits) != 1:
        problems.append((an, cn, [(sa(h[0]["name"]), sa(h[1].get("name")))
                                  for h in hits]))
        print(f"  !! {len(hits)} matches for '{sa(an)}' in '{sa(cn)}'")
        for h in hits:
            print(f"       {h[0]['id']}  {sa(h[0]['name'])}  "
                  f"[{sa(h[1].get('name'))}]")
        continue
    s, c = hits[0]
    chosen.append({"id": s["id"], "name": s["name"], "camp_id": c["id"],
                   "camp": c.get("name"), "status": s.get("status"),
                   "budget": int(s.get("daily_budget") or 0) / 100,
                   "life": int(s.get("lifetime_budget") or 0) / 100,
                   "opt": s.get("optimization_goal"),
                   "bill": s.get("billing_event"),
                   "bid": s.get("bid_strategy"),
                   "cbo": bool(c.get("daily_budget") or c.get("lifetime_budget")),
                   "obj": c.get("objective")})
    print(f"  OK  {s['id']}  ${int(s.get('daily_budget') or 0)/100:>8.2f}/day  "
          f"{s.get('status'):<7} {sa(s['name'])[:44]:<46} [{sa(c.get('name'))[:30]}]")

if problems or len(chosen) != 10:
    print(f"\nABORT: resolved {len(chosen)} of 10 - not proceeding on a "
          f"partial or ambiguous match")
    raise SystemExit(1)

json.dump(chosen, io.open(HERE / "the10.json", "w", encoding="utf-8"), indent=1)
print(f"\nresolved all 10, wrote the10.json")
print(f"campaigns involved: "
      f"{sorted({sa(r['camp']) for r in chosen})}")
print(f"objectives: {sorted({r['obj'] for r in chosen})}")
print(f"optimization goals: {sorted({r['opt'] for r in chosen})}")
print(f"any inside a CBO campaign: {[sa(r['name']) for r in chosen if r['cbo']]}")

ids = {r["id"] for r in chosen}
print("\n" + "=" * 90)
print("ADS IN THOSE 10 AD SETS")
print("=" * 90)
allads = []
for r in chosen:
    ads = get_all(f"{r['id']}/ads",
                  {"fields": "name,status,effective_status,adset_id,"
                             "creative{id,name,object_story_spec,"
                             "asset_feed_spec,url_tags,object_type,"
                             "effective_object_story_id}",
                   "limit": 50, "effective_status": ST})
    allads += ads
    print(f"  {len(ads):>3} ads   {sa(r['name'])[:52]}")
print(f"\n  {len(allads)} ads total across the 10 ad sets")
cre = {}
for a in allads:
    c = a.get("creative") or {}
    if c.get("id"):
        cre[c["id"]] = c
print(f"  {len(cre)} distinct creatives")

json.dump(allads, io.open(HERE / "the10_ads.json", "w", encoding="utf-8"),
          indent=1)

# ---------------------------------------------------------------- copy audit
OFFER = re.compile(
    r"(buy\s*\d|b\d\s*g\d|bogo|get\s+(one|two|three|1|2|3)\s+free|"
    r"\d+%\s*off|half\s+off|\$\s?\d+(\.\d\d)?|free\s+(pair|legging)|"
    r"code\s+[A-Z0-9]{4,}|CELESTE\d+|WELCOME\d+)", re.I)


def texts(c):
    """Every human-readable string on a creative, whatever its shape."""
    out = []
    oss = c.get("object_story_spec") or {}
    for blk in ("video_data", "link_data", "photo_data"):
        b = oss.get(blk)
        if not isinstance(b, dict):
            continue
        for k in ("message", "name", "description", "title", "caption",
                  "link_description"):
            if b.get(k):
                out.append((blk + "." + k, b[k]))
        cta = b.get("call_to_action") or {}
        v = cta.get("value") or {}
        if v.get("link"):
            out.append(("cta.link", v["link"]))
        if b.get("link"):
            out.append((blk + ".link", b["link"]))
        for i, ch in enumerate(b.get("child_attachments") or []):
            for k in ("name", "description", "link"):
                if ch.get(k):
                    out.append((f"child[{i}].{k}", ch[k]))
    afs = c.get("asset_feed_spec") or {}
    for key, field in (("bodies", "text"), ("titles", "text"),
                       ("descriptions", "text"), ("link_urls", "website_url")):
        for i, it in enumerate(afs.get(key) or []):
            if isinstance(it, dict) and it.get(field):
                out.append((f"afs.{key}[{i}]", it[field]))
    return out


print("\n" + "=" * 90)
print("AD COPY - every creative, with offer language flagged")
print("=" * 90)
links = {}
flagged = 0
for cid, c in cre.items():
    ts = texts(c)
    hits = []
    for where, val in ts:
        if where.endswith("link") or where.startswith("afs.link_urls"):
            links[val] = links.get(val, 0) + 1
            continue
        m = OFFER.findall(str(val))
        if m:
            hits.append((where, val))
    if hits:
        flagged += 1
        print(f"\n  creative {cid}  {sa(c.get('name'))[:50]}")
        for where, val in hits:
            print(f"    [{where}] {sa(val)[:200]}")

print("\n" + "=" * 90)
print(f"{flagged} of {len(cre)} creatives carry offer-like language")
print("\nDESTINATION LINKS IN USE")
for l, n in sorted(links.items(), key=lambda x: -x[1]):
    tag = ""
    if "v10-0" in l:
        tag = "  <- already v10"
    elif "v3-0" in l:
        tag = "  <- v3, must move"
    else:
        tag = "  <- OTHER PAGE, check"
    print(f"  x{n:<4} {sa(l)[:96]}{tag}")
