# celeste-pdp-square-gallery

A duplicate of the Halara-style legging PDP with four changes, staged for review on an
**unpublished** theme. Nothing here is live.

| | |
|---|---|
| Preview theme | **146535022643** — "SQUARE HERO PDP - review Oct 19 (DO NOT PUBLISH)" |
| Duplicated from | `templates/product.buy-2-get-1-free.json` + `sections/shopdev-halara-legging-product-page-new.liquid` on MAIN `146022301747` |
| New template suffix | `square-hero` |
| Preview (everyday legging) | `https://celestelamour.com/products/ultrasculpt-everyday-legging-b2g1f-49-95?preview_theme_id=146535022643&view=square-hero` |
| Preview (scrunch legging) | `https://celestelamour.com/products/lamour-ultrasculpt-high-waisted-scrunch-butt-lifting-tummy-control-pocket-shaping-training-leggings?preview_theme_id=146535022643&view=square-hero` |

`?view=square-hero` renders the new template on a product that is not assigned to it, which
is how the two leggings above are previewed without being changed.

## The product that owns this template

| | |
|---|---|
| Product | **8021324103731** — "UltraSculpt High-Waisted Tummy Control Leggings" |
| Handle | `ultrasculpt-high-waisted-tummy-control-leggings` |
| Duplicated from | 8020789329971, the everyday legging |
| Status | **UNLISTED** (owner approved 2026-10-19) — reachable by direct URL, out of storefront search and the sitemap |
| Template | `square-hero` |

Duplicated with `productDuplicate`: 286 variants, 235 media and all 53 metafields came
across, and it is in the same five collections, including `buy-2-get-1-free`.

It was created as a draft (404 on the storefront), then switched to UNLISTED on the owner's
say-so, matching the shop's two other template-carrier copies (the Packs page and the Mix &
Match bundle):

```
python tools/duplicate_product.py --set-status UNLISTED --id 8021324103731 --write
```

That switch also published it to Online Store, Microsoft Copilot and Meta AI and Muse — the
same three channels as its source. The script refuses ACTIVE, which is what would put it
into storefront search and the sitemap.

Two things it is worth being able to find again:

- It sits in `avada-best-sellers`, `best-seller-clone` and `buy-2-get-1-free`. UNLISTED keeps
  it out of search and the sitemap, not out of a collection page, so it can still be
  stumbled on there. Removing it from those collections is a separate decision.
- The **published** theme has no `templates/product.square-hero.json`, so on it the product
  falls back to the default `product.json` and renders normally — HTTP 200, title, price,
  ADD TO BAG (`tools/check_live_fallback.py`). The square-hero layout is only on the preview
  theme. That check has to run in a browser context that has never seen
  `?preview_theme_id=`, because that cookie pins the session to the preview theme.

Two notes on `productDuplicate`: with `synchronous: false` the mutation returns
`newProduct: null`, so a run that looks like it failed has in fact created the copy — the
script now finds it by title and finishes it rather than making a second one. And the copy
inherits `custom.pdp_rating` 4.6 / `custom.pdp_review_count` 10,837 from its source;
carried forward, not invented, and left alone.

## What changed

1. **Square gallery.** Tiles and thumbnails are 1:1 on phone and desktop (was 455 / 569).
   `assets/hl-pdp-parity.css` pins the mobile tile to `358 / 448` with a `(1,6,1)` selector
   and `!important`, so each override repeats that chain plus `.clx-sqp`.
2. **Gallery first.** The brand / title / price / rating strip that used to sit *above* the
   gallery on mobile is gone; the first thing on the page is now photography.
3. **Hero copy under the thumbnail rail** — the Gruns / Simply Revival pattern: star row,
   brand line, name, sub-headline, bold promise + description, then icon benefit rows.
4. **Price deferred.** It is not in the hero copy at all. On mobile it first appears in the
   info panel, right above the colour picker (~1,060px down a 390px-wide page, so below the
   fold). Desktop is unchanged: the info panel beside the gallery still carries it.

Desktop keeps its two-column layout — the hero copy block is mobile-only unless
"Also show it on desktop" is ticked in the section settings.

