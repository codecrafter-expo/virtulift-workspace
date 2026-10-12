# Facts ledger — verify before every batch

Everything below is **a snapshot, not a source of truth.** Prices, colourways, offers and
inventory move. Re-read them live, then use them. Gate **G8**: when a brief disagrees with
Shopify, Shopify wins and you say so.

Store: **Celeste L'Amour** · `5k20rb-1r.myshopify.com` · storefront `celestelamour.com`

---

## The one query to run first

```graphql
query AdFacts($handle: String!) {
  productByIdentifier(identifier: {handle: $handle}) {
    title handle status totalInventory
    priceRangeV2 { minVariantPrice { amount } maxVariantPrice { amount } }
    compareAtPriceRange { minVariantCompareAtPrice { amount } }
    options { name optionValues { name } }
    offerFamily: metafield(namespace: "custom", key: "offer_family") { value }
    sizeChart:  metafield(namespace: "custom", key: "pdp_size_chart_data") { value }
    collections(first: 10) { nodes { handle } }
    variants(first: 100) {
      nodes { title availableForSale inventoryQuantity price compareAtPrice }
    }
  }
}
```

Read `variants` for real availability. `totalInventory` on the product nets positives against
negatives and will hide a sold-out colourway inside a healthy-looking total.

---

## Hero leggings — verified 2026-10-12

| | **Hero A — everyday** | **Hero B — scrunch** |
|---|---|---|
| Title | UltraSculpt™ High-Rise Pocket Legging | Sculpt Scrunch Pocket Legging |
| Handle | `ultrasculpt-everyday-legging-b2g1f-49-95` | `lamour-ultrasculpt-high-waisted-scrunch-butt-lifting-tummy-control-pocket-shaping-training-leggings` |
| Price | $49.95 (compare-at $59.95) | $39.95 (compare-at $44.99) |
| Colourways | 11 | 22 |
| Sizes | XS · S · M · L · XL | XS · S · M · L · XL |
| Lengths | 7/8 · Full | 7/8 · Full |
| `offer_family` | `b2g1f` | `b2g1f` |
| `totalInventory` | **−21** (oversold) | **0** |

**These are two different garments**, not two photos of one. A has a flat seat; B has a scrunch
seam. Do not cross their reference images, spec callouts or hero shots. B's legacy spec card has
carried a third-party brand name — check before it goes in frame.

**Both were out of stock on 2026-10-12.** Gate **G5**: creative can be built, but no paid traffic
until inventory is real.

### Supporting products
| Title | Price | `offer_family` |
|---|---|---|
| Sculpt Pocket Bootcut Legging | $32.95–39.95 | `volume` |
| Sculpt Pedal Pusher Legging | $20.95–29.95 | `b2g1f` |
| Luxe Sculpt Capri Legging | $22.95–39.99 | `b2g1f` |
| Seamless Ruched 7/8 Legging | $29.95 | `b2g1f` |

The seamless line's donor image library is partly contaminated with recoloured third-party
originals. Do not pull reference frames from it without checking provenance (G4).

---

## Sizes

**XS–XL. There is no XXL.** Never write "XS–XXL" or "up to 3XL" on a creative.
The US size ladder has been wrong before — shifted by a full size — so a size claim beyond the
option list needs the `custom.pdp_size_chart_data` metafield, which is the live source.

---

## Colourways — one photo, recoloured

Colourway photography is pixel-aligned: the same shoot recoloured per variant. Useful for a
flat-lay grid, misleading as "three different shoots". One exception is Dawn Brown, which is a
genuinely separate shoot. Treat an apparent fabric-texture difference between colourways as a
recolour artefact, not a product difference, unless you have verified otherwise.

---

## Offer — read it live, twice

1. Product metafield `custom.offer_family` → currently `b2g1f` on both heroes.
2. The active **Shopify Function**. Native BXGY is **expired**; B2G1F runs as a per-product
   Function with `selectionStrategy: ALL`.

**A `discountNodes` listing query will not show it.** Confirmed again on 2026-10-12: the listing
returned Fermat app discounts, free-shipping codes and a pile of expired TxtCart codes — and no
B2G1F. A listing is not evidence that no offer is live.

The offer string also appears in the Kaching widget, the PDP pill, a JS scrubber and the
announcement bar. These drift. The creative must match the **Function**, not whichever surface you
happened to read.

Pricing math at verified prices — recompute, do not copy:
- Hero A B2G1F → 3 for $99.90 (an effective $33.30 each), clears the $75 free-shipping threshold.
- Hero B B2G1F → 3 for $79.90 (an effective $26.63 each), clears it.

Also live: an unlisted belt-bag auto-add app has been adding a $12.95 item to carts. If an ad
promises an exact cart total, verify the cart actually lands there.

---

## Shipping — verified 2026-10-12

| Method | Price |
|---|---|
| Standard (3–5 business days) | $4.99 |
| Standard — free tier | $0.00 (threshold $75+; re-verify the threshold itself) |
| Expedited (2 business days) | $25.00 |
| Priority (1 business day) | $35.00 |
| UK Express | $11.00 |

Delivery-date copy has previously disagreed with what the cart shows. Do not put a delivery date
on a creative.

---

## Returns

**Return-and-rebuy. There are no free exchanges.** Any creative that says "free exchanges",
"easy exchanges" or "swap your size free" is making a false claim (G2).

---

## Brand design system (live)

- White background · `#333` body text · `#DDD` rules · `#244317` green for the add-to-cart action
- Fonts: Mukta · DM Sans · Figtree · Karla
- All ten theme colour schemes are purple regardless of their names — do not sample a scheme for a brand colour

Match these in static ad layouts so the ad and the landing page read as one brand.

---

## Volumes — the number that keeps copy honest

Roughly **193 orders lifetime**, against review counts in the thousands rendered on the site.
**71% of buyers buy a single pair**, so "most popular" on a 3-pack is false.

This is the arithmetic behind gate **G2**. Keep it in view when a format wants social proof.
