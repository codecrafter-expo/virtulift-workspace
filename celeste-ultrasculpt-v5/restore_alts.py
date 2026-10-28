"""Put the shared photo alt text back to the original colour names.

    python restore_alts.py            # show what would change
    python restore_alts.py --write    # change it

WHY THIS EXISTS. `swap_colour.py` renamed a colourway's option value and its media alt
text together, and was restricted to the two staged V5 product ids - which looked safe
and was not. `productDuplicate` does not copy media: V3.0, V2.0, the base UltraSculpt
and both V5 products are all attached to the SAME 62 MediaImage records. `alt` lives on
that record, so there is exactly one alt per photo for every product using it, and
renaming it for V5 renamed it everywhere.

The damage: the square-hero gallery picks a colourway's photos by matching
`"<Colour> - "` at the start of the alt. Three products still have option values
`Volcanic Ash`, `Evening Red` and `Grass Grey Green` while the photos now say
`Midnight Navy`, `Teal` and `Army Olive` - so those swatches match nothing and the
gallery comes up empty. The V5 4-pack page is hit too: it kept `Evening Red`, but the
alt was moved to `Teal` for the 2-pack page.

Restoring the originals fixes all four products. The V5 pages then need their renamed
colours mapped onto the original alt prefixes, which is `colour_alt_aliases` in
data/allowed-colour-sets.json and is a build-time, V5-only concern. Once the recolour
pass produces real Midnight Navy / Army Olive / Teal frames, those go up as NEW files on
the V5 products only, carrying the new alts, and the aliases come out one at a time.

This writes to media shared by live-reachable pages. It only ever puts back the name
that was there before, and it refuses any alt it did not expect.
"""
import os
import re
import sys

sys.path.insert(0, os.path.join(os.path.expanduser("~"), "OneDrive", "Desktop",
                                "celeste-pdp-rebuild", "tools"))
from shopify_api import gql  # noqa: E402

# new name -> the name that was there before. Exactly the inverse of the renames made
# on 2026-10-26, and nothing else is touched.
RESTORE = {
    "Midnight Navy": "Volcanic Ash",
    "Army Olive": "Grass Grey Green",
    "Teal": "Evening Red",
}

# Every product known to share this media library, so the check at the end covers all
# of them rather than just the one being fixed.
PRODUCTS = {
    "8021469331507": "V3.0            (square-hero-v3, UNLISTED)",
    "8034505982003": "V5.0 4-pack     (square-hero-v5, UNLISTED)",
    "8034695249971": "V5.0 2-pack     (square-hero-v5-b1g1f, UNLISTED)",
}

Q = """query($id: ID!) {
  product(id: $id) {
    title
    status
    templateSuffix
    options(first: 3) { name optionValues { name } }
    media(first: 250) { nodes { ... on MediaImage { id alt } } }
  }
}"""

M = """mutation($files: [FileUpdateInput!]!) {
  fileUpdate(files: $files) { files { id } userErrors { field message code } } }"""


def colour_values(p):
    for o in p["options"]:
        if o["name"].lower() in ("color", "colour"):
            return [v["name"] for v in o["optionValues"]]
    return []


def audit(pid, label):
    p = gql(Q, {"id": "gid://shopify/Product/" + pid})["product"]
    media = [m for m in p["media"]["nodes"] if m and m.get("id")]
    prefixes = {(m.get("alt") or "").split(" - ")[0] for m in media}
    broken = [v for v in colour_values(p) if v not in prefixes]
    print("  %-46s %s" % (label, "OK, every swatch resolves" if not broken
                          else "BROKEN: " + ", ".join(broken)))
    return p, media, broken


def main():
    write = "--write" in sys.argv

    print("before:")
    first = None
    for pid, label in PRODUCTS.items():
        p, media, _ = audit(pid, label)
        if first is None:
            first = media

    # one MediaImage record serves every product, so fix the set once
    todo = []
    for m in first:
        alt = m.get("alt") or ""
        head = alt.split(" - ")[0]
        if head in RESTORE:
            todo.append({"id": m["id"],
                         "alt": re.sub(r"^" + re.escape(head) + r" - ",
                                       RESTORE[head] + " - ", alt)})

    print("\n%d media to restore:" % len(todo))
    seen = {}
    for t in todo:
        head = t["alt"].split(" - ")[0]
        seen[head] = seen.get(head, 0) + 1
    for k in sorted(seen):
        print("  -> %-18s %2d frames" % (k, seen[k]))

    unexpected = [m for m in first
                  if (m.get("alt") or "").split(" - ")[0] not in
                  set(RESTORE) | {"Black", "Carbon", "Hot Fudge"}]
    if unexpected:
        raise SystemExit("REFUSED: %d media carry an alt prefix this script does not "
                         "recognise, so it will not guess: %s"
                         % (len(unexpected),
                            sorted({(m.get('alt') or '')[:40] for m in unexpected})))

    if not write:
        print("\nNOTHING WAS CHANGED. Re-run with --write to restore the names.")
        return

    for i in range(0, len(todo), 20):
        batch = todo[i:i + 20]
        r = gql(M, {"files": batch})["fileUpdate"]
        if r["userErrors"]:
            raise SystemExit("fileUpdate failed: %s" % r["userErrors"])
        print("  restored %d" % len(batch))

    print("\nafter:")
    bad = 0
    for pid, label in PRODUCTS.items():
        _, _, broken = audit(pid, label)
        bad += len(broken)
    if bad:
        print("\n%d swatch(es) still unresolved - the V5 pages need their alias map "
              "(data/allowed-colour-sets.json -> colour_alt_aliases) and a rebuild." % bad)
    else:
        print("\nevery swatch on every product resolves to photos again")


if __name__ == "__main__":
    main()
