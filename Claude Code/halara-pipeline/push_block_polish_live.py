"""Push the mobile carousel + polish improvements to the LIVE main theme's
blocks/ai_gen_block_cab90a9.liquid asset.

Safe-by-design (mirrors push_block_mobile_live.py): GET the CURRENT live asset,
assert every pre-edit fragment is present exactly once (proves no drift -- aborts
otherwise), back up the pristine live content, apply each surgical replacement,
PUT, and sync the repo mirror.

Improvements (idempotent -- aborts if the carousel marker already present):
  1. Tab-1 highlight cards on mobile: 2-up grid -> edge-peeking horizontal
     scroll-snap CAROUSEL (swipe instead of long vertical scroll; overscroll
     containment so it doesn't trigger browser back-nav; hidden scrollbar).
  2. prefers-reduced-motion: disable accordion/scroll animation.
  3. -webkit-tap-highlight-color: transparent on the header (no grey tap flash).
  4. decoding="async" on the two card <img> tags (off-main-thread decode).

Usage:
    PYTHONUTF8=1 python push_block_polish_live.py --dry-run
    PYTHONUTF8=1 python push_block_polish_live.py
"""
import json
import sys
import urllib.error
import urllib.request

import halara_common as hc
import upload_shopify_draft as U

ASSET_KEY = "blocks/ai_gen_block_cab90a9.liquid"
RUN_ROOT = hc.OUTPUT.parent
REPO_FILE = RUN_ROOT / "theme_live" / "blocks__ai_gen_block_cab90a9.liquid"
BACKUP_DIR = RUN_ROOT / "theme_live" / "_orig"
BACKUP_FILE = BACKUP_DIR / "blocks__ai_gen_block_cab90a9.PRE_POLISH.liquid"

I = "{{ ai_gen_id }}"
PATCH_MARKER = "scroll-snap-type: x mandatory"

# --- 1. Mobile highlight grid -> horizontal scroll-snap carousel ----------- #
GRID_OLD = (
    "    /* Tab 1 -- highlight cards: 2-up so each card is smaller and the tab is\n"
    "       far less to scroll than full-width single-column cards. */\n"
    "    .ai-card-grid-" + I + " {\n"
    "      grid-template-columns: repeat(2, 1fr);\n"
    "      gap: {{ block.settings.card_gap_mobile }}px;\n"
    "    }\n"
)
GRID_NEW = (
    "    /* Tab 1 -- highlight cards: edge-peeking horizontal scroll-snap carousel\n"
    "       so the tab is a quick swipe instead of a long vertical scroll. The peek\n"
    "       of the next card signals it is swipeable. */\n"
    "    .ai-card-grid-" + I + " {\n"
    "      display: flex;\n"
    "      gap: {{ block.settings.card_gap_mobile }}px;\n"
    "      overflow-x: auto;\n"
    "      scroll-snap-type: x mandatory;\n"
    "      overscroll-behavior-x: contain;\n"
    "      -webkit-overflow-scrolling: touch;\n"
    "      scrollbar-width: none;\n"
    "      padding-bottom: 4px;\n"
    "    }\n"
    "\n"
    "    .ai-card-grid-" + I + "::-webkit-scrollbar {\n"
    "      display: none;\n"
    "    }\n"
    "\n"
    "    .ai-image-card-" + I + " {\n"
    "      flex: 0 0 70%;\n"
    "      scroll-snap-align: start;\n"
    "    }\n"
)

# --- 2. Header tap-highlight ------------------------------------------------ #
HEADER_OLD = (
    "    /* Comfortable tap target; keep the title clear of the +/- icon. */\n"
    "    .ai-accordion-header-" + I + " {\n"
    "      padding: 18px 0;\n"
    "      min-height: 44px;\n"
    "    }\n"
)
HEADER_NEW = (
    "    /* Comfortable tap target; keep the title clear of the +/- icon. */\n"
    "    .ai-accordion-header-" + I + " {\n"
    "      padding: 18px 0;\n"
    "      min-height: 44px;\n"
    "      -webkit-tap-highlight-color: transparent;\n"
    "    }\n"
)

# --- 3. prefers-reduced-motion (appended before {% endstyle %}) ------------- #
RM_OLD = (
    "    .ai-feature-pill-" + I + " {\n"
    "      padding: 12px 10px;\n"
    "    }\n"
    "  }\n"
    "{% endstyle %}"
)
RM_NEW = (
    "    .ai-feature-pill-" + I + " {\n"
    "      padding: 12px 10px;\n"
    "    }\n"
    "  }\n"
    "\n"
    "  @media (prefers-reduced-motion: reduce) {\n"
    "    .ai-accordion-content-" + I + ",\n"
    "    .ai-accordion-icon-" + I + ",\n"
    "    .ai-accordion-header-" + I + " {\n"
    "      transition: none;\n"
    "    }\n"
    "\n"
    "    .ai-card-grid-" + I + " {\n"
    "      scroll-behavior: auto;\n"
    "    }\n"
    "  }\n"
    "{% endstyle %}"
)

