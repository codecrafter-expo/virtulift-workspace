"""Stage C (API) -- migrate REAL Halara reviews via the cracked reviews API.

Endpoint (discovered via Playwright network capture):
  POST https://api-proxy.halara.com/mall-rest/api/v3/mallReview/queryMallReview
       ?listId=<uuid>&timestamp=<ms>
  body: {"pageNum":N,"pageSize":100,"searchKey":"<slug>",
         "showCurrentSpuReview":true,"filterTag":1,"listId":"<uuid>"}
  -> data.total (group total), data.averageStar, data.result[] (review objects)

HARD RULE: only REAL reviews are migrated. We keep reviews that (a) belong to
this product's own spuId, (b) have non-empty review text, and we dedupe by the
API's unique review id. We NEVER fabricate, pad, or synthesize. If a product has
fewer real reviews than its aggregate implies, we save only what's real.

Per the operator decision: cap = 100 newest, strict own-spuId scope.

Saves data/reviews/<slug>.json:
  {aggregate:{rating,count}, reviews:[{text,rating,author,date,size_fit,
    verified,body_type,color,size,usual_size,usual_size_unit,height,weight,
    helpful,images:[...],review_id,spu_id,fit_code}, ...]}

Resumable: skips slugs already saved (unless --force). Plain HTTP, browser
Accept header, WAF jitter.

Usage:
  python scrape_reviews_api.py                 # all products in halara-products.json
  python scrape_reviews_api.py <slug> [...]    # specific slugs
  python scrape_reviews_api.py --cap 100 --force
"""
import sys
import json
import time
import uuid
import random
import urllib.request
import urllib.error

import halara_common as hc

LOG = hc.setup_logger("scrape_reviews_api")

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
DEFAULT_CAP = 100
MAX_PAGES = 8   # safety: enough to gather 100 own-spu reviews after sibling loss


def _post(slug, page_num):
    lid = str(uuid.uuid4())
    body = json.dumps({
        "pageNum": page_num, "pageSize": PAGE_SIZE, "searchKey": slug,
        "showCurrentSpuReview": True, "filterTag": 1, "listId": lid,
    }).encode("utf-8")
    url = "%s?listId=%s&timestamp=%d" % (ENDPOINT, lid, 1780000000000 + page_num)
    last = None
    for attempt in range(4):
        try:
            req = urllib.request.Request(url, data=body, method="POST", headers=HEADERS)
            with urllib.request.urlopen(req, timeout=40) as r:
                return json.loads(r.read().decode("utf-8", "replace"))
        except urllib.error.HTTPError as e:
            last = e
            if e.code in (404, 410):
                raise RuntimeError("HTTP %d" % e.code)
            time.sleep(1.2 * (attempt + 1))
        except (urllib.error.URLError, ValueError) as e:
            last = e
            time.sleep(1.2 * (attempt + 1))
    raise RuntimeError("review POST failed for %s p%d: %s" % (slug, page_num, last))


def _norm_review(r):
    text = (r.get("reviewContent") or r.get("translationContent") or "").strip()
    imgs = []
    for im in (r.get("data") or []):
        if isinstance(im, dict) and im.get("reviewImgUrl"):
            imgs.append(im["reviewImgUrl"])
    return {
        "review_id": r.get("id"),
        "spu_id": r.get("spuId"),
        "text": text,
        "rating": r.get("star"),
        "author": r.get("userName"),          # real (masked by Halara, e.g. "m***m")
        "date": r.get("createdAt"),
        "size_fit": r.get("productFitTypeName"),   # e.g. "TRUE TO SIZE"
        "fit_code": r.get("productFitType"),
        "verified": None,                      # API exposes no explicit verified flag
        "body_type": None,                     # not provided by API
        "color": r.get("colorName"),
        "size": r.get("sizeName"),
        "usual_size": r.get("usuallyWearSize"),
        "usual_size_unit": r.get("usuallyWearSizeUnit"),
        "height": r.get("height"),
        "weight": r.get("weight"),
        "helpful": r.get("helpful"),
        "images": imgs,
    }


