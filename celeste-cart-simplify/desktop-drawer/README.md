# Desktop drawer — the bag renders as a right-hand drawer above 768px

**Built 2026-10-22. LIVE on `146022301747` since 2026-10-22, written file-by-file with the
owner's explicit approval. No theme was published.** Rollback is one command — see below.

| | |
|---|---|
| Base (live, MAIN) | `146022301747` — "Sep 29 - wallet button in place of PLACE ORDER" |
| Staged on | `146566709299` — **"COPY FIXES from live Oct 21 (DO NOT PUBLISH)"** |
| Preview | https://celestelamour.com/cart?view=halara&preview_theme_id=146566709299 |
| Files changed | `assets/hl-bag.css`, `assets/hl-quick.css`, `assets/sb-cart.css` (CSS, ≥768px only) + `layout/theme.liquid` (one condition) |

Add something to the bag first or you land on the empty state:
`https://celestelamour.com/cart/44936958115891:2,44369658052659:1` then open the preview URL.

Staged on the Oct-21 sandbox because the shop is at the **20-theme cap**, so there was no slot to
duplicate live into. That sandbox's copies of both files were byte-identical to live before this
push, so the preview is live plus these two changes and nothing else. Say the word and it moves.

## Why one page is every product's cart

`snippets/hl-bag-router.liquid` sets `BAG_URL = /cart?view=halara` and intercepts every cart link
and bag toggle on the site **in the capture phase**, ahead of `gs-cart-drawer` and the theme header
script. Checked on three PDPs at 1440: every one navigates to `/cart?view=halara`, and no overlay
drawer exists in the DOM on any of them. So this page is the cart for all of them — styling it as a
drawer is what makes the drawer the cart everywhere, and there is no second surface to keep in step.

## What was wrong

The desktop block in `hl-bag.css` was a 1400px two-column page — items left, a 414px sticky summary
card right — written before the True Classic rebuild. Measured on live at 1440:

| | live | after |
|---|---|---|
| bag width | **1440px**, full bleed | **440px**, pinned right |
| Complete Your Fit card | **698 × 952px** | **198 × 327px** |
| quick-add sheet | **1440px**, images 720 × 900 | **440px**, images 220 × 275 |
| dead space below the rail | **329px** (footer reserve under a sticky footer) | 0 |
| footer | 414px sticky card, totals laid out twice | the TC bar, 440px, fixed |

Three separate faults, one cause:

1. **The summary-card rules re-ordered and re-styled a footer that is now the TC totals block**, so
   Total / Show Details / PROTECTED CHECKOUT were being laid out twice over.
2. **`.hl-bag .hl-cyf__item` is `flex: 0 0 calc((100% - 8px) / 2)`** — two cards across the rail at
   any width, which is the owner's call from Phase 27. On a 1404px rail that is a 698px card. The
   blown-up photographs were that rule meeting a full-page layout, not a broken image.
3. **The rail rules in the desktop block still named `.hl-rec*`**, which the rebuild renamed to
   `.hl-cyf__*`. Zero elements matched them, so none of them had done anything since.

## Why the fix is 40 lines

The whole TC build in `hl-bag.css` (from ~line 655) carries **no media query** — it *is* the design
at every width — and the only phone-only block is the 989px tightening pass at line 610. So the
drawer needs no reproduction of any of it: pin the shell to the right of the viewport at drawer
width and the bag renders exactly as it does on a phone, with 65px more room. The desktop block now
holds the shell, the two tightening rules restated, and the pre-existing modal/toast sizing.

**Z-index**: the scrim takes 1 and the panel 9, both below every layer the bag already stacks
(`.hl-mask` 10, `.hl-foot` 11, `.hl-hdr` 60, `.hl-sheet` 70, `.hl-confirm` 80, `.hl-toast` 90).
Show Details still dims the items behind its panel exactly as on a phone. **No existing z-index moved.**

**Specificity**: `hl-header.liquid`'s `<style>` and `hl-bag.liquid`'s trailing `<style>` both render
*after* `hl-bag.css`, so a tie goes to them. Every contended rule is qualified with
`body:has(hl-bag)` — the theme's own qualifier for this page — and carries enough weight to win
whatever the source order: `.hl-hdr.is-up` (0,2,0) < `body:has(hl-bag) .hl-hdr.hl-hdr--bag` (0,2,2);
`#MainContent:has(hl-bag)` (1,0,1) < `body:has(hl-bag) #MainContent` (1,0,2).

