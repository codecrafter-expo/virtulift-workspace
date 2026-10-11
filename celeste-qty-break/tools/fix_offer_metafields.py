# -*- coding: utf-8 -*-
"""Correct the offer metafields that lie, and the backwards fit cue. DRY RUN by default.

Two defects, one tool, because both are "the data says one thing and checkout does another" and
both land on products and templates that are LIVE.

NOTHING HERE RUNS WITHOUT --write, AND --write ALONE WILL NOT TOUCH AN ACTIVE PRODUCT OR THE
PUBLISHED THEME. The owner has to add --allow-live, per product, after reading the diff.

================================================================================================
DEFECT 1 - BOOTCUT'S OFFER METAFIELDS DESCRIBE AN OFFER IT IS NOT IN
================================================================================================
Product 7844806590515 "Sculpt Pocket Bootcut Legging" ($39.95, ACTIVE, 20 colours).

Established 2026-10-08 from the discount objects and collection membership, not from copy:

  collections                 buy-3-for-99, offer-volume-break   (NOT in buy-2-get-1-free)
  ACTIVE discounts reaching it
      "Buy 2, Save 10%"   DiscountAutomaticBasic  10% at qty >= 2, via collection offer-volume-break
      "Buy 3, Save 20%"   DiscountAutomaticBasic  20% at qty >= 3, via collection offer-volume-break
  discounts targeting collection buy-3-for-99   NONE, at any status. The collection is DEAD -
      7 products, a live page at /collections/buy-3-for-99 titled "Buy 3 for $99", and no discount.
  the Buy-2-Get-1-Free Function ("Buy 2, Get 1 Free (per product)",
      DiscountAutomaticNode/1468850700339) reaches products through buy-2-get-1-free. Bootcut is
      not a member, so no free unit can ever fire on it.

So `custom.offer_family` = "volume" is already RIGHT, and every other offer field still describes
Buy 2 Get 1 Free. `tools/fix_offer_family.py` only ever rewrites offer_family, which is why these
survived it.

Three of the wrong values are visible to a shopper today:
  - /collections/buy-3-for-99 is a reachable page advertising "3 for $99" against a product whose
    real three-unit price is 3 x $39.95 - 20% = **$95.88**. The claim is both unbacked and wrong.
  - the product tag `promo: Mix & Match: 3 For $99` ships in the Klaviyo item payload, so email
    copy can repeat it.
  - the Klaviyo payload's Categories list carries "Buy 3 for $99".
The PDP pill itself is currently safe: `snippets/cl-offer.liquid` derives it from offer_family and
prints "Buy 2, 10% Off | Buy 3, 20% Off". It is the only surface that does. Every other consumer
reads the stale fields directly:
  sections/halara-style-collection-grid.liquid   offer_primary_label x5, offer_secondary_label x5,
                                                 offer_quantity_primary, promo_text x6
  snippets/hl-offer-copy.liquid                  offer_collection x2, offer_quantity_primary
  sections/hl-bag.liquid                         offer_collection x7, promo_text
  sections/hl-quick-data.liquid                  promo_text x3
  sections/header.liquid                         promo_text x3
  snippets/pdp-buy-actions.liquid                pdp_promo_text x2, pdp_promo_collection x2, promo_text x4

================================================================================================
DEFECT 2 - THE BACKWARDS FIT CUE
================================================================================================
"Fits true to size - size up for more compression." A bigger size compresses LESS, and the
sentence contradicts the product's own size chart.

Exhaustive hunt, 2026-10-08. Searched: 476 products' descriptionHtml and all metafields, shop
metafields, every metaobject of every definition, every page, and all 561 / 558 files of both
themes. The backwards sentence is served from exactly ONE place:

    templates/product.buy-2-get-1-free.json
      sections > shopdev_halara_legging_product_page_new_3GeCfY
        > blocks > clx_fit_cue > settings > custom_liquid
      <p class="clx-fit-cue" style="...">Fits true to size &mdash; size up for more compression.</p>

  present on BOTH themes: DEV 146164154419 and LIVE/MAIN 146022301747 (byte-identical).
  reach: 258 products carry templateSuffix "buy-2-get-1-free" - 244 ACTIVE, 12 DRAFT, 2 UNLISTED.
         Among them the plus donor (7988999553075), flare (7847409844275) and bootcut (7844806590515).
  ZERO product metafields carry it. ZERO other theme files carry it in the backwards direction.

Already correct, do not touch:
  templates/product.tc-pack.json       "size down for more compression"  (via push_tc_pack deploy.fit_fix)
  templates/product.tc-pack-plus.json  "size down for more compression"  (DEV only; absent on MAIN)
  snippets/clx-pack-guide.liquid       "Size down for more compression."
  templates/collection.{offer,canvas-sidebar,best-seller-clone,hl-bestsellers}.json
                                       "size up for a relaxed fit, size down for more compression"
Not this defect: three `gymshark_review` metaobject bodies mention sizing up and compression. They
are review prose, not brand copy, and they belong to the fabricated-review problem instead.

================================================================================================
USAGE
================================================================================================
    python tools/fix_offer_metafields.py                        # dry run: every row, before -> after
    python tools/fix_offer_metafields.py --diff                 # the same thing as a pasteable diff
    python tools/fix_offer_metafields.py --write                # applies ONLY to non-ACTIVE products
    python tools/fix_offer_metafields.py --write --allow-live   # OWNER ONLY: writes the live product
    python tools/fix_offer_metafields.py --fit-cue --theme 146164154419            # dry run
    python tools/fix_offer_metafields.py --fit-cue --theme 146164154419 --write    # patch a dev theme
    python tools/fix_offer_metafields.py --rollback audit/data/defects/SNAPSHOT-<ts>.csv

The theme patch REFUSES role=MAIN with no override, like tools/push_one.py. Getting the fix onto
the live theme is a publish-class change: patch a copy, send the preview URL, let the owner push.
"""
import argparse
import csv
import json
import os
import re
import sys
from datetime import datetime

