# -*- coding: utf-8 -*-
"""Put every colour's media in the same deliberate order.

    python tools/reorder_media.py                # dry run, prints the move
    python tools/reorder_media.py --write

Each colour leads with the side-profile walking shot, then the hand-in-pocket close-up,
then the rear/seat detail - the three the owner picked on 2026-10-20. The rest of the
product photography follows, and the three shots carrying text overlays (slimming-look,
shape-support, no-roll-no-slip) go to the end of the colour's run, because an infographic
in slot 2 reads as an ad rather than as the garment.

Nothing is uploaded or deleted: every image is already on all three products. The gallery,
the colour cards and the product's own featured image all read position, so moving them is
the whole change.

Black was shot differently from the other five and its filenames do not line up with
theirs - its lead shot is photo-09, not hero, and hero is a full-body jacket frame. Hence
a per-colour order rather than one rule.
"""
import argparse, os, re, sys, time

sys.path.insert(0, r"C:\Users\keita\OneDrive\Desktop\celeste-pdp-rebuild\tools")
from shopify_api import gql  # noqa: E402

PRODUCTS = ["8021324103731", "8021462777907", "8021469331507"]

# Slot order per colour, by the distinguishing part of the filename. Anything on the
# product that is not named here keeps its relative position and follows these.
#
# The first SIX of every colour are exactly the six it shipped with - hero, the three
# shots carrying text overlays, then the first two product frames. The owner asked for
# those back untouched on 2026-10-20 after an earlier pass promoted the product frames
# and pushed the overlays to the end.
#
# The only change is slots 7 and 8: the hand-in-pocket close-up and the rear/seat detail,
# the two frames the owner picked out, lifted from the back of the run so they are seen.
# Everything after them keeps the order it already had.
#
# Black was shot differently and its filenames do not line up with the other five - its
# pocket frame is photo-07 and its rear detail is photo-06, which already sit at slots 7
# and 6. So Black's run is its original order exactly, and no move is generated for it.
ORDER = {
    "Black": ["hero", "slimming-look", "shape-support", "no-roll-no-slip",
              "photo-05", "photo-06", "photo-07", "photo-08", "photo-09",
              "photo-10", "photo-11"],
    "DEFAULT": ["hero", "slimming-look", "shape-support", "no-roll-no-slip",
                "photo-02", "photo-03",
                "photo-06", "photo-05",          # <- the two the owner asked for
                "photo-04", "photo-07", "photo-08"],
}
COLOURS = ["Black", "Carbon", "Hot Fudge", "Grass Grey Green", "Volcanic Ash", "Evening Red"]

READ = """query($id:ID!,$c:String){ product(id:$id){ title
  media(first:250, after:$c){ pageInfo{ hasNextPage endCursor }
    nodes{ ... on MediaImage { id alt image{ url } } } } } }"""
REORDER = """mutation($id:ID!,$moves:[MoveInput!]!){
  productReorderMedia(id:$id, moves:$moves){ job{ id done } userErrors{ field message } } }"""
JOB = "query($id:ID!){ job(id:$id){ id done } }"


def slot(url):
    """The role part of a filename: celeste-gallery-mobile-black-photo-09-2026...png -> photo-09"""
    f = url.split("/")[-1].split("?")[0]
    f = re.sub(r"^celeste-(gallery|uniform-shadow)-mobile-", "", f)
    f = re.sub(r"-2026\d+(_[0-9a-f-]+)?\.png$", "", f, flags=re.I)
    for c in COLOURS:
        f = f.replace(c.lower().replace(" ", "-") + "-", "", 1)
    return f


def read(pid):
    rows, cur = [], None
    while True:
        p = gql(READ, {"id": "gid://shopify/Product/%s" % pid, "c": cur})["product"]
        d = p["media"]
        rows += [n for n in d["nodes"] if n and n.get("image")]
        if not d["pageInfo"]["hasNextPage"]:
            return p["title"], rows
        cur = d["pageInfo"]["endCursor"]


def desired(rows):
    """The full media list in the order we want, colour groups kept where they are."""
    groups, loose = {}, []
    for r in rows:
        alt = r["alt"] or ""
        hit = next((c for c in COLOURS if alt.startswith(c)), None)
        (groups.setdefault(hit, []) if hit else loose).append(r)

    out = []
    for c in COLOURS:                      # colour runs stay in this order
        mine = groups.get(c, [])
        want = ORDER.get(c, ORDER["DEFAULT"])
        rank = {s: i for i, s in enumerate(want)}
        # Unnamed files sort after the named ones but keep the order they arrived in.
        out += sorted(mine, key=lambda r, k=rank: (k.get(slot(r["image"]["url"]), 99),
                                                   mine.index(r)))
    return out + loose


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--write", action="store_true")
    a = ap.parse_args()

    for pid in PRODUCTS:
        title, rows = read(pid)
        want = desired(rows)
        if len(want) != len(rows):
            raise SystemExit("REFUSED: %s rebuilt %d of %d media" % (pid, len(want), len(rows)))

        now = [r["id"] for r in rows]
        moves = [{"id": r["id"], "newPosition": str(i)}
                 for i, r in enumerate(want) if now[i] != r["id"]]
        print("\n=== %s  %s" % (pid, title))
        print("  %d media, %d move" % (len(rows), len(moves)))
        for c in COLOURS:
            lead = next((slot(r["image"]["url"]) for r in want
                         if (r["alt"] or "").startswith(c)), "-")
            three = [slot(r["image"]["url"]) for r in want
                     if (r["alt"] or "").startswith(c)][:8]
            was = [slot(r["image"]["url"]) for r in rows
                   if (r["alt"] or "").startswith(c)][:8]
            flag = "  <- changed" if was != three else ""
            print("    %-17s %s  ->  %s%s" % (c, ", ".join(was), ", ".join(three), flag))
        if not moves:
            print("  already in order.")
            continue
        if not a.write:
            continue

        r = gql(REORDER, {"id": "gid://shopify/Product/%s" % pid, "moves": moves})
        r = r["productReorderMedia"]
        if r["userErrors"]:
            raise SystemExit("productReorderMedia: %s" % r["userErrors"])
        jid = r["job"]["id"]
        for _ in range(40):
            if gql(JOB, {"id": jid})["job"]["done"]:
                break
            time.sleep(1.5)
        print("  reordered.")

    if not a.write:
        print("\nDRY RUN. nothing changed. re-run with --write")


main()
