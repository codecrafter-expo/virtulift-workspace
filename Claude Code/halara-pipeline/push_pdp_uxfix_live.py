"""Push the CSS-cleanup + #4-7 UX fixes (sold-out sizes, image zoom, selected-size
label, currency-correct prices) to the LIVE main theme's PDP section asset.

Safe-by-design: GET the CURRENT live asset and back it up. The edits this session
were made to the local repo mirror, so this pusher does a FULL overwrite -- but
ONLY if the live asset still matches the pre-edit baseline (_orig/...PRE_CSSFIX),
proving no theme-editor drift. If live has diverged, it ABORTS and prints the diff
instead of clobbering live changes. Idempotent: aborts if already patched.

Usage:
    PYTHONUTF8=1 python push_pdp_uxfix_live.py --dry-run
    PYTHONUTF8=1 python push_pdp_uxfix_live.py
"""
import difflib
import json
import sys
import urllib.error
import urllib.request

import halara_common as hc
import upload_shopify_draft as U

ASSET_KEY = "sections/shopdev-halara-legging-product-page-new.liquid"
RUN_ROOT = hc.OUTPUT.parent
REPO_FILE = RUN_ROOT / "theme_live" / "sections__shopdev-halara-legging-product-page-new.liquid"
BACKUP_DIR = RUN_ROOT / "theme_live" / "_orig"
BASELINE = BACKUP_DIR / "sections__shopdev-halara-legging-product-page-new.PRE_CSSFIX.liquid"
BACKUP_FILE = BACKUP_DIR / "sections__shopdev-halara-legging-product-page-new.PRE_UXFIX_LIVE.liquid"

# Markers that prove the new edits are present in the local file we are about to push.
MARKERS = [
    "/* PDP UX enhancements",
    "function updateSizeAvailability",
    "function initZoom",
    "Shopify.formatMoney(cents, ppMoneyFormat",
    "pdp-size-label-",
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

    local = REPO_FILE.read_text(encoding="utf-8")
    baseline = BASELINE.read_text(encoding="utf-8")

    # The edited local file must contain every marker; the baseline must contain none.
    missing = [m for m in MARKERS if m not in local]
    if missing:
        raise SystemExit("ABORT: local file missing expected markers: %s" % missing)
    leaked = [m for m in MARKERS if m in baseline]
    if leaked:
        raise SystemExit("ABORT: baseline already has new markers (%s); wrong baseline?" % leaked)

    themes = _req(base + "/themes.json", token)["themes"]
    main_theme = next((t for t in themes if t["role"] == "main"), themes[0])
    print("main theme: %s (id %s)" % (main_theme["name"], main_theme["id"]))

    asset_url = base + "/themes/%s/assets.json?asset[key]=%s" % (main_theme["id"], ASSET_KEY)
    try:
        live = _req(asset_url, token)["asset"]["value"]
    except urllib.error.HTTPError as e:
        if e.code == 404:
            raise SystemExit("Asset not found live: %s" % ASSET_KEY)
        raise
    print("fetched live asset: %s (%d bytes)" % (ASSET_KEY, len(live)))

    if all(m in live for m in MARKERS):
        raise SystemExit("ABORT: live already contains the new markers -- already pushed.")

    # Normalize line endings for a fair comparison (Admin API may return \r\n).
    def norm(s):
        return s.replace("\r\n", "\n").replace("\r", "\n")

    live_n, base_n, local_n = norm(live), norm(baseline), norm(local)

    if live_n == local_n:
        raise SystemExit("ABORT: live already equals the edited local file -- nothing to do.")

    if live_n != base_n:
        diff = list(difflib.unified_diff(
            base_n.splitlines(), live_n.splitlines(),
            fromfile="local_baseline(PRE_CSSFIX)", tofile="LIVE", lineterm="", n=2))
        print("\n!!! DRIFT: live asset does NOT match the pre-edit baseline.")
        print("    Live has %d lines, baseline %d. First differing hunks:\n"
              % (live_n.count("\n") + 1, base_n.count("\n") + 1))
        shown = 0
        for ln in diff:
            print(ln[:200])
            shown += 1
            if shown >= 60:
                print("... (diff truncated) ...")
                break
        raise SystemExit("\nABORT: not overwriting live to avoid clobbering drift. "
                         "Reconcile first (e.g. re-apply edits onto live).")

    print("OK: live matches pre-edit baseline exactly -> safe full overwrite.")
    print("push will change size %d -> %d bytes (%+d)"
          % (len(live_n), len(local_n), len(local_n) - len(live_n)))

    BACKUP_DIR.mkdir(parents=True, exist_ok=True)
    BACKUP_FILE.write_text(live, encoding="utf-8")
    print("backed up pristine live -> %s" % BACKUP_FILE)

    if dry:
        print("\n[dry-run] not pushed. Re-run without --dry-run to PUT live.")
        return

    _req(base + "/themes/%s/assets.json" % main_theme["id"], token, method="PUT",
         body={"asset": {"key": ASSET_KEY, "value": local}})
    print("PUT live OK -> %s" % ASSET_KEY)
    print("\nDONE. Revert if needed by PUTting %s" % BACKUP_FILE)


if __name__ == "__main__":
    main(sys.argv[1:])
