# Celeste cart simplification — build notes

**Built 2026-10-05. Nothing is published. The live theme was not written to.**

| | |
|---|---|
| Base (live, MAIN) | `146022301747` — "Sep 29 - wallet button in place of PLACE ORDER" |
| Build target | `146156912691` — **"CART SIMPLIFY - from live Oct 5 (DO NOT PUBLISH)"** |
| Preview | https://celestelamour.com/cart?preview_theme_id=146156912691 |
| Files changed | `templates/cart.json`, `sections/hl-bag.liquid`, `snippets/hl-bag-line.liquid` |

Add something to the bag first or you'll land on the empty state:
`https://celestelamour.com/cart/44936958115891:1,44369658052659:1` then open the preview URL.

## Measured before → after (375×812 phone)

| | live, 1 item | built, 1 item | live, 2 items | built, 2 items |
|---|---|---|---|---|
| links leaving the cart | 18 | **5** | 22 | **5** |
| page height | 1170px | **1030px** | 1531px | 1433px |
| "spend more" asks | 6 | **3** | 6 | **3** |
| trust messages | 3 | **1** | 3 | **1** |
| payment badges | 12 | **6** | 12 | **6** |
| cross-sell cards | 10 | **4** | 10 | **4** |
| conflicting offer badges | 2 | **1** | 2 | **1** |
| CHECKOUT count | (1) | (1) | **(3)** | **(2)** ✓ |

The 5 remaining exits are the 4 cross-sell cards and the 30-day returns policy link.

## What changed

**Removed**
1. The **$249 free Tote Bag tier**. It was the last line on the page and always reported a loss — even to a shopper who had just cleared free shipping *and* the belt bag. The $79.90 belt bag stays.
2. The **two bottom tip rows** (350px). One duplicated the shipping bar at the top; both were `<a>` links to `/collections/bestsellers` sitting directly under the cart.
3. **"Apply Coupon code, Giftcard on the next step"** from the fixed footer. There is no discount field anywhere in the bag, so it was a coupon-hunt trigger with no payoff.
4. **`SHOP NOW`** from the offer group header — an exit link rendered *above* the shopper's own item.
5. **6 of 10 cross-sell cards**, and the 4 that remain are all genuinely in the 102-product `buy-2-get-1-free` collection (verified by paginating it). Previously only 5 of 10 were, so the rail advertised two different mechanics side by side.
6. **6 payment badges**, including `bizum` and `mb_way` — Spanish and Portuguese rails on a US storefront. They came from a catch-all loop over every enabled type; only the curated list renders now.
7. **PDP links on cart lines** — the image and title were links, 2 exits per line, on items already in the bag.
8. The **inert +/− stepper on the free-gift row**. Both buttons were already `aria-disabled`, so they read as broken. The count stays.

**Adjusted**
9. **Free Gift group moved first → last.** A 193px auto-added belt bag was rendering above the first product the shopper chose. Same markup and conditions, position only.
10. **`CHECKOUT (3)` → `CHECKOUT (2)`** — the count now excludes the auto-added gift (`visible_count` → `paid_count`).
11. One offer sentence, not two: *"Add 3 items - the lowest-priced one is free."*
12. `Retail Price` → `Original price`.
13. Trust strip 3 messages → 1 (30-day returns).

## Two things left deliberately undone

- **250px of empty space at the bottom.** `.hl-promos` is now an empty wrapper, but its `padding-bottom` is the *only* bottom clearance for the fixed checkout bar. `assets/hl-bag.css:233` and `:237` both say **"do not lower the 250px"** — your own prior decision, so I did not override it. It is trailing blank space below the cross-sell; nothing is hidden by it. Lowering it to `calc(96px + env(safe-area-inset-bottom))` would reclaim ~154px.
- **The items are still split** into "Items (1)" and "Buy 2, Get 1 Free" groups. Merging them is a structural change to the bucketing logic, not a setting, and it would change how the B2G1 offer is communicated. Flagged, not done.

## Known gap vs the other working copy

This build is duplicated from **live**, so it does **not** include the `2026-09-30` line-merge fix that exists only on theme `146024824883` ("Sep 29 - speed fixes"). That fix collapses a variant Shopify has split across several line items into one row. If you publish this cart work, that fix still needs to come across separately.

## Rollback

Every change is either a `templates/cart.json` setting or a commented block in the two Liquid files. `live/` in this folder is the untouched base pulled from the live theme — copy any file from there back to revert it.

## Files

- `patch_cart.py` — applies every edit to `new/` from a clean `live/` base. Asserts an expected occurrence count per replacement, so a drifted base fails loudly.
- `push_cart.py` — uploads `new/` to the sandbox. **Refuses any theme whose role is not `unpublished`.**
- `live/` — pristine base. `new/` — patched output.

---

# Round 2 — True Classic pack pattern (2026-10-05)

Pushed to the same sandbox theme `146156912691`. Adds `snippets/hl-bag-pack.liquid`
and touches `assets/hl-bag.css` + `assets/hl-bag.js`.

## What changed

**"+ Add another" is gone from every row.** It was a second add surface on top of the
stepper's "+", the offer card's own prompt and the cross-sell rail.

**One product = one card.** When a product occupies several cart lines (different colours
or sizes), they now collapse into a single summary row — image, title, unit count, combined
price — with a **"Show N items"** disclosure. A product with one line renders exactly as
before, so single-item bags are untouched.

Measured on a bag holding Carbon/XS ×1, Black/S ×1, Mood Indigo/M ×2:

| | before | after |
|---|---|---|
| cards for that one legging | 3 full-height rows | **1 summary row** |
| add surfaces per row | 2 (stepper + Add another) | **1** |
| collapsed height | ~660px | **~250px** |

Summary read: `Sculpt Scrunch Training Legging · 4 items · $119.85 · was $179.80`
— i.e. 4 units, one free under B2G1 (3 × $39.95), struck against 4 × $44.95. Verified
against `/cart.js` to the cent.

**Expanded rows carry the full variant.** Each reads `● Carbon, XS` — swatch, colour name,
then `chip_text`, which already contains **size and length** (`S (28")`) wherever a product
has a length option. These products are Color + Size only, so nothing is being dropped.
The rows keep their own price, stepper and remove; the product title is hidden there
because the pack header already states it.

**The panel survives a re-render.** `rerender()` replaces `innerHTML` wholesale, so an open
pack would snap shut on every stepper tap — the one moment a shopper is most likely to be
working inside it. Open packs are captured and restored beside the existing `detailsOpen`
handling in `assets/hl-bag.js`. Verified: tapping "+" inside an open pack left it open and
recalculated the header to `5 items · $159.80 · was $224.75`.

## Implementation notes

- `hl-bag-pack.liquid` takes `member_keys` (`,key,key,` — comma-delimited at both ends so a
  probe cannot match a key prefix). The Items group passes its key list directly; the offer
  group resolves `og_map` membership first, since only that scope can read it.
- The disclosure is a native `<details>/<summary>` — no JS to open or close it.
- Struck price mirrors `hl-bag-line`: compare-at when the product genuinely has a higher
  one, otherwise `original_line_price`. No invented figures.

## Inert leftovers (deliberate)

Removing the button left three harmless remnants, none of which render: the
`.hl-line__again` CSS in `sections/hl-bag.liquid`, a `data-hl-again` branch in
`focusSelector()`, and the `add_another_label` schema setting (still visible in the theme
editor, now doing nothing). Removing a schema setting risks stripping template values on
upload, so they were left alone.

---

# Round 3 — matched to the True Classic reference (2026-10-05)

Same sandbox theme `146156912691`. Adds `snippets/hl-rec-card.liquid` to the change set.

## What changed

1. **The offer tip line is gone** ("Add 3 more items, get one more free !"). Blanking the
   settings was not enough — every `b2g1_tip_*` carries a `| default:` fallback and `g_tip`
   is also fed by `g_sub` / `g_nudge` / `qty_tip_next`, so the `<p>` itself is no longer
   rendered. Every setting is untouched; restoring it is putting the tag back.

2. **The group header exit link is gone in every state.** It read `SHOP NOW` under Buy 2
   Get 1 Free and **`Save More` / `Save Now!`** under the volume ladder — and that label is
   **product-metafield copy** via `hl-offer-copy`, not a theme setting, so no amount of
   setting-blanking would have caught it. The anchor is no longer rendered.

3. **Expanded rows are compact**, the reference's proportions: 48×60 thumbnail, one label
   line, no per-row price (the pack header carries the money). Row height **~90px** vs True
   Classic's ~77px, down from ~140px.

4. **COMPLETE YOUR LOOK now sits directly under the items**, above Secure Payment — the
   mobile payment block moved below the rail, as True Classic puts "Complete Your Fit"
   immediately under the cart.

5. **Cross-sell cards open the popup and never navigate.** `data-hl-quick` on the card
   anchor; `hl-quick.js` already binds a document-level handler that calls
   `preventDefault()`. The `href` stays as a no-JS fallback. **Verified by clicking: the
   path stays `/cart` and `dialog.hl-qk` opens.**

## Exit links: 22 → 1

Only `/policies/refund-policy` still leaves the bag. The four cross-sell `href`s are
intercepted and verified non-navigating.

## Correction to the round-2 notes

Round 2 said these products are "Color + Size only, no Length option". That was a
three-product sample and it was wrong. **34 of 422 active products carry a Length option**
(and 27 carry "Size Type"). The implementation was already right — `chip_text` composes
size and length — and it is now verified on a real length product: the two sub-rows read
**`1x ● Dawn Brown, XS (7/8)`** and **`1x ● Dawn Brown, XS (full)`**.

