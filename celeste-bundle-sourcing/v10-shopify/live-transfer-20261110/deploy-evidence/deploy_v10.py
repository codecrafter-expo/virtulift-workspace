# -*- coding: utf-8 -*-
"""Install the 28 scoped V10 files onto the LIVE theme. Nothing else.

    python deploy_v10.py            # back up, check, write nothing
    python deploy_v10.py --write

Explicit allowlist, taken from manifest.json. No whole-theme sync, no deletes, no
layout/theme.liquid, no settings, no other templates. Every existing target is backed up
before it is touched, and every file is read back and hashed afterwards.

assets/sb-cart.js is the one shared file. The copy installed here is the LIVE file plus
the guarded V10 branch and nothing else - verified as a 12-line addition against a fresh
read of the live asset, with the trailing bytes left as live had them.
"""
import argparse, hashlib, io, json, os, sys, time

sys.path.insert(0, r"C:\Users\keita\OneDrive\Desktop\celeste-pdp-rebuild\tools")
from shopify_api import gql  # noqa: E402

PKG = (r"C:\Users\keita\OneDrive\Desktop\celeste-bundle-sourcing\v10-shopify"
       r"\live-transfer-20261110")
EXTRACT = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                       "v10zip", "theme-files")
BACKUP = os.path.join(PKG, "backup-live-20261110")
LIVE = "146022301747"
SHARED = "assets/sb-cart.js"
LIQUID_LIMIT = 262144

ONE = "query($id:ID!){ theme(id:$id){ id name role } }"
READ = """query($id:ID!,$n:[String!]){ theme(id:$id){
  files(first:40, filenames:$n){ nodes{ filename checksumMd5 size
    body{ ... on OnlineStoreThemeFileBodyText{ content } } } } } }"""
UPSERT = """mutation($id:ID!,$files:[OnlineStoreThemeFilesUpsertFileInput!]!){
  themeFilesUpsert(themeId:$id, files:$files){
    upsertedThemeFiles{ filename }
    userErrors{ code field filename message } } }"""