## The quick-add sheet — pre-existing, fixed in the same pass

The `+` on a Complete Your Fit card is only reachable from the bag, and it was opening at the full
width of the window. `.hl-qk[open] { inset: 0; width: 100% }` is the TC bottom-sheet spec, measured
at 375px and written with **no media query**, so it also overrode the centred `max-width: 560px`
modal already in that file at line 33, at every screen size. On a 1440px window each paired gallery
image came out 720 × 900.

**Verified pre-existing**: live renders it the same way today. The sheet now opens *inside* the
drawer — 440px, under the header bar — which is where True Classic open theirs. Only the sheet's box
moves; every measured number inside it is untouched.

## Verified on the staged theme

`Shopify.theme.id` asserted in the same call as every measurement. All traffic tagged `CelesteQAbot`.

| | 1024 | 1440 | 1920 | 390 (phone) |
|---|---|---|---|---|
| panel | 440 × 754, fixed right | 440 × 854 | 440 × 1034 | **static, 390 — unchanged** |
| header seam | 0px | 0px | 0px | unchanged |
| footer | fixed, 440 | fixed, 440 | fixed, 440 | fixed, 390 — unchanged |
| CYF card | 198 × 327 | 198 × 327 | 198 × 327 | **173 × 296 — unchanged** |
| page scroll | 0 | 0 | 0 | 66 — unchanged |
| JS errors | none | none | none | none |

States checked at 1440: **empty** (renders in the panel, no footer, as designed), **two products /
three lines** (panel scrolls 191px, footer fixed), **Show Details** (footer grows 216 → 272 in
place, no mask — matches the phone), **rail arrows** (one card per press, 0 → 206), **quick-add**
(opens at 440px, does not navigate, path stays `/cart`).

The `.hl-sheet` change-variant modal keeps its existing centred desktop sizing. Nothing in the TC row
renders a trigger for it any more, so it is unreachable either way — left alone rather than deleted.

## Breakpoint: 768px, not 990px

990 was the theme's inherited boundary. Left there it stranded 768–989 — a part-width laptop
window, a tablet in landscape — on the old full-bleed page with 473 × 671px cards: the same fault,
at a narrower window. 440px of drawer still leaves 328px of scrim at 768, so the pattern holds down
to where the phone layout takes over. **All three files share this breakpoint — if one moves, move
the others**, or a sheet opens full-window over a 440px drawer somewhere in between.

`hl-bag.css`'s `@media (max-width: 989px)` phone tightening pass is deliberately *not* narrowed to
match: from 768 to 989 both blocks now apply, which is right — the drawer is phone-width, so it
should carry the phone's spacing.

---

# The Simple BOGO bag — the same treatment, one surface along

## The second cart, and when a shopper gets it

A shopper landing on **`/products/ultrasculpt-high-waisted-tummy-control-leggings-v3-0`** does not
get the Halara bag at all. That product is on `templates/product.square-hero-v3.json`, whose
`clx_bag_drawer` section is of type **`sb-cart`** — the Simple BOGO bag.

`layout/theme.liquid` switches the whole store over to it per cart, not per page:

```liquid
{%- if template.name == 'cart' -%}
  {%- for sb_item in cart.items -%}
    {%- if sb_item.properties._sb_set != blank -%}{%- assign sb_bag_cart = true -%}
```

and then `{%- if sb_bag_cart -%}{%- section 'sb-cart' -%}{%- else -%}{{ content_for_layout }}`.
Line 185 also sets `sb_page = true` from it, which is what skips the header group, the footer
group, `hl-bag-router` and `hl-drawer` on that cart — so the two bags can never render together.

**Traced on live, end to end**: the v3-0 "+ ADD TO BAG" posts two lines carrying
`_sb_pair / _sb_offer / _sb_set / _sb_name / _sb_ship / _sb_eta`, the sb-cart drawer opens on the
PDP, and **both `/cart` and `/cart?view=halara` then render sb-cart with `hl-bag` absent**. So
"their cart is always this cart" already holds for that journey — with one gap, below.

## What was wrong, and what changed

