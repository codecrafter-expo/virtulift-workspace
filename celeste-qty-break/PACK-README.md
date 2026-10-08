# Celeste PDP pack selector — Singles / 3-Pack / 6-Pack

True Classic's quantity section, ported to the two commissioned legging PDPs.

> **To build this page for another product, read `PACK-PAGE-WORKFLOW.md`** - the seven-phase
> runbook, with the config contract (`config/pages/*.json`), the 1X-4X plus build-out, the Leg
> Silhouette decision and the size-chart rebuild. It also records the live state: as of 2026-10-08
> all six pack files and `templates/product.tc-pack.json` on published theme `146022301747` are
> byte-identical to this repo, so `push_tc_pack.py` has nothing left to write.

**Status (2026-10-06 evening): the True Classic pack widget lives on ONE page only - the unlisted copy https://celestelamour.com/products/ultrasculpt-high-rise-pocket-legging-packs (product 7999863226419, template `product.tc-pack.json`, deployed with `tools/push_tc_pack.py`, which never writes `product.buy-2-get-1-free.json`). Owner: "that copy should be the only page that implements this ... all other pages should have their original versions". The original UltraSculpt and Sculpt Scrunch PDPs are back on their original widget (live template byte-identical to the pre-push backup) and their original pricing; the `6-Pack Bundle` discount now applies to the pack page only. Daily real-cart check: scheduled task `celeste-daily-price-guard` runs `tools/price_guard.py` (16 cases).**

**Pack page, 2026-10-06 (owner: "okay on everything", 6-Pack "use 159.95"):** live, each step checked on dev then live:
- the gallery follows the pack, in True Classic's slot order, with Black's original studio shots, Dawn Brown's front,
  full body and side, a DETAILS callout and a fabric card (`snippets/clx-pack-gallery.liquid`);
- True Classic's Length "Compare" pop-up and its tile "Size Guide", rebuilt for leggings (`snippets/clx-pack-guide.liquid`);
- the page opens on the 6-Pack (`pk_default_tier: 6`, `?pack=1` = Singles);
- the price under the title follows the selected pack;
- the 6-Pack is $159.95.

True Classic's gallery LOOK is on dev, live next (`snippets/clx-pack-tcgallery.liquid`): a desktop rail + one photo +
hover zoom, and on the phone a paired first slide + a progress bar.

Plan and decisions: `PACK-GALLERY-PLAN.md`. Notes: `audit/MERGE-NOTES.md`.

Tests:
- `audit/gallery/qa_gallery.py` (62 checks)
- `audit/guide/qa_guide.py` (32)
- `audit/gallery/qa_tcgallery.py` (16)
- `tools/price_guard.py` (16 real carts)

Add `--live` for read-only runs on the live page.

**Two LIVE discounts exist** (created 2026-10-06, each reversible in one command): the `6-Pack Bundle` automatic
discount (pack page product only; -$39.85 since the store-wide .95 change made the legging $49.95) and the `FALLSALE`
code - see 2b. Any change to the legging's price needs the bundle resized (`tools/set_pack_price.py`).

Preview (dev theme 146164154419, "PACK BUILDER dev - from live Oct 5 (DO NOT PUBLISH)"):
- [Pack page](https://celestelamour.com/products/ultrasculpt-high-rise-pocket-legging-packs?preview_theme_id=146164154419)

---

## 0a. v3 (2026-10-06) — six-agent parity audit, fixes, pack photos

Six read-only agents compared every state against True Classic's live 1/3/6 pages at 390, 375 and 1440 (tiers,
tiles, bundle + popup design, buy rows, behaviour from TC's own source, typography) - reports in `audit/<area>/`.
About 120 fixes were merged by `audit/patch_v3*.py` (each edit must match exactly once; log in `audit/MERGE-NOTES.md`),
then a second round of three agents re-measured everything (`audit/r2/*/REPORT.md`): every applied item PASS, price
maths 138/138, 4 real carts correct, 0 widget console errors. Highlights:

- **Font:** Figtree (OFL) carrying Sk-Modernist's own vertical metrics replaces DM Sans (TC's x-height and baselines,
  18/18 line boxes). The exact font is buyable: Sean Kane sells a web licence per domain, $25-$50
  (seankanedesign.gumroad.com/l/sk-modernist) - then point `--clx-pk-font` at the licensed WOFFs.
