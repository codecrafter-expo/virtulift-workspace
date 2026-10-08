#!/usr/bin/env python3
"""assign_references.py  -- POST-IMPORT step.

Wires the reference-type PDP metafields that can't live in the Matrixify xlsx
(they need in-store GIDs that only exist after products + collections are created):

  custom.pdp_promo_collection   [collection_reference]   -> the product's OFFER collection
  custom.offer_collection       [collection_reference]   -> same offer collection
  custom.more_to_love_collection   [collection_reference]   -> the product's CATEGORY collection
  custom.similar_styles_collection [collection_reference]   -> the category collection
  custom.more_to_love_products     [list.product_reference] -> sibling products in the category
  custom.similar_styles_products   [list.product_reference] -> sibling products in the category
  custom.shop_this_look_products   [list.product_reference] -> a few sibling products

Assignment rules
  * Offer collection  = collection whose handle == the product's template suffix
                        (buy-2-get-1-free, buy-2-for-59, ...); fallback DEFAULT_OFFER.
    -> so the promo text block links to that offer collection page.
  * Category collection = COLLECTION_MAP[category] (Leggings/Shorts/Joggers/Denim/
    Dresses & Skirts/Tops); each offering tab's cards come from this collection.
  * Siblings = other products that belong to the same category collection (minus self).

Idempotent (metafieldsSet overwrites). Run after the import:
  python assign_references.py            # all celeste-* products
  python assign_references.py --dry-run  # plan only, no writes
  python assign_references.py --siblings 8 --shoplook 4
"""
import sys
import csv
import json

import halara_common as hc
import upload_shopify_draft as U
from build_import import COLLECTION_MAP, PROMO_MAP, subcollections_for

LOG = hc.setup_logger("assign_references")

DEFAULT_OFFER_HANDLE = "buy-2-get-1-free"
HANDLE_PREFIX = "celeste-"

Q_COLLECTIONS = """query{collections(first:250){edges{node{id title handle}}}}"""
Q_COLL_PRODUCTS = """query($id:ID!,$cur:String){collection(id:$id){products(first:200,after:$cur){
  pageInfo{hasNextPage endCursor} edges{node{id status}}}}}"""
Q_PRODUCTS = """query($cur:String){products(first:100,after:$cur,query:"handle:celeste-*"){
  pageInfo{hasNextPage endCursor}
  edges{node{id handle status templateSuffix}}}}"""


def paginate(sp, query, root, variables=None):
    cur = None
    while True:
        v = dict(variables or {}); v["cur"] = cur
        data = sp.call(query, v)
        node = data
        for k in root.split("."):
            node = node[k]
        for e in node["edges"]:
            yield e["node"]
        pi = node.get("pageInfo")
        if not pi or not pi.get("hasNextPage"):
            break
        cur = pi["endCursor"]


