"""Generic, drift-guarded full-file pusher for any theme asset.

GETs the current live asset; ABORTS (with a diff) unless it byte-matches the
--expect snapshot (proves no drift since the snapshot). Backs up pristine live,
then PUTs the local --file in full. Idempotent: aborts if live already == local.

Usage:
    PYTHONUTF8=1 python push_asset_live.py --key sections/foo.liquid \
        --file runs/main/theme_live/sections__foo.liquid \
        --expect runs/main/theme_live/_orig/sections__foo.EXPECT.liquid \
        --label PRE_FOO [--dry-run]
"""
import difflib
import json
import sys
import urllib.error
import urllib.request
from pathlib import Path

import halara_common as hc
import upload_shopify_draft as U

BACKUP_DIR = hc.OUTPUT.parent / "theme_live" / "_orig"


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
    key = _arg(argv, "--key")
    fpath = _arg(argv, "--file")
    expect_path = _arg(argv, "--expect")
    label = _arg(argv, "--label", "PRE_PUSH")
    if not (key and fpath and expect_path):
        raise SystemExit("Required: --key <asset key> --file <local file> --expect <snapshot>")

    local = norm(Path(fpath).read_text(encoding="utf-8"))
    expect = norm(Path(expect_path).read_text(encoding="utf-8"))
    if local == expect:
        raise SystemExit("ABORT: local file identical to --expect snapshot (no edit to push).")

    shop, token = hc.require_env("SHOPIFY_SHOP", "SHOPIFY_ADMIN_TOKEN")
    base = "https://%s/admin/api/%s" % (shop, U.API_VERSION)
    main_theme = next((t for t in _req(base + "/themes.json", token)["themes"] if t["role"] == "main"))
    print("main theme: %s (id %s)" % (main_theme["name"], main_theme["id"]))

    asset_url = base + "/themes/%s/assets.json?asset[key]=%s" % (main_theme["id"], key)
    try:
        live = norm(_req(asset_url, token)["asset"]["value"])
    except urllib.error.HTTPError as e:
        raise SystemExit("Asset not found live: %s" % key) if e.code == 404 else e
    print("fetched live %s (%d bytes)" % (key, len(live)))

    if live == local:
        raise SystemExit("ABORT: live already equals local file -- already pushed.")
    if live != expect:
        diff = list(difflib.unified_diff(expect.splitlines(), live.splitlines(),
                    fromfile="expect", tofile="LIVE", lineterm="", n=2))
        print("\n!!! DRIFT: live does NOT match --expect snapshot. First hunks:\n")
        for ln in diff[:50]:
            print(ln[:200])
        raise SystemExit("\nABORT: not overwriting live to avoid clobbering drift.")

    print("OK: live matches --expect snapshot -> safe overwrite (%d -> %d bytes, %+d)"
          % (len(live), len(local), len(local) - len(live)))
    BACKUP_DIR.mkdir(parents=True, exist_ok=True)
    safe = key.replace("/", "__").replace(".liquid", "")
    backup = BACKUP_DIR / ("%s.%s.liquid" % (safe, label))
    backup.write_text(live, encoding="utf-8")
    print("backed up pristine live -> %s" % backup)

    if dry:
        print("\n[dry-run] not pushed.")
        return
    _req(base + "/themes/%s/assets.json" % main_theme["id"], token, method="PUT",
         body={"asset": {"key": key, "value": Path(fpath).read_text(encoding="utf-8")}})
    print("PUT live OK -> %s" % key)
    print("DONE. Revert by PUTting %s" % backup)


if __name__ == "__main__":
    main(sys.argv[1:])