sys.path.insert(0, os.path.join(os.path.expanduser("~"), "OneDrive", "Desktop",
                                "celeste-pdp-rebuild", "tools"))
from shopify_api import gql  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
DEFECTS = os.path.join(ROOT, "audit", "data", "defects")

DEV_THEME = "146164154419"
MAIN_THEME = "146022301747"

BOOTCUT = 7844806590515

# The canonical label for the volume family, copied verbatim from snippets/cl-offer.liquid so this
# script and the theme can never disagree about what a volume product says.
VOLUME_LABEL = "Buy 2, 10% Off | Buy 3, 20% Off"
VOLUME_PRIMARY = "Buy 2, Save 10%"      # the ACTIVE discount's own title
VOLUME_SECONDARY = "Buy 3, Save 20%"    # the ACTIVE discount's own title
VOLUME_COLLECTION_HANDLE = "offer-volume-break"

FIT_WRONG = "size up for more compression"
FIT_RIGHT = "size down for more compression"
FIT_TEMPLATE = "templates/product.buy-2-get-1-free.json"

# ------------------------------------------------------------------------------ the planned fixes
# Each row: (namespace, key, type, current, correct, why). `correct=None` means DELETE the
# metafield - the right answer for a field with no live consumer that can only go stale again.
VOLUME_FIXES = [
    ("custom", "offer_type", "list.single_line_text_field",
     '["buy_x_get_y"]', None,
     "DELETE. The two ACTIVE discounts are percentage-off-at-quantity, so buy_x_get_y is false - "
     "no free unit can fire, because the product is not in buy-2-get-1-free. The store only uses "
     "two values for this field, 'buy_x_get_y' (203 products) and 'bundle_price' (37), and a "
     "percentage volume break is neither; no theme file on MAIN reads the field at all. Writing an "
     "invented third term would put a word in the data that nothing understands, so the honest fix "
     "is to clear it. Add a real vocabulary term the day a surface needs one. The snapshot restores it."),
    ("custom", "offer_primary_label", "list.single_line_text_field",
     '["Buy 2 Get 1 free"]', '["%s"]' % VOLUME_PRIMARY,
     "the ACTIVE discount's own title at the first tier (10% at qty 2)"),
    ("custom", "offer_secondary_label", "single_line_text_field",
     "Buy 4 Get 2 Free", VOLUME_SECONDARY,
     "the ACTIVE discount's own title at the second tier (20% at qty 3). There is no 4/6 tier: "
     "'Buy 4+, Save 20%' is EXPIRED"),
    ("custom", "offer_quantity_primary", "number_integer",
     "3", "2",
     "first tier fires at qty >= 2, not 3"),
    ("custom", "offer_quantity_secondary", "number_integer",
     "6", "3",
     "second tier fires at qty >= 3, not 6"),
    ("custom", "offer_collection", "collection_reference",
     "gid://shopify/Collection/300378521651  (buy-3-for-99)", "@offer-volume-break",
     "buy-3-for-99 has no discount at any status - it is a dead collection with a live page. "
     "The collection that actually carries the discount is offer-volume-break"),
    ("custom", "pdp_promo_collection", "collection_reference",
     "gid://shopify/Collection/300378521651  (buy-3-for-99)", "@offer-volume-break",
     "same dead collection; this is what the promo pill links to"),
    ("custom", "promo_text", "single_line_text_field",
     "Mix & Match: 3 For $99", VOLUME_LABEL,
     "three units really cost 3 x $39.95 - 20% = $95.88, and no '3 for $99' discount exists. "
     "A price claim with no discount behind it is the defect cl-offer.liquid was written to kill"),
    ("custom", "pdp_promo_text", "single_line_text_field",
     "Mix & Match: 3 For $99", VOLUME_LABEL,
     "same false price claim on the PDP field"),
    ("custom", "promo_text_short", "list.single_line_text_field",
     '["Buy 2 Get 1 free"]', '["%s"]' % VOLUME_LABEL,
     "still describes B2G1F; no theme file on MAIN reads it today, so it is a latent lie"),
]

