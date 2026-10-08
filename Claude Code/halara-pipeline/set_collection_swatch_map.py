"""Create a COLLECTION-scoped custom.pdp_swatch_hex_map metafield definition and
set the resolved global color->hex map on every collection.

This lets the Halara Style Collection section render real filter-swatch hexes
(active_collection.metafields.custom.pdp_swatch_hex_map) instead of greying out
colours that aren't in the theme's small hardcoded Liquid `case` list.

The map value is the same global dictionary for every collection (it's keyed by
colour label, not by product), so we write it to all collections uniformly.

Usage:
    PYTHONUTF8=1 python set_collection_swatch_map.py --dry-run
    PYTHONUTF8=1 python set_collection_swatch_map.py
"""
import json
import sys

import halara_common as hc
import upload_shopify_draft as U

MAP_PATH = hc.OUTPUT / "pdp" / "pdp_swatch_hex_map.json"

DEF_CREATE = """mutation($def:MetafieldDefinitionInput!){
  metafieldDefinitionCreate(definition:$def){
    createdDefinition{id name} userErrors{field message code}
  }
}"""

COLLECTIONS_Q = """{collections(first:250){edges{node{id handle title}}}}"""


def load_map():
    raw = hc.read_json(MAP_PATH, {})
    return {k: v for k, v in raw.items() if not k.startswith("_")}


def ensure_definition(sp):
    res = sp.call(DEF_CREATE, {"def": {
        "name": "Swatch Hex Map",
        "namespace": "custom",
        "key": "pdp_swatch_hex_map",
        "type": "json",
        "ownerType": "COLLECTION",
    }})
    errs = res["metafieldDefinitionCreate"]["userErrors"]
    if errs:
        # TAKEN == already exists, which is fine (idempotent).
        if all(e.get("code") == "TAKEN" for e in errs):
            print("definition already exists (COLLECTION custom.pdp_swatch_hex_map)")
            return
        raise SystemExit("definition create failed: %s" % errs)
    print("created definition: COLLECTION custom.pdp_swatch_hex_map (json)")


def main(argv):
    dry = "--dry-run" in argv
    swatch_map = load_map()
    value = json.dumps(swatch_map, ensure_ascii=False, separators=(",", ":"))
    print("loaded %d swatch colours (%d bytes JSON)" % (len(swatch_map), len(value)))

    shop, token = hc.require_env("SHOPIFY_SHOP", "SHOPIFY_ADMIN_TOKEN")
    sp = U.Shopify(shop, token, U.API_VERSION)
    print("shop %s (api %s)" % (shop, U.API_VERSION))

    collections = [e["node"] for e in sp.call(COLLECTIONS_Q)["collections"]["edges"]]
    print("collections found: %d" % len(collections))

    if dry:
        for c in collections:
            print("  would set:", c["handle"])
        print("\n[dry-run] no changes made. Re-run without --dry-run to apply.")
        return

    ensure_definition(sp)

    ok, failed = 0, []
    for c in collections:
        res = sp.call(U.Q_METASET, {"mf": [{
            "ownerId": c["id"],
            "namespace": "custom",
            "key": "pdp_swatch_hex_map",
            "type": "json",
            "value": value,
        }]})
        errs = res["metafieldsSet"]["userErrors"]
        if errs:
            failed.append((c["handle"], errs))
            print("  FAIL", c["handle"], errs)
        else:
            ok += 1
            print("  set ", c["handle"])

    print("\ndone: %d set, %d failed" % (ok, len(failed)))
    if failed:
        sys.exit(1)


if __name__ == "__main__":
    main(sys.argv[1:])
