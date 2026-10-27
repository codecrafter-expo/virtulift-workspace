# celeste-ultrasculpt-v5 — UltraSculpt V5.0, two offers

V5.0 is V3.0 with the colour picks constrained to combinations the Amazon supplier actually
ships as one box. It is built twice, off one section and one picker:

- **Buy 1 Get 1 Free** — 2 picks, from the Leafigure 2-pack
- **Buy 2 Get 2 Free** — 4 picks, from the CAMPSNAIL 4-pack

**Nothing here is live.** Both products are UNLISTED (reachable by URL, not in collections,
search or navigation) and the theme files sit on an unpublished theme. See *Not done* for
what has to happen before either could go live.

## What exists

| | Buy 1 Get 1 Free | Buy 2 Get 2 Free |
|---|---|---|
| Product | `…-v5-0-bogo` · id `8034695249971` | `…-v5-0` · id `8034505982003` |
| Template | `product.square-hero-v5-b1g1f.json` | `product.square-hero-v5.json` |
| Offer code | `b1g1f` | `b2g2f` |
| Packs | 15 (11 Full Length, 4 on 7/8) | 5 |
| Colours shown | 6 — incl. Hot Fudge, **Teal** | 5 — incl. **Evening Red** |

The two products carry **different six-colour lists**: four are shared, and each offer has
what only its own supplier sells. Teal is on the 2-pack page because Leafigure sells a
solid Teal pack; Evening Red is on the 4-pack page because it is in 2 of the 5 CAMPSNAIL
packs and Leafigure has no solid Red. Showing only selectable swatches is what makes each
page simply look like a six-colour range.

Shared: section `clx-square-pdp-v5.liquid`, picker `clx-pdp-quad-script.liquid`, staged on
theme **146566709299** "COPY FIXES from live Oct 21 (DO NOT PUBLISH)". Both products carry
96 variants and 62 media.

```
Buy 1 Get 1  https://celestelamour.com/products/ultrasculpt-high-waisted-tummy-control-leggings-v5-0-bogo?preview_theme_id=146566709299
Buy 2 Get 2  https://celestelamour.com/products/ultrasculpt-high-waisted-tummy-control-leggings-v5-0?preview_theme_id=146566709299
```

Read [`docs/SUPPLIER-COLOUR-MAP.md`](docs/SUPPLIER-COLOUR-MAP.md) first — where the six
colours come from, every allowed pack for both offers, and the gaps that need a decision.
[`docs/GPT-IMAGE-PROMPT.md`](docs/GPT-IMAGE-PROMPT.md) is the prompt for the two colourways
whose photographs are still the wrong colour.

## How it is built

The V3 page is one 256KB section with two rails — one paid pair, one free — hard coded.
Forking it per offer would have left three copies to maintain and they would drift.
Instead `build.py` rewrites the one block that assumes two rails into a loop over however
many picks the template asks for, and carries everything else across untouched:

```bash
python build.py                              # src/live + src/  ->  dist/
node test_gate.js                            # the gate, all three configurations
python sync_metafields.py                    # dry run; --write to push data/ to Shopify
python push.py 146566709299                  # dry run; --write to push dist/ to the theme
python prep_discounts.py                     # the two discounts; --write CREATES them
python swap_colour.py <product> <old> <new>  # rename a colourway, media alts included
```

Everything above is dry-run by default. `prep_discounts.py --write` is the only one that
changes anything a shopper sees — read [`docs/DISCOUNTS.md`](docs/DISCOUNTS.md) first.

`build.py` fails loudly if the live section has moved under it — it asserts on the markers
it cuts between, on the shape of what it produced, and on the gate data agreeing with each
template's pick count. `src/live/` holds verbatim copies of the MAIN theme files it builds
from; re-pull them before rebuilding if the live page has changed.

`push.py` refuses the published theme on the role the API reports, and will not overwrite a
file whose content differs without `--force`.

### One source of truth

`data/allowed-colour-sets.json` holds the palette, the swatch hexes and both offers' packs
with their ASINs. `sync_metafields.py` pushes it to both products
(`custom.pdp_allowed_colour_sets`, `pdp_swatch_hex_map`, `pdp_available_colors`) and
`test_gate.js` reads it, so the page, Shopify and the tests cannot disagree about what is
sellable. A change of supplier is an edit to that file plus a re-run — not a theme deploy.

With the metafield absent the rails are unconstrained, which is what an ungated page wants:
the same section serves both.