## The announcement bar

A slim bar across the top of the page, above the gallery - green `#244317` with a red
`#B40A0A` "Limited time" pill and a pulsing dot, one line, the same at every width. It
replaced an earlier card-shaped banner that sat in the flow under the thumbnails.

Urgency without a fake timer: set **Offer ends at** to a real timestamp with an offset
(`2026-10-26T23:59:00-04:00`) and a live countdown appears in the bar. Blank means no timer
at all - it never restarts per visitor. Leaving **Offer** blank makes the bar fall back to
the product's own `custom.pdp_promo_text`.

## A $0.00 checkout, and how it is shut

Seen on the preview 2026-10-20: a bag holding ONE line - the free pair - reading
`Total $0.00` with a `CHECKOUT - $0.00` button.

`assets/sb-cart.js` priced a line at zero on the strength of its `_sb_free` flag alone:

```js
var effective = MODE === 'offer' && prop(item, '_sb_free') === '1' ? 0 : item.final_price * qty;
```

Nothing checked that the pair being PAID for was still in the bag. Any cart left holding
only the free line therefore cost nothing. The flag now has to be backed by a
`_sb_pair: 1` line in the same `_sb_set`; an orphan falls back to its real price, so the
worst case is a line that costs what it says rather than a cart that costs nothing.
Verified by building that exact cart on purpose: it now reads **Total $49.95**.

How it arose here: for a while this page added only the free pair and left the pair being
paid for to the theme, and those two writes raced - one line was silently dropped, which
is in the round-three notes. That code is gone (one request adds both), but the guard is
the thing that matters, because a bag can lose a line in ways the page does not control.

**The published theme was exposed too, and is now patched** (owner approved by name,
2026-10-20; `tools/push_live_sbcart.py`, backup in `backup/`). `/cart` renders the bag
through `{% section 'sb-cart' %}`, which takes the section's SCHEMA defaults rather than a
template's - and `pricing_mode` defaults to `offer`, the branch that zeroes a line on its
flag alone. So the live store was one orphaned line away from a $0.00 checkout, not just
the preview.

Verified on the published store: an orphan free pair now reads **Total $49.95**, and an
ordinary two-line offer cart still reads **$49.95**, unchanged (`tools/verify_live_guard.py`).

One trap: re-reading the file through the Admin API immediately after `themeFilesUpsert`
returns the OLD content and the OLD checksum. The write had landed; the read was cached.
Wait a few seconds before confirming, or you will talk yourself into pushing twice.

## Two more from the same round

- **The bag drawer was rendering raw at the bottom of the product page** - a giant check
  mark and an unstyled list. `sb_cart` had been added to these templates so the drawer
  could open in place, but the store-wide router sends every add to `/cart` before any
  drawer can show, and `layout/theme.liquid` only loads `assets/sb-cart.css` behind
  `sb_page`, which is keyed to `simple-bogo`. The section is off these templates now. The
  bag itself is unaffected: `/cart` renders sb-cart for any cart carrying `_sb_set`.
- **"Keep shopping"** returns to the product just left. The product page writes its own
  path to `sessionStorage`, and the bag reads it instead of the link set in the editor.

## Fifth round (2026-10-20)

| Change | Notes |
|---|---|
| Cards never misalign | The grid was `1fr 1fr`. A track's default minimum is its CONTENT, so the nowrap label "2 Free pair Grass Grey Green" pushed its own column to 209px against the other's 168px. `minmax(0,1fr)` caps the track and the label clips; both stages now measure 173x173 at the same y whatever the colour is called. |
| Delivery date | Centred, 15px, ringed in the brand green rather than a tint - it was 11.5px and left-aligned, because the section sizes every span in the info panel. |
| Instalment line | It WAS rendering, just not where it was put: the cross-sell section inserts itself after the add-to-bag block at run time, so a line added as that block's next sibling ended up below it. It is appended inside the block now. |
| Express changes the price | Choosing Express moves the button to `$129.89 / $59.94` ($49.95 + $9.99) and back again, and the choice already rides on both cart lines and the cart attributes. |