- **Tiers/tiles:** per-tier curated line-ups (3-Pack 6 packs, 6-Pack 5; 6-Pack Top Seller = six different colours),
  "Nx" colour counts, TC's Customize glyph, Custom Pack tile, collapse on tier change, `?pack=3|6` in the URL.
- **Popup:** TC's 2.25-up gallery, desktop arrows + hover zoom, overlay progress, "Choose a size.", 56px "Select A Size".
- **Buy rows:** per-item Singles row, Ships Free only when the cart really ships free, TC's white sticky bar,
  Apply Code copy/aria-busy, FALLSALE row on one line at 390.
- **Behaviour:** soft-disabled "Select A Size" that shakes the size picker, "Mixed Sizes", Customize scrolls the
  bundle into view, sold-out packs struck + auto-switch to the editor, arrow-key radio groups, entrance animations.
- **Pack photos:** 19 of 24 generated images are wired as theme assets (`assets/clx-pack-*.jpg`, dev theme only) via
  the per-product defaults; 5 failed the colour check and keep the composed tile until regenerated
  (`celeste-pack-hero-kit/RETRY-5-IMAGES.md`, `retry.json`).
- **Test traffic:** `audit/harness.py` tags every Celeste page load with `CelesteQAbot` so Shopify counts it as a bot.

Still owner decisions: the Sk-Modernist licence; Insiders Club / "Style It With" / trust row (TC's exchange copy is not
true for Celeste); the main gallery following the bundle; Scrunch "Top Seller" (thin sales data).

## 0. v2 (2026-10-06) — True Classic, block for block

Rebuilt from True Classic's live PDP and its authored CSS, using the components from theme
`145484972083` (`snippets/pdp-pack.liquid`: the slot editor and bundle slots). Previous build
kept as `theme/snippets/clx-pack.v1-before-tc-exact.liquid.bak`.

### What it renders — TC's six buy-box blocks, in TC's order

| | block | TC element |
|---|---|---|
| A | `Quantity: 3` + 6-Pack / 3-Pack / Singles | `<product-pack-selector>` |
| B | Singles: `Color:` + 9 swatches + **More**. Packs: tiles + **Customize**, Custom Pack tile, `+` | `<product-colors>` |
| C | `Your Bundle \| tap to customize ⤳  n / N` + slots + the popup | `<t-custom-pack>` |
| D | `$26.61/legging · $149.70 $99.80`, divider, `$79.84 Getting 20% OFF with FALLSALE ✓` | `.liquid-pdp__price-row` |
| E | 🚚 `Arrives 10/12 - 10/16` · `✓ Ships Free` / `Add $x for Free Shipping` | `.cart-summary__expected-shipping` |
| F | quantity select (Singles only) + **Add To Cart** | `.liquid-pdp__builder-button-wrapper` |

On these two PDPs it hides the theme's own colour block and Add to Bag. Both stay in the DOM
as the source of truth — the widget drives them — so removing the block restores the PDP.

### Behaviour, matched to TC's `TCustomPack` element (its source read 2026-10-06)

- **Customize** on a tile → bundle mode, slots pre-filled with that pack's colours at the
  current size. **The popup does not open.**
- **Custom Pack** tile → bundle mode, empty slots, no popup; Add To Cart reads
  **"Choose Legging Sizes"** and stays disabled until N / N.
- empty slot → popup in **add** mode ("Add to Bundle"); filled slot → **edit** ("Update");
  no size → "Select a size", disabled.
- **Confirm closes the popup. TC does not auto-advance** (theme 145484972083's build did —
  that was the one place it differed from TC).
- "tap to customize" **shakes** the slot grid; it **bounces twice** the first time it is seen.
- Changing the PDP's size (or length) re-sizes every slot (TC's `applyMainSizeToAllSlots`).
- Popup: bottom sheet with a 22px top radius below 768px, centred 560px modal above; TC's
  transitions (`.34s cubic-bezier(.32,0,.2,1)`), Escape/backdrop close, body scroll lock,
  focus to the close button. **Size Guide opens over the popup**, as on TC.