### Only what can be selected is shown

The owner's rule (2026-10-26): a colour that cannot be ordered is not greyed out, it is not
there. Two halves:

- **Render time** — the section skips any colour that appears in none of this offer's
  packs, so Hot Fudge never reaches the DOM on the Buy 2 Get 2 page.
- **In the picker** — as earlier picks narrow what is still possible, the remaining
  colours are hidden, on the rails, on the browse row and in the theme's own swatch grid.

### Why the picker never paints itself into a corner

An exact-match rule alone would deadlock: from all-black, changing one rail gives a mix no
pack contains, so every swatch would vanish. So a pick on rail *n* keeps rails 1…*n−1* and
**refills** rails *n+1*…N from whichever pack still fits. Every state the page can reach is
a box the supplier sells.

Length matters on Buy 1 Get 1: Leafigure sells its Capri cut as different items with fewer
colourways, so the picker re-derives the live packs when Length changes, and reseeds.

`test_gate.js` lifts the shipped `remainderFor` out of the built snippet and walks every
rail × colour three picks deep for b1g1f Full, b1g1f 7/8 and b2g2f, asserting no reachable
state is unshippable, no rail is ever left with nothing shown, and every listed pack is
reachable. 46 checks.

### The bag

One line of quantity 1 per pick, never one line of quantity N: Shopify merges identical
variants into one line unless their properties differ, and the bag has to name the free
pairs. Each line carries `_sb_pair`, `_sb_free` on the free ones, `_sb_offer`, and for
fulfilment **`_sb_pack`** (the supplier pack), **`_sb_pack_asin`** (the exact ASIN for the
chosen size) and `_sb_pack_size`.

## Not done — needed before either could go live

1. **Neither V5 offer is priced.** Both discounts are written out, checked and ready in
   [`docs/DISCOUNTS.md`](docs/DISCOUNTS.md) / `prep_discounts.py`, and deliberately not
   created: an automatic discount changes what every shopper is charged the moment it
   exists. `_sb_free` is a label, not a price, so today Buy 1 Get 1 would charge $99.90
   instead of $49.95 and Buy 2 Get 2 $199.80 instead of $99.90.

   Correcting an earlier note in this file: the store *does* have a live Buy-1-Get-1 BXGY
   (`1470042931251`). It names its five products one by one, V3.0 among them, and neither
   V5 product is in it — so the V5 pages are unpriced while the store's BOGO works fine.
2. **XS and 4XL cannot be bought from either supplier**, and 3XL only in all-black on the
   4-pack. Both pages still offer all eight sizes; lines that cannot be filled are tagged
   `_sb_pack_size: UNSUPPLIED` rather than blocked. The right fix is making those variants
   unavailable in Shopify, so every surface agrees.
3. **Midnight Navy, Army Olive and Teal show the old colour** until the recolour pass runs.
   Teal is the one nothing on the site has yet; its measured target is `#0B5664`, a deep
   petrol rather than a bright teal.
4. **No compare-at price**, so the promo pill stays hidden — it gates on compare-at *and*
   an offer collection, and the stale `offer_collection` / `pdp_promo_collection`
   metafields that pointed at Buy-2-Get-1-Free have been deleted from both products. Both
   products are still *members* of that collection, which is harmless while its discount
   is expired; see DISCOUNTS.md for why that was left alone.
5. "7/8 Length" is mapped to Leafigure's **Capri** cut, which is normally shorter than 7/8.
   Closest available, not exact — worth checking before launch.
6. **The rendered pages are unconfirmed, and not because of anything here.** Shopify
   returns `429 local_rate_limited` (`retry-after: 60`, via Cloudflare) for the
   **CelesteQAbot** UA on *every* Celeste product page — the live V3 page included, with or
   without `preview_theme_id`, on both domains, and it does not clear after five minutes.
   `GET /robots.txt` with the same UA returns 200, so the storefront limiter is doing it
   per path, not blocking the address. Any test script that labels itself per the standing
   UA rule therefore cannot read a PDP at the moment; dropping the tag to get a 200 would
   feed the run into Shopify's sessions and add-to-carts, so it was not done. What *is*
   verified: `build.py`'s assertions, `test_gate.js`, and Shopify's own acceptance of the
   files at `themeFilesUpsert`, which validates Liquid and section schema on upload. Open
   the preview URLs in a normal browser to confirm the render.
