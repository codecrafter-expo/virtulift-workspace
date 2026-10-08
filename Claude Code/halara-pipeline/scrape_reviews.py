"""Stage C -- Reviews (per product).

Uses Playwright (reviews lazy-load, so a real browser is needed). For each slug
it reads JSON-LD Review / AggregateRating blocks plus the review DOM and writes:

    data/reviews/<slug>.json  ->  { aggregate: {rating, count}, reviews: [...] }

Each review captures: text, rating, size/fit, verified, body type, author, date.
Resumable: skips slugs whose reviews file already exists (unless --force).

Requires:  pip install playwright  &&  python -m playwright install chromium

Usage:
    python scrape_reviews.py                 # all slugs from halara-products.json
    python scrape_reviews.py <slug> ...
"""
import sys
import json
import time

import halara_common as hc

LOG = hc.setup_logger("scrape_reviews")

PRODUCT_URL = "https://www.halara.com/products/%s"


def _aggregate_from_jsonld(blocks):
    rating = None
    count = None
    reviews = []
    for b in blocks:
        nodes = b if isinstance(b, list) else [b]
        for node in nodes:
            if not isinstance(node, dict):
                continue
            agg = node.get("aggregateRating")
            if isinstance(agg, dict):
                rating = rating or agg.get("ratingValue")
                count = count or agg.get("reviewCount") or agg.get("ratingCount")
            rv = node.get("review")
            if isinstance(rv, dict):
                rv = [rv]
            if isinstance(rv, list):
                for r in rv:
                    if not isinstance(r, dict):
                        continue
                    rr = (r.get("reviewRating") or {})
                    reviews.append({
                        "author": (r.get("author") or {}).get("name")
                        if isinstance(r.get("author"), dict) else r.get("author"),
                        "rating": rr.get("ratingValue") if isinstance(rr, dict) else None,
                        "text": r.get("reviewBody") or r.get("description"),
                        "date": r.get("datePublished"),
                        "verified": None,
                        "size_fit": None,
                        "body_type": None,
                    })
    return rating, count, reviews


# JS evaluated in the page: collect JSON-LD + DOM review cards defensively.
_PAGE_JS = r"""
() => {
  const out = {jsonld: [], dom: [], agg: null};
  document.querySelectorAll('script[type="application/ld+json"]').forEach(s => {
    try { out.jsonld.push(JSON.parse(s.textContent)); } catch (e) {}
  });
  // Heuristic DOM scrape of review cards.
  const cards = document.querySelectorAll(
    '[class*="review" i] [class*="item" i], [class*="review-card" i], li[class*="review" i]'
  );
  cards.forEach(c => {
    const txt = (c.querySelector('[class*="content" i],[class*="text" i],p') || c).innerText || '';
    const stars = c.querySelectorAll('[class*="star" i][class*="full" i], svg[class*="active" i]').length || null;
    if (txt && txt.trim().length > 1) {
      out.dom.push({text: txt.trim().slice(0, 2000), rating: stars});
    }
  });
  const aggEl = document.querySelector('[class*="rating" i] [class*="value" i], [class*="average" i]');
  if (aggEl) out.agg = aggEl.innerText;
  return out;
}
"""


def scrape_one(page, slug, force=False):
    out_path = hc.REVIEWS / ("%s.json" % slug)
    if out_path.exists() and not force:
        LOG.info("skip (done): %s", slug)
        return None
    page.goto(PRODUCT_URL % slug, wait_until="domcontentloaded", timeout=45000)
    # nudge lazy-loaded reviews
    for _ in range(6):
        page.mouse.wheel(0, 2400)
        page.wait_for_timeout(600)
    data = page.evaluate(_PAGE_JS)
    rating, count, reviews = _aggregate_from_jsonld(data.get("jsonld", []))
    if not reviews:
        reviews = data.get("dom", []) or []
    if rating is None and data.get("agg"):
        try:
            rating = float(str(data["agg"]).split()[0])
        except Exception:
            pass
    result = {
        "slug": slug,
        "aggregate": {"rating": rating, "count": count or len(reviews)},
        "reviews": reviews,
    }
    hc.write_json(out_path, result)
    LOG.info("reviews %s: rating=%s count=%s reviews=%d",
             slug, rating, count, len(reviews))
    return result


def all_slugs():
    products = hc.read_json(hc.HALARA_PRODUCTS, default={}) or {}
    if isinstance(products, list):
        return [p["slug"] for p in products if p.get("slug")]
    return list(products.keys())


def main(argv):
    force = "--force" in argv
    argv = [a for a in argv if a != "--force"]
    slugs = [a for a in argv if not a.startswith("--")] or all_slugs()
    if not slugs:
        LOG.warning("No slugs. Run scrape_products.py first.")
        return 0
    try:
        from playwright.sync_api import sync_playwright
    except ImportError:
        LOG.error("Playwright not installed. Run:\n"
                  "  pip install playwright\n"
                  "  python -m playwright install chromium")
        return 2

    with sync_playwright() as pw:
        browser = pw.chromium.launch(headless=True)
        ctx = browser.new_context(
            user_agent=("Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                        "AppleWebKit/537.36 (KHTML, like Gecko) "
                        "Chrome/124.0.0.0 Safari/537.36"),
            locale="en-US",
        )
        page = ctx.new_page()
        for slug in slugs:
            try:
                scrape_one(page, slug, force=force)
                time.sleep(0.4)
            except Exception as e:
                LOG.error("FAILED %s: %s", slug, e)
        browser.close()
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