- Apply Code arms FALLSALE through `/discount/FALLSALE` with no navigation; the tick shows only
  once `/cart.js` reports the code back.
- The theme's sticky "+ ADD TO BAG" bar is blocked while a pack is unfinished (it would
  otherwise add one legging) and scrolls the shopper back to the pack.

### Verified

| check | result |
|---|---|
| 18 typography/size checks vs TC's computed values at 375px | **18 / 18** |
| desktop 1440: 32px swatches, 4×103px tiles + 23px `+`, 15px Top Seller, 15px offer text, 3-col slots, centred 560px modal | as TC |
| 3-Pack (Top Seller, M) via the widget's button → theme bag router | $149.70 → **$99.80** (BXGY) → **$79.84** with FALLSALE |
| 6-Pack (L) | → **$159.99** (6-Pack Bundle) → **$128.00** with FALLSALE |
| Singles ×2 via the quantity select (Scrunch) | 2 × $39.95 = $79.90 → $63.92 |
| displayed vs charged | identical in every case |
| sticky bar | hidden at the buy box, shown past it, blocked while a pack is unfinished |

### Deliberate differences from TC

- **Font.** TC uses **Sk-Modernist**; its licence is unclear (sources say "personal use only"
  or "commercial design use, no redistribution"), and serving it on a storefront is
  distribution. `--clx-pk-font` is the single place to swap it in once you hold a web licence;
  **DM Sans** (open licence, already part of Celeste's design system) stands in.
- **Cart model.** One product × N lines priced by the BXGY and the 6-Pack Bundle automatic;
  TC posts one pack product per tier.
- **Breakpoints keyed on the column, not the viewport.** TC flips its price row at a 769px
  viewport because its desktop column is wide; Celeste's is 34% (~300–450px).
- **Promo price in exact cents** ($79.84), never TC's whole-dollar rounding ($79.99 → "$80").
- **Tier "Save" amounts include the code**, exactly as TC's do ("Save $171" = $299.40 −
  $128.00). They are only true with FALLSALE applied — clear `pk_promo_code` and they fall
  back to code-free savings automatically.
- **Length row** in the popup (TC packs only vary by size).
- **Pack tiles** are composed from each colour's photo (no pack flat-lays exist), and the
  Custom Pack tile is drawn in Celeste's colours. Wording follows TC ("Add To Cart").

### Two theme traps this build had to route around

- `.pdp-info-panel p, .pdp-info-panel span { font-size: 11.5px !important }` hits every `<p>`
  and `<span>` in the buy column, and `.shopify-section.shopdev * { font-family }` hits every
  node. The widget uses a custom inline tag (`<pk-t>`) that no theme rule can name, and forces
  its font token on its own subtree.
- The theme's sticky bar is an IntersectionObserver on `#pdp-add-to-bag`. The hidden button is
  kept zero-height and invisible **but not clipped**, so the observer still sees it.

### Data the widget reads

- `custom.pack_six_price` — the 6-Pack price (written by `tools/set_pack_price.py`).
- `custom.pack_colour_images` — optional `{"Colour": n}` photo override, 1-based within that
  colour, for colourways whose first photo is a callout graphic. Set:
  UltraSculpt `{"Dawn Brown": 8}`, Sculpt Scrunch `{"Carbon": 2}`. Only this widget reads it.
- `custom.pack_config.presets` — optional curated packs; otherwise derived from colour order.

## 1. How True Classic actually builds it

Inspected live at `/products/black-triblend-long-sleeve`. Three stacked custom
elements, and the key fact is that **nothing there is a quantity**:

| layer | element | what it really is |
|---|---|---|
| tier row | `<product-pack-selector>` | each tier is a **separate Shopify product** |
| pack tiles | `<product-colors>` | each curated pack is **also its own product** |
| builder | `<t-custom-pack>` | N slots + a fullscreen "add a shirt" overlay |
| price | `.pdp-price-and-discount` | `$26.66/shirt` + struck compare-at |

