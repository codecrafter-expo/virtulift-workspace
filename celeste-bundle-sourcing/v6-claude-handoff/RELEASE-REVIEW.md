# UltraSculpt V6 bundle — review-ready draft

Built from `package/CLAUDE-CODE-PROMPT.md`. **Nothing is published.** The live theme
(146022301747) and the V3 product (8021469331507) are untouched and verified unchanged.

The package's README says the archive carries "no permission to publish or change the
live store", and that matches the owner's standing order. Nothing in it was read as
approval; the go/no-go below is yours.

---

## What exists now

| Thing | Value |
|---|---|
| V6 working theme | **146906644531** — `ULTRASCULPT V6 BUNDLE - draft (DO NOT PUBLISH)`, role `UNPUBLISHED`, duplicated from the live theme 146022301747 |
| V6 product | **8045043548211** — `UltraSculpt High-Waisted Tummy Control Leggings V6.0`, status `DRAFT`, published to **0** sales channels |
| V6 handle | `ultrasculpt-high-waisted-tummy-control-leggings-v6-0` |
| Source template suffix | `square-hero-v3` (read from Admin, not assumed) |
| **New template suffix** | `square-hero-v6` → `templates/product.square-hero-v6.json` |
| New theme files | `assets/us-v6-offer.css`, `assets/us-v6-offer.js`, `snippets/us-v6-offer.liquid`, `templates/product.square-hero-v6.json` |
| New Shopify Files | `us-v6-leggings-model-cutout`, `us-v6-free-gifts-duo`, `us-v6-free-gifts-trio`, `us-v6-gift-shorts`, `us-v6-gift-flare` |

### Preview link

```
https://5k20rb-1r.myshopify.com/products/ultrasculpt-high-waisted-tummy-control-leggings-v3-0?view=square-hero-v6&preview_theme_id=146906644531
```

That renders the **V6 template on the unpublished V6 theme**. It uses the V3 product
because a DRAFT product has no storefront URL — see blocker 3. The catalogue data is
identical (same 96 variants, same media, same price), so what you see is what the V6
product will render.

---

## Verified, with evidence

Evidence files are under `build/evidence/`.

| Check | Result | Where |
|---|---|---|
| V6 theme differs from live by **4 added files, 0 changed, 0 removed** | pass | `theme-file-diff.json` |
| V3 product unchanged (id, status, handle, template suffix) | pass | `../build/v6-product-map.json` |
| 96/96 variants mapped V3→V6, 62/62 media, 53/53 metafields | pass | `../build/v6-product-map.json` |
| 5 widths (360/390/430/1280/1440) × 3 tiers, 23 assertions each | **0 problems** | `qa-report.json` |
| Offer columns, unit prices and totals align across all three cards | pass | `qa-report.json` |
| Badges never overlap a title or price; selection does not shift text | pass | `qa-report.json` |
| Exactly one panel expanded; `aria-expanded` matches | pass | `qa-report.json` |
| Counts match the offer table (2/3/4 pairs, shorts on 2–3, flares on 3) | pass | `qa-report.json` |
| No broken images, no horizontal overflow, module fits its column | pass | `qa-report.json` |
| Keyboard: focus stays on the chosen tier after re-render | pass | `qa-report.json` |
| Preserved colour selector still drives the gallery and its label, identically to V3 | pass | `colour-gallery-ab.json` |
| Gallery preview never overwrites bundle pair colours | pass | `qa-behaviour.json` |
| No competing add-to-cart control left on the page | pass | `qa-behaviour.json` |
| Gift sizes come from real Shopify variants, not the demo's invented S–2XL | pass | `qa-behaviour.json` |
| QA added nothing to any cart and submitted no order | pass | `qa-behaviour.json` |
| Shipped module vs approved reference, measured box by box at 390px | matches within ~2px, fonts exact | `reference-diff.json` |
| Draft product cannot render on the unpublished theme (3 orderings tried) | confirmed | `draft-preview-probe.json` |

