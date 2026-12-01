"""Build the "Creative/Interest Testing" campaign.

  1. duplicate the Interest Testing campaign, shell only, PAUSED
  2. copy the 10 selected ad sets into it, shell only
  3. rebuild every ad: new creative on the v10 landing page with stale offer
     language replaced, then create the ad PAUSED
  4. $5.00/day on every ad set, scheduled to start 00:00 America/Chicago
  5. nothing is switched on

deep_copy is NOT used. It returns "Copy request is too large" (100/1885194) on
ad sets with more than a handful of ads, and it would also drag the source ads
across unchanged, on the wrong landing page. Shell copy plus explicit ad
creation is slower but survives the size limit and lets each creative be fixed
on the way through.

Creatives are immutable, so every link or copy change is a NEW creative. One new
creative per source creative, reused wherever that creative appears.

Fully resumable: the checkpoint records every object created, so a rate-limit
death mid-run continues instead of building duplicates.

Run with --go to write.
"""
import copy
import io
import json
import re
import sys
import time
from datetime import datetime, timedelta, timezone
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

SRC_CAMPAIGN = "120250331347530073"          # Interest Testing (ABO, ACTIVE)
NEW_NAME = "Creative/Interest Testing"
V10 = ("https://celestelamour.com/products/"
       "ultrasculpt-high-waisted-tummy-control-leggings-v10-0")
V10_PATH = "/products/ultrasculpt-high-waisted-tummy-control-leggings-v10-0"
BUDGET = 500                                  # $5.00/day in cents
DRY = "--go" not in sys.argv

CK = HERE / "build_campaign.json"
state = json.load(io.open(CK, encoding="utf-8")) if CK.exists() else {
    "campaign": None, "adsets": {}, "creatives": {}, "ads": {},
    "scheduled": {}}


def save():
    json.dump(state, io.open(CK, "w", encoding="utf-8"), indent=1)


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


def post(path, _tries=6, **data):
    data["access_token"] = T
    last = None
    for a in range(_tries):
        r = requests.post(f"{B}/{path}", data=data, timeout=300)
        j = r.json()
        if r.status_code == 200 and "error" not in j:
            return j
        last = j
        if (j.get("error") or {}).get("code") in (17, 80004, 4, 1, 2):
            time.sleep(25 * (a + 1))
            continue
        break
    raise RuntimeError("POST " + str(path) + ": " + json.dumps(last)[:340])


# ------------------------------------------------------------- copy cleaning
# Each rule is (pattern, replacement, label). Surgical substitutions, not a
# rewrite: the creative's voice is kept, only stale commercial claims move.
#
# Only offer language that is VERIFIED gets written in. B1G1F at $64.95 is
# confirmed two ways: discount 1470042931251 is ACTIVE, and orders
# #1266/#1267/#1268 each shipped 2 units for $64.95. The $99 and $129.95 rungs
# appear NOWHERE - not on the live page, not as a discount - so they are not
# injected into copy. Removing a stale claim is safe; inventing one is not.
#
RULES = [
    # any celestelamour product URL inside the body copy -> the v10 page
    (r"https?://(?:www\.)?celestelamour\.com/products/[^\s)\]]+", V10,
     "in-body product URL -> v10"),
    # the old two-pack price
    (r"\$\s?49\.95", "$64.95", "old $49.95 -> $64.95"),
    # old ladder rungs -> the verified rung
    (r"[Bb]uy\s*2,?\s*[Gg]et\s*1,?\s*[Ff]ree", "Buy 1, Get 1 Free",
     "B2G1F -> B1G1F"),
    (r"[Bb]uy\s*4,?\s*[Gg]et\s*2,?\s*[Ff]ree", "Buy 2, Get 2 Free",
     "B4G2F -> B2G2F"),
    # stale multi-buy pricing that no longer exists anywhere
    (r"\|?\s*\d+\s*for\s*\$\d+(?:\.\d\d)?\s*each\s*\|?", " ",
     "stale 'N for $X each'"),
    # unsubstantiated / stale discount depth
    (r"[-,]?\s*[Uu]p\s*to\s*\d{2}\s*%\s*[Oo]ff[.!]?", " ",
     "stale 'up to N% off'"),
    # dated seasonal framing
    (r"EARLY\s+BLACK\s+FRIDAY\s*:?", " ", "EARLY BLACK FRIDAY"),
    (r"[Bb]uy\s*[Mm]ore,?\s*[Ss]ave\s*[Mm]ore\s*,?", " ",
     "'Buy More, Save More'"),
]