`assets/sb-cart.css` already builds a proper drawer — `.sb-cart__panel` is
`position: absolute; top/right/bottom: 0; max-width: 440px` with a veil and a slide-in — and that
is what the PDP shows. On `/cart` the section adds `.sb-cart--page`, which deliberately undoes it:

> "A drawer that slides over a page makes no sense when it IS the page: it sits in the flow,
> centred, with no veil behind it and no way to dismiss it."

That holds on a phone, where the panel fills the screen either way. It does not hold on a wide
screen: the shopper meets this bag as a 440px panel from the right on the product page, and then
the same bag re-frames itself as a 560px card floating in an empty window the moment they open
`/cart`. Above 768px it now stays the drawer it was.

| /cart, Simple BOGO bag | before | after |
|---|---|---|
| 1440 | 560px card, centred, `position: static` | **440 × 900 panel at x=1000**, veil behind |
| 1024 | 560px card, centred | **440 × 800 at x=584** |
| 768 | 560px card, centred | **440 × 900 at x=328** |
| 767 | 560px card | **unchanged** |
| 390 (phone) | full-screen panel | **unchanged** |

**Safe against the JS.** The veil is shown again, but it is not a way out: `sb-cart.js`'s `shut()`
opens with `if (asPage) return`, so its click handler, the close cross and Escape are all no-ops on
`/cart` by design. `pointer-events: none` states that rather than offering a cursor on a dead
control. "Keep shopping" is still the way back, and page mode never locks the document's scroll.
Verified: no JS errors at any width, 2 lines rendered, totals and the upsell card unchanged.

**The PDP drawer is untouched** — the new block only matches `.sb-cart--page`, which the product
template never carries. Measured on live for comparison: panel 440 × 900 at x=1000, before and
after, identical.

## "Always this cart" — the hole in it, now closed (`layout/theme.liquid`)

The switch keyed on `_sb_set` alone, but that was not the whole of "ours". The sb-cart's **own
upsell** — the "+ ADD" on MATCH YOUR LEGGINGS — posts its line with `{ _sb_addon: '1', _sb_cmp: … }`
and **no `_sb_set`** (`assets/sb-cart.js`, `addUpsell`).

So: add 2 pairs → add the matching tank → **"Remove both pairs"**. `removeSet()` clears every line
carrying that `_sb_set` and the tank is all that is left. The test went false, and a shopper still
mid-journey and one tap from checkout was handed the Halara bag — a different design, a different
item count, and the $4.95 Shipping protection line this page exists to keep out.

```liquid
{%- if sb_item.properties._sb_set != blank or sb_item.properties._sb_addon != blank -%}
```

A line carrying `_sb_addon` was written by this bag just as surely as one carrying `_sb_set`, so it
is read the same way. **Still scoped to carts that are ours**: both properties are written only by
`sections/sb-cart.liquid` and `assets/sb-cart.js`, so no cart assembled anywhere else matches
either, and the loop is still inside `{%- if template.name == 'cart' -%}`.

### Checked first, because the guard could have made it worse

`sb-cart.js` has an `ours` test of its own — `c.items.some(i => prop(i, '_sb_set'))`. Had it gated
painting, this change would have swapped a wrong bag for an **empty** one. It does not: it sits
inside `stripRiders()` and only gates removal of a blocked rider handle, returning the cart
untouched otherwise. `row()` already reads `_sb_addon` and the sort already places upsell lines
last, so an addon-only cart was always renderable — nothing reached it.

### Verified on the staged theme

| Cart | Expected | Rendered |
|---|---|---|
| addon line only — **the fix** | sb-cart | **sb-cart**, 1 line, $19.95 |
| two `_sb_set` lines | sb-cart | sb-cart, 2 lines, $49.95 |
| **no sb properties at all** | hl-bag | **hl-bag** — the rest of the store is untouched |
| `_sb_set` + addon together | sb-cart | sb-cart, 3 lines, $69.90 |

And the journey that produced the bug, walked end to end: 2 pairs ($49.95) → + tank ($69.90) →
Remove both pairs (1 line, $19.95, cart holds only `_sb_addon`) → **reload `/cart`: still sb-cart**.
No JS errors at any step.

The bag stays honest in that state rather than carrying the offer's copy over: it reads
*"Nice! You saved $4.00"* from the tank's own compare-at, and Shipping reverts to
*"Calculated at checkout"* — correct, since $19.95 is under the $75 threshold — instead of
repeating the journey's "shipping is free".

