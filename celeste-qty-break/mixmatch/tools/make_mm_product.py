"""Create the isolated mix-and-match product and its own template.

Everything this build changes lands on a NEW product and a NEW template. The original pack
product (7999863226419) and templates/product.tc-pack.json are never written to, so they remain
a working rollback. isolation_guard.py proves that after the fact; this script is what keeps the
promise in the first place.

    python tools/make_mm_product.py            # dry run - prints what it would do
    python tools/make_mm_product.py --apply    # do it

What it does
  1. Refuses unless the isolation baseline currently verifies.
  2. Duplicates the ORIGINAL product as DRAFT, images included.
  3. Gives it an ASCII handle. (The earlier working copy's handle contains a literal U+2122
     TRADE MARK SIGN, which percent-encodes to %E2%84%A2 in the URL - this one must not.)
  4. Strips the tags that would pull it back into a discount-scoped smart collection, or that
     would advertise "Buy 2 Get 1 Free" beside a "Buy 3, Get 2 Free" offer.
  5. Removes it from manual collections that carry an offer meaning.
  6. Leaves it unpublished from the Online Store until the approval gate.
  7. Copies templates/product.tc-pack-mixmatch.json to templates/product.mm-bundle.json in the
     UNPUBLISHED review theme, and points the product at mm-bundle.

Why the template is copied from tc-pack-mixmatch rather than tc-pack: tc-pack-mixmatch is itself
already a copy of tc-pack carrying the 10/10 widget work (catalog-first picker, renamed tiers).
Starting from bare tc-pack would throw that away. The original tc-pack is untouched either way,
which is the actual requirement.
"""
import argparse, json, sys, time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, r"C:\Users\keita\OneDrive\Desktop\celeste-pdp-rebuild\tools")
sys.path.insert(0, str(ROOT / "tools"))
import shopify_api as api
import isolation_guard as guard

api.API_VERSION = "2025-10"

ORIGINAL = "gid://shopify/Product/7999863226419"
REVIEW_THEME = "gid://shopify/OnlineStoreTheme/146288148531"
SOURCE_TEMPLATE = "templates/product.tc-pack-mixmatch.json"
NEW_TEMPLATE = "templates/product.mm-bundle.json"
NEW_SUFFIX = "mm-bundle"
NEW_TITLE = "UltraSculpt\u2122 Mix & Match Bundle"
NEW_HANDLE = "ultrasculpt-mix-and-match-bundle"
DROP_COLLECTIONS = {"buy-2-get-1-free"}          # manual, offer-labelling
STATE = ROOT / "baseline" / "mm-product.json"


def find_by_handle(handle):
    d = api.gql("query($h:String!){ productByHandle(handle:$h){ id title status } }", {"h": handle})
    return d.get("productByHandle")


