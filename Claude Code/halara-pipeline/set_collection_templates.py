#!/usr/bin/env python3
"""set_collection_templates.py -- force every collection onto a template suffix.

Default suffix = canvas-sidebar (templates/collection.canvas-sidebar.json must exist).
Idempotent: skips collections already on the target. Re-run after any import that
creates new collections so they inherit the same template.

  python set_collection_templates.py                 # all -> canvas-sidebar
  python set_collection_templates.py --suffix full-width
  python set_collection_templates.py --dry-run
"""
import sys
import halara_common as hc
import upload_shopify_draft as U

LOG = hc.setup_logger("set_collection_templates")

Q = "{collections(first:250){edges{node{id title handle templateSuffix}}}}"
M = ("mutation($input:CollectionInput!){collectionUpdate(input:$input){"
     "collection{id templateSuffix} userErrors{field message}}}")


def main(argv):
    suffix = argv[argv.index("--suffix") + 1] if "--suffix" in argv else "canvas-sidebar"
    dry = "--dry-run" in argv
    shop, token = hc.require_env("SHOPIFY_SHOP", "SHOPIFY_ADMIN_TOKEN")
    sp = U.Shopify(shop, token, U.API_VERSION)

    # safety: confirm the template exists in the live theme
    import json, urllib.request, urllib.parse
    base = "https://%s/admin/api/%s" % (shop, U.API_VERSION)
    req = urllib.request.Request(base + "/themes.json", headers={"X-Shopify-Access-Token": token})
    themes = json.loads(urllib.request.urlopen(req, timeout=60).read())["themes"]
    main_theme = next((t for t in themes if t["role"] == "main"), themes[0])
    akeys = json.loads(urllib.request.urlopen(urllib.request.Request(
        base + "/themes/%s/assets.json" % main_theme["id"],
        headers={"X-Shopify-Access-Token": token}), timeout=60).read())["assets"]
    tpl = "templates/collection.%s.json" % suffix
    if not any(a["key"] == tpl for a in akeys):
        print("ABORT: %s not found in theme '%s'. Create it first." % (tpl, main_theme["name"]))
        return 2

    cols = [e["node"] for e in sp.call(Q)["collections"]["edges"]]
    todo = [c for c in cols if (c["templateSuffix"] or "") != suffix]
    print("collections: %d total | already '%s': %d | to set: %d"
          % (len(cols), suffix, len(cols) - len(todo), len(todo)))
    if dry:
        for c in todo[:50]:
            print("   would set %-30s (%s -> %s)" % (c["handle"][:30], c["templateSuffix"], suffix))
        return 0
    changed = 0
    for c in todo:
        out = sp.call(M, {"input": {"id": c["id"], "templateSuffix": suffix}})
        ue = out["collectionUpdate"]["userErrors"]
        if ue:
            LOG.error("%s: %s", c["handle"], ue)
        else:
            changed += 1
        if changed % 25 == 0 and changed:
            LOG.info("updated %d", changed)
    print("DONE: set %d collections to '%s' (template %s)." % (changed, suffix, tpl))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
