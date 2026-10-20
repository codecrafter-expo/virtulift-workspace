# -*- coding: utf-8 -*-
"""Put the square photography on the duplicate, and cut it down to the six colours the
live everyday-legging page sells.

    python tools/apply_square_gallery.py            # dry run, writes the snapshot only
    python tools/apply_square_gallery.py --write

Why the data and not the template: the gallery squares up with CSS today, which crops a
fifth off a 0.862 portrait frame. Real 1254x1254 photography exists for six colours in
snippets/sb-responsive-gallery.liquid - the set the live page already serves - so the copy
gets those as its actual product media and nothing downstream has to be special-cased.

Colour switching keys on media ALT text (updateProductMedia in the section: it matches
`data-media-alt` against the selected colour), so each image is uploaded with its colour
in the alt. No variant/media association is needed for the gallery; the hero of each
colour is still attached to that colour's variants so cart thumbnails are right.

REFUSES to touch the source product. The target is the unlisted copy and nothing else.
A snapshot of every variant and media id is written to snapshots/ before any delete.
"""
import argparse, io, json, os, sys, time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, r"C:\Users\keita\OneDrive\Desktop\celeste-pdp-rebuild\tools")
from shopify_api import gql  # noqa: E402
from square_sets import parse, ALLOWED  # noqa: E402

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SNAPS = os.path.join(HERE, "snapshots")
TARGET = 8021324103731                 # the unlisted duplicate
NEVER = {8020789329971, 7988997128243, 7999863226419, 8009188376627}

STATE = """query($id:ID!,$vc:String,$mc:String){ product(id:$id){
  id title handle status templateSuffix
  variants(first:250, after:$vc){ pageInfo{ hasNextPage endCursor }
    nodes{ id title selectedOptions{ name value } } }
  media(first:250, after:$mc){ pageInfo{ hasNextPage endCursor }
    nodes{ id ... on MediaImage { alt image{ url width height } } } } } }"""
DEL_VARIANTS = """mutation($p:ID!,$ids:[ID!]!){ productVariantsBulkDelete(productId:$p, variantsIds:$ids){
  product{ id } userErrors{ field message } } }"""
DEL_MEDIA = """mutation($p:ID!,$ids:[ID!]!){ productDeleteMedia(productId:$p, mediaIds:$ids){
  deletedMediaIds mediaUserErrors{ field message } } }"""
ADD_MEDIA = """mutation($p:ID!,$m:[CreateMediaInput!]!){ productCreateMedia(productId:$p, media:$m){
  media{ ... on MediaImage { id alt status } } mediaUserErrors{ field message } } }"""
APPEND = """mutation($p:ID!,$v:[ProductVariantAppendMediaInput!]!){
  productVariantAppendMedia(productId:$p, variantMedia:$v){
    productVariants{ id } userErrors{ field message } } }"""
SET_MF = """mutation($mf:[MetafieldsSetInput!]!){ metafieldsSet(metafields:$mf){
  metafields{ key } userErrors{ field message } } }"""


def read_all(gid):
    """Page variants and media separately; the single query caps each at 250."""
    base = gql(STATE, {"id": gid, "vc": None, "mc": None})["product"]
    variants, media = list(base["variants"]["nodes"]), list(base["media"]["nodes"])
    cur = base["variants"]["pageInfo"]
    while cur["hasNextPage"]:
        d = gql(STATE, {"id": gid, "vc": cur["endCursor"], "mc": None})["product"]["variants"]
        variants += d["nodes"]; cur = d["pageInfo"]
    cur = base["media"]["pageInfo"]
    while cur["hasNextPage"]:
        d = gql(STATE, {"id": gid, "vc": None, "mc": cur["endCursor"]})["product"]["media"]
        media += d["nodes"]; cur = d["pageInfo"]
    return base, variants, media


def colour_of(v):
    return next((o["value"] for o in v["selectedOptions"] if o["name"].lower() == "color"), None)


