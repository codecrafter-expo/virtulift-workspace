"""Render CHROME_PROMPT.md (paste into Claude in Chrome) from queue.csv + sourcing_list.md.
Run build_queue.py first so the order list is current. No customer PII is written: order numbers and ship-to state only.
Usage: python build_queue.py && python make_prompt.py
"""
import csv, datetime as dt
from collections import OrderedDict

DIR = r"C:\Users\keita\OneDrive\Desktop\celeste-fulfillment-queue"
TARGET, CAP = 10.00, 12.00
BATCH = 10

rows = list(csv.DictReader(open(DIR + r"\queue.csv", encoding="utf-8")))
sourcing = open(DIR + r"\sourcing_list.md", encoding="utf-8").read().strip()

brand = OrderedDict()
orders = OrderedDict()
for r in rows:
    if r["flag"]:
        brand.setdefault(r["order"], r["item"])
        continue
    o = orders.setdefault(r["order"], {"pri": int(r["priority"]), "days": int(r["days_waiting"]), "ship": r["ship_to"], "units": 0, "touched": False})
    o["units"] += int(r["qty"])
    o["touched"] = o["touched"] or bool(r["already"])
units = sum(o["units"] for o in orders.values())
olist = list(orders.items())
batches = [olist[i:i + BATCH] for i in range(0, len(olist), BATCH)]

def fmt_batch(i, b):
    s = ", ".join(f'{n} ({o["units"]}u, {o["ship"]}{", AutoDS failed before" if o["touched"] else ""})' for n, o in b)
    return f"- **Batch {i}** ({sum(o['units'] for _, o in b)} units): {s}"