## Three CSS traps worth recording

Documented inline in `assets/hl-bag.css` because the first attempt at compact rows broke
the layout:

- `.hl-line__media` is pinned `84×97 !important` inside a mobile media query — overriding
  it needs `!important` too.
- `.hl-line::after` is `flex: 0 0 100%`, a forced line break that existed only to push
  "+ Add another" onto its own row. That button is gone, and under any `nowrap` layout the
  pseudo-element eats the whole row and collapses `.hl-line__info` to **zero width** — the
  colour name was in the DOM but invisible.
- `.hl-line__info` must stay a **column**. Turning it into a row squeezes the chip to ~20px.

Verified on 1-item, multi-variant, length-variant, empty, mobile and desktop. No theme JS
errors (the 401s are an unrelated app request, present on live too).

---

# Round 4 — rebuilt from True Classic's own cart (2026-10-05)

I opened trueclassictees.com, put a 6-pack in their cart and read their DOM and computed
styles directly. The row is now built to those numbers, not to screenshots.

## Their measured spec → mine

| Element | True Classic | This build |
|---|---|---|
| card gap / margin | gap 5px, margin 15px 0 | same |
| main image | 86×108, radius 10px | same |
| info column x | 109 | **111** |
| product name | 13.6px/15.2px **w700**, mb 2px | same |
| variant line | 12px/18px w400 | same |
| prices | 14px/21px, right-aligned | same |
| qty row | margin-top 10px | same |
| "Show N items" | 14px/21px w400, h21, mt 16px | same |
| component row | h **39px** | same |
| component thumb | 32×32, radius **4px** | same |
| component text | 13px/19.5px, colour span **w700** | same |
| markup | `<span class="…-color">Black</span>, Small` | same |
| `Nx` prefix | only when that qty > 1 | same |

They use a native `<details>/<summary>` with Show/Hide spans — the same mechanism already
in this build.

## What their design assumes, and how it was adapted

Their pack is ONE line item whose "6 items" are fixed bundle contents, so the row carries a
single qty `<select>` and a Remove. Celeste has no bundle product — several colours are
several cart lines, and **Shopify splits a single variant across lines once a discount
covers part of the quantity** (a B2G1 cart had the same legging on 4 lines for 3 variants).
So:

- one PRODUCT is one card;
- the component list is keyed on **variant**, with quantities summed across split lines —
  without this the same colour was listed twice;