Tier radios carry the destination product, not a number:

```
Singles -> 4262218235976  black-triblend-long-sleeve
3-Pack  -> 7118644412488  classic-long-sleeve-crew-neck-tee-3-pack   $99.99 / was $119.97
6-Pack  -> 7120966877256  the-staple-long-sleeve-6-pack              $159.99 / was $239.94
```

Selecting a tier **swaps the whole PDP** to that product — hence the spinner on every
label. The Length toggle (Regular/Tall) is a third product swap. **Size is the only
real Shopify variant option** on a pack product.

Each tile likewise points at a product and carries its colours as data:

```
curated-pack-1  classic-long-sleeve-crew-neck-tee-3-pack   Black, Navy, Carbon      [Top Seller]
curated-pack-2  all-white-long-sleeve-crew-3-pack          White, White, White
curated-pack-3  true-classic-...-crew-neck-3-pack          Black, Navy, White
curated-pack-6  stealth-long-sleeve-crew-3-pack            Black, Navy, Military Green
```

So their merchandised flat-lay photo per tile, and their per-pack price, exist because
**every pack is a real product with its own media and its own price**. "Colors: Black,
Navy **+1 More**" is a pure text expand/collapse over `data-color-list`.

**We do not copy that model.** It needs dozens of pack products and a pack catalogue.

## 2. What Celeste does instead — and why the tiers are 1 / 3 / 6

One product, N real variant lines, and the **existing** automatic BXGY
"Buy 2, Get 1 Free" (`1466095829043`), gated solely on membership of the manual
collection `buy-2-get-1-free`. Measured on the live cart 2026-10-05:

| units | UltraSculpt $49.90 | Sculpt Scrunch $39.95 | discount |
|---|---|---|---|
| 1 | $49.90 | $39.95 | — |
| 2 | $99.80 | $79.90 | **none** |
| **3** | $149.70 → **$99.80** · $33.27 ea | $119.85 → **$79.90** · $26.63 ea | BXGY ×1 |
| 4 | $199.60 → $149.70 · $37.42 ea | $159.80 → $119.85 · $29.96 ea | BXGY ×1 |
| **6** | $299.40 → **$199.60** · $33.27 ea | $239.70 → **$159.80** · $26.63 ea | BXGY ×2 |

1 / 3 / 6 is exactly True Classic's shape **and needs no new discount**. 2 and 4 are
omitted deliberately: 2 gets nothing, and 4 pays the same discount as 3 for one more
unit, so it is strictly worse per unit — a trap tier.

### 2b. The $159.99 six-pack and the FALLSALE code

Added 2026-10-06. Both verified against real carts, not the admin.

**`6-Pack Bundle`** - automatic, `DiscountAutomaticNode/1468772778035`, PRODUCT class,
**-$139.41 once per order**, minimum quantity 6, scoped to UltraSculpt only.

It does **not** stack with the BXGY - it *outbids* it. Shopify applies at most one
product-class discount per line item, and the BXGY was observed attached to all six lines
of a 6-pack cart. A first attempt at a $39.61 "top-up" silently did nothing, because
$99.80 (BXGY) beat it and Shopify kept the larger. Sizing the discount to the full gap
makes Shopify choose it instead:

    6 x $49.90 = $299.40   -$139.41  ->  $159.99    (6-Pack Bundle wins)
    3 x $49.90 = $149.70   -$49.90   ->  $99.80     (min qty 6 not met; BXGY unchanged)

The same figure is written to `custom.pack_six_price` on the product in the same tool run,
and the snippet reads the price from there - so the PDP cannot advertise a price the
discount no longer grants.

**`FALLSALE`** - code, `DiscountCodeNode/1468774776883`, **20%**, **ORDER class**,
`combinesWith.productDiscounts: true`.

The class is the whole trick. A product-class code would have competed with
`6-Pack Bundle` and lost (20% of $299.40 = $59.88 < $139.41) - the shopper would click
"Apply Code" and watch nothing happen. An order-class discount is a different class, so it
layers on top. In GraphQL the class is implied by `customerGets.items`:
`DiscountProducts` -> PRODUCT, `AllDiscountItems` -> ORDER. 78 of this store's code
discounts are the former; 4 already use the latter with product-combining on.