**Express stays a checkout rate** (owner's call, 2026-10-20). A product page cannot
preselect a carrier rate - Shopify picks that at the shipping step - and adding a $9.99
line item instead would double-charge against the rate. So:

- the button quotes what the BAG will charge and nothing more; it does **not** add the
  $9.99, because a button reading $59.94 against a $49.95 bag is wrong at exactly the
  moment the shopper is checking;
- choosing Express shows **"Express shipping ($9.99) is added at checkout."** under the
  delivery date, so the figure is never a surprise;
- the choice still rides on both cart lines (`_sb_ship`, `_sb_eta`) and the cart
  attributes, so it reaches the order either way.

## OPEN: the second pair is not actually free yet

Measured 2026-10-20. Adding two pairs from any of these three previews leaves
`/cart.js` at **$99.90** across two lines, and the shop has **no active B1G1F or B2G1F
automatic discount** - `discountNodes` returns only Fermat's two and Kaching Upsell (2.0).

The bag still *displays* $49.95, because sb-cart's `offer` mode prices the `_sb_free` line
at zero for display. So the page, the bag and the checkout do not agree: the page promises
a free pair, the bag shows one, and nothing has been found that makes it free.

Function discounts can apply at the checkout rather than in `/cart.js`, so the definitive
test is taking a cart to the checkout's first step. That has not been done - it needs a
decision, because it means starting a real checkout. Until it is, treat the free pair as
**unproven**.

## Fourth round (2026-10-20)

**One type scale.** The colour and delivery blocks were Mukta 11.5/600 against the theme's
own Length and Size at DM Sans 15/600 - a different family, two sizes down. Everything now
uses the measured pattern:

| | |
|---|---|
| heading | DM Sans 15 / 600 / `#333`, line-height 22.5 |
| value | to its right, 15px, the chosen colour in bold `#333` |
| rhythm | `margin-top: 21px` per block, nothing below |

The size had to be fought for: the section sets
`.pp-section-<id> .m-product-info--wrapper p, span, li { font-size: var(--pp-body-font-size) }`
at (0,2,1), which is what pulled 15px down to 11.5px. The step labels shortened to
**Colour** and **Free pair** so heading and value fit one line in a narrow column, reading
the way `Length  7/8 Length` does. Measured gaps: colour -> length 21px, length -> size 20px.

**The fixed bar was covering the top of the hero.** The rule that makes room for it read
`.clx-sqp[data-section-type]`, which matches nothing: `clx-sqp` is on the `<section>` the
schema builds, `data-section-type` is on the inner div. No padding was applied, so on first
paint the bar sat over the photograph. It is `.clx-sqp` now, with a sensible fallback for
the moment before the height is measured. Checked: the first tile starts 12px below the
bar, and the image is 389x389 natural in a 358x358 box, so nothing is cropped.

## Third round (2026-10-20)

| Change | Where | Notes |
|---|---|---|
| Colour row under the thumbnails | all three | The lululemon row: `Colour  <name>` and a line of swatches straight under the gallery. It sets **the pair being paid for** and drives the gallery through the theme's own hidden swatch. The free pair keeps its own default. |
| V3 picker rebuilt | V3 | The Alo collection card, twice: a photograph you can swipe inside the card, dots under it, a swatch row, the name last. Moved down with the rest of the choices (`sq_pair_place: info`). |
| Announcement bar sticky | all three | Rides under the header. **Fixed, not sticky** - the section's own root carries `overflow-x:hidden`, which makes a sticky child scroll with that box and never stick. `--clx-hdr` and `--clx-annc` are measured in script because the header collapses as the page scrolls. The red rule under it is gone. |
| Sticky Add to Bag | all three | The theme's own bar, which `hl-pdp-parity.css` switches off with `body.hl-pdp-page #MainContent .pp-sticky-atc{display:none}` -> (1,2,1). One more class brings it back, and only below the real button. |
| Add to Bag price | all three | `+ ADD TO BAG  [$119.90 $49.95]  ->` in a translucent white chip on the same green button - the figures were inheriting the button's colour and coming out black on green. The struck figure is **two pairs at the compare-at price** (2 x $59.95), because two pairs is what the button adds; the live figure is the $49.95 actually charged. |

Alignment traps worth keeping: the FREE badge used to sit in the free column's label, where
it wrapped to a second line and shunted that whole card down out of line with the paid one -
it is absolutely positioned on the photograph now. The labels are one line, fixed height, with
the chosen colour in bold to the right. And `priceOnButton` reads the parsed variants, so it
has to run again at the end of init; called before them it silently rendered nothing.

## Second round (2026-10-20)

Applied to all three unless noted.

| Change | What it does |
|---|---|
| Announcement bar | One line, no "Limited time" pill: `BUY 1, GET 1 FREE + FREE SHIPPING - ENDS SOON!`. The urgency is a `sq_promo_tail` setting now. |
| "Check Your Cart" bar | `hl-bag-router` drops it on screen the moment anything is added, on top of an add-to-bag button still in view. Scoped CSS hides it until an IntersectionObserver says the real button has scrolled past. |
| Price | Gone from above the colour choice; it is printed on the button instead (`+ ADD TO BAG  $59.95 $49.95`), re-rendered on every variant change. |
| Sizes | XS S M L / XL 2XL 3XL 4XL - four across, two even rows. |
| Capri, 1X-4X | Removed. They were `custom.pdp_length_links` and `custom.pdp_plus_size_links`, cross-links to other products; the sizes are real variants here now. |
| V1 colour cards | One swipeable line instead of two rows of three - six cards stacked two deep pushed everything below off the screen. |
| V2 colour picker | Two columns, the Alo card twice: a preview image of the chosen colour over a swatch rail showing 4.5 of 6, so nobody scrolls back to the gallery to see a colour. |

### The new sizes

XXL was renamed **2XL** and **3XL / 4XL** were created for every colour and length:
72 variants -> **96** on each of the three products (`tools/extend_sizes.py`, snapshots in
`snapshots/`).

Measurements come from the SINOPHANT listing the owner pointed at
(`amazon.com/dp/B0CKZ4ZWYG`), read off its own size chart:

| Amazon row | Waist (in) | Hip (in) |
|---|---|---|
| XX-Large | 32-38 | 41-45 |
| 3X-Large | 38-42 | 46-54 |
| 4X-Large | 42-46 | 55-60 |

Those bands are wide and overlap - XX-Large alone spans this product's L **and** XL - so
they are used as outer bounds and the ladder continues at this product's own step (about
+3in waist, +3in hip) from XL at waist 34-36.5 / hip 43.5-46:

