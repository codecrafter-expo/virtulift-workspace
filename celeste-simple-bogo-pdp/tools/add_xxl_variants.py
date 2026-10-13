"""Add XXL to the UltraSculpt legging - and keep it inside the storefront's reach.

    python tools/add_xxl_variants.py --plan              # show the plan, write nothing
    python tools/add_xxl_variants.py --apply             # add the option value + variants
    python tools/add_xxl_variants.py --reorder           # put XXL after XL in each colour
    python tools/add_xxl_variants.py --verify            # what a shopper can actually buy
    python tools/add_xxl_variants.py --revert --apply    # delete the XXL variants again

WHY THIS IS NOT JUST "CREATE 12 VARIANTS".

Liquid's `product.variants` and /products/<handle>.js both stop at 250. This
product already has 270, so 20 variants are ALREADY unreachable from the
storefront - Woodsmoke and Buckskin cannot be bought at all today, and Iceberg
Green has lost its Full Length half. Nothing on the page says so.

New variants are appended, so XXL would land at position 271+ and be invisible:
the size chart would still be promising a size the page cannot sell. Hence
--reorder, which moves each colour's XXL rows up to sit directly after its XL
rows, inside the first 250.

It is a zero-sum product. Twelve variants in means twelve off the tail, and the
tail is already the colours nobody can buy. --verify prints exactly who is on
which side of the line before and after.

SCOPE: the six colours the Simple BOGO page sells. Extending XXL to all 29
would add 58 variants and push roughly nine colours out of storefront reach,
which is a trade worth making deliberately rather than as a side effect.
"""
import json
import os
import pathlib
import re
import sys
import urllib.request

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parent
HANDLE = "ultrasculpt-everyday-legging-b2g1f-49-95"
STOREFRONT_CAP = 250

NEW_SIZE = "XXL"


def sold_colours():
    """Read the page's colour list rather than restate it.

    This was a hardcoded list once, and it went stale the moment the colours
    were changed in the theme editor: XXL had been created for six colours the
    page no longer sold, and the two new ones had no XXL at all. The template
    is the thing that decides what this page sells, so the template is what is
    read. Pull the theme before running this if the list was edited in the
    Shopify editor rather than here.
    """
    t = ROOT / "theme" / "templates" / "product.simple-bogo.json"
    d = json.loads(t.read_text(encoding="utf-8"))
    raw = d["sections"]["sb_main"]["settings"].get("colours_allowed") or ""
    out = [c.strip() for c in raw.split(",") if c.strip()]
    if not out:
        raise SystemExit("colours_allowed is empty in %s - this page sells every colour, "
                         "which is not a scope this tool will guess at" % t.name)
    return out


SOLD = None  # resolved in main(), after ROOT is known

ENV_CANDIDATES = [
    pathlib.Path(os.environ["CELESTE_ENV"]) if os.environ.get("CELESTE_ENV") else None,
    ROOT.parent / "Claude Code" / "halara-pipeline" / ".env",
    pathlib.Path.home() / "OneDrive" / "Desktop" / "Claude Code" / "halara-pipeline" / ".env",
]
ENV = next((p for p in ENV_CANDIDATES if p and p.exists()), ENV_CANDIDATES[1])
UA = "CelesteQAbot/1.0 (compatible; CelesteQAbot/1.0; +https://celestelamour.com/robots.txt)"


def env():
    out = {}
    if ENV.exists():
        for line in ENV.read_text(encoding="utf-8").splitlines():
            line = line.strip()
            if line and not line.startswith("#") and "=" in line:
                k, v = line.split("=", 1)
                out[k.strip()] = v.strip().strip('"').strip("'")
    for k in ("SHOPIFY_SHOP", "SHOPIFY_ADMIN_TOKEN"):
        if os.environ.get(k):
            out[k] = os.environ[k]
    if not out.get("SHOPIFY_SHOP") or not out.get("SHOPIFY_ADMIN_TOKEN"):
        raise SystemExit("missing SHOPIFY_SHOP / SHOPIFY_ADMIN_TOKEN (looked in %s)" % ENV)
    return out


