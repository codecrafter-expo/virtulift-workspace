# -*- coding: utf-8 -*-
"""Read the square (mobile) gallery sets straight out of snippets/sb-responsive-gallery.liquid.

That snippet is what the live everyday-legging page already uses, so this reuses the
owner's own image sets rather than inventing a second source of truth. Its `mobile`
branch is the 1254x1254 square set; the `else` branch is the portrait desktop set.

    python tools/square_sets.py          # print the sets and check every image is 1:1
"""
import io, os, re, sys

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SNIPPET = os.path.join(HERE, "pull", "146022301747", "snippets", "sb-responsive-gallery.liquid")
# the colours the live page sells: sb_main.settings.colours_allowed
ALLOWED = ["Black", "Carbon", "Hot Fudge", "Grass Grey Green", "Volcanic Ash", "Evening Red"]


def parse():
    """-> {colour: ([mobile urls], [labels])}"""
    txt = io.open(SNIPPET, encoding="utf-8").read()
    blocks = re.split(r"\n\s*when '", txt)[1:]
    out = {}
    for b in blocks:
        colour = b.split("'", 1)[0]
        mob = re.search(r"if mobile\s*\n\s*assign images = '(.*?)' \| split", b, re.S)
        lab = re.search(r"assign labels = '(.*?)' \| split", b, re.S)
        if not mob:
            continue
        out[colour] = ([u.strip() for u in mob.group(1).split("|") if u.strip()],
                       [l.strip() for l in lab.group(1).split("|")] if lab else [])
    return out


def main():
    sets = parse()
    print("colours in the snippet: %s" % sorted(sets))
    missing = [c for c in ALLOWED if c not in sets]
    extra = [c for c in sets if c not in ALLOWED]
    print("allowed but missing from the snippet: %s" % (missing or "none"))
    print("in the snippet but not allowed:       %s" % (extra or "none"))

    if "--check" in sys.argv:
        sys.path.insert(0, r"C:\Users\keita\OneDrive\Desktop\celeste-pdp-rebuild\tools")
        from shopify_api import gql
        Q = """query($q:String!){ files(first:10, query:$q){ nodes{
          ... on MediaImage { image{ url width height } } } } }"""
        for c in ALLOWED:
            urls, labels = sets[c]
            print("\n%s  (%d images, %d labels)" % (c, len(urls), len(labels)))
            for i, u in enumerate(urls):
                name = u.split("/")[-1].split("?")[0]
                n = gql(Q, {"q": "filename:%s" % name})["files"]["nodes"]
                dim = "NOT FOUND"
                if n and n[0].get("image"):
                    im = n[0]["image"]
                    dim = "%dx%d%s" % (im["width"], im["height"],
                                       "" if im["width"] == im["height"] else "   <== NOT SQUARE")
                print("  %2d  %-22s %-34s %s"
                      % (i, (labels[i] if i < len(labels) else "")[:22], dim, name[:60]))
    else:
        for c in ALLOWED:
            urls, labels = sets[c]
            print("  %-18s %2d images  %2d labels" % (c, len(urls), len(labels)))


if __name__ == "__main__":
    main()
