"""Watch for new V10 bundle orders and rewrite each one to its supplier basket.

    python watch_orders.py --once                 # dry run, one pass, writes nothing
    python watch_orders.py --once --send          # rewrites the orders it finds
    python watch_orders.py --send --every 300     # keeps polling every 5 minutes

This is the piece that was missing. Everything upstream decides WHAT to buy;
nothing until now noticed that an order had arrived. The store has no webhook
subscriptions and there was no scheduler, so a customer order sat untouched
until somebody ran a script by hand.

Polling, not a webhook
----------------------
A webhook needs a public HTTPS endpoint to receive the callback. Polling needs
nothing but this machine and the admin token, and a few minutes of latency costs
nothing here because AutoDS does not buy the instant an order lands. Fewer
moving parts, and it degrades by being late rather than by silently missing an
order.

What it does to an order
------------------------
For each paid, uncancelled order carrying V10 bundle lines and not already
tagged `v10-rewritten`:

    4x UltraSculpt Leggings (Black, Volcanic Ash, Carbon, Carbon)
      -> 1x Black single + 1x Volcanic Ash single + 1x Carbon 2-pack

The customer's original lines are set to quantity 0 rather than deleted, so the
order still records what was sold, and the added lines are discounted to
reproduce the exact net the customer already paid - to the cent, with the last
line absorbing the rounding. An order edit that changes the total would leave a
balance owing or a refund due, which is why the arithmetic is asserted rather
than assumed.

BASKET-BOOK.csv is the authority, not the live optimiser
--------------------------------------------------------
`order_rewrite.plan()` reads the committed book and ALSO runs the optimiser, and
refuses if the two disagree. A disagreement means the book is stale relative to
catalog.py and neither answer can be trusted - exactly the state that let a
phantom 4X-Large band route 62 baskets to an ASIN that could not be bought.

NOT SAFE TO ARM YET
-------------------
Two things must be true before this runs unattended, and neither is this
script's to fix:

1. **`8057659490355` must be unmapped in AutoDS.** While the customer product is
   mapped, AutoDS buys the four singles off the customer's order AND the packs
   off the rewritten lines. The same basket, twice. That is not hypothetical: it
   happened on 2026-11-19 between `#1250` and `#1251`.
2. **Someone must be told when this stops.** A rewrite that never runs is
   silent: the order looks normal, AutoDS buys singles or nothing, and the first
   sign is a margin that quietly stopped improving. `--alert-after` prints the
   orders that have aged past a threshold without a rewrite; wire it to
   something that actually reaches a human.

Until then run it with `--once` and no `--send`, read what it says it would do,
and keep the writing manual.
"""
import argparse, calendar, json, os, sys, time, urllib.error, urllib.request

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import order_rewrite as OR
import bra_rewrite as BR
import alerting as ALERTS

ENV = r"C:\Users\keita\OneDrive\Desktop\Claude Code\halara-pipeline\.env"
API_VERSION = "2025-10"
DONE_TAG = "v10-rewritten"
HERE = os.path.dirname(os.path.abspath(__file__))
LOG = os.path.join(HERE, "watch-orders.log")
LOCK = os.path.join(HERE, ".watcher.lock")

# Held for the life of the process. Module-level so the handle cannot be
# garbage collected, which would drop the lock silently.
_LOCK_FH = None


def claim_single_instance():
    """True if this process now owns the writer lock, False if another holds it.

    Two armed watchers are the one failure mode the `v10-rewritten` tag does not
    cover. The tag is written AFTER the edit commits, so two processes that read
    the same untagged order in the same second both plan it and both commit -
    zeroing the originals once and adding the supplier basket TWICE. The order
    would then owe the customer nothing but instruct AutoDS to buy two of
    everything. Nothing downstream would catch it.

    That is not hypothetical once this runs unattended: a logon task plus a
    manual `--send` run, or two logon sessions, is all it takes.

    The lock is an OS byte-range lock rather than a PID file because Windows
    releases it when the process dies, however it dies. A PID file has to guess
    whether a recorded PID is a crashed watcher or an unrelated process that has
    since reused the number, and it guesses wrong eventually.
    """
    global _LOCK_FH
    try:
        import msvcrt
    except ImportError:
        return _claim_via_pidfile()
    fh = open(LOCK, "a+", encoding="utf-8")
    try:
        fh.seek(0)
        msvcrt.locking(fh.fileno(), msvcrt.LK_NBLCK, 1)
    except OSError:
        fh.close()
        return False
    fh.seek(0)
    fh.truncate()
    fh.write("pid %d  claimed %s\n" % (os.getpid(), time.strftime("%Y-%m-%d %H:%M:%S")))
    fh.flush()
    _LOCK_FH = fh
    return True


