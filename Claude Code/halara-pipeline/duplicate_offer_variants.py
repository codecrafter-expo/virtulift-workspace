#!/usr/bin/env python3
"""Duplicate the L'Amour UltraSculpt leggings once per Halara offer.

Each duplicate mirrors Halara EXACTLY: same selling price, and a compare-at
price ONLY if Halara actually shows a strikethrough for that offer (null
otherwise -- never invented).

Reads runs/main/cache/offer_spec.json  (written from the live-verify workflow):
  [{ "offer": "...", "price": 39.95, "compare_at": 44.95 | null,
     "title_suffix": "...", "promo_text": "..." }, ...]

  python duplicate_offer_variants.py --dry-run
  python duplicate_offer_variants.py            # create as DRAFT
Resumable: state in runs/main/cache/offer_dupe_state.json
"""
import json, sys, time
import halara_common as hc
import upload_shopify_draft as U

SRC = "gid://shopify/Product/7925808660531"
SPEC = hc.OUTPUT.parent / "cache" / "offer_spec.json"
STATE = hc.OUTPUT.parent / "cache" / "offer_dupe_state.json"
ALLOWED_PROMO = {"Buy 1, get 1 free", "Buy 2 Get 1 Free", "Buy 3 Get 4th Free",
                 "Buy 2 for $59, 4 for $118", "Buy 2 For $69 ,4 For $138",
                 "Buy 3 For $59, 4 For $78", "Mix & Match: 3 For $99",
                 "Buy 2, 10% Off | Buy 3, 20% Off"}
LOG = hc.setup_logger("offer_dupe")

# metafields worth carrying onto each duplicate (productDuplicate does NOT copy metafields)
SKIP_NS = {"judgeme", "air_reviews_product", "reviews", "mm-google-shopping",
           "mc-facebook", "foxkit-discount", "isEmpty", "isOptimize", "allProduct"}

M_DUP = ("mutation($id:ID!,$t:String!,$s:ProductStatus,$img:Boolean){"
         "productDuplicate(productId:$id,newTitle:$t,newStatus:$s,includeImages:$img){"
         "newProduct{id handle} userErrors{field message}}}")
M_VAR = ("mutation($pid:ID!,$v:[ProductVariantsBulkInput!]!){"
         "productVariantsBulkUpdate(productId:$pid,variants:$v){"
         "userErrors{field message} productVariants{id}}}")


def load(p, d):
    return hc.read_json(p, d) or d


def src_metafields(sp):
    out, cur = [], None
    while True:
        d = sp.call('query($id:ID!,$c:String){product(id:$id){metafields(first:100,after:$c){'
                    'pageInfo{hasNextPage endCursor} edges{node{namespace key type value}}}}}',
                    {"id": SRC, "c": cur})["product"]["metafields"]
        out += [e["node"] for e in d["edges"]]
        if not d["pageInfo"]["hasNextPage"]:
            break
        cur = d["pageInfo"]["endCursor"]
    return [m for m in out if m["namespace"] not in SKIP_NS]


def variants_of(sp, gid):
    out, cur = [], None
    while True:
        d = sp.call('query($id:ID!,$c:String){product(id:$id){variants(first:100,after:$c){'
                    'pageInfo{hasNextPage endCursor} edges{node{id}}}}}',
                    {"id": gid, "c": cur})["product"]["variants"]
        out += [e["node"]["id"] for e in d["edges"]]
        if not d["pageInfo"]["hasNextPage"]:
            break
        cur = d["pageInfo"]["endCursor"]
    return out


