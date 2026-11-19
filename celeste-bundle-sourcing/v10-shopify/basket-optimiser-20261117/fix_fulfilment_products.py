"""Make the fulfilment products presentable on a customer's order.

    python fix_fulfilment_products.py                 # dry run, prints the plan
    python fix_fulfilment_products.py --send          # applies it
    python fix_fulfilment_products.py --only mirror   # one product at a time

Why
---
The in-place order rewrite puts these products on the CUSTOMER's order page.
Order #1250 proved what that looks like today:

    UltraSculpt V10 - Single (supplier mirror)   Black / 3X-Large      [blank]
    UltraSculpt V10 - 2 Pair Fixed Pack          Navy Blue / XX-Large  [blank]

Three things are wrong with that, and all three are fixable without touching a
single variant id, so **no AutoDS mapping is disturbed**:

1. The product titles say "supplier mirror" and "Fixed Pack" - internal words on
   a customer's receipt.
2. The pack colour values are raw supplier strings. "Navy Blue" IS Carbon.
   "Black,black,black,gray,navy,brown" is a six-pack. The catalogue already
   holds the true Celeste mix for every pack, so the label is generated from
   that rather than guessed from the supplier's string.
3. Every one of the five products has ZERO media, which is why the customer saw
   empty grey squares. The V10 product carries 62 images, alt-tagged per colour,
   with a clean hero for each. Those are reused here.

What this deliberately does NOT do
----------------------------------
It does not touch the Size option. Showing the customer's true size needs 186
variants instead of 118, and every new one is a hand-mapping in the AutoDS UI -
the same UI that silently committed six wrong ASINs to the wrong rows once
already. That is a separate decision, written up in the size note below.

Size, honestly
--------------
The cascade only substitutes at 3XL and 4XL: 603 of 609 3XL baskets and 594 of
609 4XL baskets ship a smaller garment. XS through 2XL always ship the ordered
size. So for six of eight sizes a per-size variant would be accurate, and for
the other two no label can be both truthful and reassuring - the customer
ordered 3XL and receives XX-Large whatever the line says.
"""
import argparse, json, os, sys, urllib.error, urllib.request
from collections import Counter

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import catalog as C

ENV = r"C:\Users\keita\OneDrive\Desktop\Claude Code\halara-pipeline\.env"
API_VERSION = "2025-10"
HERE = os.path.dirname(os.path.abspath(__file__))

CDN = "https://cdn.shopify.com/s/files/1/0670/5181/4963/files/"
HERO = {
    "Black": CDN + "celeste-gallery-mobile-black-hero-20261014_6814ba3a-d5d6-4dca-87ed-82ee60dfad3c.png?v=1792463031",
    "Carbon": CDN + "celeste-gallery-mobile-carbon-hero-20261014_14b9a924-ef83-4d00-b33b-49e54e7ffe84.png?v=1792463440",
    "Hot Fudge": CDN + "celeste-gallery-mobile-hot-fudge-hero-20261014_76c3ef1c-25bd-497e-a4cf-82c34aea13e9.png?v=1792463034",
    "Grass Grey Green": CDN + "celeste-gallery-mobile-grass-grey-green-hero-20261014_63e5d56b-5b2a-456a-8841-3543a7652b23.png?v=1792463034",
    "Volcanic Ash": CDN + "celeste-gallery-mobile-volcanic-ash-hero-20261014_f392dd5c-c406-4fd0-abb1-b6da875a1258.png?v=1792463035",
    "Evening Red": CDN + "celeste-gallery-mobile-evening-red-hero-20261014_aaad2a39-38d3-432c-8d38-768e9a8f5555.png?v=1792463035",
}

BASE_TITLE = "UltraSculpt High-Waisted Tummy Control Leggings"

PRODUCTS = {
    "mirror": {"id": "8082323996723", "title": BASE_TITLE, "packs": None},
    "pack2": {"id": "8063828328499", "title": BASE_TITLE + " - 2 Pair", "packs": "TWO_PACKS"},
    "pack3": {"id": "8082244010035", "title": BASE_TITLE + " - 3 Pair", "packs": "THREE_PACKS"},
    "pack4": {"id": "8063827378227", "title": BASE_TITLE + " - 4 Pair", "packs": "FOUR_PACKS"},
    "pack6": {"id": "8063827443763", "title": BASE_TITLE + " - 6 Pair", "packs": "SIX_PACKS"},
}


def load_env(path=ENV):
    cfg = {}
    with open(path, encoding="utf-8", errors="replace") as fh:
        for line in fh:
            line = line.strip()
            if line and not line.startswith("#") and "=" in line:
                k, v = line.split("=", 1)
                cfg[k.strip()] = v.strip().strip('"').strip("'")
    return cfg


