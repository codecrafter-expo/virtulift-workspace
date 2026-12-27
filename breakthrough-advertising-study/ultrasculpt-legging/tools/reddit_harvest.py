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
# and back off exactly as long as it asks.
#
# MEASURED 2026-10-19: a 422 response carries the answer in its own headers --
#   x-ratelimit-reset: 33           (seconds until the window resets)
#   x-ratelimit-reset-at: 1792455540000
# Guessing a backoff shorter than that just re-hits the same wall and burns the
# budget again, which is exactly what an earlier fixed 12s backoff did. So we
# read the header and sleep for precisely as long as it says.
MIN_DELAY = 50.0
MAX_DELAY = 90.0
JITTER = 1.5
MAX_RETRIES = 8
FALLBACK_RESET = 35.0

# Adaptive pacing: raised on every 422, eased back down after sustained success.
_PACE = {"delay": MIN_DELAY, "ok_streak": 0, "throttled": 0}

SUBREDDITS = [
    # Trimmed to the six highest-signal communities. At a measured ~50s
    # sustained rate, the full 14x14 matrix would run ~3 hours for diminishing
    # returns; these six carry the desire and the objections.
    "xxfitness",            # large, active, women's training
    "leggings",             # the category itself
    "PlusSize",             # 1X-3X is a real splinter market here
    "lululemon",            # the aspirational benchmark + dupe discourse
    "femalefashionadvice",  # fit and sizing talk
    "gymsnark",             # the critical voice -- richest objection source
]

# One query per desire or objection. Arctic Shift matches on comment body.
QUERIES = [
    # One per desire or objection, eight highest-value.
    "tummy control",
    "squat proof",
    "see through leggings",
    "waistband rolls",
    "leggings pockets",
    "scrunch butt",
    "lululemon dupe",
    "leggings sizing",
]

SLUG_RE = re.compile(r"[^a-z0-9]+")


def slug(s):
    return SLUG_RE.sub("-", s.lower()).strip("-")


def polite_sleep():
    time.sleep(_PACE["delay"] + random.random() * JITTER)


def _reset_seconds(headers):
    """How long the server says to wait. Prefer the relative header; fall back
    to the absolute one; fall back again to a safe constant."""
    try:
        v = headers.get("x-ratelimit-reset")
        if v is not None:
            return max(1.0, float(v))
    except (TypeError, ValueError):
        pass
    try:
        at = headers.get("x-ratelimit-reset-at")
        if at is not None:
            delta = float(at) / 1000.0 - time.time()
            if 0 < delta < 300:
                return delta
    except (TypeError, ValueError):
        pass
    return FALLBACK_RESET


def _on_throttle():
    _PACE["throttled"] += 1
    _PACE["ok_streak"] = 0
    _PACE["delay"] = min(MAX_DELAY, _PACE["delay"] + 1.5)


def _on_success():
    _PACE["ok_streak"] += 1
    # ease back down only after a decent run of clean responses
    if _PACE["ok_streak"] >= 12 and _PACE["delay"] > MIN_DELAY:
        _PACE["delay"] = max(MIN_DELAY, _PACE["delay"] - 0.5)
        _PACE["ok_streak"] = 0


def fetch(subreddit, query, limit):
    """Returns a list of raw comment dicts. Raises on give-up so a rate limit
    is never silently mistaken for 'no results' -- the exact failure mode this
    workspace's runbooks keep warning about.

    MEASURED: subreddit is REQUIRED. Passing body alone is rejected with
    400 "'body' query parameter requires one of: author, subreddit", so there
    is no cheap all-of-Reddit mode -- the matrix has to be trimmed instead."""
    q = {"body": query, "limit": str(limit)}
    if subreddit:
        q["subreddit"] = subreddit
    params = urllib.parse.urlencode(q)
    url = "%s?%s" % (API, params)
    last = None
    for attempt in range(MAX_RETRIES):
        try:
            req = urllib.request.Request(url, headers=HEADERS)
            with urllib.request.urlopen(req, timeout=90) as r:
                d = json.loads(r.read().decode("utf-8", "replace"))
            _on_success()
            return d.get("data") or []
        except urllib.error.HTTPError as e:
            raw = b""
            try:
                raw = e.read()[:200]
            except Exception:
                pass
            last = "HTTP %d %s" % (e.code, raw.decode("utf-8", "replace"))
            if e.code == 422:
                wait = _reset_seconds(e.headers) + 2.0 + random.random() * 2
                _on_throttle()
                print("      throttled; server says wait %.0fs (pace now %.1fs)"
                      % (wait, _PACE["delay"]))
                time.sleep(wait)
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
    path = os.path.join(RAW_DIR, "%s__%s.json" % (sub or "ALL", slug(query)))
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
    ap.add_argument("--cooldown", type=int, default=0,
                    help="seconds of total silence before the first "
                         "request; clears an escalating rate penalty")
    args = ap.parse_args()

    os.makedirs(RAW_DIR, exist_ok=True)
    pairs = [(s, q) for s in SUBREDDITS for q in QUERIES]

    if args.dry_run:
        print("source     : Arctic Shift public archive (no credentials)")
        print("subreddits : %d" % len(SUBREDDITS))
        print("queries    : %d" % len(QUERIES))
        print("requests   : %d at up to %d comments each" % (len(pairs), args.limit))
        print("est. time  : %.0f min at current pace"
              % (len(pairs) * (_PACE["delay"] + JITTER / 2) / 60))
        print("cost       : $0 -- no key, no account, no paid service")
        return 0

    if args.stage in ("harvest", "all"):
        if args.cooldown:
            # MEASURED: consecutive 422s escalate the reset window (39s then
            # 50s), so retrying through a penalty extends it rather than
            # riding it out. The only thing that clears it is sending nothing.
            print("cooling down %ds before first request..." % args.cooldown)
            time.sleep(args.cooldown)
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
