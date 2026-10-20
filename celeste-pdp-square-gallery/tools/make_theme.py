# -*- coding: utf-8 -*-
"""Duplicate the PUBLISHED theme into a new UNPUBLISHED one, for preview only.

    python tools/make_theme.py "<new theme name>" [--write]

Duplicating never touches the source. The new theme starts unpublished and this script
never publishes anything - publishing a Celeste theme needs the owner's explicit say-so.
"""
import argparse, sys, time

sys.path.insert(0, r"C:\Users\keita\OneDrive\Desktop\celeste-pdp-rebuild\tools")
from shopify_api import gql  # noqa: E402

MAIN = "{ themes(first:10, roles:[MAIN]){ nodes{ id name } } }"
COUNT = "{ themes(first:60){ nodes{ id role } } }"
DUP = """mutation($id:ID!,$name:String){ themeDuplicate(id:$id, name:$name){
  newTheme{ id name role } userErrors{ field message } } }"""
STATUS = "query($id:ID!){ theme(id:$id){ id name role processing processingFailed } }"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("name")
    ap.add_argument("--write", action="store_true")
    a = ap.parse_args()

    live = gql(MAIN)["themes"]["nodes"][0]
    total = len(gql(COUNT)["themes"]["nodes"])
    print("source (MAIN): %s  %r" % (live["id"].split("/")[-1], live["name"]))
    print("themes on the shop right now: %d  (Shopify's cap is 20)" % total)
    if not a.write:
        print("\nDRY RUN. Re-run with --write to create %r." % a.name)
        return
    if total >= 20:
        raise SystemExit("REFUSED: already at the 20-theme cap. Delete an old preview first.")

    r = gql(DUP, {"id": live["id"], "name": a.name})["themeDuplicate"]
    if r["userErrors"]:
        raise SystemExit("themeDuplicate failed: %s" % r["userErrors"])
    tid = r["newTheme"]["id"].split("/")[-1]
    print("created %s  role=%s  %r" % (tid, r["newTheme"]["role"], r["newTheme"]["name"]))

    for _ in range(60):
        t = gql(STATUS, {"id": r["newTheme"]["id"]})["theme"]
        if t["processingFailed"]:
            raise SystemExit("theme %s failed to process" % tid)
        if not t["processing"]:
            print("ready: %s  role=%s" % (tid, t["role"]))
            return
        time.sleep(5)
    print("still processing after 5 minutes; check the admin")


if __name__ == "__main__":
    main()