# Not metafields, so this tool cannot fix them. Printed so they travel with the diff.
BOOTCUT_OUT_OF_SCOPE = [
    ("collection membership", "buy-3-for-99",
     "bootcut is a member of a dead offer collection whose page is live at "
     "/collections/buy-3-for-99 and advertises '3 for $99'. Remove bootcut (and review the other "
     "6 members), or unpublish the collection. Needs a collection write - owner."),
    ("product tag", "promo: Mix & Match: 3 For $99",
     "ships in the Klaviyo item payload on every bootcut page view, so email copy can repeat the "
     "false price. Needs a product tag write on a LIVE product - owner."),
    ("inventory", "totalInventory = -4",
     "a silhouette chip or family card pointing at bootcut renders Sold Out. Not a copy defect, "
     "but it lands on the same card - owner."),
]


# ------------------------------------------------------------------------------ helpers
def resolve_collection(handle):
    q = """query($h:String!){ collectionByHandle(handle:$h){ id handle title productsCount{count} } }"""
    c = gql(q, {"h": handle})["collectionByHandle"]
    if not c:
        raise SystemExit("collection not found: " + handle)
    return c


def read_product(pid):
    q = """query($id:ID!){ product(id:$id){ id legacyResourceId handle title status
      totalInventory tags
      collections(first:50){ nodes{ handle title } }
      metafields(first:150){ nodes{ namespace key type value } } } }"""
    d = gql(q, {"id": "gid://shopify/Product/%d" % pid})["product"]
    if not d:
        raise SystemExit("no such product: %s" % pid)
    d["_mf"] = {"%s.%s" % (n["namespace"], n["key"]): n for n in d["metafields"]["nodes"]}
    d["legacyResourceId"] = int(d["legacyResourceId"])
    return d