def run(apply):
    # 1. nothing protected may already have drifted
    base = json.loads(guard.BASELINE.read_text(encoding="utf-8"))
    fails = guard.verify(guard.collect(), base)
    if fails:
        print("refusing: isolation guard is already failing")
        for f in fails:
            print("  x " + f)
        return 1

    existing = find_by_handle(NEW_HANDLE)
    if existing:
        print("product already exists: %s (%s) - nothing to do"
              % (existing["id"].split("/")[-1], existing["status"]))
        new_gid = existing["id"]
    else:
        if not apply:
            print("DRY RUN - would duplicate %s as DRAFT -> %r (handle %s)"
                  % (ORIGINAL.split("/")[-1], NEW_TITLE, NEW_HANDLE))
            print("          would strip tags %s" % sorted(guard.FORBIDDEN_TAGS))
            print("          would remove from manual collection(s) %s" % sorted(DROP_COLLECTIONS))
            print("          would copy %s -> %s in theme %s (UNPUBLISHED)"
                  % (SOURCE_TEMPLATE, NEW_TEMPLATE, REVIEW_THEME.split("/")[-1]))
            return 0
        d = api.gql("""mutation($id:ID!,$t:String!){ productDuplicate(
              productId:$id, newTitle:$t, newStatus:DRAFT, includeImages:true){
              newProduct{id} userErrors{field message} } }""", {"id": ORIGINAL, "t": NEW_TITLE})
        errs = d["productDuplicate"]["userErrors"]
        if errs:
            print("productDuplicate failed: %s" % json.dumps(errs)); return 1
        new_gid = d["productDuplicate"]["newProduct"]["id"]
        print("duplicated -> %s" % new_gid.split("/")[-1])
        time.sleep(3)

    if not apply:
        return 0

    # 3/4. handle, template suffix, tags
    cur = api.gql("query($id:ID!){ product(id:$id){ tags handle templateSuffix status } }",
                  {"id": new_gid})["product"]
    keep = [t for t in cur["tags"] if t not in guard.FORBIDDEN_TAGS]
    d = api.gql("""mutation($p:ProductUpdateInput!){ productUpdate(product:$p){
          product{id handle templateSuffix status tags} userErrors{field message} } }""",
                {"p": {"id": new_gid, "handle": NEW_HANDLE, "templateSuffix": NEW_SUFFIX,
                       "tags": keep, "status": "DRAFT"}})
    errs = d["productUpdate"]["userErrors"]
    if errs:
        print("productUpdate failed: %s" % json.dumps(errs)); return 1
    p = d["productUpdate"]["product"]
    print("handle=%s suffix=%s status=%s tags=%s" % (p["handle"], p["templateSuffix"], p["status"], p["tags"]))

    # 5. leave the manual offer collections
    cols = api.gql("query($id:ID!){ product(id:$id){ collections(first:50){nodes{id handle}} } }",
                   {"id": new_gid})["product"]["collections"]["nodes"]
    for c in cols:
        if c["handle"] in DROP_COLLECTIONS:
            r = api.gql("""mutation($id:ID!,$p:[ID!]!){ collectionRemoveProducts(id:$id, productIds:$p){
                  job{done} userErrors{field message} } }""", {"id": c["id"], "p": [new_gid]})
            print("  removed from %s %s" % (c["handle"], r["collectionRemoveProducts"]["userErrors"] or "ok"))

    # 6. not on the Online Store yet
    pubs = api.gql("""query($id:ID!){ product(id:$id){ resourcePublicationsV2(first:10){
            nodes{isPublished publication{id name}} } } }""", {"id": new_gid})["product"]
    for n in pubs["resourcePublicationsV2"]["nodes"]:
        if n["isPublished"] and n["publication"]["name"] == "Online Store":
            api.gql("""mutation($id:ID!,$p:[PublicationInput!]!){ publishableUnpublish(id:$id, input:$p){
                  userErrors{field message} } }""",
                    {"id": new_gid, "p": [{"publicationId": n["publication"]["id"]}]})
            print("  unpublished from Online Store (re-publish at the approval gate)")

    # 7. the template, in the review theme only
    t = api.gql("""query($id:ID!,$n:[String!]!){ theme(id:$id){ role
          files(first:5, filenames:$n){nodes{filename body{... on OnlineStoreThemeFileBodyText{content}}}} } }""",
                {"id": REVIEW_THEME, "n": [SOURCE_TEMPLATE, NEW_TEMPLATE]})["theme"]
    if t["role"] == "MAIN":
        print("refusing: review theme is MAIN"); return 1
    have = {n["filename"]: n["body"]["content"] for n in t["files"]["nodes"]}
    if NEW_TEMPLATE in have:
        print("  %s already present - left as is" % NEW_TEMPLATE)
    else:
        src = have.get(SOURCE_TEMPLATE)
        if not src:
            print("refusing: %s missing from the review theme" % SOURCE_TEMPLATE); return 1
        r = api.gql("""mutation($id:ID!,$f:[OnlineStoreThemeFilesUpsertFileInput!]!){
              themeFilesUpsert(themeId:$id, files:$f){ upsertedThemeFiles{filename} userErrors{filename message} } }""",
                    {"id": REVIEW_THEME, "f": [{"filename": NEW_TEMPLATE, "body": {"type": "TEXT", "value": src}}]})
        errs = r["themeFilesUpsert"]["userErrors"]
        if errs:
            print("themeFilesUpsert failed: %s" % json.dumps(errs)); return 1
        print("  wrote %s (copied from %s, %d bytes)" % (NEW_TEMPLATE, SOURCE_TEMPLATE, len(src)))

    STATE.parent.mkdir(parents=True, exist_ok=True)
    STATE.write_text(json.dumps({"product": new_gid, "handle": NEW_HANDLE, "suffix": NEW_SUFFIX,
                                 "template": NEW_TEMPLATE, "theme": REVIEW_THEME}, indent=1), encoding="utf-8")

    fails = guard.verify(guard.collect(new_gid), base)
    if fails:
        print("ISOLATION GUARD FAILED after the write")
        for f in fails:
            print("  x " + f)
        return 1
    print("isolation guard OK - original product and tc-pack untouched; new product isolated")
    print("product: %s" % new_gid.split("/")[-1])
    return 0


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--apply", action="store_true")
    raise SystemExit(run(ap.parse_args().apply))
