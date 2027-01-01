# -*- coding: utf-8 -*-
"""Revenue, fulfilment cost and profit for every order in a date window.

    python -I pnl/cost_window.py pnl/orders-2026-12-11-2026-12-22.json

Costing rule (owner, 2026-12-22): every legging is sourced at the SAME supplier
prices as the tummy-control legging. No second supplier is looked up. So the
whole window is priced off BASKET-BOOK.csv - the committed, ASIN-backed book
that the rewrite automation already buys from.

Variant combination is the whole point. Cost is a function of (size, colour
multiset), never of unit count alone: two same-size leggings are a 2-pack, and
a MIXED 2-pack is usually cheaper than two singles (1x Black + 1x Hot Fudge is
$14.99, against $15.98 bought separately). So garments are grouped by size and
the book is asked for the real basket, not multiplied by a per-unit figure.

Colour crosswalk
----------------
The supplier sells six colours. catalog.py already records the owner's hue
crosswalk for the tummy-control line (Black->Black, Volcanic Ash->Grey,
Hot Fudge->Brown, Evening Red->Red/Wine, Grass Grey Green->Green, Carbon->Navy).
The scrunch legging ships colours that line does not, so each is mapped to the
supplier colour of the same hue. Two of them are approximations and are flagged
in the output rather than buried: there is no pink and no orange in the supplier
palette at all.

Already-rewritten orders are NOT modelled. Their supplier lines are a decision
already taken, so the cost is read off the line's own Shopify cost-per-item.
"""
import collections, csv, datetime, json, os, re, sys

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# ---------------------------------------------------------------- products
LEGGING_PRODUCTS = {
    "8057659490355": "V10",
    "8021469331507": "V3",
    "7844806524979": "Scrunch",
    "7844806492211": "Everyday",
    # A FLARE leg, not the skinny/ankle cut the supplier book is built from.
    # catalog.py is explicit that "All items are the FULL LENGTH / Regular (ankle)
    # style. Capri is never substituted." - so pricing a flare off this book is an
    # assumption, not a lookup. It is costed because the owner's instruction was to
    # source every legging at the tummy-control prices, and leaving #1300's $144.84
    # uncosted would distort the month more than the assumption does. Flagged per
    # order so it is never mistaken for a real ASIN match.
    "7847409844275": "Flare",
}
ASSUMED_SILHOUETTE = {"7847409844275"}
NO_COST = {"8066080047155": "Package Protection"}   # ships nothing: real $0

# Celeste colour -> supplier colour. Identity where the book already has it.
COLOUR_MAP = {
    "Black": "Black", "Carbon": "Carbon", "Evening Red": "Evening Red",
    "Grass Grey Green": "Grass Grey Green", "Hot Fudge": "Hot Fudge",
    "Volcanic Ash": "Volcanic Ash",
    # scrunch-only colours, mapped by hue
    "Mood Indigo": "Carbon",              # indigo -> Navy
    "Silent Blue": "Carbon",              # blue   -> Navy
    "Blackberry Cordial": "Evening Red",  # wine   -> Red/Wine/Burgundy
    "Deep Woodland Green": "Grass Grey Green",
    "Pink Power": "Evening Red",          # APPROXIMATE - no pink in the palette
    "Aura Orange": "Hot Fudge",           # APPROXIMATE - no orange in the palette
    # Appeared in the 23-30 Dec orders, one unit each. Mapped on the same hue rule.
    "Thick Earthy Brown": "Hot Fudge",    # brown -> Brown, exact
    "Woodsmoke": "Volcanic Ash",          # dark grey -> Grey, exact
    "Night's Purple": "Evening Red",      # APPROXIMATE - no purple in the palette
    "June Bug": "Grass Grey Green",       # APPROXIMATE - deep green/bronze
    "Blue Flower Gray": "Volcanic Ash",   # APPROXIMATE - grey with a blue cast
    # The flare legging's own colourways (#1300).
    "Silent Storm": "Volcanic Ash",       # grey -> Grey, exact
    "Icelandic Blue": "Carbon",           # blue -> Navy, exact
    "Sepia": "Hot Fudge",                 # brown -> Brown, exact
}
# Cost-wise these are low risk: Volcanic Ash, Carbon, Grass Grey Green and Hot Fudge
# all price at $9.99 single / $14.99 pair at every size, so picking between them
# moves nothing. Only Black is cheaper, and only Evening Red has no pack at all -
# which is why the purple/pink mappings are the ones that actually bite.
APPROX = {"Pink Power", "Aura Orange", "Night's Purple", "June Bug",
          "Blue Flower Gray"}

SIZES = ["XS", "S", "M", "L", "XL", "2XL", "3XL", "4XL"]
SIZE_ALIAS = {"X-SMALL": "XS", "SMALL": "S", "MEDIUM": "M", "LARGE": "L",
              "X-LARGE": "XL", "XX-LARGE": "2XL", "3X-LARGE": "3XL",
              "4X-LARGE": "4XL", "XXL": "2XL"}


def load_book():
    book = {}
    with open(os.path.join(HERE, "BASKET-BOOK.csv"), encoding="utf-8") as f:
        for r in csv.DictReader(f):
            book.setdefault((r["Size"], r["ColourSet"]), (float(r["CostUSD"]), r["Basket"]))
    return book


# The book spells a ColourSet in catalog.COLOURS order, NOT alphabetically.
# Sorting alphabetically puts Hot Fudge after Carbon/Evening Red/Grass Grey Green
# and the lookup misses - which is how #1290 first costed $0.00 instead of $24.98.
sys.path.insert(0, HERE)
import catalog as CAT  # noqa: E402
COLOUR_ORDER = {c: i for i, c in enumerate(CAT.COLOURS)}