def scrape_one(slug, spu_id, cap=DEFAULT_CAP, force=False):
    out = hc.REVIEWS / ("%s.json" % _safe(slug))
    if out.exists() and not force:
        LOG.info("skip (done): %s", slug)
        return None

    collected = []
    seen_ids = set()
    total = 0
    avg = None
    page = 1
    while page <= MAX_PAGES and len(collected) < cap:
        data = (_post(slug, page) or {}).get("data") or {}
        if page == 1:
            total = data.get("total") or 0
            avg = data.get("averageStar")
        result = data.get("result") or []
        if not result:
            break
        for r in result:
            # strict scope: only this product's own spuId; real text only
            if spu_id is not None and r.get("spuId") != spu_id:
                continue
            rid = r.get("id")
            if rid in seen_ids:
                continue
            nr = _norm_review(r)
            if not nr["text"]:
                continue
            seen_ids.add(rid)
            collected.append(nr)
            if len(collected) >= cap:
                break
        # stop if we've walked the whole group already
        if page * PAGE_SIZE >= total:
            break
        page += 1

    record = {
        "slug": slug,
        "spu_id": spu_id,
        "aggregate": {"rating": avg, "count": total},  # count = group total (NOT padded)
        "migrated_count": len(collected),
        "cap": cap,
        "scope": "own_spuId",
        "reviews": collected,
    }
    hc.write_json(out, record)
    LOG.info("reviews %s: migrated %d real (group total %s, avg %s)",
             slug, len(collected), total, avg)
    return record


def _safe(name, maxlen=120):
    import re
    return (re.sub(r'[<>:"/\\|?*\x00-\x1f]', "", str(name)).strip()[:maxlen]
            or "unknown")


def main(argv):
    force = "--force" in argv
    cap = DEFAULT_CAP
    if "--cap" in argv:
        cap = int(argv[argv.index("--cap") + 1])
    args = [a for a in argv if not a.startswith("--")
            and a != str(cap)]

    products = hc.read_json(hc.HALARA_PRODUCTS, default={}) or {}
    if isinstance(products, list):
        products = {p["slug"]: p for p in products if p.get("slug")}

    only_coll = None
    if "--collection" in argv:
        only_coll = argv[argv.index("--collection") + 1]
        args = [a for a in args if a != only_coll]

    if args:
        targets = [(s, products.get(s, {}).get("spuId")) for s in args]
    else:
        targets = []
        for slug, rec in products.items():
            if only_coll and rec.get("collection") != only_coll:
                continue
            spu = rec.get("spuId")
            spu = int(spu) if spu and str(spu).isdigit() else spu
            targets.append((slug, spu))

    LOG.info("review scrape: %d products, cap=%d, scope=own_spuId", len(targets), cap)
    ok = skipped = failed = total_migrated = 0
    fail_path = hc.DATA / "failed-reviews.txt"
    for i, (slug, spu) in enumerate(targets, 1):
        spu = int(spu) if spu and str(spu).isdigit() else spu
        try:
            res = scrape_one(slug, spu, cap=cap, force=force)
            if res is None:
                skipped += 1
            else:
                ok += 1
                total_migrated += res["migrated_count"]
                time.sleep(random.uniform(0.25, 0.7))
        except Exception as e:
            failed += 1
            LOG.error("FAILED %s: %s", slug, e)
            with fail_path.open("a", encoding="utf-8") as fh:
                fh.write("%s\t%s\n" % (slug, e))
            time.sleep(random.uniform(0.8, 1.5))
        if i % 100 == 0:
            LOG.info("progress %d/%d (ok=%d skip=%d fail=%d, %d reviews)",
                     i, len(targets), ok, skipped, failed, total_migrated)
    LOG.info("DONE: %d scraped, %d skipped, %d failed; %d real reviews migrated",
             ok, skipped, failed, total_migrated)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
