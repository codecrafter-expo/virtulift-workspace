#!/usr/bin/env python3
"""Live scrape of Halara's reviewsList page for spu 262120 via Playwright,
capturing the page's OWN review-API XHR responses (richest real data), after
switching the list to most-recent sorting. Raw capture saved for inspection:

    runs/main/cache/halara_262120_recent_capture.json   (raw API payloads)
    runs/main/cache/halara_262120_recent_reviews.json   (extracted flat list)

No metafield writes here -- capture/extract only.
"""
import json
import re
import sys
import time

import halara_common as hc

LOG = hc.setup_logger("scrape_recent")

URL = ("https://www.halara.com/reviewsList?productId=262120&title="
       "Halara%20UltraSculpt%E2%84%A2%20High%20Waisted%20Scrunch%20Butt%20Lifting"
       "%20Tummy%20Control%20Pocket%20Shaping%20Training%20Leggings")
CAP = hc.OUTPUT.parent / "cache" / "halara_262120_recent_capture.json"
OUT = hc.OUTPUT.parent / "cache" / "halara_262120_recent_reviews.json"

TEXT_KEYS = ("content", "reviewContent", "comment", "text", "reviewText")
SCORE_KEYS = ("score", "star", "stars", "rating", "reviewScore")


def find_review_lists(node, out):
    """Recursively find lists of dicts that look like review objects."""
    if isinstance(node, list):
        if node and isinstance(node[0], dict):
            k0 = set()
            for it in node[:3]:
                k0 |= set(it.keys())
            if any(t in k0 for t in TEXT_KEYS) and any(s in k0 for s in SCORE_KEYS):
                out.append(node)
                return
        for x in node:
            find_review_lists(x, out)
    elif isinstance(node, dict):
        for v in node.values():
            find_review_lists(v, out)


def main(argv):
    from playwright.sync_api import sync_playwright
    captured = []

    def on_response(r):
        try:
            url = r.url
            if not re.search(r"review|comment", url, re.I):
                return
            ct = (r.headers.get("content-type") or "")
            if "json" not in ct:
                return
            j = r.json()
            captured.append({"url": url[:200],
                             "post": (r.request.post_data or "")[:500],
                             "json": j})
            LOG.info("captured #%d: %s", len(captured), url[:110])
        except Exception:
            pass

    with sync_playwright() as pw:
        browser = pw.chromium.launch(headless=True)
        ctx = browser.new_context(
            user_agent=("Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                        "AppleWebKit/537.36 (KHTML, like Gecko) "
                        "Chrome/124.0.0.0 Safari/537.36"),
            locale="en-US", viewport={"width": 1280, "height": 900})
        page = ctx.new_page()
        page.on("response", on_response)
        LOG.info("loading reviewsList page...")
        page.goto(URL, wait_until="domcontentloaded", timeout=60000)
        page.wait_for_timeout(4000)

        # try to switch sorting to most-recent
        clicked = False
        for label in ("Most Recent", "Newest", "Recent", "Latest"):
            try:
                el = page.get_by_text(label, exact=False).first
                if el.is_visible(timeout=1500):
                    el.click()
                    clicked = True
                    LOG.info("clicked sort: %r", label)
                    page.wait_for_timeout(2500)
                    break
            except Exception:
                continue
        if not clicked:
            # maybe a dropdown must open first
            for opener in ("Sort", "Recommend", "Featured"):
                try:
                    el = page.get_by_text(opener, exact=False).first
                    if el.is_visible(timeout=1200):
                        el.click()
                        page.wait_for_timeout(1200)
                        for label in ("Most Recent", "Newest", "Recent", "Latest"):
                            try:
                                e2 = page.get_by_text(label, exact=False).first
                                if e2.is_visible(timeout=1200):
                                    e2.click()
                                    clicked = True
                                    LOG.info("dropdown sort: %s -> %s", opener, label)
                                    page.wait_for_timeout(2500)
                                    break
                            except Exception:
                                continue
                    if clicked:
                        break
                except Exception:
                    continue
        LOG.info("sort switched: %s", clicked)

        # scroll to trigger pagination until we have plenty
        def extracted_count():
            lists = []
            for c in captured:
                find_review_lists(c["json"], lists)
            seen, n = set(), 0
            for lst in lists:
                for it in lst:
                    rid = it.get("id") or it.get("reviewId") or json.dumps(it, sort_keys=True)[:80]
                    if rid not in seen:
                        seen.add(rid)
                        n += 1
            return n

        for i in range(25):
            page.mouse.wheel(0, 3000)
            page.wait_for_timeout(900)
            if i % 5 == 4:
                n = extracted_count()
                LOG.info("scroll %d: ~%d unique reviews captured", i + 1, n)
                if n >= 60:
                    break
        page.screenshot(path=str(hc.OUTPUT.parent / "cache" / "reviewsList_final.png"))
        browser.close()

    hc.write_json(CAP, captured)
    # flatten + dedup
    lists = []
    for c in captured:
        find_review_lists(c["json"], lists)
    seen, flat = set(), []
    for lst in lists:
        for it in lst:
            rid = it.get("id") or it.get("reviewId") or json.dumps(it, sort_keys=True)[:80]
            if rid in seen:
                continue
            seen.add(rid)
            flat.append(it)
    hc.write_json(OUT, flat)
    print("captured payloads:", len(captured))
    print("unique review objects:", len(flat))
    if flat:
        print("sample keys:", sorted(flat[0].keys()))
        print("sample:", json.dumps(flat[0], ensure_ascii=False)[:600])
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
