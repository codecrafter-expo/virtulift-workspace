"""Correct every wrong price and wrong offer in the Creative/Interest Testing
campaign, then repoint all 100 ads.

Why a second pass was needed - three ways the first cleaner was blind:

  1. Its removal rules were written around the examples it had seen
     ("N for $X each"), so a bare "$16 each" and "$40 each" walked straight
     past, and a rung nobody had looked for - "BUY 2 GET 3 FREE" - was never
     considered at all.
  2. Its price rules used literal ASCII digits. Ten creatives write the price in
     MATHEMATICAL BOLD digits ("$<bold>49.95"), which \\$\\s?49\\.95 cannot
     match. The copy looked identical to a human and invisible to the regex.
  3. Worst of all, its validation regex was built from the same assumptions as
     its removal rules, so it confirmed its own blind spots and reported a
     clean pass. A check that shares the cleaner's assumptions checks nothing.

So the gate here is INDEPENDENT and inverted: find every money token and every
buy/get/free construction in the raw creative JSON, fold Unicode digits to
ASCII first, then subtract a short allow-list of what is verified true.
Anything remaining fails the build.

VERIFIED TRUE for v10:
  $64.95             variant price (Shopify)
  Buy 1 Get 1 Free   discount 1470042931251 ACTIVE; orders #1266/#1267/#1268
                     each shipped 2 units for $64.95
  $75                free-shipping threshold
Nothing else is written into copy.

Creatives are immutable, so this builds new ones and repoints the ads.
Run with --go to write.
"""
import copy
import io
import json
import re
import sys
import time
import unicodedata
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

CAMP = "120251059785370073"
DRY = "--go" not in sys.argv
ST = json.dumps(["ACTIVE", "PAUSED", "ADSET_PAUSED", "CAMPAIGN_PAUSED",
                 "PENDING_REVIEW", "WITH_ISSUES", "DISAPPROVED",
                 "PREAPPROVED"])
CK = HERE / "fix_copy.json"
state = json.load(io.open(CK, encoding="utf-8")) if CK.exists() else {
    "creatives": {}, "ads": {}}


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


# --------------------------------------------------------- unicode handling
BOLD0 = 0x1D7CE


def fold(s):
    """Any Unicode decimal digit -> ASCII, so a price can actually be read."""
    return "".join(str(unicodedata.digit(ch))
                   if unicodedata.category(ch) == "Nd" and not ch.isascii()
                   else ch for ch in s)


def styled(num, sample):
    """Render num in the same digit style as sample."""
    if any(BOLD0 <= ord(c) <= 0x1D7FF for c in sample):
        return "".join(chr(BOLD0 + int(c)) if c.isdigit() else c for c in num)
    return num


