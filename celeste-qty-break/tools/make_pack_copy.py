"""Create the UNLISTED COPY product a pack page runs on, from its page config.

The pack page never re-templates the live PDP - the owner's rule since 2026-10-06 ("that copy should
be the only page that implements this ... all other pages should have their original versions").
So each page gets its own copy of the donor product, carrying the page's template suffix, and the
donor keeps its original template, price presentation and offer.

What it does, from `config/pages/<id>.json`:

  1. resolves the donor by `source.donor_pdp` and refuses if the target handle already exists
  2. productDuplicate(includeImages: true) -> DRAFT, so a half-made product is never reachable
  3. productUpdate: handle, templateSuffix (from deploy.dst_template), status
  4. copies every `custom.*` metafield from the donor (productDuplicate does NOT copy metafields,
     and the widget reads ~20 of them - a copy without them renders an empty page)
  5. joins the same manual collections as the donor. `buy-2-get-1-free` is load-bearing: the widget
     renders NOTHING for a product outside it, which looks exactly like a failed deploy
  6. publishes to Online Store

Dry run by default; prints every mutation it would send.

    python tools/make_pack_copy.py --page plus-pack
    python tools/make_pack_copy.py --page plus-pack --write
"""
import sys, os, json

sys.path.insert(0, os.path.join(os.path.expanduser("~"), "OneDrive", "Desktop", "celeste-pdp-rebuild", "tools"))
from shopify_api import gql  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
# the widget and its modules read these; a copy missing any of them renders wrong rather than failing
LOAD_BEARING = [
    "offer_family", "pdp_size_chart_data", "pdp_us_size_map", "pdp_axis_label", "pdp_axis_order",
    "pdp_available_colors", "pdp_enable_size_chart", "pdp_swatch_hex_map", "pdp_model_note",
]

Q_PRODUCT = """query($h:String!){ productByHandle(handle:$h){ id handle title status templateSuffix
  descriptionHtml vendor productType tags
  options{ name position values }
  collections(first:40){ nodes{ id handle title ruleSet{ appliedDisjunctively } } }
  metafields(first:200, namespace:"custom"){ nodes{ key namespace type value } } } }"""


def product(handle):
    return gql(Q_PRODUCT, {"h": handle})["productByHandle"]


def status_enum_has(value):
    q = """query{ __type(name:"ProductStatus"){ enumValues{ name } } }"""
    vals = [v["name"] for v in gql(q)["__type"]["enumValues"]]
    return value in vals, vals


