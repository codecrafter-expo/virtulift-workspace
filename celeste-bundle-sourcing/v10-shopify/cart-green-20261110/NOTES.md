# The bag's green now matches the V10 product page (2026-11-10)

## What it was

The bag carried `--sb-green: #244317`, the older theme green. The V10 product page renders
**#095946**. Read off the live page rather than taken from a stylesheet: the promo bar, the
add-to-bag button and the pair numbers all computed to #095946, and `--v10-accent` agreed.

Two literals carried every green in the bag:

  `--sb-green: #244317`  - 9 uses: the savings bar, "Keep shopping", the upsell label, the
                           + ADD button's border / text / hover fill, the free and save row
                           figures, and the CHECKOUT button
  `#1C3512`              - the CHECKOUT hover, and nothing else

## What changed

  `--sb-green`           #244317 -> #095946
  `.sb-cart__go:hover`   #1C3512 -> #074637

The hover was derived, not eyeballed. #244317 -> #1C3512 is a x0.78 darkening, so #095946
darkened the same way lands on #074637 and the press state sits exactly as far from its
base as it did before.

## Scope - deliberately only the cart

A theme-wide sweep of 484 files found `--sb-green` declared in THREE places:

  assets/sb-cart.css        the bag          <- changed
  assets/sb-pdp.css         the simple-BOGO PDP   <- left alone
  assets/sb-size-chart.css  the size chart        <- left alone

The bag redeclares its tokens on `.sb-cart` instead of inheriting them (see that file's own
header), so the three are independent and this cannot leak. The request was the cart, so
only the cart moved. **The other two surfaces are still on #244317 and that is DELIBERATE** -
the owner was asked on 2026-11-10 and said to leave them. Do not "tidy" them to #095946
in a later pass; the bag matching the V10 page is the whole of what was wanted.

The bag is one surface for the whole store, so this shows on every product's cart, not only
V10's. There is only one cart.

## Verified in the browser

    bag  --sb-green   #095946
    V10  --v10-accent #095946
    rendered banner   #095946     -> all three identical

Read with the bag's own markup present on the V10 page, since cart writes are still 429d.

Hash: sb-cart.css 765b15ca -> 63305318. Read-back matched.
