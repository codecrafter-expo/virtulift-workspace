"""Find EVERY price and EVERY offer claim in the new campaign's ad copy.

The previous cleaner missed things because its validation regex mirrored its own
removal rules - it looked for "N for $X each" and so never saw a bare "$16
each", and it looked for "buy 2 get 1" and so never saw "Buy 2 Get 2 Free".
A check that shares the cleaner's assumptions validates nothing.

This detector is deliberately independent and broad: it finds every money token
and every buy/get/free construction, then subtracts a short allow-list of what
is actually true. Anything left is wrong by default.

VERIFIED TRUE for v10:
  $64.95        the variant price (Shopify productByHandle)
  Buy 1 Get 1 Free   discount 1470042931251 ACTIVE, and orders #1266/#1267/#1268
                     each shipped 2 units for $64.95
  $75           free-shipping threshold
Everything else - $16, $40, $49.95, Buy 2 Get 2 Free, Buy 3 Get 3 Free - is
unverified or stale.

Read-only.
"""
import io
import json
import re
import time
from collections import Counter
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


ads = get_all(f"{CAMP}/ads",
              {"fields": "name,adset_id,creative{id,name,object_story_spec,"
                         "asset_feed_spec}", "limit": 50,
               "effective_status": ST})
cre = {}
for a in ads:
    c = a.get("creative") or {}
    if c.get("id"):
        cre[c["id"]] = c
print(f"{len(ads)} ads, {len(cre)} distinct creatives\n")

TEXT_KEYS = ("message", "name", "title", "description", "caption",
             "link_description")


def texts(c):
    out = []
    oss = c.get("object_story_spec") or {}
    for blk in ("video_data", "link_data", "photo_data"):
        b = oss.get(blk)
        if not isinstance(b, dict):
            continue
        for k in TEXT_KEYS:
            if b.get(k):
                out.append((k, b[k]))
        for ch in (b.get("child_attachments") or []):
            for k in ("name", "description"):
                if ch.get(k):
                    out.append(("child." + k, ch[k]))
    afs = c.get("asset_feed_spec") or {}
    for key, lbl in (("bodies", "body"), ("titles", "headline"),
                     ("descriptions", "description")):
        for it in (afs.get(key) or []):
            if isinstance(it, dict) and it.get("text"):
                out.append((lbl, it["text"]))
    return out


# broad, assumption-free detectors
MONEY = re.compile(r"\$\s?\d{1,4}(?:[.,]\d{1,2})?")
OFFER = re.compile(
    r"(buy\s*\w+[, ]*get\s*\w+\s*free|bogo|"
    r"get\s*\w+\s*free|\d+\s*%\s*off|half\s*off|"
    r"\d+\s*for\s*\$?\d+|\$?\d+\s*each|free\s*pair)", re.I)

OK_MONEY = {"$64.95", "$75"}
OK_OFFER = re.compile(r"^buy\s*1,?\s*get\s*1\s*free$", re.I)

money = Counter()
offers = Counter()
examples = {}
for cid, c in cre.items():
    for field, txt in texts(c):
        one = " ".join(str(txt).split())
        for m in MONEY.findall(one):
            key = m.replace(" ", "")
            money[key] += 1
            examples.setdefault(("$", key), (field, one))
        for m in OFFER.findall(one):
            s = (m if isinstance(m, str) else m[0]).strip()
            s = " ".join(s.split())
            offers[s.lower()] += 1
            examples.setdefault(("o", s.lower()), (field, one))

print("=" * 92)
print("EVERY MONEY AMOUNT IN THE AD COPY")
print("=" * 92)
for m, n in money.most_common():
    ok = m in OK_MONEY
    print(f"  {chr(111)+chr(107)+chr(32)*3 if ok else chr(87)+chr(82)+chr(79)+chr(78)+chr(71)} {sa(m):<10} x{n}")
    if not ok:
        f, ex = examples[("$", m)]
        print(f"          [{f}] {sa(ex)[:150]}")

print("\n" + "=" * 92)
print("EVERY OFFER CLAIM IN THE AD COPY")
print("=" * 92)
for o, n in offers.most_common():
    ok = bool(OK_OFFER.match(o))
    print(f"  {'ok   ' if ok else 'WRONG'} {sa(o):<34} x{n}")
    if not ok:
        f, ex = examples[("o", o)]
        print(f"          [{f}] {sa(ex)[:150]}")

badm = [m for m in money if m not in OK_MONEY]
bado = [o for o in offers if not OK_OFFER.match(o)]
print("\n" + "=" * 92)
print(f"{len(badm)} wrong price token(s), {len(bado)} wrong offer claim(s)")
json.dump({"money": dict(money), "offers": dict(offers),
           "bad_money": badm, "bad_offers": bado},
          io.open(HERE / "scan_offers.json", "w", encoding="utf-8"), indent=1)