def chunks(xs, n):
    for i in range(0, len(xs), n):
        yield xs[i:i + n]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--write", action="store_true")
    ap.add_argument("--id", type=int, default=TARGET)
    a = ap.parse_args()
    if a.id in NEVER:
        raise SystemExit("REFUSED: %d is a real catalogue product, not the preview copy." % a.id)
    gid = "gid://shopify/Product/%d" % a.id

    prod, variants, media = read_all(gid)
    if prod["status"] == "ACTIVE":
        raise SystemExit("REFUSED: %d is ACTIVE. This rewrites its whole gallery." % a.id)
    print("target %s  %r  status=%s  template=%r"
          % (a.id, prod["title"], prod["status"], prod["templateSuffix"]))
    print("  variants=%d  media=%d" % (len(variants), len(media)))

    keep = [v for v in variants if colour_of(v) in ALLOWED]
    drop = [v for v in variants if colour_of(v) not in ALLOWED]
    dropped_colours = sorted({colour_of(v) for v in drop})
    print("  keep  %3d variants across %s" % (len(keep), ALLOWED))
    print("  drop  %3d variants across %d colours: %s"
          % (len(drop), len(dropped_colours), dropped_colours))

    sets = parse()
    plan = []
    for c in ALLOWED:
        urls, labels = sets[c]
        for i, u in enumerate(urls):
            label = labels[i] if i < len(labels) else "Product photo %d" % (i + 1)
            plan.append({"colour": c, "url": u, "alt": "%s - %s" % (c, label)})
    print("  create %d square images (%s)" % (len(plan), ", ".join(
        "%s:%d" % (c, sum(1 for p in plan if p["colour"] == c)) for c in ALLOWED)))

    os.makedirs(SNAPS, exist_ok=True)
    snap = os.path.join(SNAPS, "product-%d-before-square-gallery.json" % a.id)
    io.open(snap, "w", encoding="utf-8").write(json.dumps(
        {"product": prod, "variants": variants, "media": media, "plan": plan},
        indent=1, ensure_ascii=False))
    print("  snapshot -> %s" % os.path.relpath(snap, HERE))

    if not a.write:
        print("\nDRY RUN. nothing changed. re-run with --write")
        return

    # 1. variants ---------------------------------------------------------
    for part in chunks([v["id"] for v in drop], 100):
        r = gql(DEL_VARIANTS, {"p": gid, "ids": part})["productVariantsBulkDelete"]
        if r["userErrors"]:
            raise SystemExit("variant delete: %s" % r["userErrors"])
        print("  deleted %d variants" % len(part))

    # 2. old media --------------------------------------------------------
    for part in chunks([m["id"] for m in media], 100):
        r = gql(DEL_MEDIA, {"p": gid, "ids": part})["productDeleteMedia"]
        if r["mediaUserErrors"]:
            raise SystemExit("media delete: %s" % r["mediaUserErrors"])
        print("  deleted %d media" % len(r["deletedMediaIds"]))

    # 3. square media, in colour order so Black's hero is the product hero --
    created = []
    for part in chunks(plan, 20):
        r = gql(ADD_MEDIA, {"p": gid, "m": [
            {"originalSource": p["url"], "alt": p["alt"], "mediaContentType": "IMAGE"}
            for p in part]})["productCreateMedia"]
        if r["mediaUserErrors"]:
            raise SystemExit("media create: %s" % r["mediaUserErrors"])
        created += r["media"]
        print("  created %d media (%d total)" % (len(r["media"]), len(created)))
        time.sleep(1)

    by_colour_hero = {}
    for p, m in zip(plan, created):
        by_colour_hero.setdefault(p["colour"], m["id"])

    # 4. each colour's hero onto that colour's variants, for cart thumbnails
    pairs = [{"variantId": v["id"], "mediaIds": [by_colour_hero[colour_of(v)]]}
             for v in keep if colour_of(v) in by_colour_hero]
    for part in chunks(pairs, 50):
        r = gql(APPEND, {"p": gid, "v": part})["productVariantAppendMedia"]
        if r["userErrors"]:
            print("  append warning: %s" % r["userErrors"][:2])
        else:
            print("  attached hero media to %d variants" % len(part))

    # 5. keep the availability metafield honest --------------------------
    r = gql(SET_MF, {"mf": [{"ownerId": gid, "namespace": "custom",
                             "key": "pdp_available_colors", "type": "json",
                             "value": json.dumps(ALLOWED)}]})["metafieldsSet"]
    if r["userErrors"]:
        print("  metafield warning: %s" % r["userErrors"])
    else:
        print("  custom.pdp_available_colors -> %d colours" % len(ALLOWED))

    prod, variants, media = read_all(gid)
    print("\nafter: variants=%d  media=%d" % (len(variants), len(media)))
    print("colours now: %s" % sorted({colour_of(v) for v in variants}))


if __name__ == "__main__":
    main()