def active_discounts_for(product):
    """The ACTIVE automatic discounts that actually reach this product. Proof, not copy."""
    q = """query($cursor:String){ automaticDiscountNodes(first:50, after:$cursor){
      pageInfo{hasNextPage endCursor} nodes{ id automaticDiscount{ __typename
        ... on DiscountAutomaticBasic{ title status
            minimumRequirement{ ... on DiscountMinimumQuantity{ greaterThanOrEqualToQuantity } }
            customerGets{ value{ ... on DiscountPercentage{ percentage }
                                 ... on DiscountAmount{ amount{ amount } appliesOnEachItem } }
              items{ ... on DiscountCollections{ collections(first:25){ nodes{ handle } } }
                     ... on DiscountProducts{ products(first:25){ nodes{ handle } } }
                     ... on AllDiscountItems{ allItems } } } }
        ... on DiscountAutomaticBxgy{ title status
            customerBuys{ items{ ... on DiscountCollections{ collections(first:25){ nodes{ handle } } }
                                 ... on DiscountProducts{ products(first:25){ nodes{ handle } } }
                                 ... on AllDiscountItems{ allItems } } } }
        ... on DiscountAutomaticApp{ title status appDiscountType{ functionId title } } } } } }"""
    mine = set(c["handle"] for c in product["collections"]["nodes"])
    handle = product["handle"]
    out, cur = [], None
    while True:
        d = gql(q, {"cursor": cur})["automaticDiscountNodes"]
        for n in d["nodes"]:
            x = n["automaticDiscount"] or {}
            if x.get("status") != "ACTIVE":
                continue
            if x["__typename"] == "DiscountAutomaticApp":
                # A Shopify Function. Its per-product coverage lives in the app's own config, not in
                # the discount object, so the Admin API CANNOT tell us whether it reaches this
                # product - listing queries lie about exactly this (the native BXGY reads EXPIRED
                # while "Buy 2, Get 1 Free (per product)" is what actually fires). Report it as
                # unresolved rather than silently printing NONE.
                out.append({"title": x.get("title"), "type": "FUNCTION",
                            "percentage": None, "amount": None, "min_qty": "?",
                            "function_id": (x.get("appDiscountType") or {}).get("functionId"),
                            "via": "function config - NOT readable here; prove with a real cart"})
                continue
            node = x.get("customerGets") or x.get("customerBuys") or {}
            it = node.get("items") or {}
            cols = [c["handle"] for c in ((it.get("collections") or {}).get("nodes") or [])]
            prods = [p["handle"] for p in ((it.get("products") or {}).get("nodes") or [])]
            if not (it.get("allItems") or handle in prods or (mine & set(cols))):
                continue
            val = (node.get("value") or {})
            mr = x.get("minimumRequirement") or {}
            out.append({"title": x.get("title"), "type": x["__typename"],
                        "percentage": val.get("percentage"),
                        "amount": (val.get("amount") or {}).get("amount"),
                        "min_qty": mr.get("greaterThanOrEqualToQuantity"),
                        "via": "allItems" if it.get("allItems") else (cols or prods)})
        if not d["pageInfo"]["hasNextPage"]:
            break
        cur = d["pageInfo"]["endCursor"]
    return out


def snapshot(rows):
    os.makedirs(DEFECTS, exist_ok=True)
    path = os.path.join(DEFECTS, "SNAPSHOT-offer-metafields-%s.csv"
                        % datetime.now().strftime("%Y%m%d-%H%M%S"))
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["product_id", "namespace", "key", "type", "old_value", "new_value"])
        for r in rows:
            w.writerow([r["product_id"], r["namespace"], r["key"], r["type"],
                        r["old_value"] if r["old_value"] is not None else "",
                        r["new_value"] if r["new_value"] is not None else "__DELETE__"])
    return path


# ------------------------------------------------------------------------------ defect 1
def plan_offer_fixes(pid):
    p = read_product(pid)
    disc = active_discounts_for(p)
    cols = sorted(c["handle"] for c in p["collections"]["nodes"])
    print("=" * 100)
    print("PRODUCT %d  %s" % (p["legacyResourceId"], p["handle"]))
    print("  title      %s" % p["title"])
    print("  status     %s   totalInventory %s" % (p["status"], p["totalInventory"]))
    print("  collections %s" % ", ".join(cols))
    print("  ACTIVE discounts that reach it (read from the discount objects):")
    if not disc:
        print("     NONE")
    for d in disc:
        if d["type"] == "FUNCTION":
            print("     %-34s FUNCTION  %s" % (d["title"], d["via"]))
            continue
        unit = ("%g%%" % (float(d["percentage"]) * 100)) if d["percentage"] else ("$" + str(d["amount"]))
        print("     %-34s %-6s at qty >= %-3s  via %s" % (d["title"], unit, d["min_qty"], d["via"]))
    in_volume = VOLUME_COLLECTION_HANDLE in cols
    via_volume = any(d["type"] != "FUNCTION"
                     and VOLUME_COLLECTION_HANDLE in (d["via"] if isinstance(d["via"], list) else [d["via"]])
                     for d in disc)
    if "buy-3-for-99" in cols:
        print("  !! member of buy-3-for-99 - a DEAD collection: no discount targets it at any status,")
        print("     and /collections/buy-3-for-99 is a live page advertising '3 for $99'.")
    if not (in_volume and via_volume):
        raise SystemExit(
            "\nREFUSED: this plan only describes the VOLUME family (offer-volume-break: "
            "10%% at qty 2, 20%% at qty 3).\n"
            "  product %d is %sin offer-volume-break and the volume discounts %s reach it.\n"
            "  Measure this product's real offer first - run --cohort to see the classes, or read\n"
            "  the discount objects - and never reuse these values on a different family.\n"
            % (p["legacyResourceId"], "" if in_volume else "NOT ",
               "do" if via_volume else "do NOT"))
    print()

    vol = resolve_collection(VOLUME_COLLECTION_HANDLE)
    rows = []
    for ns, key, mtype, expect_cur, correct, why in VOLUME_FIXES:
        full = "%s.%s" % (ns, key)
        cur_node = p["_mf"].get(full)
        cur_val = cur_node["value"] if cur_node else None
        new_val = correct
        if correct and correct.startswith("@"):
            new_val = vol["id"]
        rows.append({"product_id": p["legacyResourceId"], "namespace": ns, "key": key,
                     "type": (cur_node or {}).get("type") or mtype,
                     "old_value": cur_val, "new_value": new_val,
                     "documented_current": expect_cur, "why": why,
                     "drifted": cur_val is not None and expect_cur.split("  ")[0] != cur_val})
    return p, rows