## Staging: the sandbox has its own drift, and it shows on this journey

`146566709299`'s copies of the cart surface are byte-identical to live, so the previews above are
live plus these three files. Its copies of the **square-hero PDP** are not:

| File | live | sandbox |
|---|---|---|
| `sections/clx-square-pdp.liquid` | 334,161 B | 331,050 B |
| `snippets/clx-square-pdp-styles.liquid` | 54,631 B | 49,069 B |
| `templates/product.square-hero{,-v2,-v3}.json` | 61,978 / 61,981 / 62,627 B | −99 B each |

That is the sandbox's own "COPY FIXES" work, and it has a visible effect: **on the sandbox the v3-0
"+ ADD TO BAG" navigates to `/cart`, while on live it stays on the PDP and opens the drawer in
place.** Reproduced twice on each. Nothing here causes it — these changes are CSS — but it means
the *route into* the bag differs in the preview. Judge the PDP drawer on live, the cart page on the
preview. The shop is at the **20-theme cap**, so there was no clean slot to duplicate live into.

## Known limits, deliberately not changed

The scrim is **not clickable to close** on either cart — that would be JS, and this pass is CSS
only. The Halara drawer's X and the Simple BOGO bag's "Keep shopping" work as they always did.

## Publishing to live

**This writes four files into the theme that is already live. It does not publish a theme, and
nothing in this folder ever will** — publishing is the owner's action, by hand, in the admin. The
route matches round 19: write the files into `146022301747` rather than publishing a copy. That
also avoids shipping the staging sandbox's unrelated `clx-square-pdp` drift.

```bash
cd celeste-cart-simplify/desktop-drawer
python publish_to_live.py                                 # 1. pre-flight, reads only
python publish_to_live.py --write --i-have-approval       # 2. the write
python verify_live.py                                     # 3. prove it on live
```

Rollback, at any point: `python publish_to_live.py --restore --i-have-approval`.

### Done — 2026-10-22

All four files written to `146022301747`, drift gate clean, `live-backup/` holds the exact bytes
that were there before. Read-back matched on every file. `verify_live.py` then reported
**ALL CHECKS PASSED — 37 of 37**, against the same script that had found 15 failures on live an
hour earlier, so the pass is a real one and not a rubber stamp.

Checked separately on live after the write: the v3-0 PDP's "+ ADD TO BAG" **stays on the product
page** and opens sb-cart in place at 440 × 900, with no `--page` class and no JS errors — the
navigation seen on the sandbox was that sandbox's own `clx-square-pdp` drift and did not come
across, which is exactly why the files were written to live rather than the sandbox published.

`publish_to_live.py` is a separate script from `push_desktop_drawer.py` on purpose, so a live write
is never one flag away from a sandbox push. Before writing a byte it:

1. confirms live is still `146022301747` — the theme these baselines came from;
2. **drift gate** — every live file must still be byte-identical to `baseline/`, the pristine copy
   this build was patched from, so a change made on live since is named rather than buried;
3. **backs up** live's current copy of all four files to `live-backup/`. The shop is at the
   20-theme cap, so a full duplicate as rollback is not available; these four files are the whole
   change, so they are the whole rollback;
4. writes the three stylesheets first and `layout/theme.liquid` **last**, so a page rendered
   mid-write cannot reference a stylesheet the CDN has not caught up with;
5. reads every file back, polling — asset reads are eventually consistent, and an immediate read
   hands back the old body, which looks exactly like a failed write.

`--write` and `--restore` both refuse unless `--i-have-approval` is on the same command line.

### The verifier is known to catch this change

`verify_live.py` asserts `Shopify.theme.role === 'main'` inside every measurement, so a stray
`?preview_theme_id=` cookie cannot hand back a pass for the wrong theme (round 16 lost two
measurements that way). All its traffic is tagged `CelesteQAbot`, so it stays out of the store's
session and conversion numbers.

Run against **unmodified live** on 2026-10-22 it reported **15 failures** — the 440px panel, the
header seam, the 198px card and the page-scroll check at each of 1440/1024/768, both sb-cart
widths, and `addon line only -> sb` — and passed everything that was already true: the phone
layouts, every JS-error check, all seven page types, and the three cart-condition cases that
already worked. So a clean run after the write means something.