| Size | US | Waist (in) | Hip (in) |
|---|---|---|---|
| 2XL | 18 | 37-39.5 | 46.5-49 |
| 3XL | 20/22 | 40-43 | 49.5-53 |
| 4XL | 24/26 | 43.5-46 | 53.5-57 |

Every value sits inside the matching Amazon band. Inseam and outseam are carried over from
XL, which is what the SINOPHANT chart does too (26.5-27.5in from Small-Medium to 4X-Large).

## Three versions to compare

One section, three templates, three products. They differ only in how a colour is chosen,
where that choice sits, and whether the delivery block is on.

| | V1 | V2 | V3 |
|---|---|---|---|
| Template | `product.square-hero.json` | `product.square-hero-v2.json` | `product.square-hero-v3.json` |
| Product | 8021324103731 | 8021462777907 | **8021469331507** |
| Handle | `...-tummy-control-leggings` | `...-leggings-v2-0` | `...-leggings-v3-0` |
| Colour UI | photo cards | colour dots | colour dots |
| Colour sits | with size and length | with size and length | **above the product name**, under the thumbnails |
| Delivery choice | - | - | **yes**, with live dates |
| Wallet beside ATC | - | - | **yes** |

All three are UNLISTED, carry the square photography and the same six colours, and were
duplicated from the V1 copy, so nothing else differs. Three settings do the work:
`sq_pair_style`, `sq_pair_place`, `sq_ship_show`.

`python tools/compare_versions.py` shoots all three at the same three points in the page
and stitches them side by side.