- the disclosure appears when there is more than one **variant**, not more than one line;
- the qty `<select>` binds to the line when there is exactly one (their design's shape);
- **Remove clears every line of the product in one `/cart/update.js`** — verified: 4 keys
  cleared in a single request, free gift swept correctly.

## Verified against the real B2G1F product

`ultrasculpt-everyday-legging-b2g1f-49-95` — Color 29 × Length 2 × Size 5, in the
`buy-2-get-1-free` collection. Cart of 1 + 3 + 2 units renders:

```
UltraSculpt™ High-Rise Pocket Legging
XS                              $329.70
                                $199.60
Remove
Hide 6 items ∧
  [img]  Black, XS (7/8 Length)
  [img]  3x Black, XS (Full Length)
  [img]  2x Dawn Brown, XS (7/8 Length)
```

Money checks to the cent: 6 units, 2 free → 4 × $49.90 = **$199.60**; struck 6 × $54.95 =
**$329.70**.

## What a product needs (audited across all 102 B2G1 products)

| Requirement | Status |
|---|---|
| Option named `Color`/`Colour` | **102 / 102** |
| Option named `Size` | **102 / 102** |
| Variant images (drive the 32px thumbnails) | **102 / 102** |
| Compare-at price (drives the struck total) | **96 / 102** — 6 missing |
| In the `buy-2-get-1-free` collection | gates the offer + the automatic discount |

Any option that is not Color or Size — `Length` (16 products), `Size Type` (2) or anything
added later — is collected and shown in brackets, so two variants differing only on that
option can never render the same row.

The 6 products with no compare-at price simply show no struck total; nothing breaks.

## The product name wraps to two lines — and that is not a CSS defect

Fixed a real bug on the way: `.hl-tc` was adding `padding: 0 15px` on top of `.hl-group`'s
own `12px 10px`, pushing the info column to x=126 and costing the name 22px. Removed — the
column is now **189px, slightly wider than True Classic's ~181px**, at their exact font.

`UltraSculpt™ High-Rise Pocket Legging` still needs **232px** to sit on one line. It wraps
because the title is long, not because the styling differs — and **True Classic wrap long
names too**: their own live cart renders "Womens Black Ribbed 3/4 Sleeve Scoop Neck Tee"
across two lines. Their reference screenshots all happen to use short titles
("Classic Crew Neck 6-Pack" needs ~158px).

To force one line, pick one: shorten the title, or clamp to one line with an ellipsis.
Dropping the font to ~11px would fit but would break the measured parity above.

## Build-script guard added

A `{% comment %}` body containing an **unbalanced** tag opener makes Shopify's tokenizer
swallow the `endcomment`; the upload fails with "'comment' tag was never closed" — after
earlier files in the same push have already been written. `patch_cart.py` now checks every
comment body for balanced delimiters before anything is sent.

---

# Round 5 — Complete Your Fit + the discount chip (2026-10-05)

Both measured from True Classic's own cart drawer at 375px. Their cross-sell is a custom
element, `<cart-drawer-complete-your-fit class="cdcyf">`.

## Their spec → mine (every value verified in the browser)

| Element | True Classic | This build |
|---|---|---|
| section | pad `14px 18px 16px`, gap 8px, border-top 1px `rgb(229,224,213)` | identical |
| heading | **16px/17.6px w700**, left, on the same row as the arrows | identical |
| "NEW" badge | bg `rgb(224,83,31)`, #FFF, 10px/14px w700, pad 2px 7px, r4 | identical (opt-in) |
| arrow | **60×25**, r6, 1px `rgb(219,219,219)`, bg `rgba(255,255,255,.6)` | identical |
| card | **107×214**, #FFF, 1px `rgb(229,224,213)`, radius 10px | identical |
| media | **aspect-ratio 4/5**, bg `rgb(237,237,235)`, object-fit cover | identical |
| quick-add | 36×36 box, inner **28×28**, r27, bg `rgb(65,65,65)` | identical |
| card title | **12px/15px w700**, pad `8px 8px 0`, **2-line clamp** | identical |
| price block | 12px/14.4px `rgb(102,102,102)`, pad `2px 8px 8px`, gap 4px | identical |
| discount label | **w600, `rgb(151,27,27)`**, own line | identical |
| **section height** | **278px** | **278px** |

Their markup order, reproduced exactly: `media-wrapper > media > img`, the quick-add span,
`<h4><span>title</span></h4>`, then the price div holding `<s>`, the final price and the
discount label.

## The red dashed chip

From their `.discounts__discount`: **11px/11px w400, `rgb(151,27,27)`, 1px dashed
`rgb(191,191,191)`, radius 2px, padding 3px 6px** — matched exactly, and it now reads
**"Buy 2, Get 1 Free"** on the row.

Where the text comes from matters: their chip shows `DEALOFWEEK` (a code) or `Buy 3 Get 40%`
(an automatic's title), both read from the **discount application**. Mine reads the same
source — `line_level_discount_allocations[].discount_application.title`, de-duplicated across
the product's lines — so the chip can never name a discount the cart is not actually charging.

## Dropped from the old card, because theirs has neither

The colour swatch row and the star rating. The card is **107px wide**; keeping them is what
made our rail roughly twice the height of theirs.

## Still working after the rebuild

- arrows scroll the rail (0 → 113 → 0) — `data-hl-recs-nav` / `data-hl-recs-track` unchanged,
  so the existing `scrollRecs()` handler still drives it;
- a card tap opens the add-to-bag popup and **does not navigate** (path stays `/cart`);
- no theme JS errors (the console shows only the MIDA fraud-blocker app and some 401s,
  both present on live).

## The "NEW" badge is opt-in

New setting `recs_badge`, blank by default. Their orange chip is a claim about the products,
so it only renders once you fill it in. Note Shopify rejects `"default": ""` on a text
setting — the key is simply omitted.

## Two build-script traps hit this round

- Inserting a schema setting by anchoring on `"id": "recs_title"` split that object and left
  it without a `type`, which Shopify rejects. Anchor on the whole `{ … }` block.
- `"default": ""` on a text setting is refused outright ("default can't be blank").

---

# Round 6 — the quick-add popup, rebuilt to their <quick-modal> (2026-10-05)

Measured from True Classic's own popup, opened from their cart drawer at 375px.

## Their spec → mine (verified in the browser)

| Element | True Classic | This build |
|---|---|---|
| scrim | `rgba(0,0,0,.5)`, full viewport | identical |
| sheet | absolute, **top 41px / h 771**, radius **10px 10px 0 0** | identical |
| close | **32×32**, radius 50%, #FFF, 1px solid #000 | identical |
| gallery | paired, 2-up, items **188×234**, ratio **4/5** | identical |
| title | **25px/25px w600**, #000 | identical |
| social row | flex gap 5px, **h24**, 14px/16.8px | **h24** |
| avatars | **24×24**, radius 50%, 2px white ring, overlap **−8.4px** | identical |
| figures | `<strong>` **w700**; items after the first get `border-left 1px rgb(12,10,9)`, padding `0 5px` | identical |
| star | **15×15**, fill **rgb(255,191,91)**, one star not five | identical |
| option rows | fieldset **flex-wrap: nowrap** — one line | one line (scrolls) |
| option button | min 32 × **40**, 14px/21px w400, 1px `rgb(219,219,219)`, radius **5px** | identical |
| swatch | **28×28** circle, fill edged 1px `rgb(219,219,219)` | identical |
| selected ring | **2px solid rgb(181,71,8)**, offset **0** | identical |
| price | struck **17/23.8 w400 rgb(102,112,133)**; final **23/32.2 w700** | identical |
| CTA | **h44**, `rgb(12,10,9)`, 16/24 w700, radius 5px, capitalize, **inline** not sticky | identical |
| View full details | 14/21, underlined | identical |

Content order reproduced exactly: gallery → title → social row → options → colour → price →
**Add To Bag** → View full details.

Verified working: picking Carbon / 7/8 Length / XS enabled the CTA, the cart went 5 → 6 and
the popup closed.

## Three defects found and fixed on the way

1. **Nothing in the theme rendered `[data-hl-quick-config]`** — `cfg()` has always returned
   `{}`, so every string fell back to a hardcoded default and the shop's own money format was
   never used. The config element is now rendered by the cart section.
2. **Two pre-existing mojibake strings.** The family chip's chevron was a double-encoded
   U+203A, printing "Capri â€º"; `stars()` built its row from a double-encoded `★★★★★`. Local
   live and this build were byte-identical, so the damage predates the rebuild. The chevron is
   now an HTML entity; the five-star row is retired in favour of their single SVG star.
3. **CTA copy.** `text-transform: capitalize` cannot lowercase an already-uppercase string, so
   "ADD TO BAG" stayed shouting. Labels are title case now, as theirs are.

## Three things I did NOT copy, deliberately

- **Their customer faces.** Those are True Classic's own customer photographs. Putting them on
  Celeste would misrepresent who these customers are. Three `image_picker` settings are wired
  instead — supply your own and the row appears.
- **"6M+ Customers" / "45M+ Shirts Sold".** Their business figures. A `quick_stats` setting
  takes `value|label` pairs (e.g. `250k+|Customers,1M+|Sold`), blank by default.
- **Their typeface, "Modernist".** A proprietary brand font. Celeste's own stack is kept —
  everything else (size, weight, colour, spacing) matches to the pixel.

The star rating itself reads from the product's existing review metafields, so it appears on
products that genuinely have one and is omitted where there is none.

## One deviation that is mine, and why

Their option rows are `flex-wrap: nowrap` and happen to fit — nine waist sizes in 355px.
Celeste's lists are longer (7 lengths, 8 sizes, 22 colours), so the rows **scroll sideways**
rather than wrap. That keeps the single line their layout depends on; wrapping would push the
price and CTA off-screen. Colour swatches still wrap, as theirs do.

---

# Round 7 — drawer header, footer totals, paired swipe (2026-10-05)

## Their spec → mine

| Element | True Classic | This build |
|---|---|---|
| header bar | **h46**, bg `rgb(250,250,250)`, pad 15px, border-bottom 1px `rgb(219,219,219)` | identical |
| wordmark | 70×15 at x=15, `rgb(12,10,9)` | "Celeste L'Amour", same size/colour/position |
| header controls | **one X**, 24×24, right | **one X** |
| footer | pad **15px** | identical |
| totals table | 14px; th/td pad `2px 0`; th left, td right | identical |
| collapsible rows | Subtotal + Discounts, hidden by `is-collapsed` | identical |
| toggle | **11.2px**, `rgb(102,102,102)`, underlined, ml 3px | identical |
| red | `rgb(151,27,27)` | identical |
| total cell | `<s>old</s>` then new price, `padding-left: 5px` | identical |
| checkout | **345×50**, `rgb(12,10,9)`, radius 5px, pad `15px 24px`, uppercase, **ls 0.64px** | identical |
| gallery swipe | Swiper; a slide is a **PAIR** (`187.5px 187.5px`) | **5 slides × 2 images**, 375px step |

Show/Hide Details verified both ways:
collapsed → `Total  Show Details   $235.75  $149.70`;
expanded → `Subtotal $235.75` / `Discounts −$49.90` / `Total  Hide Details  $235.75 $149.70`.
That is images 3 and 4 exactly.

## Swipe

Their slide is a pair, so one swipe moves **two** images. My first pass snapped per image at
50% width, which advanced one at a time — that was the difference you could feel. Now each
`<li>` is a 100%-wide slide holding two 4/5 images, `scroll-snap-stop: always`. Measured:
slide 375px, item 188px, scroll steps 0 → 375.

## Two CSS traps

- `.hl-foot__checkout` marks background, font-weight and letter-spacing **`!important`**, which
  beats any specificity — those three had to be restated the same way, not out-specified.
- `sections/hl-bag.liquid` carries an inline `<style>` block that renders **after** the
  stylesheet, so a two-class selector loses the tie. The footer rules are three deep.

## What I did not fabricate

**Package Protection & Sustainability, and "Checkout without package protection", are not
True Classic's theme.** Both are rendered by **Corso**, a third-party package-protection app
(`#corso-checkout-plus-info`, `#corso-checkout-plus-button`). The $5.24 is a real insurance
product Corso sells and services.

Building a visually identical row would mean charging for a protection service that does not
exist behind it. The theme already has a `protection_product` setting (currently empty) and
there is a Kaching toggle product at $4.49 — point that setting at a real product you actually
honour and the row can be wired to it. Say the word and I will, but it needs a product decision
first, not a layout one.

**The expected-delivery row** is built to their spec but hidden until you set
`delivery_min_days` / `delivery_max_days`. A delivery window a shop cannot meet is worse than
none, and nothing in the theme holds your real transit times. The **FREE** cell beside it is
honest already — it reads from the live $75 threshold.

**The wordmark uses Celeste's own font**, not their proprietary "Modernist". Size, weight,
colour and position match.

## One deliberate removal

The checkout button no longer carries an item count — theirs has none. One line to put back.

---

# Round 8 — the shell: background, type scale, shipping bar (2026-10-05)

| Element | True Classic | This build |
|---|---|---|
| background | **#FFF**, flat — no grey page, no cards | identical |
| base type | **16px/24px w400**, `rgb(12,10,9)` | identical |
| shipping wrapper | **#FFF**, padding **15px**, no radius, no margin | identical |
| shipping text | **15px/22.5px w700**, `rgb(0,0,0)`, **centred** | identical |
| progress track | **h10**, `rgb(217,217,217)`, radius **100px** | identical |
| progress fill | **`rgb(111,174,74)`** | identical |
| items heading | **14px/21px w700**, `rgb(12,10,9)`, x=18 | identical |
| heading text | **Your Items (N)** — one heading over every line | **Your Items (4)** |
| row | padding `0 15px`, margin `15px 0`, image x≈16 | padding `0 15px`, margin `15px 0`, image x=15 |

## The groups are merged

This was the last structural difference — items were split across a "Buy 2, Get 1 Free"
section and an "Items" section. Their drawer carries **one** heading over everything, so the
offer section no longer renders and every chosen line sits under **Your Items (N)**, counting
units as theirs does.

Nothing is lost: the offer is still named on each row by the red dashed chip, which reads the
discount Shopify actually applied. Verified first that nothing in `hl-bag.js` or `hl-bag.css`
reads the `data-hl-offer-*` attributes. The Free Gift keeps its own group — True Classic has
no equivalent, so there is nothing to match it to.

## The typeface — the one thing that cannot be copied

Their font is **SK Modernist**, a licensed commercial webfont served as `.woff2` from their own
CDN. Copying those files onto Celeste would breach the licence, and hotlinking their CDN would
be both wrong and fragile.

**Jost** is the substitute: the same geometric-sans genre, already loaded by this theme (so no
extra request), and it carries the 700 weight the headings need. Everything else — every size,
weight, colour, line-height, letter-spacing and margin on this page — is theirs exactly.

If you want a closer match, licensing SK Modernist for the Celeste domain is the only correct
route, and it is then a one-line change to the font stack.

## CSS traps, again

`.hl-bsc-ship` and `.hl-foot__checkout` both carry `!important` declarations in the base
stylesheet, and `sections/hl-bag.liquid` has an inline `<style>` that renders after it. Neither
can be out-specified — the overrides have to restate `!important` to land.

---

# Round 9 — full row audit, delivery, and the font (2026-10-05)

## Row audit — what was wrong and is now right

Measured against their live row. Five of my values were off:

| Element | True Classic | Was | Now |
|---|---|---|---|
| struck price | **14/14 w400, `rgb(55,55,55)`** | 14/21, rgb(12,10,9) | ✔ |
| final price | **14/14 w400, `rgb(0,0,0)` — NOT bold** | bold | ✔ |
| struck → final gap | **5px** | — | **5px** |
| struck vs variant | **same line (offset 0)** | 13px above | **0** |
| Remove | **12/12 w400 `rgb(56,56,56)` underlined** | 14/21, rgb(12,10,9) | ✔ |
| qty select | **50×32**, 1px `rgb(230,230,230)`, r5, 16/16 | 36 tall, #C9C9C9 | ✔ |

The price alignment needed more than a number. Their struck price sits level with the
**variant** line, which a fixed top padding reproduces only while the title is one line — true
of every True Classic name, not of Celeste's longer ones. The head is now a two-row grid with
`display: contents` on the names wrapper, so the prices anchor to the variant whatever the
title does. Verified: offset 0, exactly theirs.

## Expected delivery — live, with your own numbers

Taken from **your published shipping policy**, not invented: orders process in **1–3 business
days** and free/standard transit is **3–5**, so the honest window is **4–8**. The row now reads
*Expected delivery 10/09 – 10/13 … FREE*, and **FREE** is driven by the live $75 threshold, so
it tells the truth per cart.

## SK Modernist — I was wrong, and it is now wired

I told you earlier this was a licensed commercial font. **That was wrong.** SK Modernist is a
**free typeface by Sean Kane (2015)**, released through his own site/Behance, reported free for
personal and commercial use with no redistribution.

What I did *not* do is pull the `.woff2` files off True Classic's CDN — that would be taking
their copy — or grab them from the aggregator sites, which contradict each other on the licence
and serve files of unknown provenance.

The theme is ready for it. `@font-face` rules for 300/400/700 are in `assets/hl-quick.css`'s
sibling block in `hl-bag.css`, and the stack is now
`"SK Modernist", Jost, …` everywhere on the cart. Upload three files to the theme's assets and
it switches over with **no further change**:

```
sk-modernist-light.woff2     (300)
sk-modernist-regular.woff2   (400)
sk-modernist-bold.woff2      (700)
```

Until they exist it falls through to Jost, and `font-display: swap` means a missing file never
blocks paint. Get them from the designer's own release — https://www.behance.net/seankanedesign
— so the licence is accepted by you and the files are authentic. Hand me the folder and I will
upload them to the theme in one pass.

## Package Protection — still needs a decision, not code

Unchanged from round 7: the row and the opt-out link are **Corso**, a third-party app that sells
and services real shipping insurance. The markup is trivial; the $5.24 is not. The theme's
`protection_product` setting is live and the row renders the moment it points at a product you
actually honour — there is a Kaching toggle at $4.49 if you want it. I will not generate a
charge for a service that does not exist behind it.

## Known remaining difference

`UltraSculpt™ High-Rise Pocket Legging` wraps to two lines. True Classic's names are short
enough never to wrap; the column is already slightly wider than theirs. Shorten the title or
clamp it — both one-liners, both your call.

---

# Round 10 — protection, removals, one-line title, colour audit (2026-10-05)

## Font colours — every one verified against theirs

| Element | True Classic | This build |
|---|---|---|
| base text | `rgb(12,10,9)` | ✔ |
| Your Items heading | `rgb(12,10,9)` | ✔ |
| product name | `rgb(12,10,9)` | ✔ |
| variant line | `rgb(12,10,9)` | ✔ |
| **struck price** | `rgb(55,55,55)` | ✔ |
| **final price** | `rgb(0,0,0)` | ✔ |
| **Remove** | `rgb(56,56,56)` | ✔ |
| shipping heading | `rgb(0,0,0)` | ✔ |
| totals labels | `rgb(12,10,9)` | ✔ |
| **Show Details** | `rgb(102,102,102)` | ✔ |
| **protection line** | `rgb(102,102,102)` | ✔ |

## Removed

- **The 30-day return strip.** `block_order` is now empty — their drawer runs the shipping bar
  straight into "Your Items" with nothing between.
- **The free gift.** `gift_product` blanked, which is what stops the award sweep; the group then
  has nothing to render.

## Product name — one line

`white-space: nowrap` + ellipsis. Celeste's names are longer than theirs, so the overflow is
clipped rather than wrapped: a second line pushed the prices, the controls and the disclosure
out of their rows. `UltraSculpt™ High-Ris…`

## Shipping protection — built, wired to a real product

| Element | True Classic | This build |
|---|---|---|
| name | **13.6/13.6 w400 `rgb(102,102,102)`** | ✔ |
| price | right aligned, same | ✔ |
| sub-line | **9.6/9.6 w400 `rgb(102,102,102)`** | ✔ |
| block | margin-top **−5px** | ✔ |
| opt-out | **12.8/19.2 w400 `rgb(102,102,102)`, underlined, centred**, mt 10px | ✔ |
| CTA while on | **PROTECTED CHECKOUT** | ✔ |

It is wired to the shop's own **UNLISTED "Shipping protection"** product
(`7920198287411` / variant `44745593192499`, **$4.90**, `requires_shipping: false`) — a real
line the store already sells, not an invented charge. Theirs is Corso and scales with cart
value; this one is flat.

**Verified end to end:** opting out removed the line, the total went **$154.60 → $149.70**, the
CTA reverted to CHECKOUT and the opt-out link disappeared. The opt-out drives the *same*
`[data-hl-protection]` handler the checkbox always used — one mutation path, not two.

**It is on by default**, which is what you asked for and what they do. Worth knowing once:
a pre-ticked paid add-on is regulated in some markets (UK/EU consumer law treats pre-ticked
extras as unenforceable), so it needs to be a service you genuinely honour. `protection_default_on`
flips it to opt-in if you ever want that.

## Two bugs caught on the way

1. **The protection product rendered as a cart row** in Your Items. It is a real cart line —
   that is how it charges — but it is not one of the shopper's items, and True Classic's never
   appears in their list either. Excluded from the group.
2. **"Your Items (3)" vs "Show 4 items".** `paid_count` already excludes the protection line, so
   subtracting it again double-counted. Now 4 and 4.

## Build-script fix

`push_cart.py` now uploads **sections before templates**. Shopify strips any template setting
its section schema does not yet know about, so cart.json going first silently dropped every new
setting. It also treats Shopify's removal of empty `blocks` / `block_order` keys as equal rather
than a mismatch.

---

# Round 11 — wording, info sheet, delivery colour (2026-10-05)

## Exact strings, now verbatim

`Free Shipping unlocked.` · `Complete Your Fit` · `Expected delivery` ·
`Package Protection & Sustainability` · `Included in Protected Checkout` ·
`Checkout without package protection`

## Expected delivery — their green, measured

Their rule is `.cart-summary .expected-shipping__text { color: rgb(69,133,30); font-weight: 700 }`.
Applied exactly. Verified: `rgb(69, 133, 30)` at weight `700`.

Worth knowing: their **live** cart currently renders a different A/B variant — "Arrives 10/07 -
10/12" in black with only the date bold. Your screenshots show the green "Expected delivery"
variant, so that is what was built. They run Intelligems, so both are live for different
visitors.

## Product name — never truncated

Reverted to wrapping. The earlier clamp is gone. This is safe now only because the prices were
moved onto a grid row anchored to the variant line in round 9 — before that, a second line
dragged the prices out of place, which is why it was clamped.

## The (i) icon and its sheet

Built to the shape of theirs: dark banner with the title and a round X, centred heading, intro,
three headed blocks, `Privacy Policy | Terms` footer.

**The copy is not theirs.** Their sheet is Corso's: it names Corso, cites a "97% customer
satisfaction score" and describes Corso's claims process. None of that is true of this shop, and
copying it would be claiming a service level you have not committed to. Every string is a
setting; the defaults describe plainly what the shop would owe. **Replace them with your real
terms before this goes live** — they are promises, not decoration.

## SK Modernist — I checked the official source, and it is not free for web

This supersedes what I told you in rounds 8 and 9. Both were wrong in different directions.

The Behance project's own "Download Font Here" link goes to the designer's Gumroad:
**seankanedesign.gumroad.com/l/sk-modernist**. The licence tiers there are:

| Tier | Price | What it covers |
|---|---|---|
| Regular Weight Desktop | **$0+** | **Desktop only** — one user, printed/digital designs |
| Complete Family Desktop | $25+ | Desktop, 1 user |
| **Complete Family Web (10k monthly visitors)** | **$25+** | **1 domain** |
| Complete Family Web (25k) | $37.50+ | 1 domain |
| Complete Family Web (100k) | $50+ | 1 domain |

The free tier is **Desktop, Regular weight only** and does not permit webfont use. Serving it
from celestelamour.com needs a **Web License, $25–$50 depending on your monthly traffic**.

So I did not download it. The mirrors that offer a "free" `.woff2` are distributing it outside
that licence, and the files are of unknown provenance. This is a purchase on your account, not
something to take on your behalf.

Nothing else is blocked by it: the `@font-face` rules and the `"SK Modernist", Jost, …` stack
are already in place, so dropping the three `.woff2` into the theme assets switches it over with
no further change.

## Remaining known difference

**The Secure Payment badge block.** True Classic's drawer has no payment badges at all; ours
still shows six. It was not on your list, so it is still there — one line to remove if you want
true parity.

---

# Round 12 — Secure Payment removed, name on one line (2026-10-05)

## Secure Payment is gone

Both copies — the body block and the desktop summary card. True Classic's drawer carries no
payment badges at all.

## Product name — one line, and the column got wider

The name is `white-space: nowrap` with an ellipsis again. But clipping harder was not the real
fix: the **name column was only 152px**, and **81 of the 100** B2G1 titles overflowed it.

The cause was structural. The red discount chip was rendering *inside* the price cell, and
"Buy 2, Get 1 Free" is ~88px wide — so the chip was sizing the whole price column and starving
the name. The chip now sits on its **own grid row**, spanning both columns and pinned right.

| | Before | After |
|---|---|---|
| name column | 152px | **194px** |
| titles that fit | 19 / 100 | **78 / 100** |
| titles that clip | 81 | **22** |

## The 22 that still clip — and how close they are

Only **two** are badly over. **Fourteen are within 15px**, which is one short word:

| Title | Over by |
|---|---|
| UltraSculpt™ High-Rise Pocket Legging | 56px |
| Seamless Ruched Full-Length Legging | 44px |
| Atelier Micro-Waffle Wide-Leg Pant | 30px |
| Sparkle Drawstring Wide-Leg Pant | 25px |
| Signature Sculpt Scrunch Legging | 21px |
| Luxe Sculpt Pedal Pusher Legging | 21px |
| Contrast Mesh Crossover Legging | 20px |
| Asymmetric Hem Mock-Neck Top | 15px |
| Faux-Leather Full-Length Legging | 14px |
| Sculpt Scrunch Training Legging | 11px |
| Sculpt Everyday Pocket Legging | 10px |
| Everyday Crossover 2-in-1 Short | 8px |
| …and 10 more within 7px | 1–7px |

The column fits about **25 characters** at True Classic's 13.6px. Dropping one word from each of
these clears the ellipsis entirely — and there is precedent: the 2026-09-11 rename already moved
179 titles onto the ≤3-word system with `rename_map.csv` as the rollback. Say the word and I will
draft the 22 shortened titles for review before anything is renamed.

---

# Round 13 — the dead space under Complete Your Fit (2026-10-05)

## What was there

**400px of empty scroll**, from two reserves stacked on top of each other:

| Source | Reserve |
|---|---|
| `.hl-promos` padding-bottom | **250px** — on a block that is now empty |
| `.hl-bag` padding-bottom | **150px** |
| | **400px total, against a 238px footer** |

The 250px is the one `assets/hl-bag.css` tells you twice not to lower. That instruction was
written when `.hl-promos` still held the coupon card and the two tip rows and was the last thing
on the page, so the reserve had to clear the fixed bar by eye. The block has been empty since
round 1 and the footer is now measured, so the reason it existed is gone — and keeping it *was*
the dead space.

## What it is now

`measureFoot()` reads the fixed footer's height on every render and publishes it as
`--hl-foot-h`; the page reserves exactly that plus 16px. A `ResizeObserver` keeps it correct
when the footer changes height, which it does whenever the protection line, the delivery row or
the opt-out link appear or disappear.

| | Before | After |
|---|---|---|
| page height | 1004px | **837px** |
| scrollable | 192px | **97px** |
| dead space under the rail | **400px** | **0** — a 16px gap, then the footer |

**Verified adaptive**, not just smaller:

| State | Footer | Reserve | Page | Gap |
|---|---|---|---|---|
| protection on | 217px | 233px | 837px | 16px |
| protection off | 187px | 203px | 807px | 16px |

No overlap in either state — the cross-sell rail stops 16px above the footer rather than
scrolling under it.

---

# Round 14 — "Sorry, that could not be loaded." + two one-line fixes (2026-10-05)

## The popup failure — found and fixed

`warm()` prefetches a card's quick-data on `pointerenter`/`touchstart`, and `warmRail()` fired
four of those **at once** on idle. `load()` caches the **promise**, not the result.

So when a prefetch failed — a throttled section render, a dropped connection; the first rail
product is a **200-variant, 82KB** section — the *rejected* promise was what the shopper's tap
got back, and `openFor()` painted the error with **no retry**. Intermittent by nature, which is
exactly how you described it.

Two changes:

1. **A tap that lands on a failed prefetch drops the cached rejection and tries once more.**
   Only a second failure is a real one.
2. **The rail warms sequentially** instead of in a burst, which is what made a throttled
   response likely in the first place.

**Verified by forcing it:** I made the first `hl-quick-data` request reject — precisely what a
throttled prefetch does — then tapped the card. Before: the error panel. Now:
`shows_error: false`, `recovered: true`, the sheet opens on "Sculpt Scrunch Lift Legging".

## "Buy 2, Get 1 Free" on one line

Measured rather than guessed. The card's usable width is **89px** (107 less borders and 8px
padding each side):

| Font size | Label width | Fits? |
|---|---|---|
| 12px | 98.8px | no |
| 11px | 90.5px | no — one pixel over, which is why it clipped |
| **10.5px** | **86.4px** | **yes** |

Set to 10.5px. Verified on all four cards: `offer_clipped: false`, one line.

**Worth knowing:** the volume-ladder label, `Buy 2, 10% Off | Buy 3, 20% Off`, needs **155px
even at 10px** — it cannot fit a 107px card at any readable size. It ellipsises rather than
wrapping. The rail is restricted to Buy 2 Get 1 Free products, so it should never appear; if you
ever widen the rail's source collection, that label is the thing that breaks.

## Card titles — one line

The cross-sell card titles no longer wrap; they clip with an ellipsis. Note this is a deliberate
divergence: True Classic clamp theirs to **two** lines (`-webkit-line-clamp: 2`) — their names
are just short enough that it rarely shows. One line was the instruction, so one line it is.


---

# Round 15 — the spinner that never stopped, and 36 × 404 per cart view

Two separate defects, both now fixed on theme **146156912691** (unpublished).

## 1. The popup hung on a spinner

Round 14 handled a prefetch that **failed**. The screenshot you sent was a different case: a
prefetch that **stalled**.

`fetch()` has no default timeout. A connection dropped mid-flight — the ordinary case on a
phone moving between cells — leaves a promise that never settles *in either direction*. It
never resolves and it never rejects. `load()` caches the **promise**, and `warm()` runs on
`touchstart`, roughly 100ms *before* the click. So on a phone your tap is normally riding the
warm request: if that request stalls, the cached promise is what the tap gets back, and the
sheet opens onto a spinner that cannot end. No error, no retry, no way out but closing it.

Round 14's retry only ran in a `.catch()` — and a stalled promise never reaches one.

**The fix,** in `assets/hl-quick.js`:

- every section request goes through one time-bounded, abortable helper (8s, `AbortController`),
  so a stall becomes a rejection and the dead connection is released;
- each retry **deletes the cache entry first**, so it issues a genuinely fresh request rather
  than awaiting the dead one again — three attempts, because the failure is a transient one;
- a response that lands after you have opened a different product is dropped instead of being
  painted over the product you are now looking at (a supersession token — this race existed
  independently of the hang);
- a real failure now paints a **Try again** button instead of a dead end, and it re-opens with
  the same intent the original tap had (a single-variant "+" still adds; a family jump still
  does not).

**Verified by forcing each path**, on the live sandbox theme:

| Scenario | Before | After |
|---|---|---|
| First request stalls, retry succeeds | spinner forever | times out at 8.0s, fresh retry, renders "A-Line Denim Short" at **8.8s** |
| All requests stall | spinner forever | exactly **3** bounded attempts, then "Sorry, that could not be loaded. **Try again**" at 25s |
| Press Try again once the network returns | n/a | renders the product |
| Normal tap (nothing stalled) | 232ms | **232ms** — unchanged |

The 8s bound is generous: a 250-variant section render measured **466ms**. The trade is that a
genuinely slow connection can now take up to 24s before reporting failure — which is still a
bounded, recoverable outcome rather than an unbounded one.

## 2. Every 404 on the cart was a font I added

36 × `404` per session, and **every one of them** was one of the three SK Modernist
`@font-face` URLs added in Round 9. A declared-but-missing `@font-face` is re-requested for
each element that asks for that weight, so three missing files produced eight failed requests
per page view and more as the popup opened.

The files were never uploaded, because the licence does not allow it: the $0+ download on the
designer's Gumroad is **Desktop/Regular only**; web embedding needs a paid Web License
($25 / $37.50 / $50 by monthly pageview tier).

The block is now **commented out**, with the rules left intact and instructions to re-enable
them. Nothing moved on screen: the stack already read
`"SK Modernist", Jost, …`, and Jost is what was rendering all along.

This theme had already hit this exact bug once before — `hl-bag.css` carries a Round 16 note
about `NexaBold.woff2` doing the same thing. My SK Modernist block reintroduced it.

**Verified:** a fresh cart load on 146156912691 now reports **zero** 4xx/5xx responses.

## Still open

- **SK Modernist** needs the Web License bought and three `.woff2` files uploaded before the
  cart can use it. Until then it renders in Jost.
- **The protection info-sheet copy is placeholder text** and must be replaced with your real
  terms before this goes live.
- The quick-view review row shows "4.5 (4k)" — those counts come from the Air Reviews metafield
  that is already known to be unbacked by published reviews. Unchanged by this round, but it is
  a customer-facing claim.

---

# Round 16 — cart thumbnails render at first paint

You were right that something was wrong, though not quite in the way it looked: the images
were never broken. They were **late**.

Every cart line thumbnail carried `loading="lazy"`. That attribute tells the browser to hold
the request back until layout has run and the element is known to be near the viewport. In the
bag these thumbnails are the *first thing on screen*, so the deferral buys nothing and costs a
visible window of empty grey placeholder boxes — which is exactly what your screenshot caught.
On a slow connection that window is long enough to read as broken, and it reappeared every
time the bag re-rendered after a quantity change or a Remove.

`lazy` on the standard line image is inherited from the live theme; on the pack row it was
this build's. Both were wrong for the same reason, so both changed:

| Image | Before | After |
|---|---|---|
| `hl-tc__img` — pack-row line thumbnail, 86px | `lazy` | `eager` + `fetchpriority="high"` |
| `hl-line__img` — standard line thumbnail, 91px | `lazy` | `eager` + `fetchpriority="high"` |
| Complete Your Fit cards, 107px | `lazy` | **unchanged** — genuinely below the fold |
| Sibling swatch thumbs, 32px | `lazy` | **unchanged** — inside a collapsed disclosure |

**Measured on 146156912691 after the change:** all three thumbnails start loading at **577ms**,
which is **1,063ms before DOMContentLoaded (1,640ms)** — they are now picked up by the preload
scanner while the HTML is still parsing, instead of waiting for layout. Across a quantity
change and the bag re-render that follows it, the number of blank thumbnails peaked at **0**.

Six 91px thumbnails are a few KB; there was never a bandwidth argument for deferring them.

## A trap worth knowing about when you check this yourself

While testing I had the preview flip out from under me **twice** — once to
`PACK BUILDER dev - from live Oct 5`, a different build of yours from the same day. A
`?preview_theme_id=` visit pins the whole browser session, and opening any other theme's
preview re-pins it silently. Two of my measurements were against the wrong theme before I
caught it.

Before trusting anything you see, check the theme in the console:

```js
Shopify.theme.id    // must be 146156912691
Shopify.theme.name  // "CART SIMPLIFY - from live Oct 5 (DO NOT PUBLISH)"
```

The grey bar at the bottom of the window shows a truncated name and is easy to misread —
`CART SIMPLIFY…` and `PACK BUILDER…` both end in `(DO NOT PUBL…`.

---

# Round 17 — the offer shows before it is earned

The chip was sourced from `line_level_discount_allocations` — a discount the cart is *already
charging*. That was deliberate ("the chip can never promise something the cart is not
charging"), but it meant a shopper holding **one** unit saw nothing at all, which is exactly
the moment the prompt is worth the most. They cannot act on an offer they cannot see.

Now: when a line has **not** earned its discount yet, the chip names the offer that product is
**eligible** for. When the discount is actually applied, the earned chip wins and replaces it —
the two can never appear together or contradict each other.

## The labels are not invented

Eligibility is collection membership, and every label is the real title of an **active**
automatic discount scoped to that collection, read from your shop on 2026-10-05, lowest tier
first:

| Collection | Active discount behind it | Chip |
|---|---|---|
| `buy-2-get-1-free` | Buy 2, Get 1 Free (BXGY, 1 at 100%) | Buy 2, Get 1 Free |
| `offer-volume-break` | Buy 2, Save 10% / Buy 3, Save 20% | Buy 2, Save 10% |
| `offer-2for59-3495` / `-3995` | Buy 2 For $59, 4 For $118 | Buy 2 For $59 |
| `offer-2for69-3995` / `-4495` | Buy 2 For $69, 4 For $138 | Buy 2 For $69 |
| `tc-ladder-leggings-core` | 2-Pack price ($14.95 off 2+) | Buy 2, Save $14.95 |

The map is a **theme setting** ("Offers a line can still earn"), so it is edited in the theme
editor when your offers change rather than in code.

## One thing worth your attention

**`buy-2-for-69` has no active discount scoped to it.** Your Sculpt Scrunch Bootcut Legging is
in that collection, but nothing in the shop's active automatic discounts references the handle
— so membership grants nothing at checkout. It is deliberately **left out** of the map: a chip
for it would promise an offer the cart would never honour. Either it is a leftover from an
ended promotion, or a discount that was meant to be scoped to it never was. Worth a look.

That product is in `offer-volume-break` as well, which is why it correctly reads
**"Buy 2, Save 10%"** rather than the Buy-2-Get-1-Free the other two lines show.

## Verified

With all three lines at **quantity 1 and zero applied discounts** — the exact state in your
screenshot — each line now carries its own correct offer, none truncated:

| Line | Chip | Source |
|---|---|---|
| Sculpt Scrunch Bootcut Legging | Buy 2, Save 10% | eligible, `offer-volume-break` |
| Washed Wide-Leg Jean | Buy 2, Get 1 Free | eligible, `buy-2-get-1-free` |
| Atelier High-Rise Flare Pant | Buy 2, Get 1 Free | eligible, `buy-2-get-1-free` |

Then with quantities raised so the discounts actually applied, every chip switched to the
earned allocation and **no row ever showed both** states.

## Styling

The eligible chip is styled **identically** to the earned one — same red, same dashed border —
because the instruction was that the offer read the same whatever the quantity. It does carry
its own `--avail` modifier class, so if you later want "not yet earned" to look different, it
is a one-line CSS override and no Liquid changes:

```css
.hl-tc__discount--avail { color: rgb(102,102,102); border-color: rgb(205,205,205); }
```

Flagging once, then leaving it as you asked: because the two states look the same, a shopper at
quantity 1 could read the chip as a discount already in the price. The line price next to it is
undiscounted, so the cart is not misstating anything — but the greyed variant above removes the
ambiguity entirely if you want it.

## Build-tooling note

`hl-bag-pack.liquid` is **CRLF** while `hl-bag.liquid` is **LF**. A multi-line anchor written
with `\n` silently matches nothing in the CRLF file, which `patch_cart.py` then reports as a
drifted base. There is now an `nl()` helper that adapts an anchor to the target file's line
endings; use it for any multi-line anchor.

---

# Round 18 — quantity select, two-line card titles, mobile and checkout

## Re-measured True Classic rather than trusting the earlier note

Their drawer, 375px, 2026-10-05, cart holding two lines:

| | True Classic | This cart, after |
|---|---|---|
| select box | 50 x 32 | 50 x 32 |
| options | **1..20** | 1..20 |
| border / radius | 1px solid rgb(230,230,230) / 5px | same |
| padding | 0 21.6px 0 8px | same |
| type | 16px / 16px, rgb(12,10,9), #FFF | same |
| wrapper margin | 0 10px 0 0 | same |
| row margin | 10px 0 0 | same |
| Remove | 12/12 w400 rgb(56,56,56), underlined | same |

Verified by diffing every property against the measured reference: **exact match on all of
them**. Two things had been wrong:

1. **The ceiling was 10; theirs is 20.**
2. **The chevron was a 12px *stroked* glyph sitting 8px off the edge.** Theirs is a 20px
   *filled* one sitting 3px off it — noticeably chunkier and closer in. Their exact path is
   now reused, drawn as a background-image so no markup changes (a background is not a click
   target, which matches their `pointer-events: none` svg).

**The stock cap stays.** True Classic offer 1..20 flat; this cart still lowers the ceiling when
a variant tracks inventory *and* denies oversell, because offering a quantity Shopify will
refuse at checkout is the exact failure this build exists to prevent. It only binds below 20 on
a genuinely low-stock variant.

### The box was rendering 50 x 56, and this is why

`base.css` carries a blanket form-control rule:

```css
.input, input[type='text'], …, textarea, select { min-height: var(--button-height); }  /* 56px */
```

This was **not** a specificity fight — `.hl-tc__select` (0,1,0) already outranks a bare
`select` (0,0,1). It was an **unset property**: the component rule only ever set `height`, so
base.css's `min-height` was the only one declared, and **min-height beats height**. Setting
`min-height: 32px` was the whole fix; no `!important` needed. Same file and same shape as the
known `input[type=text]` trap in that stylesheet.

## Card titles are two lines

Matches True Classic, and reverses the one-line call from Round 14. Their h4 measures **38px
even for a one-line title** ("Classic Polo"): 8px padding plus two 15px lines. The box reserves
both lines whether or not the second is used, so every card's price row stays on the same
baseline. Reproduced exactly: 38px, `-webkit-line-clamp: 2`, 12/15, 105px wide, card 214px —
and nothing clipped.

## Mobile

Checked at **375 x 812**, the same viewport the True Classic reference was measured at.
Thumbnails, line rows, offer chips, the quantity select, the two-line card titles and the
footer all render correctly. Quantity change tested live: 1 → 3 updated the cart, the total
moved $87.84 → $138.19, the chip switched from the eligible "Buy 2, Save 10%" to the earned
"Buy 3, Save 20%", and the select kept 50 x 32 with its 20 options through the re-render.

## Checkout

Taken all the way to Shopify's checkout with a single product at quantity 3 plus protection:

| | Cart | Checkout |
|---|---|---|
| Subtotal | $112.78 | $112.78 |
| Order discount FALLSALE | −$22.55 | −$22.55 |
| **Merchandise total** | **$90.23** | **$90.23** |
| Estimated taxes | not shown | $9.48 |
| Total savings | $49.52 | $49.52 |

**They agree exactly.** I first read the checkout figure ($99.71) against the cart ($90.23) and
thought there was a discrepancy — the difference is **estimated tax**, which a cart never
shows. There is no pricing mismatch.

Worth knowing while testing: a **FALLSALE** code (20% off all items, active from
2026-10-06 01:08 UTC) is applied in the session, and it legitimately stacks — it combines with
product discounts, and all three active automatics allow order discounts. So the cart showing
both "Buy 3, Save 20%" and FALLSALE is correct, not double-counting.

## The preview-theme trap, a third time

`location.reload()` drops the `?preview_theme_id=` and the session re-pins to
**PACK BUILDER dev (146164154419)**. That theme renders different markup, so a measurement
taken after a bare reload silently reports "cart is empty" or "the select is missing" when
neither is true. It cost two false alarms this round.

Every verification step now navigates with the full preview URL and asserts
`Shopify.theme.id === 146156912691` **in the same call as the measurement**, throwing if it
does not match. Do the same for any future check.

---

# Round 19 — pushed to the LIVE theme

The cart is live on theme **146022301747** ("Sep 29 - wallet button in place of PLACE ORDER").
Ten files written, nine identical on first read-back, `templates/cart.json` on the second.

## The push nearly reverted someone else's work

Before writing a byte, `push_live.py` compares every file's **current** live content against the
baseline this build was patched from. It stopped the first attempt: **four files had changed on
live** after my Oct-5 pull (live's `updated_at` was 20:30 that evening).

The change was a **mojibake repair** — someone fixed double-encoded UTF-8:

| Was | Became |
|---|---|
| `'Â§Â§Â§'` | `'§§§'` (a load-bearing group delimiter) |
| `â˜…â˜…â˜…â˜…â˜…` | `★★★★★` |
| `â€º` | `›` |
| `â€”` | `—` |
| `âˆ’/ï¼‹` | `−/＋` |
| `"Buy 2ï¼ŒGet 1 Free"` | `"Buy 2，Get 1 Free"` |

My build came from the *unrepaired* baseline, so an unguarded push would have **re-introduced
every one of those**. Instead the baseline was re-pulled from live, the patch re-applied on top
(all 114 edits still landed), and one anchor that depended on the old mojibake was rewritten to
accept either form and emit `&rsaquo;`, which cannot break again under any encoding round-trip.
Verified afterwards: **zero mojibake sequences anywhere in the build**, and all the repairs
intact.

## cart.json needed a second write

Nine files matched immediately. `templates/cart.json` came back 3051 B against 3325 B, with
**five settings stripped**: `delivery_label`, `protection_sub`, `protection_optout`,
`delivery_min_days`, `delivery_max_days`.

Pushing sections before templates is necessary but not sufficient — Shopify had not finished
recompiling the section schema when the template landed, so it dropped the settings that schema
did not yet know. Three were harmless (the schema default equals the template value) but
**`delivery_min_days` (4) and `delivery_max_days` (8) have no schema default**, so the delivery
estimate would have been wrong. Re-pushing the template once the schema had settled restored all
67 settings. Live now renders "Expected delivery 10/09 - 10/13".

## Verified on live

Both landing pages, with `Shopify.theme.role === 'main'` asserted in the same call as every
measurement:

| | Landing 1 — scrunch training legging | Landing 2 — everyday legging b2g1f |
|---|---|---|
| hl-bag.css / hl-bag.js / hl-quick.js load | yes | yes |
| add-to-cart present and working | yes | yes |
| 4xx/5xx on the PDP | none | none |
| 3 units → one merged pack row | yes | yes |
| offer chip | Buy 2, Get 1 Free [earned] | Buy 2, Get 1 Free [earned] |
| Complete Your Fit cards | 4, titles 38px (two lines) | 4, titles 38px (two lines) |
| thumbnails at first paint | all loaded | all loaded |
| product name on one line | yes | yes |

Shopify splits 3 units into two cart lines once a discount covers part of the quantity; the pack
row merges them back into one, which is why the quantity **select** is replaced by the
disclosure on these carts — that is the designed behaviour for a multi-line pack, not a fault.

## Rollback

Two independent routes, both ready:

```bash
python push_live.py --restore          # rewrites the 10 files from live-backup/
```

or publish theme **146165923891** — "ROLLBACK of LIVE before cart push - Oct 5", a full
duplicate taken immediately before the push. `live-backup/` holds the byte-exact live content of
all nine pre-existing files; `snippets/hl-bag-pack.liquid` is new and restore leaves it in place,
where it is inert because nothing renders it.

## Two things that are NOT mine, found while verifying

- **`500` from `justone.ai/v1/public/cart-sync`** on every cart view. That is Justuno's own API,
  called by `justuno-cart-sync.js`, which the theme still loads from the stale `t/65` asset path.
  Pre-existing, unrelated to this push, and possibly aggravated by the VPN (justone.ai is
  Cloudflare-blocked on NordVPN).
- The session preview pin kept reverting to **PACK BUILDER dev (146164154419)**; the cookie is
  httpOnly so it cannot be cleared from the page. Every live check therefore pins
  `?preview_theme_id=146022301747` explicitly and asserts `role === 'main'`.

## ACTION NEEDED — the package-protection copy is now customer-facing

This was flagged as placeholder in Round 12 and it went live with the rest. It now reads, next
to a **$4.90 charge**:

> Add protection to your order and we will resolve shipping problems for you. If your parcel is
> lost, damaged or stolen in transit, contact us and we will put it right. **What is covered:**
> Loss, damage and theft in transit, and parcels marked delivered that did not arrive.
> **How to claim:** Contact us with your order number within 30 days of the estimated delivery
> date. **Replacement or refund:** Approved claims are replaced where stock allows, or refunded
> in full.

Those are specific commitments drafted as a placeholder, not your actual policy. Ratify them or
replace them — they are theme settings, editable in the theme editor under the cart section, no
code change needed.

---

# Round 20 — the wrong template was live, and the rail arrows

Two defects, both now fixed on live.

## 1. The cart you were seeing was never patched

**This was the real miss, and it was mine.** Two templates render the `hl-bag` section:

| Template | URL |
|---|---|
| `templates/cart.json` | `/cart` |
| `templates/cart.halara.json` | `/cart?view=halara` ← **what shoppers actually get** |

`snippets/hl-bag-router.liquid` sets `BAG_URL = '/cart?view=halara'`, and every cart link on the
site points there. The halara view is the canonical cart; plain `/cart` is the secondary one. My
ten-file push list only ever included `cart.json`, so the cart customers reached kept its old
settings — which is exactly, line for line, what the screenshot showed:

| Setting | Was live | Now |
|---|---|---|
| `other_title` | Items ([n]) | Your Items ([n]) |
| `recs_title` | COMPLETE YOUR LOOK | Complete Your Fit |
| `totals_total` | Subtotal | Total |
| `shipping_met_text` | (schema default — "Yay! You've earned free shipping!") | Free Shipping unlocked. |
| `gift_product` / `gift_tiers` | Belt Bag free-gift block on | removed |
| `recs_limit` | 10 | 4 |
| `coupon_note` | "Apply Coupon code, Giftcard on the next step" | removed |
| protection settings | **absent entirely** | present |

`cart.halara.json` is no longer authored — it is **generated as a byte copy of `cart.json`** by
`patch_cart.py`. Both carry section id `main` of type `hl-bag`, so the copy is valid as-is and
the two cannot drift apart again. Verified anonymously at both URLs: identical, with every old
marker gone.

The other cart templates were checked and are unaffected — `cart.review.json`,
`cart.hl-checkout.json`, `cart.address.json` and `cart.purple-legacy.json` use different
sections entirely.

## 2. The Complete Your Fit arrows scrolled the rail into empty space

`scrollRecs()` measured its step from `.hl-rec`. This rebuild renamed the card to
`.hl-cyf__item`, so `querySelector` returned **null**, the step fell back to
`clientWidth * 0.8` — and that was then **doubled**. Measured on the live rail: a **566px**
jump against a scrollable range of **27px**.

Fixed three ways:

1. the step is the real card width plus the real gap, falling back to the first child rather
   than a viewport fraction, so a future rename costs one card of accuracy instead of breaking
   the control;
2. the `x 2` is gone — True Classic advance one card per press;
3. `scrollTo` a **clamped destination** instead of `scrollBy` an unclamped delta, so the rail
   cannot be parked past its own content whatever the engine does with an out-of-range scroll.
   This also fixes Previous, which could not return to 0 from a clamped position.

The arrows now also disable themselves when the rail does not overflow, re-evaluated on resize —
with four cards in a 425px rail the entire range is 27px, so both were live controls that did
essentially nothing.

Verified on live at 320px: steps of exactly **115px** (107px card + 8px gap), all four cards on
screen at every step, Previous returning to 0, nothing ever blank.

**Honest caveat:** the blank rail could not be reproduced in the browser here — `scrollBy` does
clamp, so the old code should merely have hit the end rather than emptying. The three defects
above are real and measured, and the explicit clamp removes the class of failure, but if the
rail still blanks on your phone, that is a different cause and I need to see it again.

## Tooling

`push_live.py`'s drift gate is now four-way. It previously could not tell our own earlier push
from a third party's edit and refused every run after the first:

```
live == new/       -> already pushed, nothing to do
live == live/      -> pre-patch content, this push updates it
live == deployed/  -> an earlier build of ours, this push updates it
none of those      -> a third party changed it; REFUSE
```

`deployed/` is written after every clean read-back. JSON templates are compared parsed rather
than byte-wise, because Shopify reformats them on upload.

---

# Round 21 — why the quick-view failed on your phone, and the failsafe

It was not the data and not the handle. All four rail products return 200 and parse cleanly
from here. It was **weight against a weak connection**, and a gallery that never loaded at all.

## 1. The payload was 82KB

Measured on live before the fix:

| | bytes |
|---|---|
| `variants` (200 of them) | 42,376 |
| `colour_media` | 17,528 |
| everything else | ~4,600 |
| **total response** | **82,517** |

Every variant carried an **800px featured-media URL** — roughly 95 bytes × 200 — and
`hl-quick.js` **never reads it**. The only images the client touches are
`p.colour_media[colour]`, `p.images`, and the separate 80px swatch on the option *value*,
which stays. Pure dead weight, and weight is what blew the 8-second budget on mobile data.

**82,517 → 59,402 bytes, a 28% cut, with no behaviour change.** The other three cards dropped
proportionally (the jean is now 18KB).

## 2. The timeout was tuned on a desktop

8 seconds was measured against a fast connection. A 60KB section render on two bars needs more
than that, so a *working* request was being aborted and reported as a failure. Now **20s**. The
bound still exists to stop a dead request hanging forever — it just no longer fails a slow one.

## 3. The gallery never loaded a single image

Separate defect, found while verifying: sheet open, first slide on screen at 231px tall, and
after **eight seconds 0 of 10 images had loaded** — every one still `complete === false`. The
URLs are fine (200). They were simply never fetched.

`loading="lazy"` inside a `<dialog>` opened with `showModal()` puts the images in the top layer,
where the lazy-loading visibility test does not reliably resolve — so the browser waits for a
signal that never comes. Same class as the Round 16 cart thumbnails, but worse, because it never
recovers.

The four images of the two opening slides are now `eager` + `fetchpriority="high"`; everything
past them stays lazy, reached by swiping, which produces a scroll the lazy loader does act on.

**Verified on live: all four opening images loaded within 800ms, popup painted in 202ms.**

## 4. The failsafe you asked for

A shopper who taps a product must never be left holding an error. The card is a real
`<a href="/products/...">` and this script only `preventDefault()`s it — so when every attempt
has genuinely failed, it now lets that link do what it would have done with no JavaScript:
**go to the product page.** The sheet closes first. The error panel with "Try again" survives
only for the case where there is no href to fall back to (a family jump from inside the sheet).

**Verified by forcing every request to reject:** three attempts, then the browser landed on
`/products/flex-wide-leg-jean` — the exact card that was tapped. No error, no dead end.

## The four layers now standing between a shopper and a dead end

1. the payload is 28% smaller, so it is far less likely to be slow in the first place;
2. a slow-but-working connection gets 20s instead of 8s;
3. a genuinely failed request is retried three times with a fresh request each time;
4. and if all of that fails, the shopper goes to the product page instead of an error.

Round 15's timeout work is what turned the original endless spinner into a reported failure;
this round removes the cause and makes the remaining failure mode harmless.

---

# Round 22 — mobile check found a real bug: only the FIRST quick-view worked

Checked on live at **375 x 812 with touch emulation and a mobile user-agent**, tapping through
the `touchstart` → tap sequence a phone actually produces.

## What the check found

The first quick-view of a session opened fine. **Every one after a close bounced the shopper to
the product page.** Reproduced deterministically: open any card → close it → tap a second card →
you leave the cart.

```
TypeError: Failed to execute 'insertBefore' on 'Node':
           parameter 1 is not of type 'Node'
  at render  ->  at applied
```

Mine, and introduced by the "CTA inline, above View full details" change. That edit **moves**
the `[data-hl-qk-foot]` node out of the sheet and into `[data-hl-qk-body]`, so the button sits
in the content flow as True Classic's does. `render()` then opens the next product by wiping
`body.innerHTML` for the spinner — which now destroyed the footer with it. The next pass found
no footer and `insertBefore(null, …)` threw.

**Round 21's failsafe then hid it completely.** The throw was caught and routed through
`fail()`, which navigates to the product page — so a crash in my own rendering looked exactly
like a slow network. That was the wrong call and is now corrected:

- a **load** failure still falls back to the product page (the failsafe, as intended);
- a **rendering** exception shows the error in place, keeps the shopper on the cart, and
  re-throws asynchronously so it reaches the console instead of being swallowed.

Fixing the crash itself took three changes, and the first attempt at it surfaced a second null
(`Cannot set properties of null (setting 'disabled')`) because `[data-hl-qk-add]` lives *inside*
the footer — detaching it orphaned the button too. The footer is now **re-homed to the sheet**
before the body is wiped, rather than detached or destroyed, which restores the original DOM
shape so every later lookup keeps working. The insert is guarded as well, so a missing footer
degrades to "no CTA in the flow" instead of taking the whole render down.

## Verified on live, mobile

Every card, twice round, open-and-close each time:

| | result |
|---|---|
| opens | **8 / 8** |
| JS exceptions | **0** |
| error panels | **0** |
| navigated away | **never** |
| opening images | 2/2 loaded every time |
| paint time | 152–165ms, consistent |
| add-to-bag after all that | **worked** — Washed Wide-Leg Jean / Deep Blue Water Denim added |

Also confirmed on mobile: paired gallery (188px items in a 375px slide, matching True Classic),
`scroll-snap: x mandatory`, a swipe advancing exactly one pair, lazy images loading on swipe
(6/10 after one swipe), the CTA chaining "Select A Length" → "Select A Size" → "Select A Color"
→ "Add To Bag", and close releasing the scroll lock.

## Note on test fidelity

Scripted `element.click()` and a synthetic `dispatchEvent(new MouseEvent(...))` do **not**
reliably reproduce a real tap here — untrusted activation on an `<a>` behaves differently, and
both produced navigations that a trusted click did not. Two of my earlier "failures" were that
artifact. Anything touching this handler must be confirmed with a real click (`ref`-based), not
a scripted one.

---

# Round 23 — a −$0 allocation was advertising an earned discount

Reported from a real cart: 3 leggings + 3 jeans, and the **jean row carried a "Buy 2, Get 1
Free" chip while paying full price**.

## The pricing is correct; the chip was not

Shopify's own allocations for that cart:

| Line | Qty | Paid | Allocation |
|---|---|---|---|
| Washed Wide-Leg Jean | 3 | $179.85 | Buy 2, Get 1 Free **−$0.00** |
| Sculpt Scrunch Pocket Legging | 1 | $39.95 | Buy 2, Get 1 Free **−$0.00** |
| Sculpt Scrunch Pocket Legging | 2 | **$0.00** | Buy 2, Get 1 Free **−$79.90** |

The offer is **collection-scoped**, not per-product: six eligible units earn **two** free ones,
and Shopify assigns them to the cheapest qualifying items — both leggings. The jean really is
undiscounted; its three units are what pay for the free leggings. That is the discount working
as configured, and it is not a theme concern.

What was wrong is the chip. It was built from any allocation with a non-blank title, and
**Shopify attaches a zero-amount allocation to every line an offer merely considered** — so the
full-price lines that funded the free units each carried a `−$0.00` "Buy 2, Get 1 Free". The
cart was advertising an earned discount beside a price that had not moved: precisely the
"never promise something the cart is not charging" rule the chip exists to honour.

**Now only an allocation that actually moved money counts as earned** (`alloc.amount > 0`). A
line the offer considered but did not pay out on falls through to the Round 17 *eligible* chip,
which is the honest description of its state.

Verified on live with that exact cart:

| Row | Shows | Chip |
|---|---|---|
| Sculpt Scrunch Pocket Legging | $134.85 → $39.95 | **EARNED** (really −$79.90) |
| Washed Wide-Leg Jean | $179.85 | **AVAILABLE** (−$0.00) |

## If you want it to work per product instead

That is a **discount configuration change in Shopify, not a theme change**. "Buy 2, Get 1 Free"
is currently one collection-wide BXGY, so a mixed cart pools its units and the free ones come
off the cheapest items. To have each product earn its own free unit you would need the offer
scoped per product, and it costs more: on this cart the giveaway goes from 2 leggings ($79.90)
to 1 legging + 1 jean ($99.90). Your call — tell me and I will set it up.

---

# Round 24 — Complete Your Fit shows two cards

Owner's call: the rail was the busiest thing in the bag. At `flex: none; width: 107px` it put
roughly **3.5 cards** on a 375px screen — four long product names competing at once.

The width is now derived rather than hardcoded, so two cards plus the single 8px gap fill the
rail exactly at any viewport:

```css
.hl-bag .hl-cyf__item { flex: 0 0 calc((100% - 8px) / 2); width: auto; max-width: none; }
```

Measured on live at 375px:

| | Before | After |
|---|---|---|
| card width | 107px | **166px** |
| fully visible | ~3.5 | **2** |
| title width | ~105px | **164px** |
| titles clipped | some | **none** |
| cards in rail | 4 | 4 (scroll for the rest) |

The second card lands flush with the right edge rather than half-cut, and all four keep their
titles and "Buy 2, Get 1 Free" chips.

No peek of a third card — two was the instruction. Discoverability rests on the `<` `>` arrows,
which Round 20 fixed to step one card and to disable themselves when the rail does not
overflow; at this width it always does, so they now genuinely have something to do.

## The trade, stated plainly

Doubling the width doubles the image height — the media keeps its 4/5 ratio — so the card grew
**214px → 287px**. The rail shows less text but occupies ~73px more vertical space. On a 375px
screen the bottom of the card now sits just under the sticky footer at the default scroll
position; it scrolls into view normally, nothing is unreachable. If the vertical cost matters
more than the text density, the lever is the media aspect ratio, not the card width.

---

# Round 25 — choosing Black showed Blackberry Cordial

`colour_media` grouped a product's media by the colour named in its alt text with a plain
**substring** test:

```liquid
{%- if alt contains needle -%}
```

`"blackberry cordial"` contains `"black"`, so every Blackberry Cordial image joined the Black
group. Measured on Sculpt Scrunch Lift Legging before the fix:

| Group | Images |
|---|---|
| Black | **9** — of which **8 were Blackberry Cordial's** |
| Blackberry Cordial | 8 |

Exactly one image in the Black group was genuinely black. A shopper selecting Black got a purple
legging — the worst kind of wrong, because it looks like a deliberate product shot.

## The fix

Both sides are normalised the same way and space-padded, so the colour must match on a **word
boundary**:

```
" blackberry cordial "   does NOT contain  " black "
" black "                does contain      " black "
```

Equality alone would have worked for these products (the alt is the bare colour name) but alts
are hand-authored across 400+ products and some read "Black front" — word-boundary keeps those
working while refusing "blackberry".

**Verified live, same product:** Black → 1 image, the genuinely black one. Blackberry Cordial →
its own 8. **Zero overlap.**

## Scope: 17 products, not one

Scanned all 422 active products for a colour name that is a substring-prefix of another:

- **16 × `Black` ← `Blackberry Cordial`** — every Scrunch/Sculpt legging and short, the Atelier
  pants, the golf pant
- **1 × `White` ← `Whitecap Gray`** — Everyday Kick-Flare Pant

All fixed by the single change, since the grouping lives in one place.

## Follow-up that is NOT a code problem

Black on Sculpt Scrunch Lift Legging now shows **one** photo, because only one image carries the
alt `Black` — every other colour has eight. The purple images were padding that gap. Tagging
more Black images (alt = `Black`) is a content job, not a theme one.

Same family as the parity CSS that hid blocks by substring: a colour name that is a prefix of
another colour name is not a rare accident, it is a naming convention waiting to happen.