CFG = load_env()
SHOP, TOKEN = CFG["SHOPIFY_SHOP"], CFG["SHOPIFY_ADMIN_TOKEN"]


def gql(query, variables=None):
    body = json.dumps({"query": query, "variables": variables or {}}).encode("utf-8")
    req = urllib.request.Request(
        "https://%s/admin/api/%s/graphql.json" % (SHOP, API_VERSION), data=body,
        headers={"Content-Type": "application/json", "X-Shopify-Access-Token": TOKEN,
                 "User-Agent": "CelesteQAbot/1.0 (+https://celestelamour.com/robots.txt)"})
    try:
        with urllib.request.urlopen(req, timeout=120) as r:
            out = json.loads(r.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        raise SystemExit("HTTP %s: %s" % (e.code, e.read().decode("utf-8")[:500]))
    if out.get("errors"):
        raise SystemExit("GraphQL errors: %s" % json.dumps(out["errors"])[:700])
    return out["data"]


def mix_label(mix):
    """['Black','Black','Volcanic Ash'] -> 'Black x2 + Volcanic Ash'."""
    counts = Counter(mix)
    parts = []
    for colour in dict.fromkeys(mix):           # preserve first-seen order
        n = counts[colour]
        parts.append("%s x%d" % (colour, n) if n > 1 else colour)
    return " + ".join(parts)


def dominant(mix):
    """The colour whose hero represents the pack: most common, ties to first."""
    counts = Counter(mix)
    best = max(counts.values())
    for colour in mix:
        if counts[colour] == best:
            return colour
    return mix[0]


def pack_index(packs_name):
    """ASIN -> (label, mix) for one pack family, joined on ASIN never on index.

    TWO_PACKS/THREE_PACKS are 3-tuples and FOUR_PACKS/SIX_PACKS are 4-tuples
    with a price in the middle, so the size dict is found by type rather than by
    position. The values are sometimes a bare ASIN and sometimes (asin, price).
    """
    out = {}
    for entry in getattr(C, packs_name):
        label, mix = entry[0], entry[1]
        bysize = next(f for f in reversed(entry) if isinstance(f, dict))
        for _band, val in bysize.items():
            asin = val[0] if isinstance(val, (tuple, list)) else val
            out[asin] = (label, mix)
    return out


PRODUCT_Q = """query ($id: ID!) {
  product(id: $id) {
    id title
    options { id name values }
    media(first: 50) { nodes { id alt } }
    variants(first: 250) {
      nodes { id sku title selectedOptions { name value } }
    }
  }
}"""

PRODUCT_UPDATE = """mutation ($product: ProductUpdateInput!) {
  productUpdate(product: $product) { product { id title } userErrors { field message } }
}"""

CREATE_MEDIA = """mutation ($id: ID!, $media: [CreateMediaInput!]!) {
  productCreateMedia(productId: $id, media: $media) {
    media { ... on MediaImage { id alt } }
    mediaUserErrors { field message }
  }
}"""

OPTION_UPDATE = """mutation ($productId: ID!, $option: OptionUpdateInput!, $values: [OptionValueUpdateInput!]) {
  productOptionUpdate(productId: $productId, option: $option, optionValuesToUpdate: $values) {
    product { id options { name values } }
    userErrors { field message }
  }
}"""

VARIANTS_UPDATE = """mutation ($productId: ID!, $variants: [ProductVariantsBulkInput!]!) {
  productVariantsBulkUpdate(productId: $productId, variants: $variants) {
    productVariants { id title }
    userErrors { field message }
  }
}"""


def ensure_media(gid, product, want_colours, send):
    """One hero per colour on this product. Returns colour -> mediaId."""
    have = {}
    for m in product["media"]["nodes"]:
        if m.get("alt") in HERO:
            have[m["alt"]] = m["id"]
    missing = [c for c in want_colours if c not in have]
    if not missing:
        return have, 0
    if not send:
        return have, len(missing)
    res = gql(CREATE_MEDIA, {"id": gid, "media": [
        {"originalSource": HERO[c], "alt": c, "mediaContentType": "IMAGE"} for c in missing]})
    errs = res["productCreateMedia"]["mediaUserErrors"]
    if errs:
        raise SystemExit("media errors: %s" % json.dumps(errs)[:400])
    # productCreateMedia returns them in order; re-read to be certain.
    fresh = gql(PRODUCT_Q, {"id": gid})["product"]
    for m in fresh["media"]["nodes"]:
        if m.get("alt") in HERO:
            have[m["alt"]] = m["id"]
    return have, len(missing)


def plan_product(key, send):
    spec = PRODUCTS[key]
    gid = "gid://shopify/Product/%s" % spec["id"]
    p = gql(PRODUCT_Q, {"id": gid})["product"]

    print("=" * 78)
    print("%s  (%s)" % (key, spec["id"]))
    print("  title now  : %s" % p["title"])
    print("  title new  : %s" % spec["title"])

    # --- work out each variant's Celeste colour label -----------------------
    renames = {}        # old colour option value -> new label
    vcolour = {}        # variantId -> dominant colour (for the image)
    if spec["packs"]:
        idx = pack_index(spec["packs"])
        with open(os.path.join(HERE, "PACK-ASIN-TO-VARIANT.json"), encoding="utf-8") as fh:
            pack_map = json.load(fh)
        vid_to_asin = {v["variantId"].rsplit("/", 1)[-1]: a for a, v in pack_map.items()}
        # Variants created by resize_fulfilment_products are not in the ASIN map
        # (that file predates them), so fall back to reading the colour straight
        # off the option value once it has already been renamed to the Celeste
        # mix. Without this, only the original variants ever get an image.
        label_to_mix = {mix_label(e[1]): e[1] for e in getattr(C, spec["packs"])}
        for v in p["variants"]["nodes"]:
            old = next((o["value"] for o in v["selectedOptions"] if o["name"] == "Color"), None)
            asin = vid_to_asin.get(v["id"].rsplit("/", 1)[-1])
            if asin and asin in idx:
                mix = idx[asin][1]
            elif old in label_to_mix:
                mix = label_to_mix[old]
            else:
                continue
            if old:
                renames[old] = mix_label(mix)
            vcolour[v["id"]] = dominant(mix)
    else:
        for v in p["variants"]["nodes"]:
            col = next((o["value"] for o in v["selectedOptions"] if o["name"] == "Color"), None)
            if col in HERO:
                vcolour[v["id"]] = col

    if renames:
        print("  colour option values:")
        for old, new in sorted(renames.items()):
            flag = "" if old != new else "   (unchanged)"
            print("     %-42s -> %s%s" % (old[:42], new, flag))

    want = sorted(set(vcolour.values()))
    print("  images     : %d variants over %d colours (%s)"
          % (len(vcolour), len(want), ", ".join(want)))
    unimaged = [v["id"] for v in p["variants"]["nodes"] if v["id"] not in vcolour]
    if unimaged:
        print("  NOT COVERED: %d variant(s) have no resolvable colour - left alone"
              % len(unimaged))

    if not send:
        print("  -- dry run, nothing sent --")
        return

    # --- apply ---------------------------------------------------------------
    if p["title"] != spec["title"]:
        r = gql(PRODUCT_UPDATE, {"product": {"id": gid, "title": spec["title"]}})
        e = r["productUpdate"]["userErrors"]
        print("  title      : %s" % ("OK" if not e else "FAILED %s" % e))

    media_by_colour, added = ensure_media(gid, p, want, send)
    print("  media      : %d added, %d available" % (added, len(media_by_colour)))

    real = {o: n for o, n in renames.items() if o != n}
    if real:
        opt = next((o for o in p["options"] if o["name"] == "Color"), None)
        if opt:
            values = []
            for o in opt["values"]:
                if o in real:
                    values.append({"name": real[o]})
            # Option value ids are needed to rename; fetch them.
            vq = gql("""query ($id: ID!) { product(id: $id) {
                   options { id name optionValues { id name } } } }""", {"id": gid})
            oid = None, None
            for oo in vq["product"]["options"]:
                if oo["name"] == "Color":
                    oid = oo["id"]
                    updates = [{"id": ov["id"], "name": real[ov["name"]]}
                               for ov in oo["optionValues"] if ov["name"] in real]
                    if updates:
                        r = gql(OPTION_UPDATE, {"productId": gid,
                                                "option": {"id": oid},
                                                "values": updates})
                        e = r["productOptionUpdate"]["userErrors"]
                        print("  colours    : %d renamed%s"
                              % (len(updates), "" if not e else "  FAILED %s" % e))

    batch = [{"id": vid, "mediaId": media_by_colour[c]}
             for vid, c in vcolour.items() if c in media_by_colour]
    for i in range(0, len(batch), 50):
        chunk = batch[i:i + 50]
        r = gql(VARIANTS_UPDATE, {"productId": gid, "variants": chunk})
        e = r["productVariantsBulkUpdate"]["userErrors"]
        if e:
            print("  variants   : FAILED %s" % json.dumps(e)[:300])
            break
    else:
        print("  variants   : %d given their colour's image" % len(batch))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--send", action="store_true")
    ap.add_argument("--only", choices=sorted(PRODUCTS))
    a = ap.parse_args()
    keys = [a.only] if a.only else ["mirror", "pack2", "pack3", "pack4", "pack6"]
    for k in keys:
        plan_product(k, a.send)
    print("=" * 78)
    if not a.send:
        print("Dry run. Re-run with --send to apply.")
    print("No variant ids change, so no AutoDS mapping is disturbed.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