## Rollback

```bash
python push_desktop_drawer.py 146566709299 --restore   # writes live's copy of all four files back
```

Files go up in `ORDER` — the three stylesheets, then `layout/theme.liquid` last, so a page rendered
mid-push cannot reference a stylesheet the CDN has not caught up with.

`push_desktop_drawer.py` refuses any theme whose role is not `unpublished`, and refuses a target
whose copy of any file is not live's, not this build's, and carries no desktop-drawer marker —
so it cannot quietly bury someone else's edit. Publishing is the owner's action, by hand, in the
Shopify admin.

---

# One cart — Phase 1 and 2a (2026-10-22). STAGED, NOT LIVE.

Owner's instruction: *"for all products please use the cart that I have assigned to [the v3-0
landing page] — there should be no other cart that is being used at all throughout the entire
site."* Agreed sequencing: fix sb-cart first, then switch.

Preview: https://celestelamour.com/cart?preview_theme_id=146566709299 — **live is untouched by this
phase**; live still runs the drawer work published earlier today.

## Why it could not just be switched on

Forced onto ordinary carts, sb-cart rendered every product and its money was right to the cent —
but it was built for a journey where every line is one unit, and it showed:

| | before | now |
|---|---|---|
| quantity control | **none anywhere** | 1–20 select per ordinary line |
| 3 units of a $44.95 legging | `$44.95` struck, `$107.88` bold | **`$134.85` struck, `$107.88`** |
| upsell | one hardcoded tank, every cart in the store | first product in a collection not already held |

`change(key, qty)` already existed and already posted a quantity — nothing rendered a control that
called it. The struck figure was `r.compare / r.qty`, the price of ONE beside the cost of ALL:
invisible at quantity 1, and above it a price that appeared to go *up*.

## What each line gets, and why not all of them

The free line and pair 1 of a BOGO set still carry **no** quantity control, for the reason the
Remove buttons already differ: the free line is a bonus attached to a paid pair, not a purchase,
and pair 1 is half of a two-line offer that nothing downstream re-pairs. "Remove both pairs" owns
that line as it always has. **Verified: the BOGO journey renders exactly as before.**

## The dynamic upsell

A collection setting (`bestsellers` by default) publishes up to 6 products with their in-stock
variants; the picker offers the first the shopper does not already hold, then matches colour and
size within it. The single-product setting stays as the fallback, so an unset collection behaves
exactly as before.

Two traps the original file had already hit, and this had to as well: a collection picker **has no
default**, and on `/cart` this section renders with defaults only — so without a handle fallback
the pool would be empty on the one page this exists for. And only `available` variants are
published, both to keep the inlined JSON down and so a sold-out colour never beats a stocked one
from the next product.

Verified: a cart holding the Everyday legging is offered the Scrunch; a cart holding the Scrunch is
offered the Everyday. Neither is offered what it already holds.

## Phase 2a — every cart page is this bag

`layout/theme.liquid`'s property test is gone; `sb_bag_cart` is true for every cart page. The
`_sb_set` / `_sb_addon` properties still draw the BOGO pair inside the bag, they just no longer
decide *which* bag renders. Verified on `/cart`, `/cart?view=halara` and `/cart?view=review`: all
three render sb-cart with a working quantity control and **`hl-bag` absent**.

## NOT DONE — Phase 2b, the drawer that opens on add

This is the rest of "no other cart anywhere", and it is not in this build. Every cart **page** is
now sb-cart, but on product and collection pages `hl-drawer` and `gs-cart-drawer` are still in the
DOM, and `hl-drawer` is what opens the Halara bag on an add for the `bsc-on` journey. Making
sb-cart the drawer site-wide means rendering it from the layout on every page and pointing adds at
`window.SBCart.open()`, then taking the others out. That touches every page on the store, so it is
a decision and a build of its own.

Still to retire once that lands: `sections/hl-bag.liquid`, `sections/hl-drawer.liquid`,
`sections/gs-cart-drawer.liquid`, `sections/cart-drawer.liquid`, `sections/tc-cart-drawer.liquid`,
`sections/main-cart.liquid`, `snippets/pp-cart-drawer-v1-0-0.liquid`, and the spare cart templates
(`cart.halara`, `cart.hl-checkout`, `cart.address`, `cart.purple-legacy`, `cart.review`).
