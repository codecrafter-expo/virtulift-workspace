"""Reddit voice-of-market harvester, via the Arctic Shift public archive.

WHY NOT THE REDDIT API: every unauthenticated reddit.com JSON route returns
HTTP 403 as of 2026-10-19 (tested: www/old/api hosts, browser and descriptive
tool UA, /search.json and /hot.json). Reddit requires OAuth for programmatic
reads, and the in-app browser pane refuses reddit.com under this session's
safety restrictions.

WHY ARCTIC SHIFT: it is a public Pushshift successor that mirrors Reddit from
2005 to present and needs no credentials, no app registration and no key.
Verified working 2026-10-19 against the comments endpoint.

  https://arctic-shift.photon-reddit.com/api/comments/search
      ?subreddit=<sub>&body=<query>&limit=<n>

Comments are the right target anyway -- that is where people actually describe
what they want and what went wrong, which is the Ch. 1 and Ch. 10 evidence.

An existing wrapper exists (github.com/maxjo020418/BAScraper, async, covers
both PullPush and Arctic Shift). It is not used here: this needs one endpoint
with careful pacing, and a dependency-free script is easier to audit and to
re-run on a machine where pip installs are awkward.

MEASURED BEHAVIOUR: the /posts/search endpoint returns 422 "Timeout. Maybe
slow down a bit" under even light load; /comments/search is reliable. Pacing
below is deliberately slow. A 422 is a backoff signal, never an empty result.

Output:
  data/reddit/raw/<sub>__<query-slug>.json
  data/reddit/corpus.jsonl    one normalized comment per line

Resumable: anything already on disk is skipped unless --force.

Usage:
  python reddit_harvest.py --dry-run
  python reddit_harvest.py                 # full harvest
  python reddit_harvest.py --limit 50      # smaller pull per pair
  python reddit_harvest.py --stage corpus  # rebuild corpus.jsonl from cache
"""
import argparse
import json
import os
import random
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(os.path.dirname(HERE), "data", "reddit")
RAW_DIR = os.path.join(DATA, "raw")

API = "https://arctic-shift.photon-reddit.com/api/comments/search"
HEADERS = {
    "User-Agent": "celeste-market-research/1.0 (Breakthrough Advertising desire study)",
    "Accept": "application/json",
}

# Arctic Shift is a free community service. Be a good citizen: slow, serial,
# and back off hard when it says to.
BASE_DELAY = 3.5
JITTER = 1.5
MAX_RETRIES = 6
BACKOFF_422 = 12.0

SUBREDDITS = [
    "xxfitness",
    "leggings",
    "PlusSize",
    "plussizefashion",
    "femalefashionadvice",
    "lululemon",
    "gymsnark",
    "HaulsandDupes",
    "Shein",
    "beyondthebump",
    "loseit",
    "frugalfemalefashion",
    "Mommit",
    "30PlusSkinCare",
]

# One query per desire or objection. Arctic Shift matches on comment body.
QUERIES = [
    "tummy control",
    "squat proof",
    "see through leggings",
    "waistband rolls",
    "leggings pockets",
    "scrunch butt",
    "muffin top leggings",
    "compression leggings",
    "leggings pilling",
    "lululemon dupe",
    "camel toe leggings",
    "postpartum leggings",
    "leggings sizing",
    "butt lifting leggings",
]

SLUG_RE = re.compile(r"[^a-z0-9]+")


def slug(s):
    return SLUG_RE.sub("-", s.lower()).strip("-")


def polite_sleep():
    time.sleep(BASE_DELAY + random.random() * JITTER)


def fetch(subreddit, query, limit):
    """Returns a list of raw comment dicts. Raises on give-up so a rate limit
    is never silently mistaken for 'no results' -- the exact failure mode this
    workspace's runbooks keep warning about."""
    params = urllib.parse.urlencode({
        "subreddit": subreddit, "body": query, "limit": str(limit),
    })
    url = "%s?%s" % (API, params)
    last = None
    for attempt in range(MAX_RETRIES):
        try:
            req = urllib.request.Request(url, headers=HEADERS)
            with urllib.request.urlopen(req, timeout=60) as r:
                d = json.loads(r.read().decode("utf-8", "replace"))
            return d.get("data") or []
        except urllib.error.HTTPError as e:
            raw = b""
            try:
                raw = e.read()[:200]
            except Exception:
                pass
            last = "HTTP %d %s" % (e.code, raw.decode("utf-8", "replace"))
            if e.code == 422:
                # service telling us to slow down -- wait properly
                time.sleep(BACKOFF_422 + attempt * 6 + random.random() * 3)
                continue
            if e.code == 400:
                raise RuntimeError("bad request: %s" % last)
            time.sleep((2 ** attempt) * 2.0 + random.random() * 2)
        except (urllib.error.URLError, ValueError, TimeoutError) as e:
            last = "%s %s" % (type(e).__name__, e)
            time.sleep((2 ** attempt) * 1.8 + random.random())
    raise RuntimeError("give up after %d tries (%s)" % (MAX_RETRIES, last))