OFFER_COLLECTIONS = {"buy-2-get-1-free": "b2g1f", "offer-volume-break": "volume",
                     "tc-ladder-leggings-core": "pack",
                     "offer-2for59-3495": "pack59", "offer-2for59-3995": "pack59",
                     "offer-2for69-3995": "pack69", "offer-2for69-4495": "pack69"}


def cohort(json_out=None):
    """Read-only census: how many products carry an offer label their offer cannot honour.

    Bootcut is not a special case. It is one member of a class, and fixing one product leaves the
    rest of the class lying. Run this before deciding what to approve.
    """
    q = """query($cursor:String){ products(first:150, after:$cursor){
      pageInfo{hasNextPage endCursor}
      nodes{ legacyResourceId handle title status
        collections(first:50){ nodes{ handle } }
        metafields(first:150){ nodes{ namespace key value } } } } }"""
    cur, rows = None, []
    while True:
        d = gql(q, {"cursor": cur})["products"]
        for pr in d["nodes"]:
            mf = {n["key"]: n["value"] for n in pr["metafields"]["nodes"] if n["namespace"] == "custom"}
            cols = [c["handle"] for c in pr["collections"]["nodes"]]
            fams = sorted(set(OFFER_COLLECTIONS[c] for c in cols if c in OFFER_COLLECTIONS))
            rows.append({"id": int(pr["legacyResourceId"]), "handle": pr["handle"],
                         "title": pr["title"], "status": pr["status"],
                         "offer_collections": [c for c in cols if c in OFFER_COLLECTIONS],
                         "in_dead_buy_3_for_99": "buy-3-for-99" in cols,
                         "truth_family": fams[0] if len(fams) == 1 else (fams or None),
                         "offer_family": mf.get("offer_family"),
                         "offer_primary_label": mf.get("offer_primary_label"),
                         "offer_secondary_label": mf.get("offer_secondary_label"),
                         "offer_quantity_primary": mf.get("offer_quantity_primary"),
                         "offer_quantity_secondary": mf.get("offer_quantity_secondary"),
                         "offer_type": mf.get("offer_type"),
                         "offer_collection": mf.get("offer_collection"),
                         "promo_text": mf.get("promo_text"),
                         "pdp_promo_text": mf.get("pdp_promo_text"),
                         "promo_text_short": mf.get("promo_text_short")})
        if not d["pageInfo"]["hasNextPage"]:
            break
        cur = d["pageInfo"]["endCursor"]

    def act(rs):
        return sum(1 for r in rs if r["status"] == "ACTIVE")

    vol_label = [r for r in rows if r["truth_family"] == "volume"
                 and r["offer_primary_label"] == '["Buy 2 Get 1 free"]']
    vol_sec = [r for r in rows if r["truth_family"] == "volume"
               and r["offer_secondary_label"] == "Buy 4 Get 2 Free"]
    vol_qty = [r for r in rows if r["truth_family"] == "volume"
               and (r["offer_quantity_primary"] == "3" or r["offer_quantity_secondary"] == "6")]
    dead = [r for r in rows if r["in_dead_buy_3_for_99"]]
    claim99 = [r for r in rows if "3 For $99" in ((r["promo_text"] or "") + (r["pdp_promo_text"] or ""))]
    fam_drift = [r for r in rows if isinstance(r["truth_family"], str)
                 and r["offer_family"] not in (None, r["truth_family"])]

    buckets = [
        ("volume products whose offer_primary_label still says 'Buy 2 Get 1 free'", vol_label),
        ("volume products whose offer_secondary_label still says 'Buy 4 Get 2 Free'", vol_sec),
        ("volume products whose offer quantities still say 3 / 6 instead of 2 / 3", vol_qty),
        ("members of the DEAD buy-3-for-99 collection", dead),
        ("products whose promo copy claims '3 For $99'", claim99),
        ("products whose offer_family disagrees with collection membership", fam_drift),
    ]
    print("=" * 100)
    print("OFFER-COPY COHORT CENSUS  (%d products read)  - read-only, nothing is written" % len(rows))
    print("=" * 100)
    for name, rs in buckets:
        print("%4d (%3d ACTIVE)  %s" % (len(rs), act(rs), name))
    print()
    print("The DEAD buy-3-for-99 collection, in full - /collections/buy-3-for-99 is a live page:")
    for r in dead:
        print("   %-14d %-9s %-62s family=%s promo=%r"
              % (r["id"], r["status"], r["handle"][:62], r["offer_family"], r["promo_text"]))
    print()
    print("Every product claiming '3 For $99':")
    for r in claim99:
        print("   %-14d %-9s %s" % (r["id"], r["status"], r["handle"][:70]))
    print()
    print("Bootcut 7844806590515 sits in five of these six buckets. Fixing it alone leaves the rest")
    print("of the class lying, so approve the class, not the one product.")
    if json_out:
        os.makedirs(os.path.dirname(json_out), exist_ok=True)
        with open(json_out, "w", encoding="utf-8") as f:
            json.dump({"counts": {n: {"total": len(rs), "active": act(rs),
                                      "ids": [r["id"] for r in rs]} for n, rs in buckets},
                       "products": rows}, f, indent=1, ensure_ascii=False)
        print("\nwrote %s" % json_out)
    return rows