## V3: delivery choice, wallet row, instalments

Free shipping (4 business days) or Express (2 business days, $9.99), the two trust lines
under them, and a delivery date right above the button that follows whichever is picked.

- **The dates are worked out in the browser, not in Liquid.** A Liquid date is baked into
  the cached HTML and would be wrong by the next morning. Business days only, weekends
  skipped, and anything after the cut-off hour counts from the next working day.
- **The choice is recorded, not charged.** It goes onto both cart lines (`_sb_ship`,
  `_sb_eta`) and onto the cart attributes, so it reaches the order either way. Pricing is
  the checkout's job, and the rates were changed on 2026-10-20 to match the page
  (`tools/set_shipping_rates.py`, snapshot in `snapshots/`):

  | General profile, Domestic (US) | before | after |
  |---|---|---|
  | Standard (3-5 Business Days) | $4.99 under $75, free from $75 | **free on every order** (the paid rate is deactivated, not deleted) |
  | Expedited (2 Business Days) | $25.00 | **$9.99** |
  | Priority (1 Business Day) | $35.00 | unchanged |

  Verified against `/cart/shipping_rates.json` for a US address on both a one-pair and a
  two-pair cart. Note the scope: the General profile covers 500 variants, so free standard
  shipping is now store-wide, not only on these leggings - scoping it would mean a separate
  delivery profile. `tools/check_checkout_rates.py` re-runs the check.
- **Apple Pay sits to the left of Add to bag.** It is Shopify's own dynamic-checkout
  button moved into the row, not a copy - a copy would not check out. It only draws when
  the browser has a wallet, so it is invisible in a headless test and on a desktop without
  one; the button takes the full width in that case. The block carried `"disabled": true`
  on the source template, which is why enabling the setting alone rendered nothing.
- The instalment line sits under the button, as a text setting.

One trap worth keeping: the ATC block IS the flex row, rather than the button and wallet
being moved into a new wrapper. The cross-sell section inserts itself after the add-to-bag
block at run time; with a wrapper it landed inside the row, took the full width and
squeezed the button to nothing.

## Two versions to compare

One section, two templates, two products - they differ in exactly one thing, how a colour
is chosen.

| | V1 | V2 |
|---|---|---|
| Template | `product.square-hero.json` | `product.square-hero-v2.json` |
| Product | 8021324103731 | **8021462777907** "...Leggings V2.0" |
| Handle | `ultrasculpt-high-waisted-tummy-control-leggings` | `ultrasculpt-high-waisted-tummy-control-leggings-v2-0` |
| Colour UI | a photo card per colour | round colour dots, what a collection card uses |
| Picker height | 682px | **178px** |
| Length lands at | 1853px | **1348px** |
| Page height | 11000px | 10455px |

Both are UNLISTED, both carry the square photography and the same six colours. The V2
product was duplicated from V1 rather than from the original 29-colour product, so nothing
else differs. The switch is one section setting, `sq_pair_style`.

## The bag

Adding writes `_sb_set` on both lines, and `layout/theme.liquid` already says that a cart
carrying `_sb_set` renders **sections/sb-cart.liquid** - the bag from the live offer page -
instead of hl-bag. So this template inherits that cart without a gate of its own: the bag
reads "Your bag (2)", labels the two lines Pair 1 and BUY 1 GET 1 FREE, and skips the
$4.95 Shipping protection line that hl-bag's own script adds (hl-bag is not rendered, so
it never runs). Verified end to end.

The page still goes to `/cart` rather than opening a drawer in place. That is store-wide,
not this template: `hl-drawer.js` patches `window.fetch` and `XMLHttpRequest` to route
every add on the store, and a bare `/cart/add.js` call with no click and no events of our
own redirects just the same. `theme.liquid` turns that off behind `sb_page`, which is
keyed to `simple-bogo` and also strips the header and footer group - too blunt to borrow
for a product page. `sb_cart` is on both templates and opens on `sb:cart:open`, ready for
the day that router is scoped.

## Two colour pickers: the paid pair and the free one

