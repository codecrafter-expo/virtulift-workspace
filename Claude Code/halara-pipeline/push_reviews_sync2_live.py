"""Patch #2: the review-loader JS recomputes the headline rating/count from the
loaded review array and overwrites the server-rendered values. Make those JS
assignments honor the pdp_rating / pdp_review_count override too, so the
headline stays 4.7 (2385) to match the PDP header.
"""
import json, sys, urllib.request
import halara_common as hc
import upload_shopify_draft as U

ASSET_KEY = "sections/celeste-product-reviews.liquid"
RUN_ROOT = hc.OUTPUT.parent
REPO_FILE = RUN_ROOT / "theme_live" / "sections__celeste-product-reviews.liquid"
BACKUP = RUN_ROOT / "theme_live" / "_orig" / "sections__celeste-product-reviews.PRE_RATINGSYNC2.liquid"
MARKER = "averageRatingEl.textContent = {% if cr_ovr_avg"

EDITS = [
    # headline average rating
    ("if (averageRatingEl) averageRatingEl.textContent = summary.average ? summary.average.toFixed(1) : '0.0';",
     "if (averageRatingEl) averageRatingEl.textContent = {% if cr_ovr_avg != blank %}'{{ cr_display_avg }}'{% else %}(summary.average ? summary.average.toFixed(1) : '0.0'){% endif %};"),
    # star fill %
    ("const percent = Math.max(0, Math.min(100, summary.average * 20));",
     "const percent = {% if cr_ovr_avg != blank %}{{ cr_display_star }}{% else %}Math.max(0, Math.min(100, summary.average * 20)){% endif %};"),
    # star aria-label
    ("averageStarsEl.setAttribute('aria-label', `Average rating is ${summary.average.toFixed(1)} out of 5 stars`);",
     "averageStarsEl.setAttribute('aria-label', `Average rating is {% if cr_ovr_avg != blank %}{{ cr_display_avg }}{% else %}${summary.average.toFixed(1)}{% endif %} out of 5 stars`);"),
    # total count (primary)
    ("totalCountEl.textContent = `(${summary.count.toLocaleString()})`;",
     "totalCountEl.textContent = {% if cr_ovr_count != blank %}'({{ cr_display_count }})'{% else %}`(${summary.count.toLocaleString()})`{% endif %};"),
    # total count (placeholder fallback)
    ("totalCountEl.textContent = blockCount ? `(${blockCount.toLocaleString()})` : '';",
     "totalCountEl.textContent = {% if cr_ovr_count != blank %}'({{ cr_display_count }})'{% else %}(blockCount ? `(${blockCount.toLocaleString()})` : ''){% endif %};"),
]


def _req(url, token, method="GET", body=None):
    data = json.dumps(body).encode() if body is not None else None
    h = {"X-Shopify-Access-Token": token, "Content-Type": "application/json"}
    return json.loads(urllib.request.urlopen(urllib.request.Request(url, data=data, headers=h, method=method), timeout=90).read())


def main(argv):
    dry = "--dry-run" in argv
    shop, token = hc.require_env("SHOPIFY_SHOP", "SHOPIFY_ADMIN_TOKEN")
    base = "https://%s/admin/api/%s" % (shop, U.API_VERSION)
    themes = _req(base + "/themes.json", token)["themes"]
    mt = next((t for t in themes if t["role"] == "main"), themes[0])
    print("main theme:", mt["name"], mt["id"])
    live = _req(base + "/themes/%s/assets.json?asset[key]=%s" % (mt["id"], ASSET_KEY), token)["asset"]["value"]
    print("fetched %s (%d bytes)" % (ASSET_KEY, len(live)))
    if MARKER in live:
        raise SystemExit("ABORT: already patched.")
    BACKUP.parent.mkdir(parents=True, exist_ok=True)
    BACKUP.write_text(live, encoding="utf-8")
    patched = live
    for old, new in EDITS:
        n = patched.count(old)
        if n != 1:
            raise SystemExit("EDIT FAILED: %d matches for %.55r" % (n, old))
        patched = patched.replace(old, new)
    assert patched.count("{% if") + patched.count("{%- if") == patched.count("{% endif") + patched.count("{%- endif"), "if/endif unbalanced"
    print("applied %d edits; %+d bytes" % (len(EDITS), len(patched) - len(live)))
    if dry:
        print("[dry-run]"); return
    _req(base + "/themes/%s/assets.json" % mt["id"], token, "PUT", {"asset": {"key": ASSET_KEY, "value": patched}})
    REPO_FILE.write_text(patched, encoding="utf-8")
    print("PUT live OK + mirror synced. Revert ->", BACKUP)


if __name__ == "__main__":
    main(sys.argv[1:])
