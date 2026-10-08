"""Push the locally-patched Celeste reviews section to the LIVE main theme's
sections/celeste-product-reviews.liquid asset.

Safe-by-design:
  1. GET the CURRENT live asset.
  2. Back it up under runs/main/theme_live/_orig/.
  3. Abort if the patch is already applied (idempotent sentinel check).
  4. Diff live vs the local patched file and assert the ONLY differences are
     additions/known edits (no unexpected large deletions) -> guards against
     clobbering anything that diverged on live.
  5. PUT the local patched file.
  6. Sync the repo mirror to match what was pushed.

Usage:
    PYTHONUTF8=1 python push_celeste_reviews_live.py --dry-run
    PYTHONUTF8=1 python push_celeste_reviews_live.py
"""
import difflib
import json
import os
import sys
import urllib.error
import urllib.request
from pathlib import Path

API_VERSION = "2024-10"
ASSET_KEY = "sections/celeste-product-reviews.liquid"

ROOT = Path(__file__).resolve().parent
LOCAL_FILE = ROOT / "theme" / "celeste-product-reviews.liquid"
MIRROR_DIR = ROOT / "runs" / "main" / "theme_live"
MIRROR_FILE = MIRROR_DIR / "sections__celeste-product-reviews.liquid"
BACKUP_DIR = MIRROR_DIR / "_orig"
BACKUP_FILE = BACKUP_DIR / "sections__celeste-product-reviews.PRE_METAFIELD_RENDER.liquid"

# Sentinel that exists ONLY in the FULLY-patched version (mobile + FAB work).
# Live already has the earlier review-uniqueness edits; this detects whether the
# mobile/back-to-top layer is also present. If so -> nothing to do.
APPLIED_SENTINEL = "cr_mf_reviews"

# Safety ceiling: our edits are overwhelmingly additive. A handful of small
# blocks were replaced (csvOptions pick, importedReviews const, etc.). If live
# vs local shows more removed lines than this, something diverged -> abort.
MAX_REMOVED_LINES = 40


def _req(url, token, method="GET", body=None):
    data = json.dumps(body).encode() if body is not None else None
    headers = {"X-Shopify-Access-Token": token, "Content-Type": "application/json"}
    req = urllib.request.Request(url, data=data, headers=headers, method=method)
    return json.loads(urllib.request.urlopen(req, timeout=120).read())


def _norm(s):
    return s.replace("\r\n", "\n").replace("\r", "\n")


def main(argv):
    dry = "--dry-run" in argv
    shop = os.environ.get("SHOPIFY_SHOP")
    token = os.environ.get("SHOPIFY_ADMIN_TOKEN")
    if not shop or not token:
        raise SystemExit("Set SHOPIFY_SHOP and SHOPIFY_ADMIN_TOKEN in env first.")

    if not LOCAL_FILE.exists():
        raise SystemExit("Local patched file missing: %s" % LOCAL_FILE)
    local_src = _norm(LOCAL_FILE.read_text(encoding="utf-8"))

    base = "https://%s/admin/api/%s" % (shop, API_VERSION)
    themes = _req(base + "/themes.json", token)["themes"]
    main_theme = next((t for t in themes if t["role"] == "main"), None)
    if not main_theme:
        raise SystemExit("No main theme found.")
    print("main theme: %s (id %s)" % (main_theme["name"], main_theme["id"]))

    asset_url = base + "/themes/%s/assets.json?asset[key]=%s" % (main_theme["id"], ASSET_KEY)
    try:
        live_src = _req(asset_url, token)["asset"]["value"]
    except urllib.error.HTTPError as e:
        if e.code == 404:
            raise SystemExit("Asset not found on live theme: %s" % ASSET_KEY)
        raise
    live_src = _norm(live_src)

    print("live asset:  %d bytes / %d lines" % (len(live_src), live_src.count("\n") + 1))
    print("local patch: %d bytes / %d lines" % (len(local_src), local_src.count("\n") + 1))

    if APPLIED_SENTINEL in live_src:
        print("\n[skip] Live already contains the patch (sentinel '%s' found). Nothing to push." % APPLIED_SENTINEL)
        return

    # Backup live before doing anything else.
    BACKUP_DIR.mkdir(parents=True, exist_ok=True)
    BACKUP_FILE.write_text(live_src, encoding="utf-8")
    print("backed up live -> %s" % BACKUP_FILE)

    # Diff guard: confirm we are only adding our edits, not clobbering divergence.
    diff = list(difflib.unified_diff(
        live_src.splitlines(), local_src.splitlines(),
        fromfile="live", tofile="local-patched", lineterm=""))
    added = sum(1 for d in diff if d.startswith("+") and not d.startswith("+++"))
    removed = sum(1 for d in diff if d.startswith("-") and not d.startswith("---"))
    hunks = sum(1 for d in diff if d.startswith("@@"))
    print("diff vs live: +%d / -%d lines across %d hunks" % (added, removed, hunks))

    if removed > MAX_REMOVED_LINES:
        print("\n[ABORT] %d removed lines exceeds safety ceiling %d — live may have diverged." % (removed, MAX_REMOVED_LINES))
        print("Review the diff below before forcing a push:\n")
        print("\n".join(diff[:400]))
        raise SystemExit(1)

    if dry:
        print("\n[dry-run] not pushed. Diff preview (first 120 lines):\n")
        print("\n".join(diff[:120]))
        print("\n[dry-run] Re-run without --dry-run to PUT live.")
        return

    _req(base + "/themes/%s/assets.json" % main_theme["id"], token, method="PUT",
         body={"asset": {"key": ASSET_KEY, "value": local_src}})
    print("PUT live OK -> %s" % ASSET_KEY)

    MIRROR_DIR.mkdir(parents=True, exist_ok=True)
    MIRROR_FILE.write_text(local_src, encoding="utf-8")
    print("mirror synced -> %s" % MIRROR_FILE)
    print("\nDONE. Rollback if needed by PUTting %s" % BACKUP_FILE)


if __name__ == "__main__":
    main(sys.argv[1:])
