# The blocked leggings can be bought: 365 variants from DENY to CONTINUE

Asked for on 2026-12-01: "fix stock so customers can purchase the those leggings".

## The diagnosis corrects an earlier claim of mine

I had reported "49 of the 61 survivors have no stock". True, but misleading as a
problem statement: **zero stock was not what blocked anything.** 2,606 variants in
this catalogue sit at or below zero and sell perfectly well, because they are set
to keep selling when out of stock.

The actual block was narrow and nothing to do with quantity:

| inventoryPolicy | tracked | qty | sellable | variants |
|---|---|---|---|---|
| CONTINUE | false | <= 0 | yes | 1,304 |
| CONTINUE | true | <= 0 | yes | 1,302 |
| CONTINUE | true | > 0 | yes | 613 |
| **DENY** | true | **<= 0** | **no** | **264** |
| DENY | true | > 0 | yes | 101 |

264 variants across 7 products were set to DENY, and in **5 of those products not
a single variant could be bought**. The other 101 DENY variants still had stock
and would have gone dark the moment it ran out - including all 100 variants of
`Celeste L'Amour UltraSculpt High Waisted Scrunch...`.

## What changed

`inventoryPolicy` set to CONTINUE on all **365** DENY variants, which is what the
other 54 live products already do.

| product | DENY variants | unbuyable before |
|---|---|---|
| Breeze Crossover Legging | 1 | 0 |
| Celeste L'Amour UltraSculpt High Waisted Scrunch | 100 | 0 |
| Everyday Scrunch Legging | 3 | 3 |
| Luxe Sculpt Capri Legging | 45 | 45 |
| Sculpt Pedal Pusher Legging | 35 | 35 |
| Sculpt Pocket Bootcut Legging | 100 | 100 |
| Sculpt Pocket Legging Plus | 81 | 81 |

**No stock numbers were invented.** Quantities are untouched, negatives included,
for two reasons: this is a dropshipping catalogue where the supplier fulfils, and
an AutoDS store resync would overwrite anything written here anyway. Five products
still read negative (-1 to -4); that is a cosmetic artifact of past oversells and
no longer stops a sale.

## Verified

- Admin API after the run: **0 DENY variants remaining**, and **0 variants not
  sellable** across all 61 live products.
- The storefront's own view, via `/products/<handle>.js`
  (`verify_storefront_available.py`, `storefront-available.json`):

  | product | storefront says |
  |---|---|
  | Sculpt Pocket Bootcut Legging | available, **100/100** variants |
  | Sculpt Pocket Legging Plus | available, **81/81** variants |

  Both had *every* variant unbuyable before. That is **181 of the 264** blocked
  variants confirmed sellable by the storefront itself.

**What is not storefront-verified:** the remaining 83 variants (Everyday Scrunch
3, Luxe Sculpt Capri 45, Sculpt Pedal Pusher 35). Their product JSON came back
**429** - the bot gate, not a refusal - so they rest on the Admin API's word
(`availableForSale: true`, policy CONTINUE) plus the identical change having been
proven on the other two products. The CelesteQAbot label does not come off to get
a cleaner result.

Gotchas this encodes: `/cart/add.js` and even `/products/x.js` answer this label
**429** once requests land close together, which is a gate and not a refusal, so
attempts are paced and retried; and a **422 "already sold out"** seconds after a
policy change is the storefront's cached copy, not the truth - the same variant
read `availableForSale: true` from the Admin API at that moment.

## Part two: the negative counts, zeroed (2026-12-02)

The owner then asked for the negative stock counts to be cleared. The scope was
wider than the five products I had quoted: **52 variants across 11 products**,
all at `2605 S Indiana Ave unit 201`, including 4 variants of the V10 landing
page product and 24 of the B1G1F pocket legging.

`zero_negative_stock.py` sets **on_hand** to 0 on each, reason `correction`. 94
inventory changes recorded, 0 errors. **47 of the 52 now read 0.**

**on_hand, not available** - and that distinction is the whole point for the
other five. `available = on_hand - committed`, and those five already had on_hand
0 with a committed unit, so they still read **available -1**. That is the honest
number: a paid order is holding a garment the store does not have. Forcing
available to 0 would have made Shopify record on_hand 1, inventing stock to
satisfy an order.

All five trace to real paid orders, and two have been sitting since early
October:

| variant | order | placed | status |
|---|---|---|---|
| Seamless Scrunch Legging / Black / L | **#1256** | 2026-11-23 | unfulfilled, paid |
| Sculpt Scrunch Pocket / Blackberry Cord | **#1206** | 2026-10-07 | partially fulfilled, paid |
| Sculpt Scrunch Lift / Vallarta Blue | **#1189** | 2026-10-04 | unfulfilled, paid |
| Sculpt Scrunch Pocket / Pink Power | **#1189** | 2026-10-04 | unfulfilled, paid |
| Sculpt Scrunch Lift / Carbon / 7/8 | **#1186** | 2026-10-03 | unfulfilled, paid |

They will clear themselves the moment those orders are fulfilled or cancelled.
Nothing here changed a price or a policy, so the V10 bundle Function and the
CONTINUE policy are untouched.

## Rollback

```powershell
cd C:\Users\keita\OneDrive\Desktop\celeste-bundle-sourcing\stock-policy-20261201
python allow_oversell.py --rollback policy-rollback-20261202T045145Z.json --confirm
```

That file holds the prior `inventoryPolicy` and quantity of all 365 variants.

```powershell
python zero_negative_stock.py --rollback stock-zero-rollback-20261202T051237Z.json --confirm
```

That one puts the 52 on_hand counts back to the negatives they were.