def _claim_via_pidfile():
    """Fallback for non-Windows. Best effort, and honest that it is weaker."""
    global _LOCK_FH
    try:
        fd = os.open(LOCK, os.O_CREAT | os.O_EXCL | os.O_RDWR)
    except FileExistsError:
        return False
    _LOCK_FH = os.fdopen(fd, "w")
    _LOCK_FH.write("pid %d\n" % os.getpid())
    _LOCK_FH.flush()
    return True


def load_env(path=ENV):
    cfg = {}
    with open(path, encoding="utf-8", errors="replace") as fh:
        for line in fh:
            line = line.strip()
            if line and not line.startswith("#") and "=" in line:
                k, v = line.split("=", 1)
                cfg[k.strip()] = v.strip().strip('"').strip("'")
    return cfg


CFG = load_env()
SHOP, TOKEN = CFG["SHOPIFY_SHOP"], CFG["SHOPIFY_ADMIN_TOKEN"]


def gql(query, variables=None):
    body = json.dumps({"query": query, "variables": variables or {}}).encode("utf-8")
    req = urllib.request.Request(
        "https://%s/admin/api/%s/graphql.json" % (SHOP, API_VERSION), data=body,
        headers={"Content-Type": "application/json", "X-Shopify-Access-Token": TOKEN,
                 "User-Agent": "CelesteQAbot/1.0 (+https://celestelamour.com/robots.txt)"})
    try:
        with urllib.request.urlopen(req, timeout=120) as r:
            out = json.loads(r.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        raise SystemExit("HTTP %s: %s" % (e.code, e.read().decode("utf-8")[:400]))
    if out.get("errors"):
        raise SystemExit("GraphQL errors: %s" % json.dumps(out["errors"])[:600])
    return out["data"]



# reverse: true is not cosmetic. Without it Shopify returns the OLDEST orders
# first, so `first: 25` on a store with hundreds of orders hands back 2025 and
# never reaches the order that just came in - the watcher would run forever,
# report "0 candidates" every pass, and look perfectly healthy while doing
# nothing. Caught on the first live dry run.
# Never touch an order placed before this date.
#
# This exists because of what teaching the watcher about the V3 landing page
# revealed. V3 has been selling B1G1F since October, so the moment the planner
# could read a V3 order, a dry run planned TWENTY-FIVE of them - real customer
# orders going back to #1227, most already fulfilled - and an armed pass would
# have rewritten every one. The rewrite is correct for a new order and nonsense
# for a settled one: it zeroes the lines the customer actually bought and adds
# supplier packs to an order that shipped weeks ago.
#
# The watcher's only filter was "paid and not yet tagged", and age was never
# part of it, because until now every un-rewritten order was new. Adding a
# product changes that assumption retroactively, and a date is the honest way to
# say "this automation starts here".
#
# Shopify's created_at: search takes a plain date and is inclusive.
ACT_FROM = "2026-11-21"

ORDERS_Q = """query ($q: String!) {
  orders(first: 25, query: $q, sortKey: CREATED_AT, reverse: true) {
    nodes {
      id name createdAt tags cancelledAt displayFinancialStatus
      # No customer fields here, deliberately. From 2026-12-01 this store is
      # not on a plan that lets a custom app read the Customer object, and
      # asking for PII fails the WHOLE query with ACCESS_DENIED - so a single
      # unused shippingAddress block stopped every pass for hours and nothing
      # was rewritten. The rewrite never needed a name or an address: it works
      # on line items, variants and money. Do not add customer fields back.
      lineItems(first: 50) {
        nodes {
          id quantity currentQuantity
          originalUnitPriceSet { shopMoney { amount } }
          discountedTotalSet { shopMoney { amount } }
          discountAllocations { allocatedAmountSet { shopMoney { amount } } }
          variant { id }
          customAttributes { key value }
        }
      }
    }
  }
}"""

BEGIN = """mutation ($id: ID!) {
  orderEditBegin(id: $id) {
    calculatedOrder {
      id
      totalOutstandingSet { shopMoney { amount } }
      lineItems(first: 60) {
        nodes { id quantity editableQuantity sku variant { id }
                customAttributes { key value } }
      }
    }
    userErrors { field message }
  }
}"""

SET_QTY = """mutation ($id: ID!, $lineItemId: ID!, $quantity: Int!) {
  orderEditSetQuantity(id: $id, lineItemId: $lineItemId, quantity: $quantity, restock: false) {
    calculatedOrder { id }
    userErrors { field message }
  }
}"""

ADD_VARIANT = """mutation ($id: ID!, $variantId: ID!, $quantity: Int!) {
  orderEditAddVariant(id: $id, variantId: $variantId, quantity: $quantity, allowDuplicates: true) {
    calculatedLineItem { id quantity originalUnitPriceSet { shopMoney { amount } } }
    calculatedOrder { id totalOutstandingSet { shopMoney { amount } } }
    userErrors { field message }
  }
}"""

ADD_DISCOUNT = """mutation ($id: ID!, $lineItemId: ID!, $discount: OrderEditAppliedDiscountInput!) {
  orderEditAddLineItemDiscount(id: $id, lineItemId: $lineItemId, discount: $discount) {
    calculatedLineItem { id }
    calculatedOrder { id totalOutstandingSet { shopMoney { amount } } }
    userErrors { field message }
  }
}"""

COMMIT = """mutation ($id: ID!, $note: String) {
  orderEditCommit(id: $id, notifyCustomer: false, staffNote: $note) {
    order { id name }
    userErrors { field message }
  }
}"""

TAG = """mutation ($id: ID!, $tags: [String!]!) {
  tagsAdd(id: $id, tags: $tags) { userErrors { field message } }
}"""


def to_planner_shape(o):
    """The shape order_rewrite/order_to_basket read."""
    items = []
    for ln in o["lineItems"]["nodes"]:
        qty = ln.get("currentQuantity")
        if qty is None:
            qty = ln.get("quantity") or 0
        if qty <= 0 or not ln.get("variant"):
            continue
        items.append({
            "id": int(str(ln["id"]).rsplit("/", 1)[-1]),
            "variant_id": int(str(ln["variant"]["id"]).rsplit("/", 1)[-1]),
            "quantity": qty,
            "price": ln["originalUnitPriceSet"]["shopMoney"]["amount"],
            # Read discountAllocations, NOT (original - discountedTotal).
            # For an ORDER-level discount Shopify leaves discountedTotalSet at
            # the full price and totalDiscountSet at 0.00, and records the real
            # money only in discountAllocations. On #1252 - a $0.00 order - the
            # subtraction therefore saw no discount at all and made the target
            # $389.70, which would have rewritten a free order into one owing
            # $389.70. The allocations are the authority.
            "discount_allocations": [
                {"amount": d["allocatedAmountSet"]["shopMoney"]["amount"]}
                for d in (ln.get("discountAllocations") or [])],
            "properties": [{"name": a["key"], "value": a["value"]}
                           for a in (ln.get("customAttributes") or [])],
        })
    return {"id": int(str(o["id"]).rsplit("/", 1)[-1]), "name": o["name"],
            "line_items": items}


def log(msg):
    stamp = time.strftime("%Y-%m-%d %H:%M:%S")
    line = "%s  %s" % (stamp, msg)
    print(line)
    try:
        with open(LOG, "a", encoding="utf-8") as fh:
            fh.write(line + "\n")
    except Exception:
        pass


def plan_order(shaped):
    """One plan covering everything on the order that we source.

    An order can hold leggings AND bras - #1273 and #1256 both do - and they
    are planned by different code: the leggings by an optimiser over a basket
    book, the bras by a fixed trio lookup. They have to be committed as ONE
    edit, because two edits on the same order means two chances to leave the
    money unbalanced.

    If either planner refuses for a real reason the WHOLE order is refused.
    Rewriting the leggings and leaving the bras would produce an order that
    looks done, is tagged done, and still buys nothing for half of it - which
    is worse than refusing, because the alert would never fire for it.
    """
    legs = OR.plan(shaped)
    bras = BR.plan(shaped)
    legs_none = (not legs.get("ok")) and "no V10 lines" in (legs.get("why") or "")
    bras_none = (not bras.get("ok")) and "no sports-bra lines" in (bras.get("why") or "")

    if legs_none and bras_none:
        return {"ok": False, "noneOfOurs": True,
                "why": "nothing on this order is ours to source"}
    if not legs.get("ok") and not legs_none:
        return legs
    if not bras.get("ok") and not bras_none:
        return bras

    parts = [x for x in (legs, bras) if x.get("ok")]
    if len(parts) == 1:
        return parts[0]

    # Both. Merge into one edit and re-split the money across every added line.
    adds = [dict(a) for x in parts for a in x["adds"]]
    removes = [r for x in parts for r in x["removes"]]
    target = round(sum(x["targetTotalUSD"] for x in parts), 2)
    n = len(adds)
    base = int(round(target * 100)) // n
    rem = int(round(target * 100)) - base * n
    for i, a in enumerate(adds):
        a["chargeUSD"] = round((base + (rem if i == n - 1 else 0)) / 100.0, 2)
    return {"ok": True, "kind": "mixed", "orderName": shaped.get("name"),
            "tier": "+".join(x.get("tier", "?") for x in parts),
            "size": "+".join(str(x.get("size", "?")) for x in parts),
            "colourSet": " | ".join(x.get("colourSet", "") for x in parts),
            "bundleCount": sum(x.get("bundleCount", 1) for x in parts),
            "removes": removes, "adds": adds, "targetTotalUSD": target,
            "costUSD": sum(x["costUSD"] for x in parts if x.get("costUSD") is not None)
                       or None,
            "savingUSD": sum(x["savingUSD"] for x in parts
                             if x.get("savingUSD") is not None) or None}


def set_line_discount(calc_id, line_id, amount):
    """Set ONE line's fulfilment discount and return the order's outstanding.

    orderEditAddLineItemDiscount REPLACES the line's discount; it does not add
    to it. That is worth stating because assuming otherwise produces a loop
    that looks like it is converging and is not: on #1257 the balance went
    0.71 -> 13.57 -> 1.36 -> 12.96, each "top-up" silently throwing away the
    discount before it.

    Returns (outstanding, error).
    """
    r = gql(ADD_DISCOUNT, {"id": calc_id, "lineItemId": line_id,
                           # currencyCode is required, not optional - omitting
                           # it fails the whole edit session.
                           "discount": {"fixedValue": {"amount": "%.2f" % amount,
                                                       "currencyCode": "USD"},
                                        "description": "Bundle fulfilment adjustment"}})
    p = r["orderEditAddLineItemDiscount"]
    if p["userErrors"]:
        return None, json.dumps(p["userErrors"])[:160]
    return round(float(p["calculatedOrder"]["totalOutstandingSet"]
                       ["shopMoney"]["amount"]), 2), None


def balance_lines(calc_id, units, baseline, say, owed_now=None):
    """Discount the added lines until Shopify says nothing is outstanding.

    `units` is [(sku, calculated line id, unit price)], one entry per UNIT.

    Why this is solved rather than computed
    --------------------------------------
    A dollar off a line does not move the balance by a dollar. An order-level
    percentage code is re-allocated over the new subtotal, so on #1257 each
    dollar moved the balance by $0.95 and the exact answer was $15.00 off a
    line that "needed" $14.25. The slope depends on which codes the order
    carries, so it is measured from two real probes rather than assumed.

    What matters is the TOTAL discount across the added lines, not how it is
    split between them: the balance is a function of the sum. So the total is
    solved for and then distributed, filling each line in turn. An earlier
    version pinned every line but the last to its full price, which on #1265 -
    two units, $64.95 needed in total - left the last line needing $0.00, and
    Shopify will not accept a discount of zero.

    Returns the final outstanding relative to `baseline`, or None on error.
    """
    if not units:
        return None

    # The basket can cost exactly what the customer paid, in which case the
    # right discount is NO discount. Shopify will not accept one of $0.00
    # ("must be greater than 0"), so a solver that always applies at least a
    # cent cannot express this and lands a cent light - #1266 staged at -$0.01
    # and was refused by the guard, correctly but uselessly. Check first.
    if owed_now is not None and abs(owed_now) < 0.005:
        say("   the added lines already match what was paid - no discount needed")
        return 0.0
    if owed_now is not None and owed_now < -0.004:
        say("   the basket costs LESS than the lines it replaces ($%.2f short); "
            "a discount cannot add value - refusing" % owed_now)
        return owed_now

    LOW = 0.01            # Shopify rejects 0.00: "must be greater than 0"
    caps = [u[2] for u in units]
    n = len(units)

    def apply_total(total):
        """Spread `total` across the lines, each at least a cent, and measure."""
        left = total
        out = None
        for i, (sku, line_id, cap) in enumerate(units):
            room_after = sum(caps[i + 1:]) - LOW * (n - i - 1)
            d = max(LOW, min(cap, round(left - max(0.0, room_after), 2)))
            d = min(d, cap)
            o, err = set_line_discount(calc_id, line_id, d)
            if err:
                say("   DISCOUNT FAILED %s %s" % (sku, err))
                return None, None
            left = round(left - d, 2)
            out = o
        return round(out - baseline, 2), None

    t_low = round(LOW * n, 2)
    t_high = round(sum(caps), 2)
    o_low, err = apply_total(t_low)
    if o_low is None:
        return None
    o_high, err = apply_total(t_high)
    if o_high is None:
        return None
    if abs(o_low - o_high) < 0.005:
        say("   discounting these lines does not move the balance - stopping")
        return o_high
    slope = (o_low - o_high) / (t_high - t_low)

    want = min(t_high, max(t_low, t_low + o_low / slope))
    o = o_high
    for _ in range(6):
        o, err = apply_total(round(want, 2))
        if o is None:
            return None
        say("   $%.2f off across %d line(s) leaves $%.2f outstanding"
            % (round(want, 2), n, o))
        if abs(o) < 0.005:
            return o
        step = o / slope
        if abs(step) < 0.005:
            step = 0.01 if o > 0 else -0.01
        nxt = min(t_high, max(t_low, want + step))
        if abs(nxt - want) < 0.005:
            break
        want = nxt
    return o


def rewrite(order, plan):
    """Execute the edit. Returns True only when Shopify committed it."""
    oid = order["id"]
    d = gql(BEGIN, {"id": oid})["orderEditBegin"]
    if d["userErrors"]:
        log("   BEGIN FAILED %s" % json.dumps(d["userErrors"])[:200])
        return False
    calc = d["calculatedOrder"]
    calc_id = calc["id"]

    def outstanding(co):
        """What Shopify says the customer still owes on the staged order.

        Positive: the order totals more than was paid. Negative: the store owes
        a refund. This is Shopify's own figure, computed after its own
        recalculation of every discount on the order, which is the whole point
        of reading it instead of predicting it.
        """
        return round(float(co["totalOutstandingSet"]["shopMoney"]["amount"]), 2)

    # Normally 0.00. Captured rather than assumed so a part-paid order is driven
    # back to the balance it already had, not silently settled to zero.
    baseline = outstanding(calc)

    # Match the customer's V10 lines by variant id. Matching on position would
    # be the same mistake that put six wrong ASINs on the wrong AutoDS rows.
    want = {}
    for r in plan["removes"]:
        want.setdefault(r["variantId"], 0)
        want[r["variantId"]] += r["quantity"]
    zeroed = 0
    for cl in calc["lineItems"]["nodes"]:
        v = cl.get("variant")
        if not v:
            continue
        vid = int(str(v["id"]).rsplit("/", 1)[-1])
        if want.get(vid) and cl["editableQuantity"] > 0:
            r = gql(SET_QTY, {"id": calc_id, "lineItemId": cl["id"], "quantity": 0})
            e = r["orderEditSetQuantity"]["userErrors"]
            if e:
                log("   SET_QTY FAILED %s" % json.dumps(e)[:200])
                return False
            zeroed += 1
    if zeroed == 0:
        log("   nothing was zeroed - refusing to add lines on top of the original")
        return False

    # ONE LINE PER UNIT, and every discount sized from Shopify's own number.
    #
    # Two defects made this necessary. Both moved real money, and neither was
    # visible in the plan, which was correct in both cases.
    #
    #  * orderEditAddLineItemDiscount applies a fixedValue PER UNIT, not per
    #    line. #1265 added one line of quantity 2 and asked $64.95 off it; the
    #    committed order came back $129.90 off, the line netted $0.00, and the
    #    customer was owed back $64.95 they had already paid. Adding quantity-1
    #    lines removes the question - per unit and per line become the same
    #    thing - and it is also the only way the split can land on whole cents.
    #
    #  * An order-level code is RE-ALLOCATED when the line set changes. #1257
    #    carried CELESTE5 (allocation ACROSS, target ALL): the planner read the
    #    net each line had before the edit, Shopify spread the code over the
    #    new lines afterwards, and the order ended $2.37 light. No arithmetic
    #    done up front can predict that, because it happens after.
    #
    # So the discounts are not computed from the plan any more. Each one is
    # sized from the outstanding balance Shopify reports on the staged order at
    # that moment, which already accounts for whatever it just re-allocated.
    # plan["adds"][*]["chargeUSD"] stays in the log as the intent; the money
    # comes from the measurement.
    units = []
    for a in plan["adds"]:
        for _ in range(int(a["quantity"])):
            r = gql(ADD_VARIANT, {"id": calc_id, "variantId": a["variantId"],
                                  "quantity": 1})
            res = r["orderEditAddVariant"]
            if res["userErrors"]:
                log("   ADD FAILED %s %s" % (a["sku"], json.dumps(res["userErrors"])[:160]))
                return False
            cl = res["calculatedLineItem"]
            units.append((a["sku"], cl["id"],
                          float(cl["originalUnitPriceSet"]["shopMoney"]["amount"]),
                          res["calculatedOrder"]))
    if not units:
        log("   nothing was added - refusing to commit a half-made edit")
        return False

    owed = balance_lines(calc_id, [(u[0], u[1], u[2]) for u in units], baseline, log,
                         outstanding(units[-1][3]) - baseline)
    if owed is None:
        return False

    # The guard this never had.
    #
    # Shopify has now priced the entire staged edit. If committing it would
    # leave the customer owing money, or the store owing a refund, the edit is
    # wrong whatever the plan said - so it does not get committed. An edit
    # refused here costs a delay and an alert; an edit committed here costs
    # real money and has to be unpicked by hand afterwards.
    if abs(owed) >= 0.005:
        log("   REFUSING TO COMMIT: the staged edit would leave $%.2f outstanding "
            "against what the customer paid. Nothing was changed." % owed)
        return False

    note = ("Lines replaced with the supplier basket for fulfilment. "
            "Original selection preserved as zero-quantity lines. "
            "Basket from BASKET-BOOK.csv; customer total unchanged.")
    r = gql(COMMIT, {"id": calc_id, "note": note})
    e = r["orderEditCommit"]["userErrors"]
    if e:
        log("   COMMIT FAILED %s" % json.dumps(e)[:200])
        return False
    gql(TAG, {"id": oid, "tags": [DONE_TAG] + plan.get("customerOrderTags", [])})
    return True


def one_pass(send, alert_after, not_before=None):
    not_before = not_before or ACT_FROM
    q = "financial_status:paid AND -tag:%s AND created_at:>=%s" % (DONE_TAG, not_before)
    orders = gql(ORDERS_Q, {"q": q})["orders"]["nodes"]
    looked, acted, refused, aged = 0, 0, 0, []
    for o in orders:
        if o.get("cancelledAt"):
            continue
        # The query already excludes these. Checked again here because this is
        # the guard standing between the automation and someone's settled order,
        # and a search filter is a remote promise - this is a local fact.
        if (o.get("createdAt") or "")[:10] < not_before:
            continue
        shaped = to_planner_shape(o)
        if not shaped["line_items"]:
            continue
        p = plan_order(shaped)
        why = p.get("why") or ""
        if not p.get("ok") and p.get("noneOfOurs"):
            continue                       # nothing of ours on this order

        looked += 1
        done = False
        if not p.get("ok"):
            refused += 1
            log("%s REFUSED: %s" % (o["name"], why))
        else:
            # The bras have no supplier catalogue - their cost is whatever
            # Amazon charges for the trio - so do not print "$0.00" and let it
            # read as free.
            cost = p.get("costUSD")
            money = ("->  $%.2f (saving $%.2f)" % (cost, p.get("savingUSD") or 0.0)
                     if cost is not None else "->  supplier cost not catalogued")
            log("%s  %s/%s  %s  %s, %d lines"
                % (o["name"], p["tier"], p["size"], p["colourSet"][:38],
                   money, len(p["adds"])))
            for a in p["adds"]:
                log("     %dx %-24s %-24s %-12s charge $%.2f"
                    % (a["quantity"], a["item"][:24], a["sku"], a["asin"], a["chargeUSD"]))
            if send:
                done = rewrite(o, p)
                log("   %s" % ("REWRITTEN" if done else "NOT rewritten - order untouched"))
                acted += int(done)

        # Age EVERY V10 order this pass did not rewrite, REFUSALS INCLUDED.
        #
        # The old version aged only orders that planned OK - which, armed, are
        # exactly the ones rewritten a second later. So the alert watched the
        # case that cannot persist and skipped the one it was written for: an
        # order the planner refuses, sitting paid and un-bought because
        # 8057659490355 is unmapped, with nothing downstream to notice. A
        # refusal is deliberate, but it is deliberate about the plan, not about
        # leaving a customer waiting.
        if alert_after and not done:
            # Shopify's createdAt is UTC. time.mktime would read it as LOCAL
            # time, which on this machine (UTC-5) makes every order look five
            # hours younger than it is - so a 6h alert would not fire until 11h.
            # calendar.timegm reads it as UTC, which is what it is.
            age_h = (time.time() - calendar.timegm(time.strptime(
                o["createdAt"][:19], "%Y-%m-%dT%H:%M:%S"))) / 3600.0
            if age_h > alert_after:
                aged.append((o["name"], round(age_h, 1)))
    if aged:
        log("ALERT: %d paid order(s) past %dh with no rewrite: %s"
            % (len(aged), alert_after, ", ".join("%s (%sh)" % a for a in aged)))
        log("   alert sent via: %s" % ", ".join(ALERTS.raise_alert(CFG, aged, alert_after)))
    else:
        # Clear it only when nothing is overdue, so the file's presence means
        # something rather than being permanent decoration.
        if ALERTS.clear_alert():
            log("   previous alert cleared - nothing is overdue")
    log("pass: %d candidate(s), %d rewritten, %d refused%s"
        % (looked, acted, refused, "" if send else "  [DRY RUN - nothing sent]"))
    return looked


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--send", action="store_true",
                    help="actually commit the rewrites; omit for a dry run")
    ap.add_argument("--once", action="store_true", help="one pass then exit")
    # 20s, and NOT for the reason first written here. The original note claimed
    # rewriting inside ~20s would usually mean AutoDS only ever saw the finished
    # order. #1253 disproved that: the rewrite landed 38 seconds after checkout
    # and AutoDS had imported the six original lines anyway. Either it captures
    # the order within that window or it imports zero-quantity lines regardless,
    # and no poll interval fixes either - a webhook would not fix the second.
    #
    # The originals arriving is fine. They land Unmonitored with no ASIN, which
    # Auto Order skips rather than attempts, and the rewritten lines follow when
    # AutoDS re-reads (~10-25 min) as the only buyable lines on the order.
    #
    # So what 20s actually buys is a short window in which a paid order is still
    # wrong in Shopify - which matters to anyone reading the order in between,
    # and to nothing else. That is reason enough to keep it.
    ap.add_argument("--every", type=int, default=20, help="seconds between passes")
    ap.add_argument("--not-before", default=ACT_FROM,
                    help="ignore orders created before this date (YYYY-MM-DD). "
                         "Default %s - the day the automation started." % ACT_FROM)
    ap.add_argument("--alert-after", type=int, default=6,
                    help="hours before an un-rewritten paid order is flagged")
    a = ap.parse_args()

    if a.send:
        if not claim_single_instance():
            log("ANOTHER ARMED WATCHER IS ALREADY RUNNING - exiting without doing anything.")
            log("   lock: %s" % LOCK)
            return 0
        log("ARMED - this pass will edit real orders.  (writer lock held, pid %d)" % os.getpid())
    while True:
        try:
            one_pass(a.send, a.alert_after, a.not_before)
        except SystemExit as e:
            log("pass failed: %s" % e)
        if a.once:
            return 0
        # Floor of 10s. At 20s this is 180 passes an hour, and each pass is one
        # GraphQL query for the 25 newest paid, un-rewritten orders - well
        # inside Shopify's cost budget. Anything under 10s is burning calls for
        # no gain, since AutoDS's own cycle is measured in minutes.
        time.sleep(max(10, a.every))


if __name__ == "__main__":
    sys.exit(main())
