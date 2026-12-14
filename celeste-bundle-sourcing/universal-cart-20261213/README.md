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

## Still open

- **The free-shipping claim can overstate on the SoCinched legging.**
  `qualifiesForFreeShipping` says FREE when the bag holds an offer line or the total clears
  `free_shipping_threshold` (75, which matches the store's general rate). That legging is
  now on its own delivery profile at a flat $7.99 / $14.99 with **no** free tier, so a cart
  of 5+ of them ($78.50) would read "Shipping FREE" and be charged $7.99. Narrow, and the
  same overstatement already existed on the Halara bag's progress bar. Not patched here:
  it is shipping copy, not cart wiring.
- **The announcement bar** still reads "Winter Sale - Buy 1, Get 1 Free + Free Shipping",
  which is not true for that product either.
- **`fine_print` / the guarantee line** now shows "30-day money-back guarantee" store-wide.
  Worth checking against the real returns policy (see memory `celeste-no-free-exchanges`).
- **The upsell is id-gated.** `leggings_product_ids` defaults to
  `8057659490355,8021469331507`, so MATCH YOUR LEGGINGS does not appear on the other 59
  products. Cosmetic, and deliberately left alone rather than guessed at.
- Not rendered-tested with a cart on: the sports-bra pack, and a B2G1F free pair.

### Corrected from the pre-apply draft
`assets/sb-cart.js` does **not** price a free pair off the `_sb_free` label any more -
`effective = item.final_price * qty`, with a comment at the guard saying `_sb_free` is a
label and not a price. Memory `celeste-sb-cart-free-pair-guard` describes a defect that has
since been fixed in this file.
