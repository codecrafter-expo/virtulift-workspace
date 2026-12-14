# Universal cart - sb-cart becomes the only bag (2026-12-13)

**Status: BUILT AND ANCHOR-VERIFIED, NOT APPLIED TO ANY THEME.**
Waiting on the owner to say which theme it goes on.

## What was asked
> "make sure that all product within the celeste l'amour store use this attached cart
> when customer add to cart. No other cart should be used or available to be used."

The attached screenshot is **sb-cart** - `sections/sb-cart.liquid` + `assets/sb-cart.js`.
It is the bag with "Your bag (N)" / "Keep shopping", the MATCH YOUR LEGGINGS upsell
carrying the Winter Sale badge, "Add package protection" and "Checkout Securely".

## What is actually true today (measured on the live theme 146022301747)

| template suffix    | active products | bag the shopper gets |
|--------------------|-----------------|----------------------|
| `buy-2-get-1-free` | 47              | Halara bag (hl-bag)  |
| `(default)`        | 11              | Halara bag (hl-bag)  |
| `simple-bogo`      | 2               | **sb-cart**          |
| `square-hero-v10`  | 1               | **sb-cart**          |

**3 of 61 active products reach the attached bag. 58 reach a different one** - including
the SoCinched legging this work repriced, which is on `buy-2-get-1-free`.

Nine cart implementations ship on the theme: `hl-bag`, `hl-drawer`, `sb-cart`,
`tc-cart-drawer`, `cart-drawer` (Dawn), `gs-cart-drawer`, `pp-cart-drawer-v1-0-0`,
`quick-view-drawer`, `main-cart`.

## How the current wiring works
- `snippets/hl-bag-router.liquid` - rendered site-wide, captures cart links and bag
  toggles and points them at `/cart?view=halara`.
- `sections/hl-drawer.liquid` - rendered on every page but `/cart`; `assets/hl-drawer.js`
  patches `fetch` and `XMLHttpRequest` so **every** add opens the Halara bag.
- `templates/cart.json` -> section `hl-bag`.
- sb-cart only appears when `sb_page` is true: the `simple-bogo` suffix, or `/cart`
  carrying a line with `_sb_set` / `_sb_addon`.

## The change
1. **`/cart` is sb-cart, unconditionally** - and so is `/cart?view=halara` and
   `?view=purple-legacy`, because Shopify resolves `?view` to `templates/cart.<view>.json`
   and the layout replaces `content_for_layout` for all of them. That is what makes the
   other bags *unreachable* rather than merely unused.
   `cart.hl-checkout` / `cart.address` / `cart.review` are **excluded** - they are custom
   checkout steps, not bags.
2. **`hl-bag-router` retired**, replaced by `snippets/sb-cart-router.liquid`.
3. **`hl-drawer` replaced** by the sb-cart drawer, skipped where the template already
   renders one (simple-bogo + the square-hero family) so there is never a second
   `[data-sb-cart]` root.
4. **`sb-cart.css` loaded site-wide** - `sb-cart.liquid` pulls in its own JS but not its
   stylesheet; the `sb_page` block in the layout had been doing that for it.
5. **Rival drawers disabled**: `cart-drawer`, `gs-cart-drawer`, `quick-view-drawer` in
   `sections/footer-group.json`; `tc-cart-drawer` removed from the five amazon /
   true-classic product templates.

### Why the router is 70 lines and hl-drawer.js is 10k
The Halara bag is server-rendered, so its drawer had to fetch `/cart?view=halara` and lift
`[data-hl-bag-root]` out of the response. sb-cart is not: the section ships an empty shell
and `assets/sb-cart.js` paints every line from `/cart.js`, already exposing `window.SBCart`
and the `sb:cart:open` / `sb:cart:changed` events. The router only has to say "the cart
moved".

It deliberately does **not** intercept cart links or add-to-cart form submits. Both
navigate to `/cart`, and `/cart` is now this bag - so those paths are correct without a
handler, and a handler never written is a handler that cannot break an add.

