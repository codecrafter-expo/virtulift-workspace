"""Reddit voice-of-market harvester for the scrunch / tummy-control legging market.

Reads Reddit's public JSON endpoints. No API key, no paid service, no auth.

Pattern borrowed from Claude Code/halara-pipeline/scrape_reviews_api.py:
plain urllib, browser-ish headers, serial requests with jitter, resumable
on-disk cache, and backoff that treats 429/503 as "slow down", not "empty".

Two stages:
  1. search  -- for each (subreddit, query) pair, collect matching posts
  2. threads -- for each kept post, pull its full comment tree

Output (one file per stage, plus a flat corpus):
  data/reddit/search/<sub>__<query-slug>.json
  data/reddit/threads/<post_id>.json
  data/reddit/corpus.jsonl        one normalized record per line

Resumable: anything already on disk is skipped unless --force.

Usage:
  python reddit_harvest.py --dry-run          # print the plan, fetch nothing
  python reddit_harvest.py --stage search
  python reddit_harvest.py --stage threads --max-threads 200
  python reddit_harvest.py --stage corpus     # build corpus.jsonl from cache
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
SEARCH_DIR = os.path.join(DATA, "search")
THREAD_DIR = os.path.join(DATA, "threads")

# Reddit asks for a descriptive UA naming the tool and a contact. Generic
# browser UAs get throttled harder and are against their stated policy.
UA = "python:celeste-market-research:1.0 (Breakthrough Advertising desire study; contact via repo)"
HEADERS = {
    "User-Agent": UA,
    "Accept": "application/json, text/plain, */*",
    "Accept-Language": "en-US,en;q=0.9",
}

# ---------------------------------------------------------------------------
# Auth.
#
# VERIFIED 2026-10-19: every unauthenticated JSON route returns HTTP 403 --
# www.reddit.com, old.reddit.com, api.reddit.com, both a browser UA and a
# descriptive tool UA, on both /search.json and /hot.json. Reddit now requires
# OAuth for programmatic reads. This is a policy block, not an IP ban.
#
# The fix is free and takes about two minutes:
#   1. https://www.reddit.com/prefs/apps -> "create another app..."
#   2. choose type "script", any name, redirect uri http://localhost:8080
#   3. put the two values in tools/.env (which .gitignore already denies):
#        REDDIT_CLIENT_ID=...
#        REDDIT_CLIENT_SECRET=...
#
# A script app needs no user account data and no review. The authenticated
# limit is 100 queries/minute, far more than this corpus needs.
# ---------------------------------------------------------------------------
TOKEN_URL = "https://www.reddit.com/api/v1/access_token"
OAUTH_HOST = "https://oauth.reddit.com"
_TOKEN = {"value": None, "expires": 0.0}


def _load_env():
    """Read tools/.env without adding a dependency. Values stay on disk."""
    path = os.path.join(HERE, ".env")
    if not os.path.exists(path):
        return {}
    env = {}
    with open(path, encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            k, v = line.split("=", 1)
            env[k.strip()] = v.strip().strip('"').strip("'")
    return env


def get_token():
    """Client-credentials token for a script app. Cached until it expires."""
    now = time.time()
    if _TOKEN["value"] and now < _TOKEN["expires"] - 60:
        return _TOKEN["value"]
    env = _load_env()
    cid = env.get("REDDIT_CLIENT_ID") or os.environ.get("REDDIT_CLIENT_ID")
    csec = env.get("REDDIT_CLIENT_SECRET") or os.environ.get("REDDIT_CLIENT_SECRET")
    if not cid or not csec:
        raise RuntimeError(
            "no Reddit credentials. Unauthenticated access is 403 as of "
            "2026-10-19. Create a free script app at "
            "https://www.reddit.com/prefs/apps and add REDDIT_CLIENT_ID and "
            "REDDIT_CLIENT_SECRET to tools/.env (see header comment)."
        )
    import base64
    basic = base64.b64encode(("%s:%s" % (cid, csec)).encode()).decode()
    body = urllib.parse.urlencode({"grant_type": "client_credentials"}).encode()
    req = urllib.request.Request(TOKEN_URL, data=body, headers={
        "Authorization": "Basic " + basic,
        "User-Agent": UA,
        "Content-Type": "application/x-www-form-urlencoded",
    })
    with urllib.request.urlopen(req, timeout=30) as r:
        d = json.loads(r.read().decode("utf-8", "replace"))
    _TOKEN["value"] = d["access_token"]
    _TOKEN["expires"] = now + float(d.get("expires_in", 3600))
    return _TOKEN["value"]


def auth_headers():
    h = dict(HEADERS)
    h["Authorization"] = "bearer " + get_token()
    return h


def to_oauth(url):
    """Rewrite a public reddit.com URL to the OAuth host, which serves the
    same JSON shape. .json suffixes are optional there but harmless."""
    return url.replace("https://www.reddit.com", OAUTH_HOST)

# Unauthenticated Reddit is roughly 10 req/min before it starts refusing.
# Stay well under it: this corpus is small and we only build it once.
BASE_DELAY = 3.0
JITTER = 1.5
MAX_RETRIES = 5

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
    "fitness30plus",
    "Mommit",
]

# Each query targets one desire or one objection. Keep them short: Reddit
# search is literal and long queries return nothing.
QUERIES = [
    "tummy control leggings",
    "squat proof leggings",
    "see through leggings",
    "leggings waistband rolls down",
    "leggings with pockets",
    "scrunch butt leggings",
    "BBL leggings",
    "leggings muffin top",
    "compression leggings comfortable",
    "leggings pilling",
    "lululemon dupe leggings",
    "leggings camel toe",
    "postpartum leggings tummy",
    "leggings sizing inconsistent",
]

SLUG_RE = re.compile(r"[^a-z0-9]+")


def slug(s):
    return SLUG_RE.sub("-", s.lower()).strip("-")


def ensure_dirs():
    for d in (SEARCH_DIR, THREAD_DIR):
        os.makedirs(d, exist_ok=True)


def polite_sleep():
    time.sleep(BASE_DELAY + random.random() * JITTER)


def get_json(url):
    """GET with backoff. Raises on give-up so callers never mistake a
    rate-limit for an empty result -- the failure mode the workspace
    runbooks repeatedly warn about."""
    last = None
    url = to_oauth(url)
    for attempt in range(MAX_RETRIES):
        try:
            req = urllib.request.Request(url, headers=auth_headers())
            with urllib.request.urlopen(req, timeout=45) as r:
                raw = r.read().decode("utf-8", "replace")
            return json.loads(raw)
        except urllib.error.HTTPError as e:
            last = "HTTP %d" % e.code
            if e.code == 401:
                # token expired mid-run -- force a refresh and retry
                _TOKEN["value"] = None
                time.sleep(1.0)
                continue
            if e.code in (404, 403):
                raise RuntimeError("%s for %s" % (last, url))
            # 429 / 503 -> back off hard
            time.sleep((2 ** attempt) * 2.0 + random.random() * 2)
        except (urllib.error.URLError, ValueError, TimeoutError) as e:
            last = str(e)
            time.sleep((2 ** attempt) * 1.5 + random.random())
    raise RuntimeError("give up after %d tries (%s): %s" % (MAX_RETRIES, last, url))


def search_one(sub, query, force=False):
    path = os.path.join(SEARCH_DIR, "%s__%s.json" % (sub, slug(query)))
    if os.path.exists(path) and not force:
        return None
    params = urllib.parse.urlencode({
        "q": query, "restrict_sr": "on", "sort": "relevance",
        "t": "all", "limit": "100", "raw_json": "1",
    })
    url = "https://www.reddit.com/r/%s/search.json?%s" % (sub, params)
    data = get_json(url)
    posts = []
    for ch in (data.get("data", {}).get("children") or []):
        d = ch.get("data") or {}
        posts.append({
            "post_id": d.get("id"),
            "subreddit": d.get("subreddit"),
            "title": d.get("title"),
            "selftext": d.get("selftext") or "",
            "score": d.get("score"),
            "num_comments": d.get("num_comments"),
            "created_utc": d.get("created_utc"),
            "permalink": d.get("permalink"),
            "over_18": d.get("over_18"),
            "query": query,
        })
    with open(path, "w", encoding="utf-8") as f:
        json.dump({"subreddit": sub, "query": query, "count": len(posts),
                   "posts": posts}, f, indent=1)
    return len(posts)


def _walk_comments(node, out, depth=0):
    if not isinstance(node, dict):
        return
    d = node.get("data") or {}
    body = (d.get("body") or "").strip()
    if body and body not in ("[deleted]", "[removed]"):
        out.append({
            "comment_id": d.get("id"),
            "body": body,
            "score": d.get("score"),
            "created_utc": d.get("created_utc"),
            "depth": depth,
        })
    replies = d.get("replies")
    if isinstance(replies, dict):
        for ch in (replies.get("data", {}).get("children") or []):
            _walk_comments(ch, out, depth + 1)


def fetch_thread(post_id, force=False):
    path = os.path.join(THREAD_DIR, "%s.json" % post_id)
    if os.path.exists(path) and not force:
        return None
    url = ("https://www.reddit.com/comments/%s.json?limit=500&depth=10&raw_json=1"
           % post_id)
    data = get_json(url)
    comments = []
    if isinstance(data, list) and len(data) > 1:
        for ch in (data[1].get("data", {}).get("children") or []):
            _walk_comments(ch, comments)
    post = {}
    if isinstance(data, list) and data:
        kids = data[0].get("data", {}).get("children") or []
        if kids:
            d = kids[0].get("data") or {}
            post = {
                "post_id": d.get("id"), "title": d.get("title"),
                "selftext": d.get("selftext") or "", "score": d.get("score"),
                "subreddit": d.get("subreddit"), "permalink": d.get("permalink"),
                "created_utc": d.get("created_utc"),
            }
    with open(path, "w", encoding="utf-8") as f:
        json.dump({"post": post, "comments": comments}, f, indent=1)
    return len(comments)


def load_search_posts():
    seen = {}
    if not os.path.isdir(SEARCH_DIR):
        return []
    for fn in sorted(os.listdir(SEARCH_DIR)):
        if not fn.endswith(".json"):
            continue
        with open(os.path.join(SEARCH_DIR, fn), encoding="utf-8") as f:
            blob = json.load(f)
        for p in blob.get("posts") or []:
            pid = p.get("post_id")
            if pid and pid not in seen:
                seen[pid] = p
    return list(seen.values())


def build_corpus():
    """Flatten cached posts + comments into one jsonl, newest-agnostic,
    deduped by id. Each record carries its source so a quote can always be
    traced back to a URL and a date."""
    out_path = os.path.join(DATA, "corpus.jsonl")
    n = 0
    with open(out_path, "w", encoding="utf-8") as out:
        for p in load_search_posts():
            rec = {
                "kind": "post", "id": p.get("post_id"),
                "subreddit": p.get("subreddit"), "query": p.get("query"),
                "score": p.get("score"), "created_utc": p.get("created_utc"),
                "url": "https://www.reddit.com" + (p.get("permalink") or ""),
                "text": ((p.get("title") or "") + "\n" + (p.get("selftext") or "")).strip(),
            }
            if rec["text"]:
                out.write(json.dumps(rec) + "\n")
                n += 1
        if os.path.isdir(THREAD_DIR):
            for fn in sorted(os.listdir(THREAD_DIR)):
                if not fn.endswith(".json"):
                    continue
                with open(os.path.join(THREAD_DIR, fn), encoding="utf-8") as f:
                    blob = json.load(f)
                post = blob.get("post") or {}
                base = "https://www.reddit.com" + (post.get("permalink") or "")
                for c in blob.get("comments") or []:
                    out.write(json.dumps({
                        "kind": "comment", "id": c.get("comment_id"),
                        "subreddit": post.get("subreddit"),
                        "parent_post": post.get("post_id"),
                        "score": c.get("score"), "created_utc": c.get("created_utc"),
                        "url": base, "text": c.get("body"),
                    }) + "\n")
                    n += 1
    return out_path, n


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--stage", choices=["search", "threads", "corpus", "all"],
                    default="all")
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--force", action="store_true")
    ap.add_argument("--max-threads", type=int, default=150)
    ap.add_argument("--min-comments", type=int, default=3)
    args = ap.parse_args()

    ensure_dirs()
    pairs = [(s, q) for s in SUBREDDITS for q in QUERIES]

    if args.dry_run:
        print("subreddits : %d" % len(SUBREDDITS))
        print("queries    : %d" % len(QUERIES))
        print("search reqs: %d" % len(pairs))
        est = len(pairs) * (BASE_DELAY + JITTER / 2)
        print("est. search time: %.1f min (serial, polite)" % (est / 60))
        print("then up to %d thread fetches" % args.max_threads)
        print("cost: $0 -- public JSON endpoints, no key, no paid service")
        return 0

    if args.stage in ("search", "all"):
        done = 0
        for i, (sub, q) in enumerate(pairs, 1):
            try:
                got = search_one(sub, q, force=args.force)
                if got is None:
                    continue
                done += 1
                print("[search %d/%d] r/%s %r -> %d posts" % (i, len(pairs), sub, q, got))
            except RuntimeError as e:
                print("[search %d/%d] r/%s %r -> SKIP (%s)" % (i, len(pairs), sub, q, e))
            polite_sleep()
        print("search done, %d new files" % done)

    if args.stage in ("threads", "all"):
        posts = load_search_posts()
        posts = [p for p in posts if (p.get("num_comments") or 0) >= args.min_comments]
        posts.sort(key=lambda p: (p.get("num_comments") or 0), reverse=True)
        posts = posts[: args.max_threads]
        print("threads to fetch: %d" % len(posts))
        for i, p in enumerate(posts, 1):
            pid = p.get("post_id")
            try:
                got = fetch_thread(pid, force=args.force)
                if got is None:
                    continue
                print("[thread %d/%d] %s -> %d comments" % (i, len(posts), pid, got))
            except RuntimeError as e:
                print("[thread %d/%d] %s -> SKIP (%s)" % (i, len(posts), pid, e))
            polite_sleep()

    if args.stage in ("corpus", "all"):
        path, n = build_corpus()
        print("corpus: %s (%d records)" % (path, n))

    return 0


if __name__ == "__main__":
    sys.exit(main())