_COL_NAMES = {}


def _label(v):
    """Print a collection_reference as gid + handle, everything else verbatim."""
    if v is None:
        return "(absent / delete)"
    if v.startswith("gid://shopify/Collection/"):
        h = _COL_NAMES.get(v)
        if h is None:
            try:
                c = gql("""query($id:ID!){ collection(id:$id){ handle title } }""", {"id": v})["collection"]
                h = "%s  %r" % (c["handle"], c["title"]) if c else "(collection not found)"
            except Exception as e:
                h = "(lookup failed: %s)" % str(e)[:60]
            _COL_NAMES[v] = h
        return "%s   -> %s" % (v, h)
    return v


def print_offer_plan(p, rows, as_diff=False):
    changed = [r for r in rows if r["old_value"] != r["new_value"]]
    if as_diff:
        print("--- a/product/%s/metafields" % p["legacyResourceId"])
        print("+++ b/product/%s/metafields" % p["legacyResourceId"])
        for r in changed:
            print("@@ custom.%s @@" % r["key"])
            print("-%s" % (r["old_value"] if r["old_value"] is not None else "(absent)"))
            print("+%s" % (r["new_value"] if r["new_value"] is not None else "(delete)"))
        return changed
    print("-" * 100)
    for r in rows:
        mark = "*" if r["old_value"] != r["new_value"] else " "
        print("%s custom.%s   (%s)" % (mark, r["key"], r["type"]))
        print("      now     %s" % _label(r["old_value"]))
        print("      correct %s" % _label(r["new_value"]))
        print("      why     %s" % r["why"])
        if r["drifted"]:
            print("      !! DRIFT: the value on the store is not what this tool documented "
                  "(%r). Re-read before writing." % r["documented_current"])
    print("\n%d of %d fields need a write." % (len(changed), len(rows)))
    print("\nNOT A METAFIELD - cannot be fixed by this tool:")
    for kind, what, why in BOOTCUT_OUT_OF_SCOPE:
        print("  [%s] %s\n      %s" % (kind, what, why))
    return changed