Open happens on the next tick after an add, so `assets/clx-v10-cart.js` - which re-reads
`/cart.js` and removes its own lines if the bundle total does not check out - finishes
first and the bag paints what survived rather than what was posted.

## Apply

```
python tools/apply_universal_cart.py --theme <theme_id>            # dry run
python tools/apply_universal_cart.py --theme <theme_id> --apply
python tools/verify_universal_cart.py --theme <theme_id>
```

The script refuses the live theme without `--i-know-this-is-live`, aborts if any anchor is
not found exactly once, and writes a byte-for-byte backup of every file it touches to
`backup-<theme>-<stamp>/` before writing. **Nine** files are written (the four layout
anchors, two schema defaults in `sections/sb-cart.liquid`, `sections/footer-group.json`,
the five product templates, and the new snippet).

## APPLIED TO LIVE - 2026-12-13, on the owner's explicit instruction

Theme **146022301747** (MAIN). Backup of the pre-change files:
`backup-146022301747-20261213T234150Z/`. To revert, upsert those eight files back and
delete `snippets/sb-cart-router.liquid`; `snippets/hl-bag-router.liquid` and
`sections/hl-drawer.liquid` were left on the theme untouched, so the revert is
file-for-file with nothing to rebuild.

### Two schema defaults changed as part of this

`{% section 'sb-cart' %}` in the layout is a **static** render: it takes the section
schema's **defaults**, not the per-template JSON settings. Two of those defaults were
written for one product page and are wrong for a store-wide bag.

| setting | was | now | why |
|---|---|---|---|
| `pricing_mode` | `offer` | `cart` | `offer` totals the lines itself; `cart` reads `cart.total_price`, which already carries every automatic and Function result. With four different offer mechanics reaching this bag, the only honest total is what Shopify will charge. |
| `back_handle` | `ultrasculpt-everyday-legging-b2g1f-49-95` | *(key removed)* | "Keep shopping" on `/cart` pointed at one hard-coded legging. With no default the liquid falls through to `/`. Verified live: `class="sb-cart__back" href="/"`. |

**Shopify refuses `"default": ""` on a text setting** - `Invalid schema: setting with
id="back_handle" default can't be blank` - so the key is removed rather than blanked. That
refusal came back as `userErrors` on a `themeFilesUpsert` that otherwise looked like a
success (`upsertedThemeFiles: []`, HTTP 200), and the first run of this script printed
`wrote sections/sb-cart.liquid (14843 bytes) ... DONE` for a write that never landed. The
script now checks `userErrors` and the returned filename on every file, and exits naming
the backup if any file is refused.

### Verified on the live store

Read-back of all nine files from the Admin API: **20/20 assertions pass**.

Rendered, fetched as `CelesteQAbot` (per the workspace rule), every page asserting
`Shopify.theme.id == 146022301747` before being measured:

| surface | result |
|---|---|
| `/cart`, `/cart?view=halara`, `/cart?view=purple-legacy` | all three serve `sb-cart--page`; no `hl-bag`, `main-cart`, `cart-drawer`, `tc-cart-drawer` or `hl-bag-router` anywhere |
| `/cart?view=hl-checkout`, `?view=address`, `?view=review` | still the checkout steps (`data-hl-co`), **no bag** - the suffix exclusion holds |
| SoCinched PDP (`buy-2-get-1-free`) | exactly 1 sb-cart root, drawer mode, `pricingMode: "cart"` |
| `sculpt-leggings-2-pack` (`(default)`) | same |
| V10.0 (`square-hero-v10`) | same - 1 root, not 2: the `sb_tpl_owns_cart` guard works |
| Everyday B2G1F (`simple-bogo`) | same |
| homepage, `/collections/bestsellers` | 1 drawer root, header group intact, no Liquid errors |

Live cart write (tagged, then cleared): `POST /cart/add.js` 2 x the SoCinched legging ->
`items_subtotal 3140`, `final_price 1570` per unit, no cart-level discounts; `/cart`
rendered the bag as the page with the checkout button and `href="/"` on Keep shopping;
`POST /cart/clear.js` returned `item_count 0`. (`clear.js` needs a `Content-Length` -
an empty `--data '{}'` - or it answers **411**.)