# characters that act as separators in this copy: punctuation plus the emoji
# the ads are littered with. Anything outside the BMP word ranges counts.
SEP = r"[\s\|\-–—•·,;:.!?✅✨ἰ0-ᾯF]"

# a headline reduced to punctuation and emoji is worse than the stale one it
# replaced, so it gets a verified line instead
FALLBACK = {"headline": "Buy 1, Get 1 Free",
            "description": "Free shipping on $75+",
            "body": None}


def letters(s):
    return sum(1 for ch in str(s) if ch.isalnum())


URL_RE = re.compile(r"https?://[^\s\"'<>)\]]+")


def normalise(s):
    """Repair the joins a deletion leaves behind.

    URLs are masked first. An earlier version split letter-from-digit to repair
    welds like "included30-day", which also turned "leggings-v10-0" into
    "leggings-v 10-0" and silently broke the landing-page URL inside 20 ads'
    body copy. Every removal rule now substitutes a space rather than empty, so
    that repair is unnecessary - but URLs stay masked regardless, because no
    text-tidying rule has any business inside one.
    """
    keep = []

    def mask(m):
        keep.append(m.group(0))
        return f"\x00URL{len(keep)-1}\x00"

    s = URL_RE.sub(mask, s)
    # dangling conjunction left pointing at nothing
    s = re.sub(r"\b(and|&|plus|with)\s*(?=[.!?,;:]|$)", "", s, flags=re.I)
    s = re.sub(r"\b(and|&)\s+(?=(?:No|Free|Shop|Buy)\b)", "", s)
    # runs of separators collapse to one space; keep a single real separator
    s = re.sub(r"[ \t]{2,}", " ", s)
    s = re.sub(r"\s+([,.!?;:])", r"\1", s)
    s = re.sub(r"([,;:])\s*\1+", r"\1", s)
    s = re.sub(r"(\n\s*){3,}", "\n\n", s)
    s = s.strip(" \t–—-|,;:")
    for i, u in enumerate(keep):
        s = s.replace(f"\x00URL{i}\x00", u)
    return s


def clean(text, field="body"):
    """Returns (new_text, [labels of rules that fired])."""
    if not isinstance(text, str) or not text.strip():
        return text, []
    out, fired = text, []
    for pat, rep, label in RULES:
        new = re.sub(pat, rep, out)
        if new != out:
            fired.append(label)
            out = new
    if not fired:
        return text, []
    out = normalise(out)
    fb = FALLBACK.get(field)
    if fb and letters(out) < 4:
        out = fb
        fired.append("emptied -> verified fallback")
    return out, fired


def to_v10(old):
    """Swap the product path, keep scheme/host/query/fragment so ?trybe=
    creator-attribution codes survive."""
    p = urlsplit(old)
    return urlunsplit((p.scheme, p.netloc, V10_PATH, p.query, p.fragment))


# Meta RETURNS these on read but REJECTS them on write alongside image_hash
DERIVED = ("image_url", "picture", "image_crops")


# Same class of trap as DERIVED above: Meta RETURNS these inside
# degrees_of_freedom_spec on read and REJECTS them on write - "Creative should
# not include standard enhancements ... has been deprecated" (100/3858504).
# Present on 40 of the 90 source creatives.
DEPRECATED_DOF = ("standard_enhancements", "standard_enhancements_catalog")


def strip_dof(d):
    d = copy.deepcopy(d)
    cfs = d.get("creative_features_spec")
    if isinstance(cfs, dict):
        for k in DEPRECATED_DOF:
            cfs.pop(k, None)
    return d


def strip_derived(b):
    if not isinstance(b, dict):
        return
    if b.get("image_hash"):
        for k in DERIVED:
            b.pop(k, None)
    for ch in (b.get("child_attachments") or []):
        if isinstance(ch, dict) and ch.get("image_hash"):
            for k in DERIVED:
                ch.pop(k, None)


TEXT_KEYS = ("message", "name", "description", "title", "caption",
             "link_description")
FIELD_OF = {"message": "body", "name": "headline", "title": "headline",
            "description": "description", "caption": "description",
            "link_description": "description"}