Photo cards, one per colour, in two steps - "1 Pick your colour" and "2 Pick your free pair"
with a FREE badge - sitting directly above Length and Size. Every choice is a picture of the
thing, so nobody scrolls back to the gallery to see what a colour looks like.

The theme's own swatch grid is not removed, it is hidden and still driven: clicking a card
clicks the matching `.pdp-color-swatch`, so the gallery swap, the variant lookup, the price,
the size availability and the URL all keep working through the theme's code rather than a
second copy of it. A MutationObserver watches that grid so step 1 also follows a colour the
theme changes on its own.

**The bag gets two lines.** The theme adds the pair being paid for; this adds the free pair
as a second line with `_sb_pair: 2` / `_sb_free: 1`, the same line properties
`assets/sb-pdp.js` already writes on the live page, so both pages read the same in the bag
and on the order. Two lines of quantity 1, not one of quantity 2, because Shopify merges
identical variants into one line unless their properties differ.

Three things that had to be measured rather than assumed, all of them now in the code:

- The theme starts its add on **pointerdown**, not click. A document-capture `click`
  listener here saw nothing at all while the bag still filled.
- Its handler is bound ahead of anything this script can register: document-capture
  pointerdown with `stopImmediatePropagation` still left its line in the bag, so trying to
  take the whole job over produced three lines. Adding only the missing line gives two.
- Sending both at the same moment raced - two concurrent writes to one cart, one line
  silently dropped, sometimes theirs and sometimes ours. The press only arms the free pair
  now; the theme's own `/cart/add` response is what fires it (XHR and fetch are both
  wrapped), and the request is `keepalive` because the theme navigates to the bag
  immediately afterwards.

`python tools/verify_cart.py` adds to a real cart on the preview, prints the lines, and
clears it again.

## The offer banner

A green strip (`#244317`, the ATC colour) with a red `#B40A0A` "Limited time" pill and a
pulsing dot, the offer in Figtree 800 uppercase, the perk beside it, and small print under.
Printed twice from one capture: under the thumbnail rail on mobile, at the top of the info
panel on desktop (on a wide screen the media column runs far past the fold, so a banner
below the gallery would never be seen). Only one is ever displayed.

Urgency without a fake timer: set **Offer ends at** to a real timestamp with an offset
(`2026-10-26T23:59:00-04:00`) and a live countdown appears in the banner. Leave it blank
and there is no timer at all - the countdown never restarts per visitor.

Leaving **Offer** blank makes the banner fall back to the product's own
`custom.pdp_promo_text`, so it tracks whatever offer the product is wired to.

### Two things the banner copy does not agree with

1. **The price pill a few hundred pixels below says "Buy 2, Get 1 Free."** It is driven by
   `custom.pdp_promo_text` / `custom.offer_family = b2g1f`, and the live B2G1F discount is a
   per-product Function that needs quantity 3. The banner says "Buy 1, Get 1 Free" because
   that is what the live everyday-legging page says (`sb_main.settings.offer_name`,
   `offer_code: b1g1f`). Two surfaces, two offers, one page. Either change the banner to
   "Buy 2, Get 1 Free" (or blank it, so it follows the metafield), or change the metafield -
   but a shopper should not be able to see both.
2. **"Free Shipping" is conditional.** Since 2026-10-06: Standard $4.99, free over $75. The
   two-pair offer is $99.90, so it does ship free - a single $49.95 pair does not. The small
   print says "Both pairs ship free" rather than a flat free-shipping claim for that reason.

## Square photography and the six colours

The gallery was square by CSS crop, which threw away about a fifth of every 0.862 portrait
frame. Real **1254x1254** photography exists for six colours in
`snippets/sb-responsive-gallery.liquid` - the set the live everyday-legging page already
serves - so the copy now carries that as its actual product media. All 62 images are 1:1,
so nothing is cropped at all.

Colours were cut from 29 to the six that page sells
(`sb_main.settings.colours_allowed`): Black, Carbon, Hot Fudge, Grass Grey Green,
Volcanic Ash, Evening Red. 286 variants -> 72.