Shopify **floors** the code's cents off the post-product-discount subtotal (20% of
$159.99 = $31.998, it takes $31.99), which is why the six-pack lands on **$128.00** and
not $127.99. The widget mirrors that floor exactly, and floors the per-unit figure too -
quoting $26.67 would imply a $160.02 six-pack.

| tier | before code | with FALLSALE | per unit |
|---|---|---|---|
| UltraSculpt single | $49.90 | **$39.92** | $39.92 |
| UltraSculpt 3-Pack | $99.80 | **$79.84** | $26.61 |
| UltraSculpt 6-Pack | $159.99 | **$128.00** | $21.33 |
| Scrunch single | $39.95 | **$31.96** | $31.96 |
| Scrunch 3-Pack | $79.90 | **$63.92** | $21.30 |
| Scrunch 6-Pack | $159.80 | **$127.84** | $21.30 |

Every row verified on a real cart; displayed equals charged in all six.

**Scrunch's 6-Pack is $159.80 and cannot be made $159.99.** The BXGY alone already takes
it below that, and a discount cannot raise a price. Hitting $159.99 exactly would mean
pulling Scrunch out of `buy-2-get-1-free`, which would also strip the "Buy 2, Get 1 Free"
badge from every surface that reads that collection. Not worth 19 cents.

**Apply Code** uses Shopify's own `/discount/FALLSALE?redirect=<this page>` route, which
arms the code and returns. The green tick appears only once `/cart.js` reports the code
back, so the page never claims a discount the cart refused. One deliberate exception: an
empty cart reports every armed code as `applicable:false` (an order discount has nothing
to attach to), so while the cart is empty "armed" counts as applied - otherwise the button
would look broken the instant a shopper pressed it.

**Turning either off:**

```bash
python tools/set_pack_price.py --write --off      # 6-Pack Bundle -> back to $199.60
python tools/set_promo_code.py --write --off      # FALLSALE
```

Clear `pk_promo_code` on the block's render call when FALLSALE ends, or the PDP keeps
advertising a dead code.

### 2c. INCIDENT 2026-10-06: the 6-Pack Bundle stacked with the new Buy 2 Get 1 function ($60.19)