### How each family reaches the bag now

- **47 `buy-2-get-1-free` + 11 `(default)`**: `theme.js`'s `ProductForm.onSubmit` ->
  `CartStore.add` -> plain `fetch('/cart/add.js')`. The router sees it and fires
  `sb:cart:changed` then `sb:cart:open`. `CartStore.add` also dispatches
  `cart-drawer:open`, which now has no listener - harmless.
- **`square-hero-v10`**: `assets/clx-v10-cart.js` calls `window.SBCart.open()` itself. It
  adds through `cleanFetch()` (a `fetch` taken from a blank hidden iframe), so the router
  never sees that add - which is why the page opening the bag itself matters.
- **`simple-bogo` / square-hero**: `assets/sb-pdp.js` dispatches `sb:cart:open` directly.

### What this change DID alter beyond the bag

- **`/cart` no longer renders the store header or footer.** `sb_bag_cart` sets `sb_page`
  (layout line 227), which suppresses `header-group` and `footer-group`. That is the bag's
  own page design - it carries a "Keep shopping" link instead - and it is how the Simple
  BOGO bag page has already worked in production. Confirmed live: 0 header-group, 0
  footer-group on all three cart views. Reverting just this is one line.
- **The free-gift sweep now runs on `/cart`.** Its guard is
  `querySelector('[data-hl-bag-root], [data-hl-co]')`, and sb-cart has neither, so the
  layout's sweep - previously left to the Halara bag's own richer version - now owns the
  cart page. It only matches handles starting with `celeste-free-gift-`, and sb-cart has no
  gift logic of its own, so this is the right owner; expect a `location.reload()` on `/cart`
  when an unearned gift is swept.

## Follow-ups applied 2026-12-14

Applier: `tools/apply_cart_followups.py` (same shape as the cutover script - byte-for-byte
backup, anchors must hit exactly once, `userErrors` checked on every write). Backup:
`backup-followups-146022301747-20261214T100134Z/`.

### 1. The bag icon had gone dead, and that was this cutover's fault

`assets/theme.js` binds `[data-cart-toggle]` on `document`. Because the theme's cart type
is `drawer` it calls `preventDefault()` and dispatches **`cart-drawer:open`** instead of
letting the `<a href="/cart">` navigate. This cutover disabled `<cart-drawer>` in
`sections/footer-group.json`, so nothing answered the event: no drawer, no navigation, **no
console error**. `CartStore.add()` in the same file dispatches it too, so the theme's own
add-to-cart went quiet with it.

The pre-apply note in `snippets/sb-cart-router.liquid` said cart links were safe to leave
alone because "/cart is now the sb-cart page". That reasoning was wrong for the icon,
because the icon never reaches `/cart` - theme.js cancels the click first. The router now
answers `cart-drawer:open` (and falls back to navigating to `/cart` if sb-cart is absent,
so the icon can never be dead again). **Verified in a real tagged browser: clicking the
header bag sets `.sb-cart.is-open`, URL unchanged, zero page errors.**

Worth remembering generally: a `preventDefault()` whose handler was removed elsewhere is
silent. Nothing in the console, nothing in the network tab, nothing in a read-back.

### 2-3. Per-product line name and offer badge

Both were hard-coded single product ids, or absent. Two tables now, in the section schema,
one `id|text` per line - so these are data, and `{% section %}` renders them from the
schema defaults store-wide:

| setting | default |
|---|---|
| `line_names` | `8057659490355|UltraSculpt™ Leggings` + `7844806524979|UltraSculpt™ Tummy Control Leggings` |
| `offer_labels` | `7844806524979|Buy 2, Get 1 Free` |

The badge gets its own chip (`.sb-line__pair--offer`, brand green) rather than the red
`sb-line__tag`: in this bag red means "this line costs nothing", and a paid line wearing it
would be the bag contradicting its own prices.

