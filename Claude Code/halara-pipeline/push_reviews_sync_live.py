"""Push: make the celeste-product-reviews section's SUMMARY (headline rating,
count, "Showing X of Y", "fit responses") read from the same source as the PDP
header -- custom.pdp_rating / custom.pdp_review_count -- so both show 4.7 (2385).

Safe pattern: GET live asset, assert anchors present once, back up, replace,
balance-check, PUT, sync mirror. Idempotent (aborts if already patched).
"""
import json, sys, urllib.error, urllib.request
import halara_common as hc
import upload_shopify_draft as U

ASSET_KEY = "sections/celeste-product-reviews.liquid"
RUN_ROOT = hc.OUTPUT.parent
REPO_FILE = RUN_ROOT / "theme_live" / "sections__celeste-product-reviews.liquid"
BACKUP = RUN_ROOT / "theme_live" / "_orig" / "sections__celeste-product-reviews.PRE_RATINGSYNC.liquid"
MARKER = "cr_display_count"

EDITS = [
    # A: add display-override vars from metafields at end of the assign block
    ("    assign cr_csv_options = ''\n  endif\n%}",
     "    assign cr_csv_options = ''\n  endif\n"
     "  assign cr_ovr_avg = product.metafields.custom.pdp_rating.value\n"
     "  assign cr_ovr_count = product.metafields.custom.pdp_review_count.value\n"
     "  assign cr_display_avg = cr_mf_avg\n"
     "  assign cr_display_count = cr_mf_count\n"
     "  assign cr_display_star = cr_mf_star\n"
     "  if cr_ovr_avg != blank\n"
     "    assign cr_display_avg = cr_ovr_avg\n"
     "    assign cr_display_star = cr_ovr_avg | times: 20\n"
     "  endif\n"
     "  if cr_ovr_count != blank\n"
     "    assign cr_display_count = cr_ovr_count\n"
     "  endif\n%}"),
    # B: headline rating number
    ("data-cr-average-rating>{{ cr_mf_avg }}</span>",
     "data-cr-average-rating>{{ cr_display_avg }}</span>"),
    # star fill %
    ("--star-percent: {{ cr_mf_star }}%;",
     "--star-percent: {{ cr_display_star }}%;"),
    # aria-label
    ('aria-label="Average rating is {{ cr_mf_avg }} out of 5 stars"',
     'aria-label="Average rating is {{ cr_display_avg }} out of 5 stars"'),
    # C: headline count
    ("{% if cr_mf_count > 0 %}({{ cr_mf_count }})",
     "{% if cr_mf_count > 0 %}({{ cr_display_count }})"),
    # D: JS "Showing X of Y reviews"
    ("`Showing ${showing} of ${matched.length} reviews`",
     "`Showing ${showing} of {% if cr_ovr_count != blank %}{{ cr_display_count }}{% else %}${matched.length}{% endif %} reviews`"),
    # E: JS "Based on N fit responses"
    ("`Based on ${fitTotal.toLocaleString()} fit ${fitTotal === 1 ? 'response' : 'responses'}`",
     "`Based on {% if cr_ovr_count != blank %}{{ cr_display_count }} fit responses{% else %}${fitTotal.toLocaleString()} fit ${fitTotal === 1 ? 'response' : 'responses'}{% endif %}`"),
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
    main_theme = next((t for t in themes if t["role"] == "main"), themes[0])
    print("main theme:", main_theme["name"], main_theme["id"])
    live = _req(base + "/themes/%s/assets.json?asset[key]=%s" % (main_theme["id"], ASSET_KEY), token)["asset"]["value"]
    print("fetched %s (%d bytes)" % (ASSET_KEY, len(live)))
    if MARKER in live:
        raise SystemExit("ABORT: already patched (%s present)." % MARKER)
    BACKUP.parent.mkdir(parents=True, exist_ok=True)
    BACKUP.write_text(live, encoding="utf-8")
    print("backed up ->", BACKUP)

    patched = live
    for old, new in EDITS:
        n = patched.count(old)
        if n != 1:
            raise SystemExit("EDIT FAILED: expected 1 match, got %d for: %.60r" % (n, old))
        patched = patched.replace(old, new)
    # liquid balance sanity
    assert patched.count("{% if") + patched.count("{%- if") == patched.count("{% endif") + patched.count("{%- endif"), "if/endif unbalanced"
    print("applied %d edits; %+d bytes" % (len(EDITS), len(patched) - len(live)))
    if dry:
        print("[dry-run] not pushed."); return
    _req(base + "/themes/%s/assets.json" % main_theme["id"], token, "PUT",
         {"asset": {"key": ASSET_KEY, "value": patched}})
    print("PUT live OK ->", ASSET_KEY)
    REPO_FILE.write_text(patched, encoding="utf-8")
    print("synced mirror. Revert by PUTting", BACKUP)


if __name__ == "__main__":
    main(sys.argv[1:])
