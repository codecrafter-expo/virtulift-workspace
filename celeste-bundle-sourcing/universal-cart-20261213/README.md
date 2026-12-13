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
The script refuses the live theme without `--i-know-this-is-live`, and writes a
byte-for-byte backup of all 7 touched files to `backup-<theme>-<stamp>/` before writing.
8 files are written; all 4 layout anchors were confirmed unique against live on 2026-12-13.

## Known gaps to settle before this goes live
- **The drawer's settings are schema defaults.** `{% section 'sb-cart' %}` is a static
  render, so it does not inherit the per-template settings the square-hero and simple-bogo
  instances carry (upsell product, free-shipping threshold, blocked handles). The bag will
  function; the MATCH YOUR LEGGINGS card may be absent or mis-targeted until those defaults
  are set in `sections/sb-cart.liquid`'s schema.
- **Not yet rendered-tested.** Needs a real cart on each of: a `buy-2-get-1-free` PDP, a
  `(default)` PDP, the V10 bundle, the sports-bra pack, and a B2G1F free pair.
- `assets/sb-cart.js` prices a free pair from the `_sb_free` label rather than Shopify's
  `final_price` (see memory `celeste-sb-cart-free-pair-guard`). Exposing this bag to the
  47 `buy-2-get-1-free` products puts far more traffic through that path.