# ---------------------------------------------------------------- the rules
# \d matches Unicode digits in Python, which is the point: these must catch the
# bold-digit prices too.
def fix_text(s, short):
    """Returns (new, [labels]). short=True for headlines/descriptions."""
    if not isinstance(s, str) or not s.strip():
        return s, []
    out, fired = s, []

    def sub(pat, rep, label, flags=re.I):
        nonlocal out, fired
        new = re.sub(pat, rep, out, flags=flags)
        if new != out:
            fired.append(label)
            out = new

    # 1. the wrong rung, with its wrong per-unit price
    sub(r"BUY\s*2\s*GET\s*3\s*FREE\s*\|\s*\$\s?\d+(?:[.,]\d\d)?\s*each\s*\|?\s*",
        "BUY 1 GET 1 FREE | ", "BUY 2 GET 3 FREE | $16 each")
    sub(r"buy\s*2,?\s*get\s*3,?\s*free", "Buy 1, Get 1 Free",
        "Buy 2 Get 3 Free")

    # 2. stale per-unit prices
    sub(r"\(\s*\$\s?\d+(?:[.,]\d\d)?\s*each\s*", "(", "($N each")
    sub(r"\$\s?\d+(?:[.,]\d\d)?\s*each\s*\|?\s*", "", "$N each")
    sub(r"\$\s?\d+(?:[.,]\d\d)?\s+(?=Lululemon)", "", "$40 Lululemon")

    # 3. the stale signup promo - the welcome offer is no longer 15%/$150
    sub(r"Get\s*\d+\s*%\s*OFF[^.]*?sign\s*up\s*for\s*Email\s*\+\s*SMS\.?",
        "", "15% off first order of $150 signup promo")

    # 4. the unverified rung
    if short:
        sub(r"buy\s*3,?\s*get\s*3,?\s*free", "Buy 1, Get 1 Free",
            "Buy 3 Get 3 Free -> B1G1F")
    else:
        sub(r"[^\w\s]?\s*buy\s*3,?\s*get\s*3,?\s*free\s*[^\w\s]?\s*", " ",
            "Buy 3 Get 3 Free removed")

    # 5. the retired two-pack price, in whatever digit style it is written
    def price(m):
        return "$" + styled("64.95", m.group(0))
    new = re.sub(r"\$\s?\d\d[.,]\d\d", lambda m:
                 price(m) if fold(m.group(0)).replace(" ", "") == "$49.95"
                 else m.group(0), out)
    if new != out:
        fired.append("$49.95 -> $64.95")
        out = new

    if not fired:
        return s, []
    # tidy the joins a removal leaves behind, URLs masked
    keep = []

    def mask(m):
        keep.append(m.group(0))
        return f"\x00U{len(keep)-1}\x00"
    out = re.sub(r"https?://[^\s\"'<>)\]]+", mask, out)
    out = re.sub(r"\|\s*\|", "|", out)
    out = re.sub(r"[ \t]{2,}", " ", out)
    out = re.sub(r"\s+([,.!?;:])", r"\1", out)
    out = out.strip(" \t|,;:-\u2013\u2014")
    for i, u in enumerate(keep):
        out = out.replace(f"\x00U{i}\x00", u)
    if short and sum(ch.isalnum() for ch in out) < 4:
        out = "Buy 1, Get 1 Free"
        fired.append("emptied -> verified fallback")
    return out, fired


DERIVED = ("image_url", "picture", "image_crops")
DEPRECATED_DOF = ("standard_enhancements", "standard_enhancements_catalog")
SHORT_KEYS = ("name", "title", "description", "caption", "link_description")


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


def strip_dof(d):
    d = copy.deepcopy(d)
    cfs = d.get("creative_features_spec")
    if isinstance(cfs, dict):
        for k in DEPRECATED_DOF:
            cfs.pop(k, None)
    return d


def rebuild(c):
    oss = copy.deepcopy(c.get("object_story_spec") or {})
    afs = copy.deepcopy(c.get("asset_feed_spec") or {})
    changes = []
    for blk in ("video_data", "link_data", "photo_data"):
        b = oss.get(blk)
        if not isinstance(b, dict):
            continue
        strip_derived(b)
        for k in ("message",) + SHORT_KEYS:
            if b.get(k):
                new, f = fix_text(b[k], k in SHORT_KEYS)
                if f:
                    changes.append((f"{blk}.{k}", b[k], new, f))
                b[k] = new
        for i, ch in enumerate(b.get("child_attachments") or []):
            for k in ("name", "description"):
                if ch.get(k):
                    new, f = fix_text(ch[k], True)
                    if f:
                        changes.append((f"{blk}.child[{i}].{k}", ch[k], new, f))
                    ch[k] = new
    for key, short in (("bodies", False), ("titles", True),
                       ("descriptions", True)):
        for i, it in enumerate(afs.get(key) or []):
            if isinstance(it, dict) and it.get("text"):
                new, f = fix_text(it["text"], short)
                if f:
                    changes.append((f"afs.{key}[{i}]", it["text"], new, f))
                it["text"] = new
    return oss, afs, changes


# ------------------------------------------------------------------- gather
ads = get_all(f"{CAMP}/ads",
              {"fields": "name,status,adset_id,creative{id,name,"
                         "object_story_spec,asset_feed_spec,url_tags,"
                         "degrees_of_freedom_spec,contextual_multi_ads,"
                         "instagram_user_id}", "limit": 50,
               "effective_status": ST})
cre = {}
for a in ads:
    c = a.get("creative") or {}
    if c.get("id"):
        cre[c["id"]] = c
print(f"{len(ads)} ads, {len(cre)} distinct creatives in the campaign\n")

allch, touched = [], 0
for cid, c in cre.items():
    _, _, ch = rebuild(c)
    if ch:
        touched += 1
    allch += ch
