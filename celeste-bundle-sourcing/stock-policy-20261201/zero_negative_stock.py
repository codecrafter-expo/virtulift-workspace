# -*- coding: utf-8 -*-
"""Clear the negative stock counts left behind by past oversells.

Owner, 2026-12-02: "Yes, zero them".

52 variants across 11 products sit below zero, all at 2605 S Indiana Ave unit 201.
This sets on_hand to 0 on each, with reason "correction".

on_hand, NOT available, and the difference matters for five of them:
available = on_hand - committed, and those five have on_hand 0 already with a
committed unit, i.e. an unfulfilled order is holding stock the store does not
have. Setting on_hand to 0 leaves those at available -1, which is the truthful
number. Forcing available to 0 there would make Shopify record on_hand 1 -
inventing a garment to satisfy an order. Those five are listed in the output and
clear by themselves when the orders are fulfilled or cancelled.

Nothing here changes a price or a policy, so neither the V10 bundle Function
(which asserts a $64.95 unit price) nor the CONTINUE policy that keeps these
sellable is touched.

usage: python zero_negative_stock.py [--confirm] [--rollback <file>]
"""
import datetime, io, json, sys
sys.path.insert(0, r"C:\Users\keita\AppData\Local\Temp\claude\becbb8ec49427274"
                   r"\9b549e8a-fd92-4a4f-9d2a-8b2363dec80e\scratchpad")
import mr_lib  # noqa: E402

CONFIRM = "--confirm" in sys.argv
ROLLBACK = "--rollback" in sys.argv
STAMP = datetime.datetime.now(datetime.timezone.utc).strftime("%Y%m%dT%H%M%SZ")
SRC = r"C:\Users\keita\AppData\Local\Temp\claude\becbb8ec49427274" \
      r"\9b549e8a-fd92-4a4f-9d2a-8b2363dec80e\scratchpad\negatives.json"
M = """mutation($input:InventorySetQuantitiesInput!){
  inventorySetQuantities(input:$input){
    inventoryAdjustmentGroup{ createdAt reason changes{ name delta quantityAfterChange } }
    userErrors{ field message code } } }"""


def apply(quantities, name="on_hand"):
    out = mr_lib.gql(M, {"input": {"name": name, "reason": "correction",
                                   "ignoreCompareQuantity": True,
                                   "quantities": quantities}})["inventorySetQuantities"]
    return out["userErrors"], out.get("inventoryAdjustmentGroup")


if ROLLBACK:
    snap = json.load(io.open(sys.argv[sys.argv.index("--rollback") + 1], encoding="utf-8"))
    q = [{"inventoryItemId": e["inventoryItemId"], "locationId": e["locationId"],
          "quantity": e["onHandBefore"]} for e in snap["levels"]]
    print("restoring on_hand on %d levels" % len(q))
    if not CONFIRM:
        raise SystemExit("DRY RUN - add --confirm")
    for i in range(0, len(q), 200):
        errs, _ = apply(q[i:i + 200])
        assert not errs, errs
    print("restored")
    raise SystemExit(0)

neg = json.load(io.open(SRC, encoding="utf-8"))
levels = []
for n in neg:
    for l in n["levels"]:
        if (l["q"].get("available") or 0) < 0:
            levels.append({"inventoryItemId": n["inventoryItemId"], "locationId": l["locationId"],
                           "location": l["location"], "variantId": n["variantId"],
                           "product": n["product"], "variant": n["variant"],
                           "availableBefore": l["q"].get("available"),
                           "onHandBefore": l["q"].get("on_hand"),
                           "committed": l["q"].get("committed") or 0})
blocked = [e for e in levels if e["committed"] > 0]
print("levels to zero: %d across %d products" % (len(levels), len({e["product"] for e in levels})))
print("of those, %d have a committed unit and will stay at available -1 until that order clears:"
      % len(blocked))
for e in blocked:
    print("   %-15s %-44s committed=%s" % (e["variantId"],
                                           (e["product"][:26] + " / " + e["variant"])[:44], e["committed"]))
io.open("stock-zero-rollback-%s.json" % STAMP, "w", encoding="utf-8", newline="\n").write(
    json.dumps({"capturedUtc": STAMP, "name": "on_hand", "levels": levels}, indent=1) + "\n")
print("snapshot: stock-zero-rollback-%s.json" % STAMP)
if not CONFIRM:
    print("")
    print("DRY RUN - pass --confirm to set on_hand 0 on %d levels" % len(levels))
    raise SystemExit(0)

q = [{"inventoryItemId": e["inventoryItemId"], "locationId": e["locationId"], "quantity": 0}
     for e in levels]
changed = 0
for i in range(0, len(q), 200):
    errs, group = apply(q[i:i + 200])
    assert not errs, errs
    changed += len((group or {}).get("changes") or [])
print("")
print("inventory changes recorded: %d" % changed)
raise SystemExit(0)