The **free** line reads from the same table (edit `J5b`, applied after the first live run
caught it). It had been showing the panel's generic `offer_tag`, so a free pair earned on a
Buy 2 Get 1 Free product was tagged **"BUY 1, GET 1 FREE"** directly under a paid line
reading "Buy 2, Get 1 Free" - the bag disagreeing with itself about the offer the shopper
had just earned. Both lines now say Buy 2, Get 1 Free, confirmed in a real tagged cart.

**The badge is backed.** `automaticDiscountNodes` lists no B2G1F for this product, which is
the listing lying exactly as `celeste-b2g1f-per-product-function` warns - the offer is the
Shopify **Function** `DiscountAutomaticNode/1468850700339`, ACTIVE, scoped to collection
`300378325043`, which this product is in. Proven with a real tagged cart: 3 x $15.70 →
`total_discount 1570`, one line `final_line_price 0`, title "Buy 2, Get 1 Free".

### 4. The free-shipping threshold is scoped, and visible before it is earned

Previously `free_shipping_threshold` (75) was applied to every bag. That was wrong twice:

- The **V10** is on the `AutoDS Free Shipping` profile - free at any amount - so a countdown
  there invents a hurdle that does not exist.
- The **scrunch legging** is on its own profile which, until today, had **no free tier at
  all**, so "FREE over $75" was a promise the rate table did not keep.

New setting `threshold_product_ids` (default `7844806524979`) names the products whose own
delivery profile really has the tier. A bag with none of them is judged exactly as before.
Those bags now also get the **countdown** - the same component as the unlocked banner, in a
quieter palette, because the green should mark the reward and not the hurdle.

The matching rate change: profile `98493464627` gained **Standard $0.00 at $75+** and its
$7.99 Standard was conditioned to `<= $74.99`. Expedited $14.99 is unchanged.

### 5. The sports bra card in every bag

It was gated on the bag holding one of the two `leggings_product_ids`, so every other
product in the store got no upsell at all. `rankedBraPacks` needs leggings only to rank by
colour and degrades to catalogue order without them, so the gate bought nothing. The card is
now offered whenever the pack config is enabled and the bag does not already hold bras.

### Product data changed the same day

- **2XL / 3XL / 4XL on the scrunch legging** - 60 new variants (20 colours x 3 sizes) at
  $15.70 / compare $54.99, `CONTINUE`, SKUs following the existing `handle-colour-size`
  pattern, each attached to its colour's existing media. 100 -> 160 variants. All 60 were
  moved onto delivery profile `98493464627` - **new variants land in the default profile,
  so a per-product profile has to be re-applied after every variant add.**
- **The size chart** (`custom.pdp_size_chart_data`) gained the same three rows, translated
  from the V10's chart into this product's own key scheme (`78`/`full`, US/UK/EU/AU only).
  Rollback: `sizechart-rollback-so.json` in the session scratchpad.

## Second round, 2026-12-14 (threshold $74, one-line names, quantity)

**The threshold is $74, and package protection counts toward it.** The $2.99 was being
subtracted before the comparison, so the bag could say "$1.50 away" when Shopify's own
rate condition - which reads the cart subtotal, and protection IS a line in it - had
already cleared. The bag was the pessimistic one of the two, which is the quieter way to
be wrong but wrong all the same: a shopper switching protection on is moving toward free
shipping, and the bag told them they had not moved. Profile `98493464627` moved with it:
`$7.99` now conditioned to `<= 73.99`, free at `>= 74.00`.

**The line name fits on one line at any width** (`fitLineTitles`). The name is 35
characters in a column that is ~200px on a phone, and the column is whatever is left
after the thumbnail and the price - so it moves with the viewport, with the price's digit
count, and with whether the row is a bundle row. No fixed font-size is right everywhere,
so it measures and steps down to a floor, on paint, on open, on resize and on rotate.
Under 391px the row also buys the name ~32px back from the thumbnail, padding and gap,
which is the difference between fitting at ~11px and not fitting at all.