def write_offer_fixes(p, changed, allow_live):
    if p["status"] == "ACTIVE" and not allow_live:
        raise SystemExit(
            "\nREFUSED: product %d is ACTIVE - a live customer-facing PDP.\n"
            "  Read the plan above, then re-run with --write --allow-live if you are the owner.\n"
            % p["legacyResourceId"])
    if not changed:
        print("nothing to write")
        return
    snap = snapshot(changed)
    print("snapshot: %s" % snap)
    sets = [{"ownerId": p["id"], "namespace": r["namespace"], "key": r["key"],
             "type": r["type"], "value": r["new_value"]}
            for r in changed if r["new_value"] is not None]
    dels = [{"ownerId": p["id"], "namespace": r["namespace"], "key": r["key"]}
            for r in changed if r["new_value"] is None]
    if sets:
        m = """mutation($mf:[MetafieldsSetInput!]!){ metafieldsSet(metafields:$mf){
          metafields{ namespace key value } userErrors{ field message } } }"""
        r = gql(m, {"mf": sets})["metafieldsSet"]
        if r["userErrors"]:
            raise SystemExit("metafieldsSet FAILED: " + json.dumps(r["userErrors"]))
        print("wrote %d metafields" % len(r["metafields"]))
    if dels:
        m = """mutation($mf:[MetafieldIdentifierInput!]!){ metafieldsDelete(metafields:$mf){
          deletedMetafields{ key } userErrors{ field message } } }"""
        r = gql(m, {"mf": dels})["metafieldsDelete"]
        if r["userErrors"]:
            raise SystemExit("metafieldsDelete FAILED: " + json.dumps(r["userErrors"]))
        print("deleted %d metafields" % len(r["deletedMetafields"]))
    back = read_product(p["legacyResourceId"])
    bad = [r["key"] for r in changed
           if (back["_mf"].get("custom." + r["key"]) or {}).get("value") != r["new_value"]]
    print("read-back mismatch: %s" % (bad or "none"))


def rollback(path):
    rows = list(csv.DictReader(open(path, encoding="utf-8")))
    by_pid = {}
    for r in rows:
        by_pid.setdefault(r["product_id"], []).append(r)
    for pid, rs in by_pid.items():
        gid = "gid://shopify/Product/%s" % pid
        sets = [{"ownerId": gid, "namespace": r["namespace"], "key": r["key"],
                 "type": r["type"], "value": r["old_value"]} for r in rs if r["old_value"]]
        dels = [{"ownerId": gid, "namespace": r["namespace"], "key": r["key"]}
                for r in rs if not r["old_value"]]
        if sets:
            m = """mutation($mf:[MetafieldsSetInput!]!){ metafieldsSet(metafields:$mf){
              metafields{ key } userErrors{ field message } } }"""
            out = gql(m, {"mf": sets})["metafieldsSet"]
            if out["userErrors"]:
                raise SystemExit("rollback FAILED: " + json.dumps(out["userErrors"]))
        if dels:
            m = """mutation($mf:[MetafieldIdentifierInput!]!){ metafieldsDelete(metafields:$mf){
              deletedMetafields{ key } userErrors{ field message } } }"""
            gql(m, {"mf": dels})
        print("restored %d fields on product %s" % (len(rs), pid))


# ------------------------------------------------------------------------------ defect 2
def theme_file(theme_id, filename):
    q = """query($id:ID!,$n:[String!]){ theme(id:$id){ id name role
      files(filenames:$n, first:3){ nodes{ filename size
        body{ ... on OnlineStoreThemeFileBodyText{ content } } } } } }"""
    t = gql(q, {"id": "gid://shopify/OnlineStoreTheme/%s" % theme_id, "n": [filename]})["theme"]
    if not t:
        raise SystemExit("no such theme: %s" % theme_id)
    nodes = t["files"]["nodes"]
    body = (nodes[0]["body"] or {}).get("content") if nodes else None
    return t, body