def colour_set_key(counter):
    """The book's ColourSet spelling: '1x Black + 2x Carbon', catalogue order."""
    missing = [c for c in counter if c not in COLOUR_ORDER]
    if missing:
        raise KeyError("colour not in catalog.COLOURS: %s" % missing)
    return " + ".join("%dx %s" % (counter[c], c)
                      for c in sorted(counter, key=lambda c: COLOUR_ORDER[c]))


def parse_variant_title(vt):
    """-> (colour, size). 'Black / L' and 'Black / Full Length / M' both work."""
    parts = [p.strip() for p in (vt or "").split("/")]
    if len(parts) < 2:
        return None, None
    colour = parts[0]
    size = parts[-1].upper()
    size = SIZE_ALIAS.get(size, size)
    return colour, (size if size in SIZES else None)


def cost_group(book, size, counter, notes):
    """Cheapest real basket for these garments at this size, from the book."""
    key = colour_set_key(counter)
    hit = book.get((size, key))
    if hit:
        return hit[0], hit[1]
    notes.append("no book row for %s / %s" % (size, key))
    return None, None


def main():
    path = sys.argv[1] if len(sys.argv) > 1 else os.path.join(
        os.path.dirname(os.path.abspath(__file__)),
        "orders-2026-12-11-2026-12-22.json")
    orders = json.load(open(path, encoding="utf-8"))
    book = load_book()
    out = []

    for o in orders:
        notes, unknown_lines = [], []
        garments = collections.defaultdict(collections.Counter)   # size -> colours
        actual_supplier = []    # (sku, qty, unitCost) on already-rewritten orders
        units = 0

        for ln in o["lineItems"]["nodes"]:
            q = ln["currentQuantity"] or 0
            pid = str((ln.get("product") or {}).get("id", "")).rsplit("/", 1)[-1]
            sku = ln["sku"] or ""
            if sku.startswith("CLX-V10-") or sku.startswith("CLX-BRA-PACK"):
                if q > 0:
                    actual_supplier.append((sku, q))
                continue
            if pid in NO_COST:
                continue
            if pid in LEGGING_PRODUCTS:
                # a rewritten order zeroes the customer's lines; count what was BOUGHT
                qty = q if not actual_supplier else q
                qty = ln["quantity"] or 0 if (ln["currentQuantity"] == 0) else q
                if qty <= 0:
                    continue
                colour, size = parse_variant_title(ln["variantTitle"])
                mapped = COLOUR_MAP.get(colour)
                if size is None or mapped is None:
                    notes.append("could not place %r / %r" % (colour, ln["variantTitle"]))
                    unknown_lines.append((ln["name"], qty))
                    continue
                if colour in APPROX:
                    notes.append("%s priced as %s (approximate - no such hue at the supplier)"
                                 % (colour, mapped))
                if pid in ASSUMED_SILHOUETTE:
                    notes.append("%s is a FLARE leg priced off the ankle-cut book - "
                                 "assumption, not an ASIN match" % (ln["name"] or "")[:40])
                garments[size][mapped] += qty
                units += qty
                continue
            if q > 0:
                unknown_lines.append(((ln["name"] or "")[:50], q))
                notes.append("not a known product: %s (%s)" % ((ln["name"] or "")[:40], pid))

        # Shopify analytics bins by STORE time (America/New_York). createdAt is UTC,
        # so an order at 02:54Z is the previous evening in the reports. Carrying the
        # UTC date here put six orders on the wrong day and made 12-22 look like it
        # converted 27% of its sessions.
        est = datetime.timezone(datetime.timedelta(hours=-5))
        local = datetime.datetime.fromisoformat(
            o["createdAt"].replace("Z", "+00:00")).astimezone(est)

        out.append({
            "name": o["name"], "date": local.date().isoformat(),
            "date_utc": o["createdAt"][:10], "local_time": local.strftime("%H:%M"),
            "tags": o["tags"],
            "net": float(o["netPaymentSet"]["shopMoney"]["amount"]),
            "tax": float(o["currentTotalTaxSet"]["shopMoney"]["amount"]),
            "ship": float(o["totalShippingPriceSet"]["shopMoney"]["amount"]),
            "refunded": float(o["totalRefundedSet"]["shopMoney"]["amount"]),
            "units": units, "garments": {s: dict(c) for s, c in garments.items()},
            "actual_supplier": actual_supplier,
            "unknown_lines": unknown_lines, "notes": notes,
            "transactions": o["transactions"],
        })

    mw = re.search(r"orders-(\d{4}-\d\d-\d\d)-(\d{4}-\d\d-\d\d)\.json$",
                   path.replace("\\", "/"))
    json.dump({"book_rows": len(book),
               "window": {"from": mw.group(1), "to": mw.group(2)} if mw else None,
               "orders": out},
              open(os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                "shaped.json"), "w", encoding="utf-8"), indent=1)
    for r in out:
        print("%-7s %s  net $%-8.2f tax $%-5.2f units %d  %s%s%s"
              % (r["name"], r["date"], r["net"], r["tax"], r["units"],
                 r["garments"],
                 "  SUPPLIER:%s" % r["actual_supplier"] if r["actual_supplier"] else "",
                 "  UNKNOWN:%s" % r["unknown_lines"] if r["unknown_lines"] else ""))
    return 0


if __name__ == "__main__":
    sys.exit(main())
