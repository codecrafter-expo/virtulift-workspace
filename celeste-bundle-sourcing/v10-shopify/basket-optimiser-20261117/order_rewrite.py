"""Rewrite a customer order IN PLACE so its lines are the supplier basket.

    python -I order_rewrite.py screenshot-order.json

**This module sends nothing.** It builds the Shopify order-edit mutation
sequence and prints it. Committing an edit to a real order is a separate,
deliberate step.

The point of this route
-----------------------
One order, not two. The customer's order is rewritten so its line items ARE what
should be bought, then AutoDS reads that single order. Nothing is double counted
because nothing is duplicated: there is no second order to exclude from revenue,
AOV or conversion.

    before   4x UltraSculpt Leggings  (Black, Volcanic Ash, Carbon, Carbon)
    after    1x Black single + 1x Volcanic Ash single + 1x Carbon 2-pack
             3 lines, $34.97 to buy instead of $39.96

BASKET-BOOK.csv is the authority
--------------------------------
The basket is READ from the committed book, keyed on (Tier, Size, ColourSet),
not recomputed on the fly. The book is the artefact that was reviewed; computing
fresh at order time would let a catalogue edit change what ships without anyone
having looked at it.

As a guard the live optimiser is run anyway and the two are compared. **If they
disagree the rewrite is refused**, because a disagreement means the book is stale
relative to the catalogue and neither answer can be trusted.

Money
-----
An order edit that changes the total leaves the customer owing a balance or due
a refund. So the added lines are discounted to reproduce EXACTLY the net the
customer already paid for the lines being removed, to the cent, with the last
line absorbing the rounding remainder.

The automatic bundle discount does not survive this: the pack and mirror
products are not in the offer collection, so no automatic discount applies to
them. All of the money has to come from the explicit per-line discounts computed
here. That is why the arithmetic is reproduced and asserted rather than assumed.
"""
import collections, csv, json, os, re, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import catalog as C
import order_to_basket as O
import resolve_basket as R

HERE = os.path.dirname(os.path.abspath(__file__))

# Keyed "ASIN|SIZE", not ASIN. Since the fulfilment products were rebuilt to
# carry the CUSTOMER's sizes, one supplier band fans out across several
# variants - B0CBS1RSBD serves XS, S and M; B0CBT9R4FM serves 2XL, 3XL and 4XL -
# and 84 of the 117 ASINs in use are like that. Keying on ASIN alone picks
# whichever variant happens to be first, so an order for M could be rewritten to
# a line reading XS. That is the defect the renaming work existed to prevent, so
# the size is part of the key and `lookup()` refuses rather than guessing.
with open(os.path.join(HERE, "VARIANT-INDEX.json"), encoding="utf-8") as _f:
    INDEX = json.load(_f)


def lookup(asin, size):
    """The variant for this ASIN AT THIS SIZE, or None. Never a near-miss."""
    return INDEX.get("%s|%s" % (asin, size))