def main(argv):
    global SPEC, STATE
    if "--spec" in argv:
        SPEC = hc.OUTPUT.parent / "cache" / argv[argv.index("--spec") + 1]
    if "--state" in argv:
        STATE = hc.OUTPUT.parent / "cache" / argv[argv.index("--state") + 1]
    dry = "--dry-run" in argv
    spec = json.load(open(SPEC, encoding="utf-8"))
    print("offers to build: %d" % len(spec))
    for s in spec:
        ca = ("$%.2f" % s["compare_at"]) if s.get("compare_at") else "NONE (no strikethrough)"
        print("  %-42s price=$%-7.2f compare_at=%s" % (s["offer"][:42], s["price"], ca))
    if dry:
        print("\n(DRY RUN -- nothing created)")
        return 0

    shop, token = hc.require_env("SHOPIFY_SHOP", "SHOPIFY_ADMIN_TOKEN")
    sp = U.Shopify(shop, token, U.API_VERSION)
    st = load(STATE, {})
    base_mfs = src_metafields(sp)
    LOG.info("carrying %d metafields per duplicate", len(base_mfs))

    for s in spec:
        key = s["offer"]
        if st.get(key, {}).get("done"):
            LOG.info("skip (done): %s", key)
            continue
        rec = st.setdefault(key, {})

        # 1. duplicate (images included, DRAFT)
        if not rec.get("gid"):
            title = "L'Amour UltraSculpt\u2122 High Waisted Scrunch Butt Lifting Tummy Control Pocket Shaping Training Leggings" + s["title_suffix"]
            out = sp.call(M_DUP, {"id": SRC, "t": title, "s": "DRAFT", "img": True})["productDuplicate"]
            if out["userErrors"]:
                LOG.error("%s: %s", key, out["userErrors"][:2]); continue
            rec["gid"] = out["newProduct"]["id"]
            # force a clean ASCII handle (auto-handle keeps the TM char)
            hu = sp.call('mutation($input:ProductInput!){productUpdate(input:$input){'
                         'product{handle} userErrors{field message}}}',
                         {"input": {"id": rec["gid"], "handle": s["handle"]}})["productUpdate"]
            rec["handle"] = (hu["product"] or {}).get("handle") or out["newProduct"]["handle"]
            hc.write_json(STATE, st)
            LOG.info("duplicated %s -> %s", key, rec["handle"])
            time.sleep(4)   # let variant/image copy settle

        gid = rec["gid"]

        # 2. price + compare-at on every variant (compare_at None => explicitly cleared)
        if not rec.get("priced"):
            vs = variants_of(sp, gid)
            payload = {"price": "%.2f" % s["price"],
                       "compareAtPrice": ("%.2f" % s["compare_at"]) if s.get("compare_at") else None}
            for i in range(0, len(vs), 100):
                chunk = [dict(id=v, **payload) for v in vs[i:i + 100]]
                o = sp.call(M_VAR, {"pid": gid, "v": chunk})["productVariantsBulkUpdate"]
                if o["userErrors"]:
                    LOG.error("price %s: %s", key, o["userErrors"][:1])
            rec["priced"] = len(vs)
            hc.write_json(STATE, st)
            LOG.info("priced %d variants for %s", len(vs), key)

        # 3. metafields: copy base, then apply promo overrides SEPARATELY.
        #    metafieldsSet is atomic -- a constrained field (custom.promo_text has a
        #    choice list) rejecting one value silently drops the whole batch, which is
        #    how the first run left 8 products showing the source product's promo text.
        if not rec.get("mfs"):
            over = {"pdp_promo_text", "promo_text", "collection_promo_text"}
            mf = [{"ownerId": gid, "namespace": m["namespace"], "key": m["key"],
                   "type": m["type"], "value": m["value"]} for m in base_mfs
                  if not (m["namespace"] == "custom" and m["key"] in over)]
            ok = 0
            for i in range(0, len(mf), 25):
                o = sp.call(U.Q_METASET, {"mf": mf[i:i + 25]})["metafieldsSet"]
                if o["userErrors"]:
                    LOG.error("mf %s: %s", key, o["userErrors"][:1])
                else:
                    ok += len(mf[i:i + 25])

            txt = s["promo_text"]
            DEL = ('mutation($mf:[MetafieldIdentifierInput!]!){metafieldsDelete(metafields:$mf)'
                   '{deletedMetafields{key} userErrors{message}}}')
            if txt:
                for k2 in ("pdp_promo_text", "collection_promo_text"):
                    o = sp.call(U.Q_METASET, {"mf": [{"ownerId": gid, "namespace": "custom",
                        "key": k2, "type": "single_line_text_field", "value": txt}]})["metafieldsSet"]
                    if o["userErrors"]:
                        LOG.error("%s %s: %s", k2, key, o["userErrors"][:1])
                if txt in ALLOWED_PROMO:
                    sp.call(U.Q_METASET, {"mf": [{"ownerId": gid, "namespace": "custom",
                        "key": "promo_text", "type": "single_line_text_field", "value": txt}]})
                else:
                    sp.call(DEL, {"mf": [{"ownerId": gid, "namespace": "custom", "key": "promo_text"}]})
            else:
                sp.call(DEL, {"mf": [{"ownerId": gid, "namespace": "custom", "key": k2}
                                      for k2 in ("pdp_promo_text", "promo_text", "collection_promo_text")]})
            rec["mfs"] = ok
            hc.write_json(STATE, st)
            LOG.info("set %d metafields + promo overrides for %s", ok, key)

        # 4. hidden test page: remove any collections carried over by the duplicate
        if not rec.get("unlisted"):
            cols = sp.call('query($id:ID!){product(id:$id){collections(first:100){'
                           'edges{node{id title}}}}}', {"id": gid})["product"]["collections"]["edges"]
            RM = ('mutation($id:ID!,$pids:[ID!]!){collectionRemoveProducts(id:$id,productIds:$pids)'
                  '{userErrors{field message}}}')
            for e in cols:
                sp.call(RM, {"id": e["node"]["id"], "pids": [gid]})
            rec["unlisted"] = len(cols)
            hc.write_json(STATE, st)
            LOG.info("removed from %d collections (hidden test page)", len(cols))

        rec["done"] = True
        hc.write_json(STATE, st)

    print("\n===== OFFER DUPLICATES =====")
    for k, v in st.items():
        print("  %-42s %s  (%s)" % (k[:42], v.get("handle", "-"), "DRAFT"))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