# --- 4 & 5. decoding="async" on the two card <img> tags --------------------- #
IMG1_OLD = '<img src="{{ card.image }}" alt="{{ card.title }}" loading="lazy" width="600" height="800">'
IMG1_NEW = '<img src="{{ card.image }}" alt="{{ card.title }}" loading="lazy" decoding="async" width="600" height="800">'
IMG2_OLD = '<img src="{{ image | image_url: width: 600 }}" alt="{{ image.alt | default: _pdp.title }}" loading="lazy" width="600" height="800">'
IMG2_NEW = '<img src="{{ image | image_url: width: 600 }}" alt="{{ image.alt | default: _pdp.title }}" loading="lazy" decoding="async" width="600" height="800">'

EDITS = [
    ("1: mobile carousel", GRID_OLD, GRID_NEW),
    ("2: header tap-highlight", HEADER_OLD, HEADER_NEW),
    ("3: prefers-reduced-motion", RM_OLD, RM_NEW),
    ("4: card img decoding", IMG1_OLD, IMG1_NEW),
    ("5: fallback img decoding", IMG2_OLD, IMG2_NEW),
]


def _req(url, token, method="GET", body=None):
    data = json.dumps(body).encode() if body is not None else None
    headers = {"X-Shopify-Access-Token": token, "Content-Type": "application/json"}
    req = urllib.request.Request(url, data=data, headers=headers, method=method)
    return json.loads(urllib.request.urlopen(req, timeout=90).read())


def main(argv):
    dry = "--dry-run" in argv
    shop, token = hc.require_env("SHOPIFY_SHOP", "SHOPIFY_ADMIN_TOKEN")
    base = "https://%s/admin/api/%s" % (shop, U.API_VERSION)

    themes = _req(base + "/themes.json", token)["themes"]
    main_theme = next((t for t in themes if t["role"] == "main"), themes[0])
    print("main theme: %s (id %s)" % (main_theme["name"], main_theme["id"]))

    asset_url = base + "/themes/%s/assets.json?asset[key]=%s" % (main_theme["id"], ASSET_KEY)
    try:
        live = _req(asset_url, token)["asset"]["value"]
    except urllib.error.HTTPError as e:
        if e.code == 404:
            raise SystemExit("Asset not found: %s (block missing in live theme)" % ASSET_KEY)
        raise
    print("fetched live asset: %s (%d bytes)" % (ASSET_KEY, len(live)))

    if PATCH_MARKER in live:
        raise SystemExit("ABORT: live asset already contains the carousel "
                         "(scroll-snap-type) -- already patched.")

    patched = live
    for label, old, new in EDITS:
        n = patched.count(old)
        if n != 1:
            raise SystemExit("EDIT FAILED (%s): expected 1 match in LIVE asset, "
                             "got %d (drift; aborting)." % (label, n))
        patched = patched.replace(old, new)
        print("  ok edit %s" % label)

    # sanity
    assert patched.count("{") == patched.count("}"), "CSS/Liquid brace imbalance"
    assert patched.count(PATCH_MARKER) == 1, "carousel rule missing"
    assert "grid-template-columns: repeat(2, 1fr)" in patched, "tablet 2-up grid lost"
    assert patched.count('decoding="async"') == 2, "expected 2 decoding=async imgs"
    print("applied %d edits; new size %d bytes (%+d)"
          % (len(EDITS), len(patched), len(patched) - len(live)))

    BACKUP_DIR.mkdir(parents=True, exist_ok=True)
    BACKUP_FILE.write_text(live, encoding="utf-8")
    print("backed up pristine live -> %s" % BACKUP_FILE)

    if dry:
        i = patched.index(PATCH_MARKER) - 200
        print("\n--- carousel region ---\n" + patched[i:i + 900])
        print("\n[dry-run] not pushed. Re-run without --dry-run to PUT live.")
        return

    _req(base + "/themes/%s/assets.json" % main_theme["id"], token, method="PUT",
         body={"asset": {"key": ASSET_KEY, "value": patched}})
    print("PUT live OK -> %s" % ASSET_KEY)

    REPO_FILE.write_text(patched, encoding="utf-8")
    print("synced repo mirror -> %s" % REPO_FILE)
    print("\nDONE. Revert if needed by PUTting %s" % BACKUP_FILE)


if __name__ == "__main__":
    main(sys.argv[1:])