def order_key(name):
    """assets and snippets first, then the section, then the template"""
    if name.startswith(("assets/", "snippets/")):
        return (0, name)
    if name.startswith("sections/"):
        return (1, name)
    return (2, name)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--write", action="store_true")
    a = ap.parse_args()

    gid = "gid://shopify/OnlineStoreTheme/" + LIVE
    t = gql(ONE, {"id": gid})["theme"]
    print("target: %s  %r  role=%s" % (LIVE, t["name"][:46], t["role"]))
    if t["role"] != "MAIN":
        raise SystemExit("REFUSED: %s reports role=%s, not MAIN. Reporting the "
                         "mismatch instead of writing." % (LIVE, t["role"]))

    man = json.load(io.open(os.path.join(PKG, "manifest.json"), encoding="utf-8"))
    allow = [e["filename"] for e in man["files"]]
    assert len(allow) == 28, "expected 28 files, manifest lists %d" % len(allow)
    assert len(set(allow)) == 28, "the manifest repeats a filename"

    # ---- local copies, and the per-file Liquid limit ----------------------
    local = {}
    for f in allow:
        p = os.path.join(EXTRACT, f.replace("/", os.sep))
        local[f] = io.open(p, encoding="utf-8", newline="").read()
    sec = local["sections/clx-square-pdp-v10.liquid"]
    body = sec[:sec.rfind("{% schema %}")] if "{% schema %}" in sec else sec
    n = len(body.encode("utf-8"))
    print("\nsection Liquid body: %d B of %d  (%d spare)"
          % (n, LIQUID_LIMIT, LIQUID_LIMIT - n))
    if n >= LIQUID_LIMIT:
        raise SystemExit("REFUSED: the section is over Shopify's per-file Liquid limit")

    # ---- what is already there --------------------------------------------
    have = {}
    for i in range(0, len(allow), 20):
        chunk = allow[i:i + 20]
        for node in gql(READ, {"id": gid, "n": chunk})["theme"]["files"]["nodes"]:
            have[node["filename"]] = node

    os.makedirs(BACKUP, exist_ok=True)
    existing = [f for f in allow if f in have]
    print("\nalready on the live theme : %d of 28  -> %s"
          % (len(existing), existing or "none"))
    print("new files                 : %d" % (28 - len(existing)))

    for f in existing:
        dest = os.path.join(BACKUP, f.replace("/", "__"))
        io.open(dest, "w", encoding="utf-8", newline="").write(
            have[f]["body"]["content"])
        print("  backed up %-24s -> %s" % (f, os.path.basename(dest)))

    state = {
        "takenUtc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "liveTheme": LIVE,
        "filesAlreadyPresent": {f: have[f]["checksumMd5"] for f in existing},
        "filesNew": [f for f in allow if f not in have],
        "sharedFile": {
            "path": SHARED,
            "liveMd5Before": have.get(SHARED, {}).get("checksumMd5"),
            "installedMd5": hashlib.md5(local[SHARED].encode()).hexdigest(),
            "note": "live + the guarded V10 branch (12 added lines); "
                    "trailing bytes left as live had them",
        },
    }
    io.open(os.path.join(BACKUP, "pre-deploy-state.json"), "w",
            encoding="utf-8", newline="\n").write(json.dumps(state, indent=2) + "\n")

    # the shared file must be live + the branch, never a stale base
    if SHARED in have:
        live_txt = have[SHARED]["body"]["content"]
        import difflib
        d = [l for l in difflib.unified_diff(live_txt.split("\n"),
                                             local[SHARED].split("\n"),
                                             lineterm="", n=0)
             if l and l[0] in "+-" and not l.startswith(("---", "+++"))]
        adds = len([l for l in d if l.startswith("+")])
        dels = len([l for l in d if l.startswith("-")])
        print("\n%s vs live: +%d -%d lines" % (SHARED, adds, dels))
        if dels > 1 or adds > 20:
            raise SystemExit("REFUSED: the shared asset diff is larger than the V10 branch")
        if "THE BAG DOES NOT PRICE ANYTHING" not in local[SHARED]:
            raise SystemExit("REFUSED: the shared asset would drop the bag-pricing fix")

    if not a.write:
        print("\nDRY RUN. nothing written. re-run with --write")
        return 0

    # ---- upload, in dependency order --------------------------------------
    print("\nuploading %d files" % len(allow))
    for f in sorted(allow, key=order_key):
        r = gql(UPSERT, {"id": gid,
                         "files": [{"filename": f,
                                    "body": {"type": "TEXT", "value": local[f]}}]})
        r = r["themeFilesUpsert"]
        if r["userErrors"]:
            raise SystemExit("themeFilesUpsert %s: %s" % (f, r["userErrors"]))
        print("  wrote %-54s md5=%s"
              % (f, hashlib.md5(local[f].encode()).hexdigest()[:12]))

    # ---- read back and hash ------------------------------------------------
    print("\nreading back...")
    time.sleep(6)   # an immediate read can return the pre-write copy
    back = {}
    for i in range(0, len(allow), 20):
        chunk = allow[i:i + 20]
        for node in gql(READ, {"id": gid, "n": chunk})["theme"]["files"]["nodes"]:
            back[node["filename"]] = node
    bad = []
    for f in allow:
        want = hashlib.md5(local[f].encode()).hexdigest()
        got = back.get(f, {}).get("checksumMd5")
        if got != want:
            bad.append((f, want, got))
        print("  %s %-54s %s" % ("OK " if got == want else "MISMATCH", f, got))
    print("\n%s" % ("all 28 verified on the live theme" if not bad
                    else "MISMATCHES: %s" % bad))
    return 0 if not bad else 1


if __name__ == "__main__":
    sys.exit(main())