def plan_fit_cue(theme_id, write):
    t, body = theme_file(theme_id, FIT_TEMPLATE)
    print("=" * 100)
    print("THEME %s  role=%s  name=%r" % (theme_id, t["role"], t["name"]))
    print("FILE  %s" % FIT_TEMPLATE)
    if body is None:
        print("  file absent on this theme - nothing to do")
        return
    n = body.lower().count(FIT_WRONG)
    print("  occurrences of %r: %d" % (FIT_WRONG, n))
    if n == 0:
        print("  already correct (or the wording moved) - nothing to do")
        return
    data = json.loads(re.sub(r"/\*.*?\*/", "", body, flags=re.S))
    touched = []
    for sid, sec in (data.get("sections") or {}).items():
        for bid, blk in (sec.get("blocks") or {}).items():
            liq = ((blk.get("settings") or {}).get("custom_liquid") or "")
            if FIT_WRONG in liq:
                new = liq.replace(FIT_WRONG, FIT_RIGHT)
                touched.append({"section": sid, "block": bid, "old": liq, "new": new})
                blk["settings"]["custom_liquid"] = new
    if len(touched) != n:
        raise SystemExit("expected %d custom_liquid blocks to carry the string, patched %d - "
                         "the wording moved. Re-locate it before writing." % (n, len(touched)))
    for tc in touched:
        print("\n  sections > %s > blocks > %s > settings > custom_liquid" % (tc["section"], tc["block"]))
        print("  - %s" % tc["old"].strip())
        print("  + %s" % tc["new"].strip())
    print("\n  reach: every product whose templateSuffix is 'buy-2-get-1-free'")
    print("         measured 2026-10-08: 258 products, 244 of them ACTIVE.")
    if t["role"] == "MAIN":
        print("\nREFUSED: %s is the PUBLISHED theme. There is no override.\n"
              "  Patch a copy, send the owner the preview URL, and let them publish." % theme_id)
        return
    if not write:
        print("\n  DRY RUN - pass --write to patch this unpublished theme.")
        return
    out = json.dumps(data, indent=2, ensure_ascii=False) + "\n"
    m = """mutation($id:ID!,$files:[OnlineStoreThemeFilesUpsertFileInput!]!){
      themeFilesUpsert(themeId:$id, files:$files){ upsertedThemeFiles{ filename }
        userErrors{ filename message } } }"""
    r = gql(m, {"id": t["id"],
                "files": [{"filename": FIT_TEMPLATE, "body": {"type": "TEXT", "value": out}}]})
    r = r["themeFilesUpsert"]
    if r["userErrors"]:
        raise SystemExit("UPSERT FAILED: " + json.dumps(r["userErrors"]))
    _t2, back = theme_file(theme_id, FIT_TEMPLATE)
    ok = FIT_WRONG not in (back or "").lower() and FIT_RIGHT in (back or "")
    print("  patched %s  read-back correct = %s" % (FIT_TEMPLATE, ok))
    if not ok:
        raise SystemExit("READ-BACK MISMATCH")


# ------------------------------------------------------------------------------ main
def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0],
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--product", type=int, default=BOOTCUT, help="product to correct (default bootcut)")
    ap.add_argument("--fit-cue", action="store_true", help="work the fit-cue template patch instead")
    ap.add_argument("--theme", default=DEV_THEME, help="theme for --fit-cue (MAIN is refused)")
    ap.add_argument("--write", action="store_true")
    ap.add_argument("--allow-live", action="store_true",
                    help="second gate: permits a write to an ACTIVE product. Owner only.")
    ap.add_argument("--diff", action="store_true", help="print as a unified-ish diff and exit")
    ap.add_argument("--rollback", help="restore from a SNAPSHOT csv")
    ap.add_argument("--cohort", action="store_true",
                    help="read-only census of every product in the same defect class")
    args = ap.parse_args()

    if args.rollback:
        rollback(args.rollback)
        return
    if args.cohort:
        cohort(os.path.join(DEFECTS, "offer_cohorts.json"))
        return
    if args.fit_cue:
        plan_fit_cue(args.theme, args.write)
        return

    p, rows = plan_offer_fixes(args.product)
    changed = print_offer_plan(p, rows, as_diff=args.diff)
    if args.diff:
        return
    if not args.write:
        print("\nDRY RUN. Nothing was written.")
        if p["status"] == "ACTIVE":
            print("This is an ACTIVE product: --write alone will still refuse it. "
                  "The owner adds --allow-live.")
        return
    write_offer_fixes(p, changed, args.allow_live)


if __name__ == "__main__":
    main()