All storefront traffic in every script is tagged `CelesteQAbot`.

The 30 QA screenshots live in `build/evidence/screens/` on disk. They are **not committed**
— the repo's root `.gitignore` excludes `**/*.png` as regenerable heavy media, and that
rule was left alone. `python tools/qa_capture.py` rebuilds all of them.

### Preserved regions

The V6 template renders on the same product and theme as the untouched V3 template, so
the comparison is an exact A/B rather than a screenshot guess. At all five widths the
header, hero gallery, star row, brand line, heading, subtitle, intro copy and the four
benefit rows are byte-identical in text and computed typography.

One region differs, intentionally: the old **paid/free pair chooser** (`.clx-alo__chosen`,
two instances) is gone, because the new module owns pair selection. Everything else in
the colour selector — the `Color` heading, the selected-colour label, the swatch grid, the
browse rail, the colour-to-hero behaviour — is intact and verified working.

### What was switched off in the V6 template (and only there)

`length_selector`, `size_selector`, `clx_qty_break`, `add_to_bag`, `clx_dynamic_checkout`,
plus the section setting `sq_pair_show`. All of them are competing purchase controls; the
module replaces each one. Kept: the fit cue, the trust bar with its existing rolling
delivery-date logic, the size guide, reviews, FAQ and footer.

The 334 KB `clx-square-pdp` section was **not** cloned — it is over the 256 KB write limit
and nothing in it needed to change. The module is injected through a `custom_liquid`
block, the same mechanism the theme already uses for the fit cue and the quantity break.

---

## Blockers — these need you

### 1. The offer prices cannot be charged at the current V6 unit price

V6 copies V3 at **$49.95** a pair. Against that:

| Tier | Pairs | At list | Offer | Discount needed |
|---|---:|---:|---:|---:|
| Buy 1, Get 1 FREE | 2 | $99.90 | $109.99 | **−$10.09** |
| Buy 2 + 2 FREE Gifts | 3 | $149.85 | $159.00 | **−$9.15** |
| Buy 3 + 3 FREE Gifts | 4 | $199.80 | $189.00 | +$10.80 |

Two of the three tiers would have to *raise* the price, and a Shopify discount can only
reduce a total. The offer table is a repricing, not a discount off $49.95 — which matches
`CURRENT-OFFER-ECONOMICS.md`, where $109.99 is derived from a $25 contribution target with
a $50 CAC, not from the current list price.

The lowest unit price at which all three tiers are discountable is **$55.00**. At
**$109.99** the arithmetic is clean and tier 1 becomes a literal buy-one-get-one:

| Tier | At list | Offer | Fixed discount |
|---|---:|---:|---:|
| b1g1f | $219.98 | $109.99 | $109.99 |
| b2g2f | $329.97 | $159.00 | $170.97 |
| b3g3f | $439.96 | $189.00 | $250.96 |

`tools/phase5_bundle_pricing.py` prints this and the exact `discountAutomaticBasicCreate`
calls it would make. **It is dry-run only and was not run against the store.** Three
quantity-gated fixed-amount product discounts scoped to the V6 product do the job; because
they are non-combining, Shopify picks the single best one, which lands each cart on the
right tier. I did not create them: an automatic discount is live from the moment it
exists, which is a storefront change.

Until then the Add to Bag button is gated by `pricing_live: false` in the template. It
validates every selection, resolves every real variant id, and then **refuses to add**,
explaining why. Nobody can be charged list price for a bundle by accident.

**Decision needed:** the V6 unit price, then approval to create the three discounts.

### 2. The free gifts have no confirmed product

The package specifies "1 black pocket shorts" and "1 black flare leggings" and prices them
from Amazon ($9.09 and $15). No Shopify product is named. I wired two existing catalogue
products as **candidates**, configurable in one line of the V6 template:

- shorts → `Sculpt Pocket Biker Short 7"` (7847426261043, $24.95)
- flares → `Everyday Pocket Flare Legging` (7847409844275, $34.95)