def norm(c, subreddit, query):
    body = (c.get("body") or "").strip()
    return {
        "id": c.get("id"),
        "subreddit": c.get("subreddit") or subreddit,
        "query": query,
        "author": c.get("author"),
        "score": c.get("score"),
        "created_utc": c.get("created_utc"),
        "permalink": c.get("permalink"),
        "link_id": c.get("link_id"),
        "text": body,
    }


def is_bot_or_boilerplate(text):
    """Drop automod and mod-bot boilerplate -- it dominates some subs and
    carries no market signal."""
    t = text.lower()
    if t.startswith("^"):
        return True
    markers = ("please read the faq", "i am a bot", "this action was performed",
               "your post has been removed", "automoderator",
               "rules and content guidelines", "contact the moderators")
    return any(m in t for m in markers)


def harvest_one(sub, query, limit, force=False):
    path = os.path.join(RAW_DIR, "%s__%s.json" % (sub, slug(query)))
    if os.path.exists(path) and not force:
        return None
    items = fetch(sub, query, limit)
    with open(path, "w", encoding="utf-8") as f:
        json.dump({"subreddit": sub, "query": query, "count": len(items),
                   "items": items}, f)
    return len(items)


def build_corpus():
    out_path = os.path.join(DATA, "corpus.jsonl")
    seen = set()
    kept = dropped = 0
    with open(out_path, "w", encoding="utf-8") as out:
        if not os.path.isdir(RAW_DIR):
            return out_path, 0, 0
        for fn in sorted(os.listdir(RAW_DIR)):
            if not fn.endswith(".json"):
                continue
            with open(os.path.join(RAW_DIR, fn), encoding="utf-8") as f:
                blob = json.load(f)
            sub = blob.get("subreddit")
            q = blob.get("query")
            for c in blob.get("items") or []:
                rec = norm(c, sub, q)
                cid = rec["id"]
                text = rec["text"]
                if not cid or cid in seen:
                    continue
                if not text or text in ("[deleted]", "[removed]"):
                    continue
                if is_bot_or_boilerplate(text):
                    dropped += 1
                    continue
                seen.add(cid)
                out.write(json.dumps(rec, ensure_ascii=False) + "\n")
                kept += 1
    return out_path, kept, dropped


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--stage", choices=["harvest", "corpus", "all"], default="all")
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--force", action="store_true")
    ap.add_argument("--limit", type=int, default=100)
    args = ap.parse_args()

    os.makedirs(RAW_DIR, exist_ok=True)
    pairs = [(s, q) for s in SUBREDDITS for q in QUERIES]

    if args.dry_run:
        print("source     : Arctic Shift public archive (no credentials)")
        print("subreddits : %d" % len(SUBREDDITS))
        print("queries    : %d" % len(QUERIES))
        print("requests   : %d at up to %d comments each" % (len(pairs), args.limit))
        print("est. time  : %.0f min (serial, deliberately slow)"
              % (len(pairs) * (BASE_DELAY + JITTER / 2) / 60))
        print("cost       : $0 -- no key, no account, no paid service")
        return 0

    if args.stage in ("harvest", "all"):
        total = 0
        for i, (sub, q) in enumerate(pairs, 1):
            try:
                got = harvest_one(sub, q, args.limit, force=args.force)
                if got is None:
                    continue
                total += got
                print("[%3d/%3d] r/%-20s %-22s -> %3d" % (i, len(pairs), sub, q, got))
            except RuntimeError as e:
                print("[%3d/%3d] r/%-20s %-22s -> SKIP (%s)"
                      % (i, len(pairs), sub, q, str(e)[:70]))
            polite_sleep()
        print("harvest done, %d comments fetched" % total)

    if args.stage in ("corpus", "all"):
        path, kept, dropped = build_corpus()
        print("corpus: %s (%d kept, %d bot/boilerplate dropped)"
              % (path, kept, dropped))

    return 0


if __name__ == "__main__":
    sys.exit(main())