by = {}
for w, o, n, labels in allch:
    for l in labels:
        by[l] = by.get(l, 0) + 1
print("=" * 92)
print("FIXES")
print("=" * 92)
for l, n in sorted(by.items(), key=lambda x: -x[1]):
    print(f"  x{n:<4} {l}")
print(f"\n  {touched} of {len(cre)} creatives change, {len(allch)} edits")

shown, seenpair = 0, set()
print("\n  BEFORE / AFTER")
for w, o, n, labels in allch:
    key = (" ".join(o.split())[:60])
    if key in seenpair:
        continue
    seenpair.add(key)
    print(f"\n  [{w}]  {', '.join(labels)}")
    print(f"    BEFORE  {sa(' '.join(o.split()))[:300]}")
    print(f"    AFTER   {sa(' '.join(n.split()))[:300]}")
    shown += 1
    if shown >= 8:
        break

# ---------------------------------------------------------- independent gate
MONEY = re.compile(r"\$\s?\d{1,4}(?:[.,]\d{1,2})?\+?")
BUYGET = re.compile(r"buy[^.!?\n]{0,18}?get[^.!?\n]{0,18}?free", re.I)
OK_MONEY = {"$64.95", "$75", "$75+"}
OK_OFFER = re.compile(r"^buy\s*(1|one)[^\w]{0,8}(pair[, ]*)?get\s*(1|one)"
                      r"[, ]*free$", re.I)
print("\n" + "=" * 92)
print("INDEPENDENT GATE  (folds unicode digits, allow-list only)")
print("=" * 92)
badm, bado = {}, {}
for cid, c in cre.items():
    oss, afs, _ = rebuild(c)
    blob = fold(json.dumps(oss, ensure_ascii=False)
                + json.dumps(afs, ensure_ascii=False))
    for m in MONEY.findall(blob):
        t = m.replace(" ", "")
        if t not in OK_MONEY:
            badm[t] = badm.get(t, 0) + 1
    for m in BUYGET.findall(blob):
        t = " ".join(m.split()).lower()
        if not OK_OFFER.match(t):
            bado[t] = bado.get(t, 0) + 1
print(f"  money tokens outside the allow-list : {len(badm)}")
for k, v in sorted(badm.items(), key=lambda x: -x[1]):
    print(f"    x{v:<4} {sa(k)}")
print(f"  offer claims outside the allow-list : {len(bado)}")
for k, v in sorted(bado.items(), key=lambda x: -x[1]):
    print(f"    x{v:<4} {sa(k)}")
if badm or bado:
    raise SystemExit("ABORT: wrong price or offer still present - nothing "
                     "written")
print("  PASS - every price is $64.95 or $75, every offer is Buy 1 Get 1 Free")

if DRY:
    print("\n[DRY] nothing written. Re-run with --go.")
    raise SystemExit(0)

print("\n" + "=" * 92)
print(f"NEW CREATIVES ({touched} needed, {len(cre)} total)")
print("=" * 92)
n = 0
for cid, c in cre.items():
    n += 1
    if cid in state["creatives"]:
        continue
    oss, afs, ch = rebuild(c)
    if not ch:
        state["creatives"][cid] = cid      # unchanged, repoint is a no-op
        save()
        continue
    kw = {"name": (c.get("name") or "creative")[:80] + " fix",
          "object_story_spec": json.dumps(oss)}
    if afs:
        kw["asset_feed_spec"] = json.dumps(afs)
    if c.get("degrees_of_freedom_spec"):
        kw["degrees_of_freedom_spec"] = json.dumps(
            strip_dof(c["degrees_of_freedom_spec"]))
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

print("\n" + "=" * 92)
print(f"REPOINT ADS ({len(ads)})")
print("=" * 92)
n = 0
for a in ads:
    n += 1
    if a["id"] in state["ads"]:
        continue
    old = (a.get("creative") or {}).get("id")
    new = state["creatives"].get(old)
    if new and new != old:
        post(a["id"], creative=json.dumps({"creative_id": new}))
    state["ads"][a["id"]] = new
    save()
    if n % 20 == 0 or n == len(ads):
        print(f"  {len(state['ads'])}/{len(ads)}", flush=True)
    time.sleep(0.3)

print(f"\ndone: {touched} creatives rebuilt, {len(ads)} ads repointed")