def main(argv):
    dry = "--dry-run" in argv
    n_sib = int(argv[argv.index("--siblings") + 1]) if "--siblings" in argv else 8
    n_look = int(argv[argv.index("--shoplook") + 1]) if "--shoplook" in argv else 4
    shop, token = hc.require_env("SHOPIFY_SHOP", "SHOPIFY_ADMIN_TOKEN")
    sp = U.Shopify(shop, token, U.API_VERSION)

    # slug -> category, via the build index + product records
    idx_slug = {}
    idxp = hc.OUTPUT / "halara_index.csv"
    if idxp.exists():
        for r in csv.DictReader(open(idxp, encoding="utf-8")):
            idx_slug[r["new_handle"]] = r["slug"]
    prods_json = hc.read_json(hc.HALARA_PRODUCTS, {}) or {}

    # ---- resolve collections (title->gid, handle->gid) ----
    by_title, by_handle, coll_gids = {}, {}, {}
    for c in paginate(sp, Q_COLLECTIONS, "collections"):
        by_title[c["title"].strip().lower()] = c["id"]
        by_handle[c["handle"]] = c["id"]
    # category collection gid per category tag
    cat_gid = {}
    for cat, title in COLLECTION_MAP.items():
        gid = by_title.get(title.strip().lower())
        cat_gid[cat] = gid
        if not gid:
            LOG.warning("category collection '%s' (%s) not found -- import it first", title, cat)
    # sibling pool = products in each category collection
    cat_pool = {}
    for cat, gid in cat_gid.items():
        pool = []
        if gid:
            pool = [n["id"] for n in paginate(sp, Q_COLL_PRODUCTS, "collection.products", {"id": gid})]
        cat_pool[cat] = pool
    LOG.info("collections: %d | category pools: %s", len(by_handle),
             {c: len(p) for c, p in cat_pool.items()})

    # ---- products to wire ----
    products = list(paginate(sp, Q_PRODUCTS, "products"))
    REFS = {
        "more_to_love_collection": "collection_reference",
        "similar_styles_collection": "collection_reference",
        "offer_collection": "collection_reference",
        "pdp_promo_collection": "collection_reference",
        "more_to_love_products": "list.product_reference",
        "similar_styles_products": "list.product_reference",
        "shop_this_look_products": "list.product_reference",
    }
    done = skipped = 0
    miss_cat = no_promo = 0
    membership = {}          # collection_gid -> [product_gid,...] for collectionAddProducts
    for p in products:
        gid, handle = p["id"], p["handle"]
        slug = idx_slug.get(handle)
        rec = prods_json.get(slug, {}) if slug else {}
        cat = rec.get("collection")
        if cat not in cat_gid:
            skipped += 1
            continue
        catg = cat_gid.get(cat)
        # offer/promo collection = the product's OWN scraped promo -> PROMO_MAP -> title -> gid
        promo_title = (PROMO_MAP.get((rec.get("promo_text") or "").strip())
                       or "Buy 2, Get 1 FREE")   # default to hero offer
        offer = by_title.get(promo_title.strip().lower())
        if not catg:
            miss_cat += 1
        if not offer:
            no_promo += 1
        # accumulate collection membership: category + promo + leggings sub-collections
        member_gids = [catg, offer]
        for sct_title in subcollections_for(rec):
            member_gids.append(by_title.get(sct_title.strip().lower()))
        for g in member_gids:
            if g:
                membership.setdefault(g, []).append(gid)
        siblings = [g for g in cat_pool.get(cat, []) if g != gid]
        sib = siblings[:n_sib]
        look = siblings[:n_look]

        mf = []
        def add(key, typ, val):
            if val:
                mf.append({"ownerId": gid, "namespace": "custom", "key": key,
                           "type": typ, "value": val})
        add("more_to_love_collection", "collection_reference", catg)
        add("similar_styles_collection", "collection_reference", catg)
        add("offer_collection", "collection_reference", offer)
        add("pdp_promo_collection", "collection_reference", offer)
        add("more_to_love_products", "list.product_reference", json.dumps(sib) if sib else "")
        add("similar_styles_products", "list.product_reference", json.dumps(sib) if sib else "")
        add("shop_this_look_products", "list.product_reference", json.dumps(look) if look else "")

        if dry:
            print("  %-50s cat=%-16s sib=%d offer=%s" % (handle[:50], cat, len(sib), bool(offer)))
            done += 1
            continue
        out = sp.call(U.Q_METASET, {"mf": mf})
        ue = out["metafieldsSet"]["userErrors"]
        if ue:
            LOG.error("%s: %s", handle, ue[:2])
        done += 1
        if done % 20 == 0:
            LOG.info("wired %d products", done)

    # ---- collection membership: add each product to its category + promo collection ----
    ADD = ("mutation($id:ID!,$pids:[ID!]!){collectionAddProducts(id:$id,productIds:$pids)"
           "{userErrors{field message}}}")
    added = 0
    if not dry:
        for cgid, pids in membership.items():
            for i in range(0, len(pids), 200):
                sp.call(ADD, {"id": cgid, "pids": pids[i:i + 200]})
            added += len(pids)

    print("\n===== ASSIGN REFERENCES %s =====" % ("(DRY RUN)" if dry else ""))
    print("products wired   : %d" % done)
    print("skipped (no cat) : %d" % skipped)
    print("products w/o promo (no offer link): %d" % no_promo)
    print("collection memberships added: %d across %d collections" % (added, len(membership)))
    print("missing category collection gid: %d" % miss_cat)
    print("siblings/product : %d  | shop-this-look: %d" % (n_sib, n_look))
    if miss_cat:
        print("NOTE: run the Matrixify import first so category collections exist.")

    # ---- finalize: re-assert theme templates -------------------------------
    # collections -> canvas-sidebar ; celeste-* products -> buy-2-get-1-free
    # (idempotent; catches any collections/products newly created by the import)
    if not dry:
        try:
            import set_collection_templates as _sct
            import set_product_templates as _spt
            print("\n-- re-asserting templates --")
            _sct.main([])           # all collections -> canvas-sidebar
            _spt.main([])           # celeste-* products -> buy-2-get-1-free
        except Exception as e:      # never fail the reference wiring on this
            LOG.warning("template re-assert skipped: %s", e)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