The Buy 2 Get 1 is no longer the BXGY above: it is now a Shopify Function, **"Buy 2, Get 1 Free (per product)"**
(`DiscountAutomaticNode/1468850700339`, app celeste-checkout-functions, created 2026-10-06 08:42Z), and it **combines
with product discounts**. The `6-Pack Bundle` (-$139.41, sized to *outbid* the old non-combining BXGY) then *stacked*
with it: a real UltraSculpt 6-Pack cart came to **$60.19** ($299.40 - $99.80 - $139.41) for about four hours.
**0 orders were affected** (the bundle's usage count was 0; 2 orders store-wide since Oct 5).

Fixed 12:32Z by resizing the bundle to the top-up `tools/set_pack_price.py` computes, **-$39.61**:
$299.40 - $99.80 (B2G1, 2 free) - $39.61 = **$159.99**, and **$128.00** with FALLSALE (both verified on real live
carts with `audit/price_probe.py`). If the function ever stops combining, Shopify keeps only the larger single
discount (the B2G1) and the 6-Pack is $199.60 - this sizing can never undercharge. Section 2b's "outbid" logic is obsolete.

### 2d. Gifts off (owner, 2026-10-06: "no gifts for now")

Live's bag already had its gift ladder blank, but the review step (`templates/cart.review.json`, `sections/hl-review`)
never set `gift_tiers`, so the schema default (free Belt Bag at $149, Tote at $249) still ADDED gifts right before
checkout. `tools/gifts_off.py` now gives the review step an unreachable ladder: no gift is ever awarded and any gift
line already in a cart is removed there; the dev theme's bag ladder is blanked too. Verified on live and dev with real
carts (`audit/gifts_probe.py`). Restore: `python tools/gifts_off.py <theme> --write --restore` (backups in `backup/gifts/`).

### Read this before approving the copy

This was originally a real problem: with the BXGY alone, 3 and 6 landed on the *same*
per-unit price, so the 6-Pack had no per-unit argument at all. **The `6-Pack Bundle`
discount fixes that for UltraSculpt** - six is now $26.66/legging against the 3-Pack's
$33.26, a genuine 20% step down.

**Sculpt Scrunch still has the flat problem**: 3 and 6 are both $26.63/legging, because
only the BXGY governs it. Its 6-Pack sells on the absolute saving ($79.90) alone. To fix
it, add a target to `TARGETS` in `tools/set_pack_price.py` and re-run.

## 3. Files

| file | what |
|---|---|
| `theme/snippets/clx-pack.liquid` | the whole widget — markup, CSS, JS. Self-contained. |
| `tools/push_pack.py` | push + wire the block; refuses MAIN without an explicit flag |
| `backup/146164154419__product.buy-2-get-1-free.BEFORE-PACK.json` | the rollback |

It reuses the one `custom_liquid` block `clx_qty_break` already in
`templates/product.buy-2-get-1-free.json` (between `clx_fit_cue` and
`add_to_bag_p4Lym4`), swapping the render call:

```
- {% render 'clx-qty-break', qb_section_id: section.id, qb_product: selected_product %}
+ {% render 'clx-pack', pk_section_id: section.id %}
```

**The 276 KB PDP section is not touched.** A `custom_liquid` setting is `"type":"liquid"`,
so it evaluates `{% render %}` and resolves `section.id`.

## 4. What was lifted from the earlier build

The heavy design work came from **`sections/amz-pack-selector.liquid`** on theme
`145885134899` ("Amazon PDP build — amazon-true-classic"), which had already rebuilt
True Classic's buy box against real measurements. Carried over:

- the **four-column tile grid with a reserved 26px column** for the `+` control, so it
  never sits on top of a tile; `data-expanded` turns it into a plain 4-col grid
- the black full-height `+` bar itself
- the **dual price row**: per-unit left in the deal colour, payable total right with the
  struck was-price, baseline aligned, no card
- "Quantity: N" / "Colors: …" line styling, and the `+N More` expand
- the rule that **if the chosen pack sits outside the collapsed row, expand** rather
  than hide the shopper's own choice
- tokens `--tc-primary #161618`, `--tc-border #e1e1e4`, `--tc-muted #5f5f68`,
  `--tc-deal #0f6a31`, inlined since the live theme has no `tc-*` stylesheet

`amz-pack-selector` itself could not be dropped in: it is written against the `tc-*`
theme family (`<tc-pdp>`, `.tc-row` accordion, `input[data-tc-colour]`), and these two
PDPs run `shopdev-halara-legging-product-page-new` instead. The theme that hosted the
original pack template (`145668636723`) **has since been deleted**; that build now
survives only at `Desktop/Gym Shark/celeste-pdp-build/true-classic/`.

From `clx-qty-break` (the live predecessor): the variant-matrix merge with its
cross-wiring guard, the runtime swatch-hex harvest, the iOS-safe custom listbox, the
double gate, and the form-shaping add.

## 5. How the add works

`snippets/hl-bag-router.liquid` intercepts the PDP form and posts `new FormData(form)`
to `/cart/add.js`, so the widget **never adds to cart** — it shapes that form:

- **Singles** → untouched. Native `name="id"` input, native path.
- **3 / 6** → the native `id` input is `disabled` (FormData skips a disabled field) and
  hidden `items[0..N][id]` / `[quantity]` inputs are written carrying
  `form="pdp-product-form-<sid>"`.

Re-synced on tier change, preset change, listbox change, main-picker clicks, and on
`pointerdown`/`keydown` of Add to Bag — so the form is right at the instant the router
reads it. If no size is chosen the widget leaves the form alone, so the section's own
"Please Select Size" gate is what the shopper meets.

## 6. Presets

Curated combos come from `custom.pack_config.presets` (or `pack.presets`) when set;
**neither product carries them today**, so they are derived from the product's own
colour order — `[c0]`, `[c0,c1,c2]`, `[c3,c4,c5]`, `[c6,c7,c8]`, `[c9,c10,c11]` — plus a
"build your own" tile. A new product therefore needs no data entry to get sensible tiles.
Tile art is sliced one column per distinct colour from the product's own media, matched
on **media alt text == colour name** (29/29 and 22/22 matched).

To curate them properly, set `custom.pack_config` on the product:

```json
{ "presets": [ { "colours": ["Black","Carbon","Volcanic Ash"], "badge": "Top Seller" },
               { "colours": ["Hot Fudge","Dawn Brown","Almond Milk"] } ] }
```

## 7. Verified (dev theme, real carts, 2026-10-05)

| check | result |
|---|---|
| UltraSculpt Singles | $49.90, 1 line, native `id` path, no `items[]`, no discount |
| UltraSculpt 3-Pack, mixed Black/Dawn Brown/Tibetan Red / M | $149.70 → **$99.80**, save $49.90, "Buy 2, Get 1 Free" |
| UltraSculpt 6-Pack | $299.40 → **$199.60**, save $99.80, BXGY ×2 |
| Sculpt Scrunch 6-Pack, mixed Black/Carbon/Hot Fudge / L | $239.70 → **$159.80**, save $79.90 |
| displayed vs charged | identical in every case above |
| size chosen *after* building a custom pack | all pairs follow (XS→L→M); a deliberate per-pair XL is preserved |
| no size chosen | form untouched, mirror reads "Choose your size above" |
| 360 / 375 / 1024 (303px column) | no page, widget or row overflow; rows exactly 49px; grid 4×68.5+26 / 4×62.2+26 |
| colour listbox panel | stays in viewport, flips above when short of room |

## 8. Four class collisions found and fixed

Each one silently broke something, and all four are the same mistake — a block-level
name reused for a child:

| collided | symptom | now |
|---|---|---|
| `__pack` container vs tile | `querySelectorAll('.clx-pk__pack')` returned a 7th "tile" | container is `__packwrap` |
| `__more` colour toggle vs `+` bar | "+1 More" rendered as a black 26px block | toggle is `__moretxt` |
| `__badge` tier vs tile | tier badge silently restyled by the tile rules | tier is `__tierbadge` |
| `__unit` price vs per-pair row | price line inherited `display:flex; min-height:49px` | price is `__peru` |

**Also:** the live theme styles bare `<button>`/`<p>` with enough specificity to beat the
UA's `[hidden]` rule, so the attribute alone hid nothing — everything here is shown and
hidden by that attribute, so `.clx-pk[hidden], .clx-pk [hidden] { display:none !important }`
is load-bearing.

## 9. Two theme facts worth keeping

1. **Inside a `custom_liquid` block setting, section-level `{% assign %}` variables are
   not in scope.** `selected_product` resolves to nil, so `qb_product: selected_product`
   was always a no-op and the predecessor has been running on the global `product`.
   Proven with a render probe. Pass nothing; let `product` win.
2. **The section updates `#pdp-variant-id-<sid>` by assigning `.value`** — no `change`
   event, no attribute mutation, so neither a change listener nor a MutationObserver sees
   a size being picked. Watch `.pdp-option-selector` / `.pdp-color-swatch` clicks instead.

## 10. Going live

Not done, and deliberately not done — standing order is never to write to a live Celeste
theme unasked. When you want it:

```bash
python tools/push_pack.py 146022301747 --write --i-know-this-is-live
```

Rollback: re-upsert `backup/LIVE-146022301747__product.buy-2-get-1-free.ORIGINAL.json`,
or run `push_pack.py <theme> --write --revert` to point the block back at `clx-qty-break`.
The snippet can stay; nothing renders it once the block no longer calls it.

**Before shipping, note a parallel session is editing this same widget.** On 2026-10-05
~20:10–20:13 local, `theme/snippets/clx-qty-break.liquid` in this repo was replaced with a
port of `product-volume-tiers.liquid` from theme `145484972083`, and the previous version
saved as `clx-qty-break.DROPDOWN-VERSION.liquid.bak`. That work targets the same block in
the same template. Only one of the two can own `clx_qty_break` — reconcile before pushing
either to MAIN.
