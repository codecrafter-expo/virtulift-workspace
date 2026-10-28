"""Put the iPad PDP fix on the LIVE theme. One file, one media query.

    python apply_tablet_fix_to_main.py           # show the change
    python apply_tablet_fix_to_main.py --write   # apply it to MAIN
    python apply_tablet_fix_to_main.py --undo --write   # restore the backup

This writes to the published theme, so the storefront changes the moment it runs. It
was approved for that. It does NOT publish anything - MAIN is already published, and
nothing here touches theme roles.

Only snippets/clx-square-pdp-styles.liquid is written. The section and the templates
already match, because staging copied them FROM MAIN.

The patch is the same one verified on theme 146566709299, confined to
`(min-width:768px) and (max-width:1023px)`:
  - the info panel's children were capped at 680px under a full-width image;
  - the square gallery item made the first photo 736-788px tall, so the whole first
    screen was photograph;
  - the theme's own brand / title / price / rating blocks were exposed, because the
    phone rule that hides them stops at 768 and the desktop rule starts at 1024.

A copy of the file as it was is written to docs/tablet/ before anything changes.
"""
import os
import pathlib
import sys

sys.path.insert(0, os.path.join(os.path.expanduser("~"), "OneDrive", "Desktop",
                                "celeste-pdp-rebuild", "tools"))
from shopify_api import gql  # noqa: E402

sys.path.insert(0, str(pathlib.Path(__file__).parent))
from stage_tablet_fix import NEW, OLD  # noqa: E402  - one source for the patch

MAIN = "146022301747"
FILE = "snippets/clx-square-pdp-styles.liquid"
BACKUP = pathlib.Path(__file__).parent / "docs" / "tablet" / "MAIN-styles-before.liquid"

Q = """query($id: ID!, $names: [String!]!) {
  theme(id: $id) {
    name role
    files(filenames: $names, first: 2) {
      nodes { filename body { ... on OnlineStoreThemeFileBodyText { content } } }
    }
  }
}"""

M = """mutation($id: ID!, $files: [OnlineStoreThemeFilesUpsertFileInput!]!) {
  themeFilesUpsert(themeId: $id, files: $files) {
    upsertedThemeFiles { filename }
    userErrors { filename message }
  }
}"""


def main():
    write = "--write" in sys.argv
    undo = "--undo" in sys.argv

    t = gql(Q, {"id": "gid://shopify/OnlineStoreTheme/" + MAIN,
                "names": [FILE]})["theme"]
    if t["role"] != "MAIN":
        raise SystemExit("REFUSED: %s reports role %s, not MAIN. Check the id before "
                         "writing anything." % (MAIN, t["role"]))
    live = t["files"]["nodes"][0]["body"]["content"]
    print("theme   : %s  %s  %s" % (MAIN, t["role"], t["name"][:40]))
    print("file    : %s  (%d bytes)" % (FILE, len(live.encode())))

    if undo:
        if not BACKUP.exists():
            raise SystemExit("no backup at %s" % BACKUP)
        body = BACKUP.read_text(encoding="utf-8")
        print("restoring the backup: %d bytes" % len(body.encode()))
    else:
        n = live.count(OLD)
        if n != 1:
            raise SystemExit(
                "REFUSED: the 768-1023 block is not what this patch expects (%d "
                "matches). Either it is already applied, or MAIN has been edited "
                "since - re-read it before changing anything." % n)
        body = live.replace(OLD, NEW, 1)
        BACKUP.parent.mkdir(parents=True, exist_ok=True)
        BACKUP.write_text(live, encoding="utf-8")
        print("backup  : %s (%d bytes)" % (BACKUP.name, len(live.encode())))
        print("new size: %d bytes (+%d)"
              % (len(body.encode()), len(body.encode()) - len(live.encode())))

    print("\nThis is the PUBLISHED theme. The storefront changes immediately.")
    if not write:
        print("NOTHING WAS WRITTEN. Re-run with --write.")
        return

    r = gql(M, {"id": "gid://shopify/OnlineStoreTheme/" + MAIN,
                "files": [{"filename": FILE,
                           "body": {"type": "TEXT", "value": body}}]})["themeFilesUpsert"]
    if r["userErrors"]:
        raise SystemExit("failed: %s" % r["userErrors"])
    print("written : %s" % ", ".join(f["filename"] for f in r["upsertedThemeFiles"]))
    print("\nVerify on the rendered page, not by reading the API back - a read within a "
          "few seconds of themeFilesUpsert returns the old content and checksum.")


if __name__ == "__main__":
    main()
