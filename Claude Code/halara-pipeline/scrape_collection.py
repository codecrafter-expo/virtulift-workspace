"""Stage A -- Collection crawl.

Reads collection URLs from config/collections.txt, hits Halara's CMS list API
( handleName=<handle>&isCmsList=true&pageNum=N&pageSize=12 ), paginates while
hasNext is true, dedupes by searchKey, and writes:

    data/collection-<handle>.json  ->  [ { slug, spuId, title, searchKey }, ... ]

Stdlib only (urllib). Resumable: an existing collection file is loaded first and
merged, so re-running only adds new items.

Usage:
    python scrape_collection.py                 # all URLs in collections.txt
    python scrape_collection.py leggings        # one handle directly
    python scrape_collection.py --api <url>     # override the API base
"""
import sys
import json
import time
import urllib.request
import urllib.error
import urllib.parse

import halara_common as hc

LOG = hc.setup_logger("scrape_collection")

# The CMS list endpoint. Overridable with --api or env HALARA_CMS_API because
# Halara occasionally moves the path. The query contract is the cracked one.
import os
# Cracked CMS list endpoint (discovered via Playwright network inspection during
# the image run). The CMS listing REQUIRES handleName + isCmsList=true, else the
# endpoint returns a non-paginating recommendation list. Effective pageSize ~21.
DEFAULT_API = os.environ.get(
    "HALARA_CMS_API",
    "https://api-proxy.halara.com/mall-goods-rest/api/v1/product-list",
)

# Halara's WAF intermittently returns HTTP 405 for requests lacking a
# browser-like Accept header, so the browser Accept is required.
BROWSER_HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
        "(KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
    ),
    "Accept": ("text/html,application/xhtml+xml,application/xml;q=0.9,"
               "image/avif,image/webp,*/*;q=0.8"),
    "Accept-Language": "en-US,en;q=0.9",
    "Referer": "https://www.halara.com/",
}

PAGE_SIZE = 20
MAX_PAGES = 500  # safety cap


def http_get_json(url, retries=4, backoff=1.5):
    last = None
    for attempt in range(retries):
        try:
            h = dict(BROWSER_HEADERS)
            h["Accept"] = "application/json"
            req = urllib.request.Request(url, headers=h)
            with urllib.request.urlopen(req, timeout=40) as resp:
                raw = resp.read().decode("utf-8", "replace")
            return json.loads(raw)
        except urllib.error.HTTPError as e:
            last = e
            if e.code in (404, 410):  # permanent
                raise RuntimeError("GET %s -> HTTP %d (permanent)" % (url, e.code))
            LOG.warning("GET failed (attempt %d): HTTP %s", attempt + 1, e.code)
            time.sleep(backoff * (attempt + 1))
        except (urllib.error.URLError, ValueError) as e:
            last = e
            LOG.warning("GET failed (attempt %d): %s", attempt + 1, e)
            time.sleep(backoff * (attempt + 1))
    raise RuntimeError("GET failed after %d retries: %s (%s)" % (retries, url, last))


def _first(d, *keys, default=None):
    for k in keys:
        if isinstance(d, dict) and d.get(k) not in (None, ""):
            return d[k]
    return default


def _find_list_and_hasnext(payload):
    """Locate the product array + hasNext flag in a flexible response shape."""
    # common envelopes: {data:{list:[...], hasNext:bool}} or {result:{...}}
    node = payload
    for key in ("data", "result", "body"):
        if isinstance(node, dict) and key in node and isinstance(node[key], dict):
            node = node[key]
    items = None
    for key in ("list", "spuList", "items", "products", "records", "content"):
        if isinstance(node, dict) and isinstance(node.get(key), list):
            items = node[key]
            break
    if items is None and isinstance(payload, dict):
        # last resort: first list value anywhere one level deep
        for v in payload.values():
            if isinstance(v, list):
                items = v
                break
            if isinstance(v, dict):
                for vv in v.values():
                    if isinstance(vv, list):
                        items = vv
                        break
    has_next = _first(node, "hasNext", "has_next", "hasMore", "hasmore",
                       default=None)
    return (items or []), has_next