E = env()


def gql(query, variables=None):
    req = urllib.request.Request(
        "https://%s/admin/api/2024-10/graphql.json" % E["SHOPIFY_SHOP"],
        data=json.dumps({"query": query, "variables": variables or {}}).encode("utf-8"),
        headers={"X-Shopify-Access-Token": E["SHOPIFY_ADMIN_TOKEN"],
                 "Content-Type": "application/json", "User-Agent": UA})
    d = json.loads(urllib.request.urlopen(req, timeout=120).read())
    if d.get("errors"):
        raise SystemExit("GraphQL: %s" % json.dumps(d["errors"])[:600])
    return d["data"]


FETCH = """query($h:String!,$c:String){productByHandle(handle:$h){
  id title
  options{id name position optionValues{id name}}
  variants(first:250,after:$c){pageInfo{hasNextPage endCursor}
    nodes{id title sku price compareAtPrice inventoryPolicy
      media(first:1){nodes{id}}
      inventoryItem{id tracked requiresShipping}
      selectedOptions{name value}}}}}"""


def load():
    cur, vs, prod = None, [], None
    while True:
        p = gql(FETCH, {"h": HANDLE, "c": cur})["productByHandle"]
        if not p:
            raise SystemExit("product %s not found" % HANDLE)
        prod = prod or p
        vs.extend(p["variants"]["nodes"])
        if not p["variants"]["pageInfo"]["hasNextPage"]:
            break
        cur = p["variants"]["pageInfo"]["endCursor"]
    return prod, vs


def sel(v, name):
    return next((o["value"] for o in v["selectedOptions"] if o["name"].lower() == name), None)


def slug(s):
    return re.sub(r"-+", "-", re.sub(r"[^a-z0-9]+", "-", s.lower())).strip("-")


def sku_for(colour, length, size):
    """Exactly the pattern the existing 270 use."""
    return "hl-everyday-leggings-high-rise-full-length-side-pocket-%s-%s-%s" % (
        slug(colour), slug(length), slug(size))


def planned(prod, vs):
    """One XXL per (sold colour, length) that has an XL to copy from."""
    out = []
    for colour in SOLD:
        for length in [ov["name"] for ov in next(o for o in prod["options"]
                                                 if o["name"] == "Length")["optionValues"]]:
            twin = next((v for v in vs if sel(v, "color") == colour
                         and sel(v, "length") == length and sel(v, "size") == "XL"), None)
            if not twin:
                print("  skip %s / %s - no XL to copy" % (colour, length))
                continue
            if any(sel(v, "color") == colour and sel(v, "length") == length
                   and sel(v, "size") == NEW_SIZE for v in vs):
                continue                       # already there
            media = twin["media"]["nodes"]
            out.append({
                "colour": colour, "length": length, "twin": twin["title"],
                "input": {
                    "optionValues": [
                        {"optionName": "Color", "name": colour},
                        {"optionName": "Length", "name": length},
                        {"optionName": "Size", "name": NEW_SIZE},
                    ],
                    "price": twin["price"],
                    "compareAtPrice": twin["compareAtPrice"],
                    "inventoryPolicy": twin["inventoryPolicy"],
                    "inventoryItem": {"sku": sku_for(colour, length, NEW_SIZE),
                                      "tracked": twin["inventoryItem"]["tracked"],
                                      "requiresShipping": twin["inventoryItem"]["requiresShipping"]},
                    **({"mediaId": media[0]["id"]} if media else {}),
                },
            })
    return out


def reach(vs):
    """Who is inside the storefront's 250, by colour."""
    blocks = {}
    for i, v in enumerate(vs):
        c = sel(v, "color")
        lo, hi = blocks.get(c, (i + 1, i + 1))
        blocks[c] = (min(lo, i + 1), max(hi, i + 1))
    whole, part, gone = [], [], []
    for c, (lo, hi) in sorted(blocks.items(), key=lambda kv: kv[1][0]):
        (whole if hi <= STOREFRONT_CAP else part if lo <= STOREFRONT_CAP else gone).append(c)
    return whole, part, gone