**The first version of that measured the wrong thing** and is worth remembering: it
compared `scrollWidth` with `clientWidth` on an element carrying `text-overflow: ellipsis`,
where once the text is ellipsized the browser can report `scrollWidth` as the CLIPPED
width. The two come out equal, the loop exits on its first pass, the title stays full size
and simply gets cut - and a check written the same way agrees that it fits. It measured the
symptom away, and only a screenshot caught it. It now measures the string off to one side
in the same font, where nothing is clipping anything.

**A line says how many it is.** There was no quantity anywhere in the bag, so a line
holding two pairs looked exactly like a line holding one - same photo, name, colour and
size - and only the price gave it away. That is reachable in two clicks: take a 3-pair bag
(2 paid + 1 free) and drop one pair, and Shopify un-discounts the free one and merges what
is left into a SINGLE line of two at $31.40. Nothing was mispriced; the bag just never said
two. Lines above one now carry `Qty N`.

Worth being precise about the other half of that report: **removing a paid pair from a
3-pair bag renders correctly** and did before this change. Driven against the real Shopify
payloads - `/cart/change.js` with the paid line's key and quantity 0 returns one unit at
`final_line_price 1570`, no discount - the bag paints one line, "UltraSculpt™ Tummy
Control Leggings", $15.70. A bag still showing $31.40 and the long raw title there is
running `sb-cart.js` from before the per-product name table went live; a hard reload
clears it.

## Everyday legging, 2026-12-14 (product 7844806492211)

$54.95 -> **$24.95** on all variants, **2XL/3XL/4XL added** (100 -> 160), renamed
*Everyday High-Waisted Tummy Control Pocket Leggings*, brand line set to
**Celeste L'Amour UltraSculpt(tm)** via `custom.pdp_brand_name` (the same string the V10 and
the scrunch legging already carry - per-product, so `vendor` is left alone), and its own
delivery profile `98508275763`: **Standard $7.99 / Expedited $12.99**, flat, no free tier.
It is deliberately NOT in `threshold_product_ids`: with no free tier there is nothing to
count down to, and the bag correctly shows no shipping bar for it.

**The size buttons needed no theme work.** The two-line tile - letter above the US numbers -
already exists and reads `custom.pdp_us_size_map` + `custom.pdp_size_order`. Both were simply
unset on these two products. Set now from the V10's own map, so all three pickers read alike:
`XS(0/2) S(4/6) M(8/10) L(12/14) XL(16) 2XL(18) 3XL(20/22) 4XL(24/26)`.

### The badge is generated, not typed

`snippets/cl-offer.liquid` says in its own header that it is the single source of truth for a
product's offer label and that every surface **including the bag** must render it, because the
original bug was five surfaces each deriving the string their own way. The hand-typed
`offer_labels` table would have been a sixth, so it is no longer where the wording comes from.

`sections/sb-cart.liquid` now takes a list of product **handles** (`offer_handles`), renders
`cl-offer` for each, and publishes `offerTiers`. cl-offer separates a tiered family's labels
with a pipe - `volume` returns `"Buy 2, 10% Off | Buy 3, 20% Off"` - so splitting on it yields
the tiers in order and the bag picks between them without inventing any wording. Capped at 20
handles, because `all_products` is capped per render.

The tier is chosen on **how many of that product the whole bag holds**, not the line's own
quantity: a Buy-X offer splits into two cart lines the moment it fires, so a line's quantity
is not how many the shopper has.

### Proven against real carts before the badge went up

| cart | Shopify says | the bag says |
|---|---|---|
| 1 x $24.95 | $24.95, no discount | chip **"Buy 2, 10% Off"**, no Qty label |
| 2 x $24.95 | **$44.92**, -$4.98, "Buy 2, Save 10%" | chip **"Buy 3, 20% Off"**, **Qty 2**, $44.92 |
| 3 x $24.95 | **$59.88**, -$14.97, "Buy 3, Save 20%" | chip **"Buy 3, 20% Off"**, **Qty 3**, $59.88 |

Both discounts are live automatics on collection `offer-volume-break`
(`1466768490547` min 2 / 10%, `1466768523315` min 3 / 20%), which this product is in. The
badge is a promise the bag makes on the line, so it was checked before it was made.

