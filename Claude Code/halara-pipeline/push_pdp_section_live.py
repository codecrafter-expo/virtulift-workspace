"""Generic, drift-guarded full-file pusher for the PDP section asset.

GETs the current live asset; ABORTS (with a diff) unless it byte-matches the
--expect snapshot, proving nobody changed live since that snapshot was taken.
Backs up pristine live, then PUTs the local repo mirror in full. Idempotent:
aborts if live already equals the local file.

Usage:
    PYTHONUTF8=1 python push_pdp_section_live.py --expect <snapshot> [--label NAME] [--dry-run]
"""
import difflib
import json
import sys
import urllib.error
import urllib.request
from pathlib import Path

import halara_common as hc
import upload_shopify_draft as U

ASSET_KEY = "sections/shopdev-halara-legging-product-page-new.liquid"
RUN_ROOT = hc.OUTPUT.parent
REPO_FILE = RUN_ROOT / "theme_live" / "sections__shopdev-halara-legging-product-page-new.liquid"
BACKUP_DIR = RUN_ROOT / "theme_live" / "_orig"


def _arg(argv, name, default=None):
    return argv[argv.index(name) + 1] if name in argv and argv.index(name) + 1 < len(argv) else default


def _req(url, token, method="GET", body=None):
    data = json.dumps(body).encode() if body is not None else None
    headers = {"X-Shopify-Access-Token": token, "Content-Type": "application/json"}
    req = urllib.request.Request(url, data=data, headers=headers, method=method)
    return json.loads(urllib.request.urlopen(req, timeout=90).read())


def norm(s):
    return s.replace("\r\n", "\n").replace("\r", "\n")


def main(argv):
    dry = "--dry-run" in argv
    label = _arg(argv, "--label", "PRE_PUSH")
    expect_path = _arg(argv, "--expect")
    if not expect_path:
        raise SystemExit("Required: --expect <snapshot file of the expected current live content>")
    expect = norm(Path(expect_path).read_text(encoding="utf-8"))
    local = norm(REPO_FILE.read_text(encoding="utf-8"))
    if local == expect:
        raise SystemExit("ABORT: local file is identical to the --expect snapshot (no edit to push).")

    shop, token = hc.require_env("SHOPIFY_SHOP", "SHOPIFY_ADMIN_TOKEN")
    base = "https://%s/admin/api/%s" % (shop, U.API_VERSION)
    themes = _req(base + "/themes.json", token)["themes"]
    main_theme = next((t for t in themes if t["role"] == "main"), themes[0])
    print("main theme: %s (id %s)" % (main_theme["name"], main_theme["id"]))

    asset_url = base + "/themes/%s/assets.json?asset[key]=%s" % (main_theme["id"], ASSET_KEY)
    try:
        live = norm(_req(asset_url, token)["asset"]["value"])
    except urllib.error.HTTPError as e:
        raise SystemExit("Asset not found live: %s" % ASSET_KEY) if e.code == 404 else e
    print("fetched live asset: %d bytes" % len(live))

    if live == local:
        raise SystemExit("ABORT: live already equals the edited local file -- already pushed.")
    if live != expect:
        diff = list(difflib.unified_diff(expect.splitlines(), live.splitlines(),
                    fromfile="expect", tofile="LIVE", lineterm="", n=2))
        print("\n!!! DRIFT: live does NOT match the --expect snapshot. First hunks:\n")
        for ln in diff[:60]:
            print(ln[:200])
        raise SystemExit("\nABORT: not overwriting live to avoid clobbering drift.")

    print("OK: live matches --expect snapshot exactly -> safe overwrite (%d -> %d bytes, %+d)"
          % (len(live), len(local), len(local) - len(live)))
    BACKUP_DIR.mkdir(parents=True, exist_ok=True)
    backup = BACKUP_DIR / ("sections__shopdev-halara-legging-product-page-new.%s.liquid" % label)
    backup.write_text(live, encoding="utf-8")
    print("backed up pristine live -> %s" % backup)

    if dry:
        print("\n[dry-run] not pushed.")
        return
    _req(base + "/themes/%s/assets.json" % main_theme["id"], token, method="PUT",
         body={"asset": {"key": ASSET_KEY, "value": REPO_FILE.read_text(encoding="utf-8")}})
    print("PUT live OK -> %s" % ASSET_KEY)
    print("DONE. Revert by PUTting %s" % backup)


if __name__ == "__main__":
    main(sys.argv[1:])