def show_reach(vs, label):
    whole, part, gone = reach(vs)
    print("  %s: %d variants, cap %d" % (label, len(vs), STOREFRONT_CAP))
    print("    fully buyable  : %d colours" % len(whole))
    print("    partly cut     : %s" % (", ".join(part) or "none"))
    print("    not buyable    : %s" % (", ".join(gone) or "none"))


def cmd_plan():
    prod, vs = load()
    print("%s\n  %d variants today" % (prod["title"], len(vs)))
    show_reach(vs, "now")
    todo = planned(prod, vs)
    print("\n  would create %d variants:" % len(todo))
    for t in todo:
        print("    %-14s %-12s %-4s  sku %s" % (t["colour"], t["length"], NEW_SIZE,
                                                t["input"]["inventoryItem"]["sku"]))
    print("\n  copied from the matching XL: price %s / compare %s / policy %s / tracked %s"
          % (todo[0]["input"]["price"], todo[0]["input"]["compareAtPrice"],
             todo[0]["input"]["inventoryPolicy"],
             todo[0]["input"]["inventoryItem"]["tracked"]) if todo else "")
    print("\n  after --apply and --reorder the total is %d; run --verify to see who moves"
          % (len(vs) + len(todo)))


def cmd_apply():
    prod, vs = load()
    todo = planned(prod, vs)
    if not todo:
        print("  nothing to create - XXL already exists for every sold colour")
        return
    size_opt = next(o for o in prod["options"] if o["name"] == "Size")
    if NEW_SIZE not in [ov["name"] for ov in size_opt["optionValues"]]:
        print("  adding the %r value to the Size option" % NEW_SIZE)
        d = gql("""mutation($p:ID!,$o:ID!,$add:[OptionValueCreateInput!]){
          productOptionUpdate(productId:$p, option:{id:$o}, optionValuesToAdd:$add,
            variantStrategy: LEAVE_AS_IS){
            userErrors{field message code}}}""",
                {"p": prod["id"], "o": size_opt["id"], "add": [{"name": NEW_SIZE}]})
        errs = d["productOptionUpdate"]["userErrors"]
        if errs:
            raise SystemExit("  REFUSED: %s" % json.dumps(errs))
    else:
        print("  the Size option already carries %r" % NEW_SIZE)

    print("  creating %d variants" % len(todo))
    d = gql("""mutation($p:ID!,$v:[ProductVariantsBulkInput!]!){
      productVariantsBulkCreate(productId:$p, variants:$v, strategy: DEFAULT){
        productVariants{id title sku}
        userErrors{field message code}}}""",
            {"p": prod["id"], "v": [t["input"] for t in todo]})
    errs = d["productVariantsBulkCreate"]["userErrors"]
    if errs:
        raise SystemExit("  REFUSED: %s" % json.dumps(errs))
    for v in d["productVariantsBulkCreate"]["productVariants"]:
        print("    created %-34s %s" % (v["title"], v["id"].split("/")[-1]))
    print("\n  now run --reorder, or they sit past position %d and no shopper sees them."
          % STOREFRONT_CAP)


SIZE_ORDER = ["XS", "S", "M", "L", "XL", "XXL"]


def desired(prod, vs):
    """Colour order as the product lists it, then length, then the size ladder."""
    corder = [ov["name"] for ov in next(o for o in prod["options"] if o["name"] == "Color")["optionValues"]]
    lorder = [ov["name"] for ov in next(o for o in prod["options"] if o["name"] == "Length")["optionValues"]]
    key = lambda v: (corder.index(sel(v, "color")) if sel(v, "color") in corder else 99,
                     lorder.index(sel(v, "length")) if sel(v, "length") in lorder else 99,
                     SIZE_ORDER.index(sel(v, "size")) if sel(v, "size") in SIZE_ORDER else 99)
    return sorted(vs, key=key)