def rebuild(c):
    """New object_story_spec + asset_feed_spec: v10 links, cleaned copy.
    Returns (oss, afs, [(where, before, after, labels)])."""
    oss = copy.deepcopy(c.get("object_story_spec") or {})
    afs = copy.deepcopy(c.get("asset_feed_spec") or {})
    changes = []

    def fixlink(d, key, where):
        if isinstance(d, dict) and d.get(key):
            old = d[key]
            new = to_v10(old)
            if new != old:
                changes.append((where, old, new, ["link -> v10"]))
            d[key] = new

    for blk in ("video_data", "link_data", "photo_data"):
        b = oss.get(blk)
        if not isinstance(b, dict):
            continue
        strip_derived(b)
        fixlink(b, "link", f"{blk}.link")
        cta = b.get("call_to_action")
        if isinstance(cta, dict):
            fixlink(cta.get("value") or {}, "link", f"{blk}.cta.link")
        for k in TEXT_KEYS:
            if b.get(k):
                new, fired = clean(b[k], FIELD_OF.get(k, "body"))
                if fired:
                    changes.append((f"{blk}.{k}", b[k], new, fired))
                b[k] = new
        for i, ch in enumerate(b.get("child_attachments") or []):
            fixlink(ch, "link", f"{blk}.child[{i}].link")
            c2 = ch.get("call_to_action")
            if isinstance(c2, dict):
                fixlink(c2.get("value") or {}, "link",
                        f"{blk}.child[{i}].cta.link")
            for k in ("name", "description"):
                if ch.get(k):
                    new, fired = clean(ch[k], FIELD_OF.get(k, "body"))
                    if fired:
                        changes.append((f"{blk}.child[{i}].{k}", ch[k], new,
                                        fired))
                    ch[k] = new

    AFS_FIELD = {"bodies": "body", "titles": "headline",
                 "descriptions": "description"}
    for key in ("bodies", "titles", "descriptions"):
        for i, it in enumerate(afs.get(key) or []):
            if isinstance(it, dict) and it.get("text"):
                new, fired = clean(it["text"], AFS_FIELD[key])
                if fired:
                    changes.append((f"afs.{key}[{i}]", it["text"], new, fired))
                it["text"] = new
    for i, it in enumerate(afs.get("link_urls") or []):
        if isinstance(it, dict) and it.get("website_url"):
            old = it["website_url"]
            new = to_v10(old)
            if new != old:
                changes.append((f"afs.link_urls[{i}]", old, new,
                                ["link -> v10"]))
            it["website_url"] = new
    return oss, afs, changes


# ------------------------------------------------------------------ schedule
# 00:00 America/Chicago == 01:00 America/New_York. Chicago is UTC-6 in
# November (CST), so the next local midnight is 06:00 UTC on the next day.
now_utc = datetime.now(timezone.utc)
chi = now_utc - timedelta(hours=6)
start_local = (chi + timedelta(days=1)).replace(hour=0, minute=0, second=0,
                                                microsecond=0)
START = start_local.strftime("%Y-%m-%dT00:00:00-0600")

plan = json.load(io.open(HERE / "the10.json", encoding="utf-8"))
ads = json.load(io.open(HERE / "the10_ads.json", encoding="utf-8"))
if len(plan) != 10:
    raise SystemExit(f"ABORT: the10.json holds {len(plan)}, expected 10")

by_set = {}
for a in ads:
    by_set.setdefault(a.get("adset_id"), []).append(a)
cre = {}
for a in ads:
    c = a.get("creative") or {}
    if c.get("id"):
        cre[c["id"]] = c

print("=" * 92)
print("PLAN")
print("=" * 92)
print(f"  new campaign : {NEW_NAME}  (shell copy of Interest Testing, PAUSED)")
print(f"  ad sets      : {len(plan)}, each $5.00/day, PAUSED")
print(f"  schedule     : {START}  = 00:00 America/Chicago / 01:00 ET")
print(f"  ads          : {len(ads)} rebuilt on {V10}")
print(f"  creatives    : {len(cre)} new")
for r in plan:
    print(f"    {len(by_set.get(r['id'], [])):>3} ads  "
          f"${r['budget']:>8.2f} -> $5.00   {sa(r['name'])[:48]}")

