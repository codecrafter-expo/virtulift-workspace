# Celeste — Simple BOGO PDP

A whole product page built to `UltraSculpt-PDP-simple-BOGO.pdf`: red bar, minimal
header, photo with a BUY 1 / GET 1 / FREE stamp, deal box, colour + size + length,
one button, three reasons, reviews, three questions, green footer, sticky bar, and
a bag that comes in from the right.

**Staged on dev theme `146337497139` — "SIMPLE BOGO PDP - from live Oct 12 (DO NOT PUBLISH)".**
Nothing is published. Nothing on the live theme changed.

Preview (declines nothing, changes nothing — `?view=` renders the alternate template
without touching the product's template assignment):

```
https://celestelamour.com/products/ultrasculpt-everyday-legging-b2g1f-49-95?preview_theme_id=146337497139&view=simple-bogo
```

> `?preview_theme_id=` pins the whole browser session to that theme. Check
> `Shopify.theme.role` in the console, or open it in a private window.

## Files

| Path | What it is |
| --- | --- |
| `theme/templates/product.simple-bogo.json` | The page: nine sections, in order |
| `theme/sections/sb-announcement.liquid` | Red bar (separate phone wording) |
| `theme/sections/sb-header.liquid` | Wordmark + bag button |
| `theme/sections/sb-main-product.liquid` | Gallery, deal box, picker, button |
| `theme/sections/sb-why.liquid` | "Why people love it" |
| `theme/sections/sb-reviews.liquid` | Rating heading + three quotes |
| `theme/sections/sb-questions.liquid` | Three questions (`<details>`, no JS) |
| `theme/sections/sb-footer.liquid` | Green band |
| `theme/sections/sb-sticky.liquid` | Bar at the bottom |
| `theme/sections/sb-cart.liquid` | The bag + the matching-tank upsell |
| `theme/snippets/sb-number.liquid` | `10837` → `10,837` |
| `theme/assets/sb-pdp.{css,js}` | The page |
| `theme/assets/sb-cart.{css,js}` | The bag |
| `theme/layout/theme.liquid` | Six gated edits — see below |
| `theme/sections/sb-size-chart.liquid` | The size chart, down to Model Fit |
| `theme/assets/sb-size-chart.{css,js}` | …and its behaviour; it must never scroll |
| `theme/snippets/sb-size-chart-data.liquid` | Its numbers — **generated**, see below |
| `tools/patch_layout.py` | Regenerates those edits from a fresh pull |
| `tools/push.py` | Pushes `theme/` to a theme; refuses the published one |
| `tools/size_chart.py` | Builds the chart data; can push it to the live metafield |
| `tools/add_xxl_variants.py` | Adds XXL and reorders it inside the 250 cap |
| `tools/tank_pricing.py` | Holds every tank variant at the brief's $19.95 |
| `tools/build_length_image.py` | Rebuilds `sb-length-compare.jpg` — **not committed** |

```bash
python tools/push.py 146337497139          # push everything
python tools/push.py 146337497139 --dry    # list what would change
```

**Two files in `theme/` are generated, and one of them is not in git.**
`sb-size-chart-data.liquid` is built from the live metafield by
`tools/size_chart.py --build`. `theme/assets/sb-length-compare.jpg` is a raster
image, which this repo deliberately does not track (see `.gitignore` — images are
excluded because they are regenerable, and this one is). Run this once after a
fresh clone, before pushing, or the size chart's "Compare lengths" opens nothing:

```bash
python tools/build_length_image.py --apply
```

## How the offer is wired

Nothing in the deal box is typed in. Pair 1 is the variant's `price`, pair 2 and the
strike-through are its `compare_at_price`, the saving is the difference and the
percentage follows. The brief's own arithmetic falls out of the live variant:

```
49.95 + 59.95 free · was 119.90 · saved 69.95 · 58% off
```

Add-to-bag posts **two lines, not one of quantity 2** — Shopify merges identical
variants unless their line properties differ, and the bag has to name one of them
"Pair 2" and price it at zero. Five hidden properties carry it:

| Property | Why |
| --- | --- |
| `_sb_pair` | `1` or `2` |
| `_sb_free` | pair 2 renders as FREE |
| `_sb_cmp` | compare-at in cents; `/cart.js` does not return it |
| `_sb_set` | ties a pair together, so two sets in one bag stay grouped and in order |
| `_sb_name` | the title *this page* shows, so the bag does not contradict it |
| `_sb_addon` | the tank, so the upsell card knows to stand down |

The underscore keeps all of them out of the customer's view in cart and checkout
while leaving them on the order.

## The six layout edits

`layout/theme.liquid` renders a header group, a footer group, the Halara bag router,
the Halara drawer and two pop-up embeds on every page. This template draws its own,
so each is wrapped in `unless sb_page`, and `sb_page` is only ever true for
`template.suffix == 'simple-bogo'`. That is not tidiness: `hl-drawer.js` patches
`window.fetch` and `XMLHttpRequest` to open the Halara bag on every add site-wide, and
`hl-bag-router.liquid` takes cart links in the capture phase — left alone, one tap on
"Add 2 pairs to bag" opens two bags over each other.

Re-run `tools/patch_layout.py` against a fresh pull if the live layout moves on; it
refuses to apply twice and names any anchor it cannot find exactly once.

## Three things in the store's data, not in this build

1. ~~No Buy-1-Get-1-Free discount exists.~~ **Done 2026-10-13.** Created
   `UltraSculpt Pocket Legging - Buy 1, Get 1 Free`
   (`gid://shopify/DiscountAutomaticNode/1470042931251`), ACTIVE, scoped to this one
   product — see `tools/create_bogo_discount.py` for why that scope and not the
   collection the metafield points at. Measured on a real cart:

   | pairs | was | pays | free |
   | --- | --- | --- | --- |
   | 1 | $49.95 | $49.95 | — |
   | 2 | $99.90 | **$49.95** | 1 |
   | 3 | $149.85 | $99.90 | 1 |
   | 4 | $199.80 | $99.90 | 2 |
   | 6 | $299.70 | $149.85 | 3 |

   At six pairs the `6-Pack Bundle` automatic does **not** also apply: this discount
   sets `combinesWith.productDiscounts: false`, so Shopify takes the better of the two.
   The bag's **"What the bag shows"** setting is now on *what Shopify will charge* — it
   reads the live cart, so if this discount is ever paused the page stops claiming
   $49.95 instead of quietly lying.
2. **The free-shipping promise.** Live rates since 10/06 are Standard $4.99, free over
   $75. The brief promises free shipping at $49.95. Either a shipping rule follows the
   offer, or the copy does.
3. **Every Sculpt Twist Crop Tank variant is out of stock** — 99 variants, 0 available,
   `inventoryPolicy: DENY`. The "+ ADD" upsell is wired correctly and Shopify refuses
   it with *"…is already sold out"*, which the bag surfaces. It works the moment there
   is stock.

## Shopify's 250-variant cap

The product carries **286 variants**; the storefront stops serving at 250, in Liquid
and at `/products/<handle>.js` alike. It is a hard cap and the page cannot see past it.

As of the XXL addition (`tools/add_xxl_variants.py`), 24 colours are fully buyable and
these are not:

* **Kashmir, Iceberg Green, Woodsmoke, Buckskin** — invisible to any storefront page,
  this one included.
* **Pink Power** — partly cut.

It is zero-sum. Every variant added at the head costs one at the tail, which is why the
XXL tool prints the before/after reach and why it adds XXL only for the colours this
page actually sells. The fix at source is fewer variants on the product — splitting
length into its own product, as the `pdp_length_links` metafield already anticipates.

New variants also **append**, so anything added lands past 250 and is unreachable until
it is reordered up. That is what `--reorder` is for, and it is not optional.

This build does not pretend otherwise: the colour row is built from the variants that
exist rather than from the option's value list, and the two dropdowns are rebuilt for
whichever colour is chosen, so the page never offers a combination it cannot add. The
fix at source is fewer variants on the product — splitting length into its own product,
as the `pdp_length_links` metafield already anticipates.

## Notes

* **"Everything fits on the first screen" no longer holds on a phone, by instruction.**
  It held for a while: with the gallery as a band of square tiles the Add button sat at
  **652 of 659**. The gallery was then changed, deliberately, to a **square showing one
  photograph at a time** — a shopper should not see parts of three images and have to
  swipe for a whole one. A full-width square is 390px of a 659px screen, and the
  arithmetic does not survive it: announce bar + header + square come to 456px, and the
  buy box below needs about 385. The Add button now sits at **867 of 659**.

  The two cannot both be had at 390px wide. If the first screen matters more than the
  square, the lever is section 13 in `sb-pdp.css` — delete it and the tile band returns.

  **The sticky bar carries the guarantee instead.** It used to appear only once you had
  scrolled *past* the Add button; it now appears whenever that button is off screen in
  either direction, so there is an add control in reach from the moment the page loads
  and it still never covers the real one. That is the brief's own answer — page 3 gives
  the phone page "a bar at the bottom that keeps the button in reach".
* Review copy (4.6, 10,837, "79% say it fits true to size", three quotes) is rendered
  exactly as the brief specifies, from the product's `pdp_rating` / `pdp_review_count`
  metafields with the quotes as editable blocks. See `celeste-review-counts-unbacked`.