def cmd_reorder(apply):
    prod, vs = load()
    want = desired(prod, vs)
    moves = [v for i, v in enumerate(want) if vs[i]["id"] != v["id"]]
    print("  %d of %d variants are out of place" % (len(moves), len(vs)))
    show_reach(vs, "before")
    show_reach(want, "after ")
    if not moves:
        print("  nothing to do")
        return
    if not apply:
        print("\n  DRY RUN - nothing written. Add --apply.")
        return
    # the mutation takes at most 250 positions per call
    # ProductVariantPositionInput is {id, position} and position is 1-based.
    full = [{"id": v["id"], "position": i + 1} for i, v in enumerate(want)]
    for i in range(0, len(full), 250):
        chunk = full[i:i + 250]
        d = gql("""mutation($p:ID!,$v:[ProductVariantPositionInput!]!){
          productVariantsBulkReorder(productId:$p, positions:$v){
            userErrors{field message code}}}""", {"p": prod["id"], "v": chunk})
        errs = d["productVariantsBulkReorder"]["userErrors"]
        if errs:
            raise SystemExit("  REFUSED: %s" % json.dumps(errs))
        print("    repositioned %d..%d" % (i + 1, i + len(chunk)))
    print("  done - run --verify")


def cmd_verify():
    prod, vs = load()
    print("%s\n  admin: %d variants" % (prod["title"], len(vs)))
    show_reach(vs, "admin order")
    req = urllib.request.Request("https://celestelamour.com/products/%s.js" % HANDLE,
                                 headers={"User-Agent": "Mozilla/5.0 " + UA})
    js = json.loads(urllib.request.urlopen(req, timeout=60).read())
    print("\n  storefront serves %d variants" % len(js["variants"]))
    xxl = [v for v in js["variants"] if NEW_SIZE in (v.get("option3"), v.get("option2"), v.get("option1"))]
    print("  %s variants a shopper can reach: %d" % (NEW_SIZE, len(xxl)))
    for v in xxl:
        print("    %-36s available=%s" % (v["title"], v.get("available")))
    missing = [c for c in SOLD if not any(c == v.get("option1") and NEW_SIZE in
                                          (v.get("option2"), v.get("option3")) for v in js["variants"])]
    print("  sold colours still WITHOUT a reachable %s: %s" % (NEW_SIZE, ", ".join(missing) or "none"))


def cmd_revert(apply):
    prod, vs = load()
    doomed = [v for v in vs if sel(v, "size") == NEW_SIZE]
    print("  %d %s variants would be deleted" % (len(doomed), NEW_SIZE))
    for v in doomed:
        print("    %s" % v["title"])
    if not apply:
        print("\n  DRY RUN - nothing deleted. Add --apply.")
        return
    d = gql("""mutation($p:ID!,$ids:[ID!]!){
      productVariantsBulkDelete(productId:$p, variantsIds:$ids){
        userErrors{field message}}}""", {"p": prod["id"], "ids": [v["id"] for v in doomed]})
    errs = d["productVariantsBulkDelete"]["userErrors"]
    if errs:
        raise SystemExit("  REFUSED: %s" % json.dumps(errs))
    print("  deleted")


def main():
    global SOLD
    a = sys.argv[1:]
    if not a:
        raise SystemExit(__doc__)
    SOLD = sold_colours()
    print("page sells: " + ", ".join(SOLD))
    print("")
    apply = "--apply" in a
    if "--plan" in a:
        cmd_plan()
    elif "--revert" in a:
        cmd_revert(apply)
    elif "--reorder" in a:
        cmd_reorder(apply)
    elif "--verify" in a:
        cmd_verify()
    elif apply:
        cmd_apply()
    else:
        raise SystemExit(__doc__)


if __name__ == "__main__":
    main()