now = dt.datetime.now().strftime("%Y-%m-%d %H:%M")
P = f"""You are working in my browser for my Shopify store Celeste L'Amour (celestelamour.com,
admin: admin.shopify.com/store/5k20rb-1r), my AutoDS account (app.autods.com) and Amazon.com.
I am already signed in to all three. If any of them asks you to sign in, STOP and tell me. Never type a password.

GOAL
Get every open order below sourced from Amazon and placed through AutoDS, with an Amazon cost per
product of at most ${CAP:.2f} all-in (aim for ${TARGET:.2f}), the right item, colour and size, and a
tracking number flowing back to Shopify. Queue generated {now}: {len(orders)} orders / {units} units.

WHY THESE ORDERS ARE STUCK (read this first, it changes how you work)
AutoDS only receives a Shopify order when the item is stocked at AutoDS's own fulfilment location.
Every one of these orders is assigned to my warehouse location "2605 S Indiana Ave unit 201", so
AutoDS never picked them up, and 11 lines show "Fulfillment failed on AutoDS side". Do NOT try to fix
the routing or the product mappings. For this run, place each order in AutoDS one by one: use the
order if AutoDS already lists it, otherwise use AutoDS's manual/custom order option with the Amazon
link and the shipping address from the Shopify order page.

HARD RULES (these come from real incidents on this store)
1. COST: all-in cost per unit = Amazon item price + shipping + estimated sales tax. It must be
   <= ${CAP:.2f}. Prefer <= ${TARGET:.2f}. A multi-pack only counts if the per-unit price fits AND
   the pack contains the exact colour and size needed. Over ${CAP:.2f} = bucket C, never buy.
2. MATCH: same garment type and the "Must match" features (pockets, high waist, built-in bra,
   scrunch, 7/8 vs full length, capri, bootcut). On 2026-09-23 a customer got plain tanks instead of
   tanks with built-in bras and left two 1-star "scam" reviews. Wrong item = worse than a refund.
   Judge colour by the PHOTO on my listing (link in the table), not by the colour name. My colour
   names are brand names ("Hot Fudge" = chocolate brown, "Carbon" = charcoal grey, "Volcanic Ash" =
   mid grey, "Mood Indigo" = deep navy-purple, "Majolica Blue" = bright mid blue, "Pink Power" =
   bright pink, "Vallarta Blue" = teal-blue, "Hazelnut Black" = very dark brown).
3. SIZE: exact size. "1X" = Amazon plus 1X/16W. "M(8/10)" = M. "Tall" denim = long inseam option.
4. DELIVERY: in stock now, ships to the US, arrives within 5 days (Prime preferred). Seller rating
   >= 4.2 stars with >= 200 reviews.
5. NO THIRD-PARTY BRANDS: never buy or substitute for a "Gymshark" (or any other brand) order.
   These go on the refund list: {", ".join(f"{k} ({v})" for k, v in brand.items()) or "none"}.
6. AUTODS IS DANGEROUS: on 2026-09-29 AutoDS auto-deleted 614 product variants and took the store
   to zero orders for 14 hours. In AutoDS you may ONLY create or place orders. Do NOT import,
   edit, map, re-sync or delete any product or variant. Do NOT change any setting, automation,
   monitoring, price rule or store connection. If AutoDS offers to "import product" or "sync",
   decline.
7. NO DOUBLE BUYING: before buying for an order, search AutoDS Orders AND Amazon "Your Orders" for
   that Shopify order number and for the customer name. If an Amazon order already exists, mark it
   SKIP-ALREADY-ORDERED and move on.
8. NEVER mark an order fulfilled in Shopify yourself. Shopify should only change when AutoDS pushes a
   real tracking number.
9. Do not message customers, issue refunds, edit Shopify products or prices, accept any terms or
   upgrade offers, or enter payment details. Use only the payment method AutoDS/Amazon already has.
10. Every purchase needs my explicit "approve batch N" in this chat first. A batch I approved does
   not approve the next one.

HOW TO WORK FAST
- Source by STYLE, not by row. Most rows are the same few styles in different colours/sizes. For each
  style, find ONE Amazon listing whose colour/size grid covers as many of the needed rows as possible,
  read that grid once, and fill every row it covers. Open at most 3 candidate listings per style.
- Start with these previously vetted listings (Sep 24 benchmark, check price/stock again):
  high-waisted pocket leggings GAYHAY B082QQDVHL ($5.99, 25.7k reviews), FULLSOFT B08K987KMM ($5.39),
  Leafigure B0F9WHCF6F ($5.99); plus-size pocket leggings HLTPRO B0DB2GCLVY ($5.99); capri 2-pack
  Leafigure B0FW44JF6D ($7.99 / 2); belt bag B0BCPVLDX6 (already used for this store's belt bag).
- Style groups: (a) high-waisted tummy-control side-pocket leggings, full and 7/8 length: UltraSculpt
  High-Rise Pocket / Everyday / Training / Sculpt Everyday; (b) scrunch-butt pocket leggings:
  UltraSculpt Leggings / Sculpt Scrunch Pocket, Lift and Training / UltraSculpt Leggings High Rise;
  (c) plus-size pocket legging 1X; (d) bootcut/slight-flare pocket legging; (e) capri and pedal-pusher;
  (f) 5-inch lace-back biker short with pocket; (g) 2-in-1 running short; (h) belt bag;
  (i) tops: twist cropped tank WITH built-in bra, ribbed off-shoulder long-sleeve WITH built-in bra,
  ruched crew tee, keyhole-back halter blouse; (j) ribbed maxi dress with side pockets;
  (k) stretchy wide-leg washed jeans, tall.
- Keep one running table. Do not re-open a listing you already recorded.

PHASE 0: PRE-FLIGHT (about 5 minutes, then STOP)
a. Confirm you are signed in to Shopify admin, AutoDS and Amazon.
b. In AutoDS, confirm which Amazon buying method is connected (AutoDS Fulfillment or my own Amazon
   buyer account) and whether a "mark as gift / hide prices" option exists for Amazon orders. Change nothing.
c. Run the double-buy check (rule 7) for every order in the batch list below.
d. Report: what's signed in, which buying method AutoDS uses, the gift/hide-price option, and the list
   of orders already ordered. Then STOP and wait for me.

PHASE 1: SOURCE (research only, no carts, no checkouts)
Go through the SOURCING LIST in order (P1 Shop orders first). For each S# row record:
S#, Amazon title, ASIN, URL, colour/size you would select, item price, shipping, est. tax, ALL-IN per
unit, Prime/delivery date, seller rating and reviews, colour confidence (EXACT/CLOSE/POOR), features matched.
Bucket each row:
  A = all rules met and colour EXACT
  B = price/size/features fine but colour CLOSE. I decide.
  C = nothing <= ${CAP:.2f} that matches. Give the cheapest real match and its price.
Never stretch a match to fill a row. "No match" is a useful answer. A wrong item is not.

PHASE 2: APPROVAL GATE (one batch at a time)
For the next batch below, show me one table per ORDER: order number, each item, chosen ASIN,
colour/size, qty, all-in cost, bucket. Then the batch subtotal and a running grand total. Put any
B or C rows at the top. Then STOP until I reply "approve batch N" (I may edit rows first).

PHASE 3: PLACE (only the orders I approved)
For each approved order: open it in AutoDS (or create the manual/custom order), set the Amazon link,
exact colour/size and qty, use the shipping address from the Shopify order page exactly as written,
select gift/hide-prices if AutoDS offers it, and place it with the payment method AutoDS already has.
Confirm AutoDS shows the order as ordered with an Amazon order ID. If AutoDS errors, copy the exact
error text, try once more at most, then move on and report it. Never buy the same order twice.

PHASE 4: TRACKING CHECK (end of each batch)
In AutoDS, check that each placed order has tracking sync to Shopify enabled. Report any order where
it is off, but don't change the setting; I'll decide. Do NOT mark anything fulfilled in Shopify.

FINAL REPORT (after each batch, as a table I can paste into a spreadsheet)
Shopify order | S# | ASIN | colour/size | qty | all-in/unit | line total | Amazon order ID | AutoDS status |
est. delivery | tracking (number or "pending") | notes
Then three lists: placed, skipped (already ordered), needs my decision (B/C rows, errors). Last, the
refund list, with the Gymshark orders plus any C rows I choose not to source.

BATCHES (Shop-app orders first, then oldest first; ship-to state shown, the full address is in Shopify)
""" + "\n".join(fmt_batch(i + 1, b) for i, b in enumerate(batches)) + f"""

SOURCING LIST (one row per unique item, with the orders it serves)
{sourcing}
"""
open(DIR + r"\CHROME_PROMPT.md", "w", encoding="utf-8").write(P)
print("wrote CHROME_PROMPT.md:", len(P), "chars,", len(orders), "orders,", units, "units,", len(batches), "batches; refund list:", list(brand))