print("\n" + "=" * 92)
print("COPY CHANGES")
print("=" * 92)
allch, touched = [], 0
for cid, c in cre.items():
    _, _, ch = rebuild(c)
    if ch:
        touched += 1
    allch += ch
bylabel = {}
for where, old, new, labels in allch:
    for l in labels:
        bylabel[l] = bylabel.get(l, 0) + 1
for l, n in sorted(bylabel.items(), key=lambda x: -x[1]):
    print(f"  x{n:<4} {l}")
print(f"\n  {touched} of {len(cre)} creatives changed, {len(allch)} edits")

print("\n  SAMPLE (first 6 text edits)")
shown = 0
for where, old, new, labels in allch:
    if where.endswith("link") or "link_urls" in where:
        continue
    print(f"\n  [{where}]  {', '.join(labels)}")
    print(f"    BEFORE  {sa(' '.join(old.split()))[:230]}")
    print(f"    AFTER   {sa(' '.join(new.split()))[:230]}")
    shown += 1
    if shown >= 6:
        break

# ---------------------------------------------------------------- validation
# A cleaner that silently leaves a stale claim in place is worse than no
# cleaner, because it looks like it ran. Re-derive every creative and assert
# nothing stale survives, before a single object is created.
STALE_LEFT = re.compile(
    r"(\d+\s*for\s*\$\d+|up\s*to\s*\d{2}\s*%\s*off|\$\s?49\.95|"
    r"buy\s*2,?\s*get\s*1|black\s+friday|buy\s*more,?\s*save\s*more|"
    r"celestelamour\.com/products/(?!ultrasculpt-high-waisted-tummy-control"
    r"-leggings-v10-0))", re.I)

print("\n" + "=" * 92)
print("VALIDATION")
print("=" * 92)
bad, thin = [], []
for cid, c in cre.items():
    oss, afs, _ = rebuild(c)
    blob = json.dumps(oss, ensure_ascii=False) + json.dumps(afs,
                                                            ensure_ascii=False)
    for m in set(STALE_LEFT.findall(blob)):
        bad.append((cid, m if isinstance(m, str) else m[0]))
for where, old, new, labels in allch:
    if where.endswith("link") or "link_urls" in where:
        continue
    if letters(old) and letters(new) < letters(old) * 0.4:
        thin.append((where, old, new))

print(f"  stale fragments surviving : {len(bad)}")
for cid, m in bad[:12]:
    print(f"    creative {cid}: {sa(m)[:70]}")
print(f"  edits removing >60% of text: {len(thin)}")
for where, old, new in thin[:8]:
    print(f"    [{where}]")
    print(f"      BEFORE {sa(' '.join(old.split()))[:110]}")
    print(f"      AFTER  {sa(' '.join(new.split()))[:110]}")

# every destination link must be the v10 page
links = set()
for cid, c in cre.items():
    oss, afs, _ = rebuild(c)
    blob = json.dumps(oss) + json.dumps(afs)
    links |= set(re.findall(r"https?://[^\"\\\\ ]+", blob))
offpage = [l for l in links if "celestelamour.com" in l
           and V10_PATH not in l]
print(f"  destination links not on v10: {len(offpage)}")
for l in offpage[:8]:
    print(f"    {sa(l)[:100]}")

if bad or offpage:
    raise SystemExit("ABORT: validation failed - nothing was created")
print("  PASS")

if DRY:
    print(f"\n[DRY] nothing created. Re-run with --go.")
    raise SystemExit(0)

# ----------------------------------------------------------- 1. the campaign
print("\n" + "=" * 92)
print("1. CAMPAIGN")
print("=" * 92)
if not state["campaign"]:
    r = post(f"{SRC_CAMPAIGN}/copies", deep_copy="false",
             status_option="PAUSED")
    newc = r.get("copied_campaign_id") or r.get("id")
    # Record the id BEFORE renaming. The first run saved only after the rename,
    # the rename was refused (account UNSETTLED), and the id was lost - leaving
    # an orphan "Interest Testing - Copy" that a re-run would have duplicated.
    # Never let a created object exist outside the checkpoint, even briefly.
    state["campaign"] = newc
    state["campaign_needs_rename"] = True
    save()
