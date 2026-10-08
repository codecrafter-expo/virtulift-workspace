# `custom.offer_family` vs the offer each product is really in

`custom.offer_family` is what the PDP cross-sell cards, their tab headings and
the Shop the Look cards label a product with. The DISCOUNT comes from collection
membership. Where the two disagree, the card promises a discount checkout will
not honour.

| product | handle | offer collection | offer_family says | should be |
|---|---|---|---|---|
| Cool-Touch Ruched Crew Top | `celeste-round-neck-short-sleeve-ruched-cool-touch-yoga-sports-top-upf50-10-134` | `buy-2-get-1-free` | **volume** | `b2g1f` |
| Corduroy Mid-Rise Pant Extended | `hl-mid-rise-button-zipper-side-pocket-corduroy-casual-pants` | `offer-2for59-3495` | **pack59** | `2for59` |
| Everyday Kick-Flare Pant | `hl-high-waisted-back-side-pocket-slight-flare-work-pants` | `offer-2for59-3495` | **pack59** | `2for59` |
| Everyday Padded Crop Tank | `celeste-in-my-feels-tank-tops` | `buy-2-get-1-free` | **volume** | `b2g1f` |
| Everyday Zip-Pocket Flare Pant | `hl-flex-high-waisted-side-zipper-pocket-work-flare-pants-10-566` | `offer-2for59-3995` | **pack59** | `2for59` |
| Ruched Cool-Touch Tank | `celeste-round-neck-ruched-cool-touch-yoga-tank-top-10-743` | `buy-2-get-1-free` | **volume** | `b2g1f` |
| Sculpt High-Rise Pocket Legging | `hl-everyday-leggings-high-rise-full-length-side-pocket` | `offer-2for59-3495` | **pack59** | `2for59` |
| Sculpt Stripe Baggy Pant | `hl-ultrasculpt-high-waisted-tummy-control-color-block-stripes-yoga-baggy-pants-with-pockets-10-944` | `offer-2for69-3995` | **pack69** | `2for69` |
| Sculpt Twist Crop Tank | `ultrasculpt-twist-tank` | `buy-2-get-1-free` | **volume** | `b2g1f` |
| Washed Baggy Wide-Leg Jean | `hl-high-waisted-multiple-pockets-wide-leg-washed-stretchy-knit-casual-jeans` | `offer-2for69-4495` | **pack69** | `2for69` |

10 mismatched of 207 active products with an offer.

## Proof that the collection is the truth, not the metafield

`ultrasculpt-twist-tank`, added to cart on the live storefront:

| qty | charged | Shopify's discount |
|---|---|---|
| 1 | $19.95 | none |
| 2 | $39.90 | **none** - the card's "Buy 2, 10% Off" pays nothing |
| 3 | $39.90 | `Buy 2, Get 1 Free -$19.95` |
| 4 | $59.85 | `Buy 2, Get 1 Free -$19.95` |