The full title is 50 characters and bottomed the auto-fit out at its 9.5px floor, so the bag
shows the short name **UltraSculpt(tm) Everyday Leggings** (`line_names`), 14px and unclipped -
the same treatment the other two leggings already get.

## One row per pair, 2026-12-14

Shopify keeps two pairs of the same variant on ONE cart line of quantity two. The bag used to
print that line once with a "Qty 2" beside it; it now prints what a shopper counts - two
pairs, two rows - and Remove on a row takes ONE pair off instead of the whole line
(`data-sb-dec`, which reads the line's current quantity and steps it down by one).

**Rendering only.** `expandRows()` is called at the point the lines are built and nowhere
else. Everything that reasons about the bag - the totals, the free-shipping basis, which
upsell to show, which offer tier the shopper has reached - still runs on the real
unexpanded rows, because those are what Shopify holds. Splitting for arithmetic would
double-count.

A bundle, a bra pack, a tank trio and the protection line are **not** split: each is one
thing with an internal quantity, and its Remove takes the whole set.

Each split row shows that pair's own share - `effective / qty`, an exact divide, since
`effective` is a line total. Three discounted pairs read $19.96 each against a struck
$24.95, and the three sum to the $59.88 Shopify bills.

### The shipping bar the Everyday legging was missing

It had none because it was correctly not in `threshold_product_ids`: its profile was a flat
$7.99 / $12.99 with **no free tier**, so there was nothing to count down to. A bar there
would have promised a discount that did not exist.

Fixed in the rate card first, then the bag. Profile `98508275763` now carries the same shape
as the scrunch legging's: `Standard $7.99` conditioned `<= $73.99`, a second
`Standard $0.00` conditioned `>= $74.00`, Expedited $12.99 unconditioned. Only then was the
product added to `threshold_product_ids`. Read back from the Admin API before the theme was
touched.

Note for next time: `deliveryProfileUpdate` takes **`priceConditionsToCreate`** on a method
definition, not `conditionsToCreate`, and its `criteria` is a `MoneyInput` - the
field/operator shape the read query returns is not the shape the write takes.

### Confirmed live, in a real tagged browser (split rows)

| bag | rows | what each row shows |
|---|---|---|
| 2 x Everyday | **2** | $24.95 struck -> $22.46, chip "Buy 3, 20% Off", bar "You're $26.09 away" |
| 3 x Everyday | **3** | $24.95 struck -> $19.96 each, total $62.87, bar "You're $11.13 away" |
| 3 x scrunch (2 paid + 1 free) | **3** | two paid rows at $15.70 with per-pair Remove, free row keeps its BUY 2, GET 1 FREE tag |

No "Qty" label survives anywhere in those bags, and every paid row's Remove is a decrement.

Then the real thing, on the live store with a real cart: add 3, click one row's Remove ->
the bag goes 3 rows to 2, $62.87 to $47.91, and `/cart.js` agrees the line is now quantity
2. Zero page errors from our code. (A stubbed `/cart.js` makes Shopify's own analytics
bundle log `analyticsProcessingAllowed`; the string appears nowhere in `sb-cart.js` and the
real-cart run is clean.)

### Confirmed live, in a real tagged browser

| check | result |
|---|---|
| header bag icon, empty cart | `.sb-cart.is-open`, URL unchanged, 0 page errors - twice, after each write |
| 3 x $15.70 scrunch, server | `item_count 3`, `total_price 3140`, `total_discount 1570`, one line at `0` |
| ...line name | "UltraSculpt™ Tummy Control Leggings" on one line |
| ...offer chip | "Buy 2, Get 1 Free" on the paid line |
| ...free line tag | "BUY 2, GET 1 FREE" (was "BUY 1, GET 1 FREE" before `J5b`) |
| ...shipping bar | "You're $43.60 away from FREE SHIPPING", countdown class, track 42% |
| ...shipping row | "Calculated at checkout" |
| ...bra card | "UltraSculpt™ Sports Bras", 3 packs offered - on a bag holding **no** listed legging |
| 16 pairs ($172.70 after the offer) | "You've unlocked FREE SHIPPING!", shipping row "FREE" |
| cleanup | `/cart/clear.js` 200, `item_count 0` |
| PDP render | theme 146022301747 main, 0 Liquid errors, sizes XS-4XL in the variant JSON, size chart carries the 2XL row |
| remove the paid pair from a 3-pair bag | one line, "UltraSculpt™ Tummy Control Leggings", **$15.70**, no Qty label |
| the merged two-pair line | **Qty 2** beside the variant, $31.40 |
| line name at 360 / 420 / 1280 | one row, not clipped, at 10.5 / 12.25 / 13.25px |
| bar with protection on, $34.39 bag | "You're $39.61 away" - i.e. $74.00 - $34.39, the $2.99 counted |
| V10-only bag, $67.94 | **no banner at all** - the exemption holds; line reads "UltraSculpt™ Leggings", no chip; bra card offered |
| tank-only bag, $22.94 | no banner; bra card offered - a non-legging, non-bra product |

The last two were measured by serving the bag a cart payload in the real response's shape
with only the product swapped, because the Cloudflare gate had closed on cart writes again.
The payload has to include the **$2.99 Package Protection line**: `refresh()` runs
`reconcileProtection()` before it paints, and that WRITES to the cart when the line is
missing - so a stub without it never paints at all and the bag reads as broken when it is
not. That cost a detour; it is in memory now.

The bra card appearing on a scrunch-only bag is the "every cart" proof: that product is
**not** in `leggingsProductIds` (`8057659490355,8021469331507`), which is exactly the case
the old gate rejected.

## Still open

- ~~The free-shipping claim can overstate on the SoCinched legging.~~ **Fixed 2026-12-14**
  from both ends: the profile gained a free tier at $75+, and the bag now judges a bag
  holding that product by the threshold alone.
- **The store-wide $75 threshold is OFF at the rate card, and only the scrunch legging has
  it.** On the `General profile` the conditioned `Standard $4.99` for $0-$74.99 is
  **INACTIVE** and an unconditioned `Standard $0.00` is active - so almost everything in the
  store ships free at any amount today. That is why `threshold_product_ids` lists one
  product and not "everything except the V10": listing more would put a countdown on bags
  that already ship free. Re-arming the General profile's conditional pair is a one-call
  change and would start charging $4.99 under $75 on most of the catalogue - a pricing
  decision, left for the owner.
- **The announcement bar** still reads "Winter Sale - Buy 1, Get 1 Free + Free Shipping",
  which is not true for that product either.
- **`fine_print` / the guarantee line** now shows "30-day money-back guarantee" store-wide.
  Worth checking against the real returns policy (see memory `celeste-no-free-exchanges`).
- ~~The upsell is id-gated.~~ **Fixed 2026-12-14** - the bra card is offered in every bag.
  `leggings_product_ids` still governs the clean name and the approved Black cart photo.
- **The XL row's EU size now collides with 2XL's.** The existing XL row says EU 48; the V10
  row copied in for 2XL also says EU 48 (the V10's own XL says 46). That is the pre-existing
  one-size shift recorded in `celeste-size-chart-sources`, not something the new rows
  introduced, and correcting it means changing a row the owner may have set deliberately.
- **The V10 bag says "Calculated at checkout" even though the V10 ships free at any
  amount** (profile `AutoDS Free Shipping`). Unchanged by this work and it errs safe -
  understating shipping costs nobody - but it is a conversion cue the product has earned
  and does not get. Saying FREE there is a one-line setting away once somebody confirms
  that profile is the one it will keep.

### Corrected from the pre-apply draft
`assets/sb-cart.js` does **not** price a free pair off the `_sb_free` label any more -
`effective = item.final_price * qty`, with a comment at the guard saying `_sb_free` is a
label and not a price. Memory `celeste-sb-cart-free-pair-guard` describes a defect that has
since been fixed in this file.