def normalize_item(it):
    slug = _first(it, "slug", "linkName", "link_name", "seoUrl", "handle",
                  "searchKey", "search_key")
    spu = _first(it, "spuId", "spu_id", "productSpuId", "spuid", "id")
    title = _first(it, "title", "productName", "name", "spuName", "goodsName")
    search_key = _first(it, "searchKey", "search_key", default=slug)
    return {
        "slug": str(slug) if slug is not None else None,
        "spuId": str(spu) if spu is not None else None,
        "title": title,
        "searchKey": str(search_key) if search_key is not None else None,
    }


def handle_from_url(line):
    line = line.strip()
    if not line:
        return None
    if line.startswith("http"):
        path = urllib.parse.urlparse(line).path.rstrip("/")
        return path.split("/")[-1] if path else None
    return line  # already a bare handle


def crawl(handle, api=DEFAULT_API):
    out_path = hc.DATA / ("collection-%s.json" % handle)
    existing = hc.read_json(out_path, default=[]) or []
    by_key = {}
    for rec in existing:
        k = rec.get("searchKey") or rec.get("slug")
        if k:
            by_key[k] = rec
    LOG.info("Crawling collection '%s' (api=%s); %d already saved",
             handle, api, len(by_key))

    page = 1
    added = 0
    total = None
    empty_streak = 0
    while page <= MAX_PAGES:
        q = urllib.parse.urlencode({
            "handleName": handle,
            "isCmsList": "true",
            "searchKey": handle,
            "pageNum": page,
            "pageSize": PAGE_SIZE,
            "style": "collection",
            "listId": "grab",
        })
        url = "%s?%s" % (api, q)
        try:
            payload = http_get_json(url)
        except RuntimeError as e:
            LOG.error("Stopping at page %d: %s", page, e)
            break
        data = payload.get("data", {}) if isinstance(payload, dict) else {}
        if total is None:
            total = data.get("count")
            LOG.info("Collection '%s' reports %s products", handle, total)
        items = data.get("data") or []
        has_next = data.get("hasNext")
        before = len(by_key)
        for it in items:
            rec = normalize_item(it)
            key = rec["searchKey"] or rec["slug"]
            if not key:
                continue
            if key not in by_key:
                by_key[key] = rec
                added += 1
        new = len(by_key) - before
        if new == 0:
            empty_streak += 1
        else:
            empty_streak = 0
        LOG.info("Page %d: %d items (%d new, total unique %d). hasNext=%s",
                 page, len(items), new, len(by_key), has_next)
        # save incrementally for resumability
        hc.write_json(out_path, list(by_key.values()))
        if not has_next or empty_streak >= 3:
            break
        if total and len(by_key) >= total:
            break
        page += 1
        time.sleep(0.3)

    LOG.info("Done '%s': %d unique products (+%d new) -> %s",
             handle, len(by_key), added, out_path)
    return list(by_key.values())


def main(argv):
    api = DEFAULT_API
    force = "--force" in argv
    args = []
    i = 0
    while i < len(argv):
        if argv[i] == "--force":
            i += 1
            continue
        if argv[i] == "--api" and i + 1 < len(argv):
            api = argv[i + 1]
            i += 2
            continue
        args.append(argv[i])
        i += 1

    if args:
        handles = [handle_from_url(a) for a in args]
    else:
        if not hc.COLLECTIONS.exists():
            LOG.error("No config/collections.txt found.")
            return 1
        handles = []
        for line in hc.COLLECTIONS.read_text(encoding="utf-8").splitlines():
            s = line.strip()
            if not s or s.startswith("#"):
                continue
            h = handle_from_url(s)
            if h:
                handles.append(h)

    handles = [h for h in handles if h]
    if not handles:
        LOG.warning("No collection URLs/handles to crawl. "
                    "Edit config/collections.txt (uncomment the URL).")
        return 0
    for h in handles:
        out_path = hc.DATA / ("collection-%s.json" % h)
        if out_path.exists() and not force:
            existing = hc.read_json(out_path, default=[]) or []
            if existing:
                LOG.info("SKIP '%s': already scraped (%d products). Use --force to re-crawl.",
                         h, len(existing))
                continue
        crawl(h, api=api)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