def load_book():
    """(Tier, Size, ColourSet) -> row, from the committed book."""
    out = {}
    with open(os.path.join(HERE, "BASKET-BOOK.csv"), encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            out[(r["Tier"], r["Size"], r["ColourSet"])] = r
    return out


BOOK = load_book()


def parse_basket(cell):
    """'1x 2x Carbon [B0GYX635G9] | ...' -> [(qty, item, asin), ...]"""
    out = []
    for part in cell.split("|"):
        m = re.match(r"\s*(\d+)x\s+(.+?)\s+\[([A-Z0-9]+)\]\s*$", part)
        if m:
            out.append((int(m.group(1)), m.group(2), m.group(3)))
    return out


def v10_lines(order):
    """The V10 lines, with the net the customer actually paid for each."""
    out = []
    for ln in order.get("line_items", []):
        vid = int(ln.get("variant_id") or 0)
        if vid not in O.VARIANTS:
            continue
        qty = int(ln.get("quantity") or 1)
        gross = float(ln.get("price") or 0) * qty
        disc = sum(float(d.get("amount") or 0)
                   for d in (ln.get("discount_allocations") or []))
        out.append({"id": ln.get("id"), "variantId": vid, "quantity": qty,
                    "net": round(gross - disc, 2)})
    return out


def plan(order):
    decision = O.decide(order)
    if not decision["groups"]:
        return {"ok": False, "why": "no V10 lines on this order"}
    if len(decision["groups"]) > 1:
        return {"ok": False, "why": "order holds %d bundles; rewrite one order per "
                                    "bundle is not supported yet" % len(decision["groups"])}

    g = decision["groups"][0]
    key = (g["tier"], g["size"], g["colourSet"])
    row = BOOK.get(key)
    if not row:
        return {"ok": False, "why": "no BASKET-BOOK row for %s" % (key,)}

    book_items = parse_basket(row["Basket"])
    live_items = sorted((b["qty"], b["asin"]) for b in g["buy"])
    if sorted((q, a) for q, _i, a in book_items) != live_items:
        return {"ok": False, "why": "BOOK AND OPTIMISER DISAGREE - refusing. "
                                    "book=%s live=%s" % (book_items, g["buy"])}

    removes = v10_lines(order)
    if not removes:
        return {"ok": False, "why": "no V10 lines to replace"}
    target = round(sum(r["net"] for r in removes), 2)
    # $0.00 is a legitimate target, not a failure: a fully discounted order (a
    # 100%-off test, a full gift-card redemption) nets zero and still has to be
    # rewritten. Only a negative total is nonsense. An earlier version refused
    # at `<= 0` and would not rewrite any free order - caught by the live test.
    if target < 0:
        return {"ok": False, "why": "removed lines net a negative total (%.2f)" % target}

    adds = []
    for qty, item, asin in book_items:
        hit = lookup(asin, g["size"])
        if not hit:
            return {"ok": False,
                    "why": "ASIN %s (%s) has no Shopify variant at size %s"
                           % (asin, item, g["size"])}
        adds.append({"asin": asin, "item": item, "quantity": qty,
                     "variantId": hit["variantId"], "sku": hit["sku"],
                     "substituted": hit["substituted"], "shipped": hit["shipped"]})

    # Split the paid amount across the new lines, last line absorbs the remainder.
    n = len(adds)
    base = int(round(target * 100)) // n
    rem = int(round(target * 100)) - base * n
    for i, a in enumerate(adds):
        cents = base + (rem if i == n - 1 else 0)
        a["chargeUSD"] = round(cents / 100.0, 2)

    assert abs(sum(a["chargeUSD"] for a in adds) - target) < 0.005, "split does not reconcile"

    return {"ok": True, "orderName": decision.get("orderName"),
            "tier": g["tier"], "size": g["size"], "colourSet": g["colourSet"],
            "bookRow": key, "removes": removes, "adds": adds,
            "targetTotalUSD": target,
            "costUSD": float(row["CostUSD"]), "savingUSD": float(row["SavingUSD"]),
            "substituted": row["SizeSubstituted"],
            "mutations": mutations(order, removes, adds)}


def mutations(order, removes, adds):
    oid = "gid://shopify/Order/%s" % order.get("id")
    seq = [{"step": "orderEditBegin", "variables": {"id": oid}}]
    for r in removes:
        seq.append({"step": "orderEditSetQuantity",
                    "note": "remove the customer's V10 line (kept at qty 0 for the audit trail)",
                    "variables": {"id": "<calculatedOrderId>",
                                  "lineItemId": "<calculatedLineItemId for order line %s>" % r["id"],
                                  "quantity": 0, "restock": False}})
    for a in adds:
        seq.append({"step": "orderEditAddVariant",
                    "note": "%dx %s (%s)" % (a["quantity"], a["item"], a["asin"]),
                    "variables": {"id": "<calculatedOrderId>", "variantId": a["variantId"],
                                  "quantity": a["quantity"], "allowDuplicates": True}})
        seq.append({"step": "orderEditAddLineItemDiscount",
                    "note": "hold the order total at what the customer already paid",
                    "variables": {"id": "<calculatedOrderId>",
                                  "lineItemId": "<calculatedLineItemId of the line just added>",
                                  "discount": {"fixedValue": {"amount": "<list - %.2f>" % a["chargeUSD"]},
                                               "description": "Bundle fulfilment adjustment"}}})
    seq.append({"step": "orderEditCommit",
                "note": "notifyCustomer MUST be false - the customer already has their confirmation",
                "variables": {"id": "<calculatedOrderId>", "notifyCustomer": False,
                              "staffNote": "Lines replaced with the supplier basket for fulfilment. "
                                           "Original selection preserved as zero-quantity lines."}})
    return seq


def main():
    if len(sys.argv) < 2:
        print(__doc__)
        return 1
    p = plan(json.load(open(sys.argv[1], encoding="utf-8")))
    if not p["ok"]:
        print("REFUSED: %s" % p["why"])
        return 1

    print("order            : %s" % p["orderName"])
    print("book row         : %s / %s / %s" % p["bookRow"])
    print("to buy           : $%.2f   saving $%.2f" % (p["costUSD"], p["savingUSD"]))
    if p["substituted"]:
        print("size substituted : %s" % p["substituted"])
    print("")
    print("REMOVE (set to quantity 0, kept on the order as the record of what was sold):")
    for r in p["removes"]:
        print("   line %-16s variant %-16s qty %d   net $%.2f"
              % (r["id"], r["variantId"], r["quantity"], r["net"]))
    print("   customer paid for these: $%.2f" % p["targetTotalUSD"])
    print("")
    print("ADD (these become what AutoDS buys):")
    for a in p["adds"]:
        print("   %dx  %-24s %-24s %-12s charge $%.2f"
              % (a["quantity"], a["item"], a["sku"], a["asin"], a["chargeUSD"]))
    print("   added lines total       : $%.2f  (matches to the cent)"
          % sum(a["chargeUSD"] for a in p["adds"]))
    print("")
    print("%d mutations in sequence:" % len(p["mutations"]))
    for i, m in enumerate(p["mutations"], 1):
        print("  %2d. %-28s %s" % (i, m["step"], m.get("note", "")))
    print("")
    print("Nothing was sent.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
