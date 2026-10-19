"""Pull the full review corpus for one Halara product.

Reuses the endpoint discovered by Claude Code/halara-pipeline/scrape_reviews_api.py.
That script is scoped to the Shopify migration and caps at 100 newest reviews
per product; this one is scoped to a single product and pulls everything,
because for a desire study the 1-3 star reviews are the point.

Only real reviews are kept. Nothing is fabricated, padded or synthesized.
Deduped by the API's own review id.

WAF: Halara returns 405/403/429 under concurrency. Strictly serial, browser
Accept header, jitter between pages, exponential backoff on failure. A failed
page raises rather than returning empty -- the silent-empty-result failure mode
is called out repeatedly in this workspace's runbooks.

MEASURED LIMIT (2026-10-19) -- read before trusting the totals.
The endpoint reports total=24135 but hard-caps pagination at 495 records:
pages 1-5 return data, page 6 and beyond return an empty result array. No
parameter changes this. Tested and ruled out: filterTag 0/1/2 and absent,
showCurrentSpuReview true/false, star, starList, sortType 1/2/3, orderBy,
sort. All return the identical rating-sorted page 1.

Consequence: the retrievable corpus is positively censored. Of the 495,
424 are 5-star and the lowest rating obtainable at all is 3-star -- there
are no 1 or 2 star reviews on this path. Good for desire vocabulary,
useless for objections. For objection evidence use the Gymshark corpus at
Gym Shark/review_insights/, which does include 1-3 star reviews.

Note also that three different review counts exist for this product:
24135 (on-page widget), 3153 (the page's own JSON-LD aggregateRating),
and 495 (actually retrievable). Cite the 495; it is the only auditable one.

Output:
  data/halara/reviews.jsonl     one review per line
  data/halara/summary.json      star distribution, fit split, totals

Usage:
  python halara_reviews.py --dry-run
  python halara_reviews.py                 # full pull, resumable
  python halara_reviews.py --max-pages 20  # sample
"""
import argparse
import json
import os
import random
import sys
import time
import urllib.error
import urllib.request
import uuid

HERE = os.path.dirname(os.path.abspath(__file__))
OUT_DIR = os.path.join(os.path.dirname(HERE), "data", "halara")

SLUG = ("socinched-high-waisted-butt-lifting-tummy-control-side-pocket-"
        "shaping-training-ultrasculpt-leggings")
ENDPOINT = "https://api-proxy.halara.com/mall-rest/api/v3/mallReview/queryMallReview"
UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36")
HEADERS = {
    "User-Agent": UA,
    "Accept": "application/json, text/plain, */*",
    "Accept-Language": "en-US,en;q=0.9",
    "Content-Type": "application/json",
    "Origin": "https://www.halara.com",
    "Referer": "https://www.halara.com/",
}
PAGE_SIZE = 100
BASE_DELAY = 1.1
JITTER = 0.9
MAX_RETRIES = 5


def post_page(page_num):
    lid = str(uuid.uuid4())
    body = json.dumps({
        "pageNum": page_num, "pageSize": PAGE_SIZE, "searchKey": SLUG,
        "showCurrentSpuReview": True, "filterTag": 1, "listId": lid,
    }).encode("utf-8")
    url = "%s?listId=%s&timestamp=%d" % (ENDPOINT, lid, 1780000000000 + page_num)
    last = None
    for attempt in range(MAX_RETRIES):
        try:
            req = urllib.request.Request(url, data=body, method="POST",
                                         headers=HEADERS)
            with urllib.request.urlopen(req, timeout=45) as r:
                return json.loads(r.read().decode("utf-8", "replace"))
        except urllib.error.HTTPError as e:
            last = "HTTP %d" % e.code
            time.sleep((2 ** attempt) * 1.5 + random.random() * 2)
        except (urllib.error.URLError, ValueError, TimeoutError) as e:
            last = "%s %s" % (type(e).__name__, e)
            time.sleep((2 ** attempt) * 1.2 + random.random())
    raise RuntimeError("page %d failed after %d tries: %s"
                       % (page_num, MAX_RETRIES, last))


def norm(r):
    imgs = []
    for im in (r.get("data") or []):
        if isinstance(im, dict) and im.get("reviewImgUrl"):
            imgs.append(im["reviewImgUrl"])
    return {
        "review_id": r.get("id"),
        "spu_id": r.get("spuId"),
        "text": (r.get("reviewContent") or r.get("translationContent") or "").strip(),
        "rating": r.get("star"),
        "author": r.get("userName"),
        "date": r.get("createdAt"),
        "fit": r.get("productFitTypeName"),
        "color": r.get("colorName"),
        "size": r.get("sizeName"),
        "usual_size": r.get("usuallyWearSize"),
        "height": r.get("height"),
        "weight": r.get("weight"),
        "helpful": r.get("helpful"),
        "images": imgs,
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--max-pages", type=int, default=0, help="0 = all")
    args = ap.parse_args()

    os.makedirs(OUT_DIR, exist_ok=True)
    out_path = os.path.join(OUT_DIR, "reviews.jsonl")

    first = post_page(1)
    d0 = first.get("data") or {}
    total = int(d0.get("total") or 0)
    avg = d0.get("averageStar")
    pages = (total + PAGE_SIZE - 1) // PAGE_SIZE
    if args.max_pages:
        pages = min(pages, args.max_pages)

    if args.dry_run:
        print("product : %s" % SLUG)
        print("total   : %s reviews (avg %s)" % (total, avg))
        print("pages   : %d at %d/page" % (pages, PAGE_SIZE))
        print("est time: %.1f min (serial + jitter)"
              % (pages * (BASE_DELAY + JITTER / 2) / 60))
        print("cost    : $0 -- Halara's own public endpoint, no key")
        return 0

    seen = set()
    stars = {}
    fits = {}
    kept = 0
    with_text = 0
    with open(out_path, "w", encoding="utf-8") as out:
        for page in range(1, pages + 1):
            blob = first if page == 1 else post_page(page)
            res = ((blob.get("data") or {}).get("result")) or []
            if not res:
                print("page %d empty -- stopping" % page)
                break
            for raw in res:
                rec = norm(raw)
                rid = rec["review_id"]
                if not rid or rid in seen:
                    continue
                seen.add(rid)
                out.write(json.dumps(rec, ensure_ascii=False) + "\n")
                kept += 1
                if rec["text"]:
                    with_text += 1
                s = str(rec["rating"])
                stars[s] = stars.get(s, 0) + 1
                f = rec["fit"] or "UNSPECIFIED"
                fits[f] = fits.get(f, 0) + 1
            if page % 10 == 0 or page == pages:
                print("page %d/%d  kept=%d  with_text=%d" % (page, pages, kept, with_text))
            time.sleep(BASE_DELAY + random.random() * JITTER)

    summary = {
        "slug": SLUG, "api_total": total, "api_average": avg,
        "collected": kept, "with_text": with_text,
        "star_distribution": dict(sorted(stars.items())),
        "fit_distribution": dict(sorted(fits.items(), key=lambda kv: -kv[1])),
    }
    with open(os.path.join(OUT_DIR, "summary.json"), "w", encoding="utf-8") as f:
        json.dump(summary, f, indent=2)
    print(json.dumps(summary, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
