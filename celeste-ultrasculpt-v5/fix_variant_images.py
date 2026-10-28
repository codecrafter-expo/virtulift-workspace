"""Point every variant at a photo of its own colour, so the cart stops showing Black.

    python fix_variant_images.py                      # V3.0, show what would change
    python fix_variant_images.py --write              # apply it
    python fix_variant_images.py --product <id> ...   # another product in the family

The cart line image does NOT come from the PDP gallery. Shopify takes it from the
variant's own assigned media, falling back to the product's featured image. On V3.0,
80 of 96 variants were assigned `Black - The legging`, so adding Carbon to the bag put a
black legging in the bag. Only the 16 Black variants happened to be right.

This is not the alt-text problem and was not caused by it - `fileUpdate` only ever writes
alt text, and nothing in this project assigns or reorders variant media. The variants
simply never had per-colour media assigned, and every colour inherited the first image.

For each variant it picks the hero frame of that variant's own colour - the media whose
alt is `"<Colour> - The legging"`, or the first frame of that colour if there is no hero -
and sets `mediaId`. It changes nothing else, skips variants that are already right, and
refuses to run if a colour has no photos at all (which would mean the alt text is wrong
again - see restore_alts.py).
"""
import collections
import os
import sys

sys.path.insert(0, os.path.join(os.path.expanduser("~"), "OneDrive", "Desktop",
                                "celeste-pdp-rebuild", "tools"))
from shopify_api import gql  # noqa: E402

DEFAULT = "8021469331507"  # V3.0
HERO = " - The legging"

Q = """query($id: ID!) {
  product(id: $id) {
    title
    status
    templateSuffix
    media(first: 250) { nodes { ... on MediaImage { id alt } } }
    variants(first: 250) {
      nodes {
        id
        title
        selectedOptions { name value }
        media(first: 1) { nodes { ... on MediaImage { id alt } } }
      }
    }
  }
}"""

M = """mutation($productId: ID!, $variants: [ProductVariantsBulkInput!]!) {
  productVariantsBulkUpdate(productId: $productId, variants: $variants) {
    userErrors { field message }
  }
}"""


def colour_of(v):
    for o in v["selectedOptions"]:
        if o["name"].lower() in ("color", "colour"):
            return o["value"]
    return None


def main():
    write = "--write" in sys.argv
    pid = DEFAULT
    if "--product" in sys.argv:
        pid = sys.argv[sys.argv.index("--product") + 1]
    gid = "gid://shopify/Product/" + pid

    p = gql(Q, {"id": gid})["product"]
    media = [m for m in p["media"]["nodes"] if m and m.get("id")]
    variants = p["variants"]["nodes"]
    print("%s  (%s, %s)  %d media, %d variants"
          % (p["title"], p["templateSuffix"], p["status"], len(media), len(variants)))

    # colour -> the frame to use. Hero first, else the colour's first frame.
    by_colour = collections.OrderedDict()
    for m in media:
        alt = m.get("alt") or ""
        if " - " not in alt:
            continue
        head = alt.split(" - ")[0]
        if head not in by_colour or (alt.endswith(HERO)
                                     and not (by_colour[head]["alt"] or "").endswith(HERO)):
            by_colour[head] = m
    print("\nhero frame per colour:")
    for c, m in by_colour.items():
        print("  %-18s %s" % (c, m["alt"]))

    wanted = sorted({colour_of(v) for v in variants if colour_of(v)})
    missing = [c for c in wanted if c not in by_colour]
    if missing:
        raise SystemExit(
            "\nREFUSED: no photo carries the alt prefix for %s. The alt text is wrong "
            "again - run restore_alts.py before this." % ", ".join(missing))

    todo, already = [], 0
    per_colour = collections.Counter()
    for v in variants:
        c = colour_of(v)
        if not c:
            continue
        target = by_colour[c]
        cur = (v["media"]["nodes"] or [None])[0]
        if cur and cur["id"] == target["id"]:
            already += 1
            continue
        todo.append({"id": v["id"], "mediaId": target["id"]})
        per_colour[c] += 1

    print("\n%d variants already correct, %d to repoint:" % (already, len(todo)))
    for c, n in sorted(per_colour.items()):
        print("  %-18s %2d variants -> %s" % (c, n, by_colour[c]["alt"]))

    if not todo:
        print("\nnothing to do")
        return
    if not write:
        print("\nNOTHING WAS CHANGED. Re-run with --write to apply.")
        return

    for i in range(0, len(todo), 50):
        batch = todo[i:i + 50]
        r = gql(M, {"productId": gid, "variants": batch})["productVariantsBulkUpdate"]
        if r["userErrors"]:
            raise SystemExit("failed: %s" % r["userErrors"])
        print("  updated %d" % len(batch))

    p2 = gql(Q, {"id": gid})["product"]
    bad = []
    for v in p2["variants"]["nodes"]:
        c = colour_of(v)
        cur = (v["media"]["nodes"] or [None])[0]
        alt = (cur or {}).get("alt") or ""
        if c and not alt.startswith(c + " "):
            bad.append((v["title"], alt))
    print("\nafter: %d of %d variants carry a photo of their own colour"
          % (len(p2["variants"]["nodes"]) - len(bad), len(p2["variants"]["nodes"])))
    for t, a in bad[:8]:
        print("   still wrong: %-34s %r" % (t, a))


if __name__ == "__main__":
    main()
