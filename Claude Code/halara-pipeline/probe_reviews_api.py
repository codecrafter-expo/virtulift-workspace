"""Probe a Halara product page for a REVIEWS API via Playwright network capture.

Opens one product, scrolls to the reviews area, triggers "load more" a few times,
and records every XHR/fetch response whose JSON body looks review-shaped
(contains review text + rating/author/date). Prints candidate endpoints, their
query params, the response keys, and a sample review object so we can decide
whether an API exists (preferred) or we must fall back to DOM scraping.

Usage:  python probe_reviews_api.py [<slug>]
"""
import sys
import json
import re
import halara_common as hc

LOG = hc.setup_logger("probe_reviews_api")

DEFAULT_SLUG = "High-Waisted-Drawstring-Side-Pocket-Wide-Leg-Casual-Pants-10-602"
UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36")

REVIEW_HINT = re.compile(
    r"reviewbody|review_body|\"comment\"|\"content\"|reviewlist|review_list|"
    r"\"reviews\"|ratingvalue|\"rating\"|sizefit|size_fit|fitfeel|\"author\"|"
    r"reviewcontent|commentcontent|skcContent", re.I)


def main(argv):
    slug = argv[0] if argv else DEFAULT_SLUG
    url = "https://www.halara.com/products/%s" % slug
    try:
        from playwright.sync_api import sync_playwright
    except ImportError:
        print("Playwright not installed."); return 2

    captured = []   # (url, method, status, ct, body)
    all_xhr = []

    with sync_playwright() as pw:
        browser = pw.chromium.launch(headless=True)
        ctx = browser.new_context(user_agent=UA, locale="en-US",
                                  viewport={"width": 1366, "height": 900})
        page = ctx.new_page()

        def on_response(resp):
            try:
                req = resp.request
                rurl = resp.url
                rtype = req.resource_type
                if rtype not in ("xhr", "fetch"):
                    return
                all_xhr.append(rurl)
                ct = (resp.headers or {}).get("content-type", "")
                if "json" not in ct and not rurl.endswith(".json"):
                    # still peek if url hints reviews
                    if "review" not in rurl.lower() and "comment" not in rurl.lower():
                        return
                body = resp.text()
                if REVIEW_HINT.search(body):
                    captured.append((rurl, req.method, resp.status, ct, body))
            except Exception:
                pass

        page.on("response", on_response)
        LOG.info("navigating %s", url)
        page.goto(url, wait_until="domcontentloaded", timeout=60000)
        page.wait_for_timeout(3000)

        # scroll through the page to trigger lazy review loads
        for _ in range(12):
            page.mouse.wheel(0, 2200)
            page.wait_for_timeout(700)

        # try clicking any "load more / more reviews / see more" controls
        for label in ["load more", "more review", "see more", "show more",
                      "view more", "load more reviews"]:
            try:
                loc = page.get_by_text(re.compile(label, re.I))
                cnt = loc.count()
                for i in range(min(cnt, 1)):
                    el = loc.nth(i)
                    if el.is_visible():
                        for _click in range(4):
                            el.scroll_into_view_if_needed(timeout=2000)
                            el.click(timeout=2000)
                            page.wait_for_timeout(1500)
            except Exception:
                pass
        # final scroll burst
        for _ in range(6):
            page.mouse.wheel(0, 2500)
            page.wait_for_timeout(600)
        browser.close()

    print("\n=== XHR/fetch endpoints seen (%d) ===" % len(all_xhr))
    hosts = {}
    for u in all_xhr:
        host = re.sub(r"^https?://([^/]+)/.*", r"\1", u)
        hosts[host] = hosts.get(host, 0) + 1
    for h, c in sorted(hosts.items(), key=lambda x: -x[1]):
        print("  %4d  %s" % (c, h))
    # show review-ish urls even if not captured as json
    rev_urls = [u for u in all_xhr if re.search(r"review|comment", u, re.I)]
    print("\n=== review-ish XHR URLs (%d) ===" % len(rev_urls))
    for u in sorted(set(rev_urls))[:25]:
        print("  ", u[:160])

    print("\n=== CAPTURED review-bearing responses (%d) ===" % len(captured))
    seen_ep = set()
    for (rurl, method, status, ct, body) in captured:
        ep = rurl.split("?")[0]
        key = (method, ep)
        if key in seen_ep:
            continue
        seen_ep.add(key)
        print("\n--- %s %s  (status %s, %s)" % (method, ep, status, ct))
        # query params
        if "?" in rurl:
            from urllib.parse import urlparse, parse_qs
            q = parse_qs(urlparse(rurl).query)
            print("  params:", {k: v[0] for k, v in q.items()})
        try:
            obj = json.loads(body)
            _describe(obj)
        except Exception as e:
            print("  (non-json body, %d chars) %s" % (len(body), body[:200]))
    if not captured:
        print("  NONE -> reviews appear to be DOM-only (no JSON API captured).")
    # persist for offline inspection
    hc.write_json(hc.DATA / "_review_probe.json", {
        "slug": slug,
        "endpoints": sorted({u.split('?')[0] for u in all_xhr}),
        "review_urls": sorted(set(rev_urls)),
        "captured": [{"url": u, "method": m, "status": s} for (u, m, s, _c, _b) in captured],
    })
    return 0


def _describe(obj, prefix="  "):
    def keys(d):
        return list(d.keys()) if isinstance(d, dict) else None
    print(prefix + "top-level type:", type(obj).__name__,
          keys(obj) if isinstance(obj, dict) else "")
    # walk to find a list of review-like dicts
    def find_review_list(o, path="$"):
        if isinstance(o, list) and o and isinstance(o[0], dict):
            k = set(map(str.lower, o[0].keys()))
            if k & {"reviewbody", "comment", "content", "reviewcontent",
                    "commentcontent", "text", "skccontent"} or \
               ({"rating"} & k and {"author", "username", "nickname", "userName"} & set(o[0].keys())):
                return path, o
        if isinstance(o, dict):
            for kk, vv in o.items():
                r = find_review_list(vv, path + "." + str(kk))
                if r:
                    return r
        if isinstance(o, list):
            for i, vv in enumerate(o[:3]):
                r = find_review_list(vv, path + "[%d]" % i)
                if r:
                    return r
        return None
    found = find_review_list(obj)
    if found:
        path, lst = found
        print(prefix + "REVIEW LIST at %s (len %d)" % (path, len(lst)))
        print(prefix + "review[0] keys:", list(lst[0].keys()))
        print(prefix + "review[0] sample:", json.dumps(lst[0], ensure_ascii=False)[:600])
    else:
        print(prefix + "(no obvious review list found in this response)")


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