Both have a real Black colourway and real stock states, which is how the module now shows
**XS–XL** instead of the demo's invented S–2XL. **There is no 2XL** in either, contrary to
the mockup. Supplier mapping, fulfilment and cost behind these are unverified, and AutoDS /
DSers were deliberately not touched.

**Decision needed:** confirm these two, or name the real gift products.

### 3. A draft product cannot be previewed on a draft theme

Shopify's draft-product preview (`onlineStorePreviewUrl`) pins the session to the **MAIN**
theme and ignores `preview_theme_id` — I tested both orderings and a combined URL. So
there is no single URL that shows the V6 product *and* the V6 theme. The preview link
above is the closest honest substitute. The only way to get both is to publish V6 to the
Online Store channel, which the brief forbids and I did not do.

### 4. V6 inherited an offer promise nothing honours

The duplicate carries V3's `buy-2-get-1-free` collection and its `promo: Buy 2 Get 1 Free`
tag, but **no active discount resolves to V6** — the live B1G1F is a BXGY that lists
products one by one, and a duplicate is not on that list. Before V6 goes anywhere, either
the tag and collection come off or the discount list includes it.

### 5. Not covered by this build

- Cart-side enforcement that removing a paid pair also removes the free gift. The lines
  carry a shared `_usv6_bundle` id and role properties for readability, but properties do
  not price anything; that guard needs a cart function or app and is out of reach until
  the pricing mechanism exists.
- End-to-end cart/checkout totals, tax and shipping. No cart was written and no order was
  submitted, by design.
- The demo's shipping chooser (Free / Express $9.99) and Shop Pay instalment line were
  **dropped**: the store's real rates are Standard $4.99 / free over $75, Expedited $25,
  Priority $35, so the demo's copy would have been false. Delivery dates come from the
  theme's existing rolling logic, untouched.
- On desktop the module uses the approved *narrow* treatment, because the real PDP
  purchase column is 308–449 px wide while the approved desktop card assumed ~742 px. At
  the 768 px breakpoint, where the column really is ~736 px, the wide treatment applies.

---

## Rollback

| To undo | Do this |
|---|---|
| Everything | Delete theme **146906644531** and product **8045043548211**. Nothing else was created. |
| Just the module | Delete the 4 files listed above from theme 146906644531. |
| The uploaded art | Delete the five `us-v6-*` entries from Shopify Files. |

Nothing to roll back on the live theme or on V3 — neither was written to.

---

## How it was built

`tools/` holds every step, each re-runnable and idempotent:

| Script | Does |
|---|---|
| `sapi.py` | Admin API shim. Resolves the MAIN theme fresh, refuses live writes, checks the 20-theme cap (themeDuplicate fails silently at the cap with an empty error list). |
| `phase1_inventory.py` | Freezes the V3 source: ids, status, real template suffix, variants, media, metafields, collections. |
| `phase1_template.py` | Pulls the assigned template and maps its section/asset/snippet dependencies. |
| `phase2_duplicate_theme.py` | Duplicates live → unpublished V6 theme, verifying the theme count moved by exactly 1. |
| `phase2_duplicate_product.py` | Duplicates V3 → DRAFT V6, builds the old→new variant map, checks V3 is unchanged. |
| `phase4_upload_assets.py` | Uploads the five offer images under `us-v6-*` names. |
| `phase3_build_template.py` | Builds and uploads the V6 template and the three module files. |
| `phase5_bundle_pricing.py` | Dry-run bundle pricing plan and conflict scan. Creates nothing. |
| `qa_capture.py` | 5 widths × 3 tiers, screenshots and assertions. |
| `qa_behaviour.py` | Preserved-control behaviour, gift sizes, the blocked add path. |
| `qa_colour_gallery_ab.py` | V3-vs-V6 A/B of the colour-to-gallery behaviour. |
| `qa_reference_diff.py` | Measures the shipped module against the frozen reference on port 8772. |
