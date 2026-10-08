#!/usr/bin/env python3
"""Phase 2: replay Halara's queryMallReview API in-page (site cookies intact)
for pages 1..8, collect up to 80 reviews, save flat list + aggregate."""
import json
import sys

import halara_common as hc

LOG = hc.setup_logger("paginate")
URL = ("https://www.halara.com/reviewsList?productId=262120&title=x")
OUT = hc.OUTPUT.parent / "cache" / "halara_262120_recent_reviews.json"
AGG = hc.OUTPUT.parent / "cache" / "halara_262120_aggregate.json"

FETCH_JS = """
async ({pageNum, listId}) => {
  const body = {pageNum, pageSize: 10, searchKey: "262120",
                showCurrentSpuReview: false, filterTag: 1, listId};
  const r = await fetch(
    "https://api-proxy.halara.com/mall-rest/api/v3/mallReview/queryMallReview?listId="
      + listId + "&timestamp=" + Date.now(),
    {method: "POST", credentials: "include",
     headers: {"Content-Type": "application/json"},
     body: JSON.stringify(body)});
  return await r.json();
}
"""


def main(argv):
    from playwright.sync_api import sync_playwright
    listid_holder = {}

    def on_response(r):
        if "queryMallReview" in r.url and "listId=" in r.url:
            listid_holder.setdefault("listId", r.url.split("listId=")[1].split("&")[0])

    with sync_playwright() as pw:
        browser = pw.chromium.launch(headless=True)
        ctx = browser.new_context(
            user_agent=("Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                        "AppleWebKit/537.36 (KHTML, like Gecko) "
                        "Chrome/124.0.0.0 Safari/537.36"),
            locale="en-US")
        page = ctx.new_page()
        page.on("response", on_response)
        page.goto(URL, wait_until="domcontentloaded", timeout=60000)
        page.wait_for_timeout(4000)
        lid = listid_holder.get("listId", "00000000-0000-0000-0000-000000000000")
        LOG.info("listId: %s", lid)

        all_rev, agg = [], {}
        for pn in range(1, 9):
            try:
                j = page.evaluate(FETCH_JS, {"pageNum": pn, "listId": lid})
            except Exception as e:
                LOG.error("page %d failed: %s", pn, e)
                break
            d = (j or {}).get("data") or {}
            if not agg:
                agg = {"total": d.get("total"), "averageStar": d.get("averageStar"),
                       "spuStarData": d.get("spuStarData")}
            res = d.get("result") or []
            LOG.info("page %d: %d reviews", pn, len(res))
            if not res:
                break
            all_rev += res
            page.wait_for_timeout(700)
        browser.close()

    # dedup by id, preserve order
    seen, flat = set(), []
    for r in all_rev:
        if r.get("id") in seen:
            continue
        seen.add(r.get("id"))
        flat.append(r)
    hc.write_json(OUT, flat)
    hc.write_json(AGG, agg)
    print("aggregate:", json.dumps(agg)[:300])
    print("unique reviews:", len(flat))
    print("dates (first 15):", [r.get("createdAt") for r in flat[:15]])
    print("stars (first 20):", [r.get("star") for r in flat[:20]])
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