CAMP = state["campaign"]
if state.get("campaign_needs_rename"):
    post(CAMP, name=NEW_NAME, status="PAUSED")
    state["campaign_needs_rename"] = False
    save()
c = get(CAMP, {"fields": "name,status,objective,daily_budget,lifetime_budget"})
print(f"  {CAMP}  {sa(c.get('name'))}  {c.get('status')}  "
      f"{c.get('objective')}  campaign budget "
      f"{c.get('daily_budget') or 'none (ABO)'}")
if c.get("name") != NEW_NAME:
    raise SystemExit(f"ABORT: campaign name is {sa(c.get('name'))}")

# ------------------------------------------------------------- 2. the adsets
print("\n" + "=" * 92)
print("2. AD SETS")
print("=" * 92)
for r in plan:
    if state["adsets"].get(r["id"]):
        continue
    # start_time MUST be set at copy time. Meta stamps a copy's start_time with
    # the moment of copying, then refuses to edit it ("Start Time Can't Be
    # Edited", 100/1487057) because that moment has already passed. The copies
    # endpoint accepts start_time directly and it holds; a follow-up POST does
    # not.
    cp = post(f"{r['id']}/copies", campaign_id=CAMP, deep_copy="false",
              status_option="PAUSED", start_time=START)
    nid = cp.get("copied_adset_id") or cp.get("id")
    # record before any further edit, same reason as the campaign above
    state["adsets"][r["id"]] = nid
    save()
    post(nid, name=r["name"], daily_budget=BUDGET, status="PAUSED")
    print(f"  {nid}  $5.00/day  {START}  {sa(r['name'])[:50]}")
    time.sleep(0.5)

# ---------------------------------------------------------- 3. the creatives
print("\n" + "=" * 92)
print(f"3. CREATIVES ({len(cre)})")
print("=" * 92)
n = 0
for cid, c in cre.items():
    n += 1
    if cid in state["creatives"]:
        continue
    oss, afs, _ = rebuild(c)
    kw = {"name": (c.get("name") or "creative")[:84] + " v10LP",
          "object_story_spec": json.dumps(oss)}
    if afs:
        kw["asset_feed_spec"] = json.dumps(afs)
    # Carry the SOURCE's degrees_of_freedom_spec. A text-only asset_feed_spec
    # zero-delivers without one and the flag is immutable once set, so it must
    # be right first time - and a guessed value was wrong: an earlier version
    # invented {"standard_enhancements": OPT_OUT} and every creative was
    # refused.
    dof = c.get("degrees_of_freedom_spec")
    if dof:
        kw["degrees_of_freedom_spec"] = json.dumps(strip_dof(dof))
    if c.get("contextual_multi_ads"):
        kw["contextual_multi_ads"] = json.dumps(c["contextual_multi_ads"])
    if c.get("instagram_user_id"):
        kw["instagram_user_id"] = c["instagram_user_id"]
    if c.get("url_tags"):
        kw["url_tags"] = c["url_tags"]
    nc = post(f"{ACCT}/adcreatives", **kw)
    state["creatives"][cid] = nc["id"]
    save()
    if n % 10 == 0 or n == len(cre):
        print(f"  {len(state['creatives'])}/{len(cre)}", flush=True)
    time.sleep(0.3)

# ---------------------------------------------------------------- 4. the ads
print("\n" + "=" * 92)
print(f"4. ADS ({len(ads)})")
print("=" * 92)
n = 0
for a in ads:
    n += 1
    if a["id"] in state["ads"]:
        continue
    dest = state["adsets"].get(a.get("adset_id"))
    newcre = state["creatives"].get((a.get("creative") or {}).get("id"))
    if not dest or not newcre:
        raise SystemExit(f"ABORT: no destination for ad {a['id']}")
    na = post(f"{ACCT}/ads", _tries=4, name=a.get("name") or "ad",
              adset_id=dest, creative=json.dumps({"creative_id": newcre}),
              status="PAUSED")
    state["ads"][a["id"]] = na["id"]
    save()
    if n % 20 == 0 or n == len(ads):
        print(f"  {len(state['ads'])}/{len(ads)}", flush=True)
    time.sleep(0.3)

print(f"\ndone: campaign {CAMP}, {len(state['adsets'])} ad sets, "
      f"{len(state['creatives'])} creatives, {len(state['ads'])} ads - all "
      f"PAUSED")