def main():
    if "--page" not in sys.argv:
        raise SystemExit(__doc__)
    page_id = sys.argv[sys.argv.index("--page") + 1]
    write = "--write" in sys.argv
    cfg = json.load(open(os.path.join(ROOT, "config", "pages", page_id + ".json"), encoding="utf-8"))
    dep = cfg["deploy"]
    donor_handle = cfg["source"]["donor_pdp"]
    target_handle = dep["handle"]
    suffix = os.path.basename(dep["dst_template"]).replace("product.", "").replace(".json", "")

    existing = product(target_handle)
    if existing:
        print("target handle already exists: %s (%s, status %s, template %r)"
              % (target_handle, existing["id"], existing["status"], existing["templateSuffix"]))
        print("nothing to do - delete it by hand first if you meant to rebuild.")
        return
    donor = product(donor_handle)
    if not donor:
        raise SystemExit("donor not found: " + donor_handle)

    want_status = cfg.get("product", {}).get("copy_status", "UNLISTED")
    ok, vals = status_enum_has(want_status)
    if not ok:
        raise SystemExit("ProductStatus has no %r (allowed: %s)" % (want_status, ", ".join(vals)))

    mfs = donor["metafields"]["nodes"]
    missing = [k for k in LOAD_BEARING if k not in {m["key"] for m in mfs}]
    manual_cols = [c for c in donor["collections"]["nodes"] if not c.get("ruleSet")]

    title = cfg.get("product", {}).get("copy_title") or (donor["title"] + " Packs")
    print("page            %s" % page_id)
    print("donor           %s  %s  (%s)" % (donor["handle"], donor["id"], donor["title"]))
    print("new product     handle=%s  title=%r  status=%s  templateSuffix=%s" % (target_handle, title, want_status, suffix))
    print("options         %s" % ", ".join("%s[%d]" % (o["name"], len(o["values"])) for o in donor["options"]))
    print("metafields      %d custom to copy" % len(mfs))
    if missing:
        print("  WARNING: donor has no %s - the widget reads these" % ", ".join(missing))
    print("collections     %d manual to join: %s" % (len(manual_cols), ", ".join(c["handle"] for c in manual_cols)))
    if not any(c["handle"] == "buy-2-get-1-free" for c in manual_cols):
        print("  WARNING: donor is not in buy-2-get-1-free - the widget renders NOTHING outside it")
    if not write:
        print("\nDRY RUN - re-run with --write")
        return

    dup = gql("""mutation($id:ID!,$t:String!,$s:ProductStatus){ productDuplicate(productId:$id, newTitle:$t,
             newStatus:$s, includeImages:true){ newProduct{ id handle status } userErrors{ field message } } }""",
             {"id": donor["id"], "t": title, "s": "DRAFT"})["productDuplicate"]
    if dup["userErrors"]:
        raise SystemExit("DUPLICATE FAILED: " + json.dumps(dup["userErrors"]))
    new = dup["newProduct"]
    print("  duplicated -> %s (%s)" % (new["id"], new["handle"]))

    upd = gql("""mutation($p:ProductUpdateInput!){ productUpdate(product:$p){
             product{ id handle status templateSuffix } userErrors{ field message } } }""",
             {"p": {"id": new["id"], "handle": target_handle, "templateSuffix": suffix, "status": want_status}})["productUpdate"]
    if upd["userErrors"]:
        raise SystemExit("UPDATE FAILED: " + json.dumps(upd["userErrors"]))
    print("  set handle/template/status -> %s" % json.dumps(upd["product"]))

    payload = [{"ownerId": new["id"], "namespace": m["namespace"], "key": m["key"], "type": m["type"], "value": m["value"]}
               for m in mfs]
    for i in range(0, len(payload), 25):
        r = gql("""mutation($m:[MetafieldsSetInput!]!){ metafieldsSet(metafields:$m){
                 metafields{ key } userErrors{ field message } } }""", {"m": payload[i:i + 25]})["metafieldsSet"]
        if r["userErrors"]:
            raise SystemExit("METAFIELDS FAILED: " + json.dumps(r["userErrors"]))
        print("  metafields %d-%d copied" % (i + 1, i + len(payload[i:i + 25])))

    for c in manual_cols:
        r = gql("""mutation($id:ID!,$p:[ID!]!){ collectionAddProducts(id:$id, productIds:$p){
                 userErrors{ field message } } }""", {"id": c["id"], "p": [new["id"]]})["collectionAddProducts"]
        if r["userErrors"]:
            print("  WARNING: could not join %s: %s" % (c["handle"], json.dumps(r["userErrors"])))
        else:
            print("  joined %s" % c["handle"])

    pubs = gql("""query{ publications(first:20){ nodes{ id name } } }""")["publications"]["nodes"]
    onl = next((p for p in pubs if p["name"] == "Online Store"), None)
    if onl:
        r = gql("""mutation($id:ID!,$p:[PublicationInput!]!){ publishablePublish(id:$id, input:$p){
                 userErrors{ field message } } }""", {"id": new["id"], "p": [{"publicationId": onl["id"]}]})["publishablePublish"]
        print("  published to Online Store" if not r["userErrors"] else "  WARNING: publish: " + json.dumps(r["userErrors"]))

    back = product(target_handle)
    print("\nread-back: %s  status=%s  template=%r  metafields=%d  collections=%d"
          % (back["handle"], back["status"], back["templateSuffix"],
             len(back["metafields"]["nodes"]), len(back["collections"]["nodes"])))
    print("preview: https://celestelamour.com/products/%s?preview_theme_id=<dev theme>" % target_handle)


if __name__ == "__main__":
    main()