Colour switching keys on media **alt text** (`updateProductMedia` matches `data-media-alt`
against the selected colour), so each image was uploaded with its colour in the alt. That
is also why no template change was needed: fixing the data meant the existing gallery,
thumbnail rail and swatch machinery kept working untouched. Verified by clicking all six
swatches - each shows its own six square tiles, no JS errors.

```
python tools/square_sets.py --check          # the sets, with every dimension checked
python tools/apply_square_gallery.py         # dry run; --write to apply
python tools/attach_heroes.py                # hero media -> variants, once Shopify says READY
python tools/fix_failed_media.py             # re-create anything Shopify marked FAILED
python tools/check_colour_switch.py          # click each swatch, confirm the gallery follows
```

Three traps those scripts encode:

- `productCreateMedia` returns before Shopify has processed the image, and
  `productVariantAppendMedia` rejects media that is not yet `READY` - and it fails the whole
  batch, not the one entry. Attaching is a separate pass for that reason.
- One image (`celeste-gallery-mobile-carbon-hero`) came back `IMAGE_PROCESSING_FAILURE`,
  "the uploaded image is corrupt", from a URL that serves fine on the live page. Re-fetching
  it worked; `fix_failed_media.py` falls back to pushing the bytes through a staged upload.
- A snapshot of every variant and media id goes to `snapshots/` before anything is deleted.

## Where the benefit copy comes from

`tools/analyse_reviews.py` reads the two CSVs every legging PDP loads from the Files CDN
(`celeste_reviews_leggings.csv` + `celeste_reviews_batch2_leggings_with_images.csv`),
4,000 rows in total, and counts them:

| Claim on the page | Measured |
|---|---|
| Side pockets — "49% of reviews" | `pockets` keyword on 1,958 / 4,000 rows (49.0%); "pocket" in the body text of 38.3%, "phone" 19.4% |
| "48% of reviewers call them flattering" | `flattering` on 1,936 rows (48.4%) |
| "Named in 17% of reviews" (squat-proof) | `squat proof` on 696 rows (17.4%) |
| "81% of reviewers say they fit true to size" | `fit_value = True_to_size` on 3,230 rows (80.8%) |

Two things to know about those numbers:

- The pool is **category-wide, not per-product**: all 4,000 rows carry the scrunch legging's
  handle, and the same pool renders on every legging PDP. The percentages are rates across
  that pool.
- The star row shows the product's own `custom.pdp_rating` / `custom.pdp_review_count`
  (4.6 / 10,837 on the everyday legging, 4.5 / 3,153 on the scrunch), untouched. The pool's
  own mean is 4.86 and its size is 4,000, so the rate and the count do not share a
  denominator. See the `celeste-review-counts-unbacked` note.
- `templates/product.simple-bogo.json` already says **"79% say it fits true to size"**.
  The measured figure is 80.8%. The two surfaces will disagree until one is changed.

## Files

```
build/sections/clx-square-pdp.liquid        duplicate of the live PDP section, 3 edits
build/snippets/clx-square-pdp-styles.liquid the only CSS difference, all scoped to .clx-sqp
build/templates/product.square-hero.json    duplicate template + the new copy/benefit blocks
build/layout/theme.liquid                   adds `square-hero` to hl_templates (see below)
```

`layout/theme.liquid` keys the white Halara shell to a list of template suffixes. A new
suffix that is not in that list renders the lavender Celeste store shell instead, so one
word had to be added to `hl_templates`. That is the only shared file this build touches,
and it is only touched on the preview theme.

## Re-running

```
python build.py                          # pull/ -> build/, no network
python tools/push.py 146535022643        # dry run; add --write to upload
python tools/verify.py --live-compare    # headless check + screenshots in shots/
python tools/verify_scrunch.py           # same template, the other legging
```

`tools/push.py` re-queries `themes(roles:[MAIN])` at run time and refuses the published
theme. `tools/verify*.py` import `celeste_qa_ua`, so every storefront request is tagged
`CelesteQAbot` and analytics does not count the run as a shopper.

Screenshots land in `shots/` and are **not** committed — PNG is hard-denied in the root
`.gitignore`.
