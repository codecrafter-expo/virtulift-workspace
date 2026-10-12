"""Hand the mix-and-match build over from the old working copy to the isolated product, then
retire the working copy.

The order matters. 8007036370995 is not just a stray duplicate - it is the legging in the
Function's eligible set, in catalog.json, in the QA scripts and in the discount tests. Retiring
it first would leave the whole staged build pointing at a product nobody can buy, so every
reference is migrated to 8009188376627 before the old product is touched.

    python tools/retire_working_copy.py            # dry run
    python tools/retire_working_copy.py --apply

The new product is set to UNLISTED rather than ACTIVE. That is the posture the ORIGINAL pack
product already uses: reachable by direct URL (so the preview and QA work) but kept out of
search, collections and the sitemap. It is what makes the page previewable without recreating
the crawlable-duplicate problem we are retiring the working copy to solve.

The working copy goes to DRAFT and is unpublished from the Online Store. Nothing is deleted, so
this is reversible.

NOTE: the deployed Function still carries the old product id in its eligible set. This script
only updates source. The new product cannot price bundles correctly until the Function is
redeployed - that remains a separate, gated step.
"""
import argparse, json, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPO = ROOT.parents[1]
sys.path.insert(0, r"C:\Users\keita\OneDrive\Desktop\celeste-pdp-rebuild\tools")
sys.path.insert(0, str(ROOT / "tools"))
import shopify_api as api
import isolation_guard as guard

api.API_VERSION = "2025-10"

OLD = "8007036370995"
NEW = "8009188376627"
OLD_GID = "gid://shopify/Product/" + OLD
NEW_GID = "gid://shopify/Product/" + NEW

# Every file that names the old product as the bundle's legging. Markdown is excluded on
# purpose: the plan and the review notes are a record of what was true when written.
TOUCH = [
    "celeste-checkout-functions/extensions/celeste-b2g1f-per-product/src/mixmatch.mjs",
    "celeste-qty-break/mixmatch/checkout/mixmatch.mjs",
    "celeste-qty-break/mixmatch/checkout/mixmatch.test.mjs",
    "celeste-qty-break/mixmatch/checkout/fixture-five.json",
    "celeste-qty-break/mixmatch/catalog.json",
    "celeste-qty-break/mixmatch/qa_cart.py",
    "celeste-qty-break/mixmatch/qa_checkout.py",
    "celeste-qty-break/mixmatch/qa_completion.py",
]


def migrate_sources(apply):
    changed = []
    for rel in TOUCH:
        p = REPO / rel
        if not p.exists():
            print("  ! missing %s" % rel); continue
        raw = p.read_bytes()
        text = raw.decode("utf-8")
        if OLD not in text:
            continue
        n = text.count(OLD)
        if apply:
            p.write_bytes(text.replace(OLD, NEW).encode("utf-8"))
        changed.append((rel, n))
    for rel, n in changed:
        print("  %s %-78s %d reference(s)" % ("rewrote" if apply else "would rewrite", rel, n))
    return changed


def catalog_title(apply):
    """catalog.json also carries the old product's title and handle."""
    p = REPO / "celeste-qty-break/mixmatch/catalog.json"
    rows = json.loads(p.read_text(encoding="utf-8"))
    d = api.gql("query($id:ID!){product(id:$id){title handle}}", {"id": NEW_GID})["product"]
    for r in rows:
        if r["id"] == NEW_GID:
            if r["title"] != d["title"] or r["handle"] != d["handle"]:
                print("  %s catalog.json title/handle -> %r / %s"
                      % ("set" if apply else "would set", d["title"], d["handle"]))
                r["title"], r["handle"] = d["title"], d["handle"]
    if apply:
        p.write_text(json.dumps(rows, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def set_status(gid, status, apply):
    cur = api.gql("query($id:ID!){product(id:$id){status handle}}", {"id": gid})["product"]
    if cur["status"] == status:
        print("  %s already %s" % (cur["handle"][:46], status)); return True
    if not apply:
        print("  would set %s: %s -> %s" % (cur["handle"][:46], cur["status"], status)); return True
    d = api.gql("""mutation($p:ProductUpdateInput!){productUpdate(product:$p){
          product{status handle} userErrors{field message}}}""", {"p": {"id": gid, "status": status}})
    errs = d["productUpdate"]["userErrors"]
    if errs:
        print("  productUpdate failed: %s" % json.dumps(errs)); return False
    print("  %s: -> %s" % (d["productUpdate"]["product"]["handle"][:46], d["productUpdate"]["product"]["status"]))
    return True


def online_store(gid, want_published, apply):
    d = api.gql("""query($id:ID!){product(id:$id){handle resourcePublicationsV2(first:10){
          nodes{isPublished publication{id name}}}}}""", {"id": gid})["product"]
    node = next((n for n in d["resourcePublicationsV2"]["nodes"]
                 if n["publication"]["name"] == "Online Store"), None)
    is_pub = bool(node and node["isPublished"])
    if is_pub == want_published:
        print("  %s Online Store already %s" % (d["handle"][:46], "published" if is_pub else "unpublished"))
        return True
    if not apply:
        print("  would %s %s on the Online Store"
              % ("publish" if want_published else "unpublish", d["handle"][:46])); return True
    if want_published:
        pubs = api.gql("""{publications(first:20){nodes{id name}}}""")["publications"]["nodes"]
        pid = next(p["id"] for p in pubs if p["name"] == "Online Store")
        m = "publishablePublish"
    else:
        pid = node["publication"]["id"]
        m = "publishableUnpublish"
    r = api.gql("""mutation($id:ID!,$p:[PublicationInput!]!){ %s(id:$id, input:$p){
          userErrors{field message}}}""" % m, {"id": gid, "p": [{"publicationId": pid}]})
    errs = r[m]["userErrors"]
    if errs:
        print("  %s failed: %s" % (m, json.dumps(errs))); return False
    print("  %s: Online Store %s" % (d["handle"][:46], "published" if want_published else "unpublished"))
    return True


def main(apply):
    base = json.loads(guard.BASELINE.read_text(encoding="utf-8"))
    fails = guard.verify(guard.collect(), base)
    if fails:
        print("refusing: isolation guard is already failing")
        for f in fails:
            print("  x " + f)
        return 1

    print("1. migrate source references %s -> %s" % (OLD, NEW))
    migrate_sources(apply)
    catalog_title(apply)

    print("2. new product takes over (UNLISTED + on the Online Store, like the original)")
    if not set_status(NEW_GID, "UNLISTED", apply): return 1
    if not online_store(NEW_GID, True, apply): return 1

    print("3. retire the working copy")
    if not set_status(OLD_GID, "DRAFT", apply): return 1
    if not online_store(OLD_GID, False, apply): return 1

    if apply:
        fails = guard.verify(guard.collect(NEW_GID), base)
        if fails:
            print("ISOLATION GUARD FAILED after the handover")
            for f in fails:
                print("  x " + f)
            return 1
        print("isolation guard OK")
        print("\nREMINDER: the deployed Function still lists %s. The new product cannot price"
              "\nbundles until the Function is redeployed - a separate, gated step." % OLD)
    return 0


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--apply", action="store_true")
    raise SystemExit(main(ap.parse_args().apply))
