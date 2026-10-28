# celeste-ultrasculpt-v5 — UltraSculpt V5.0, two offers

V5.0 is V3.0 with the colour picks constrained to combinations the Amazon supplier actually
ships as one box. It is built twice, off one section and one picker:

- **Buy 1 Get 1 Free** — 2 picks, from the Leafigure 2-pack
- **Buy 2 Get 2 Free** — 4 picks, from the CAMPSNAIL 4-pack

**No page here is live.** Both products are UNLISTED (reachable by URL, not in
collections, search or navigation) and the theme files sit on an unpublished theme.

**Two things are live**, and they are the exception worth knowing about: the two
automatic discounts created on 2026-10-27 are real store objects, active now. They can
only reach these two UNLISTED products, so no shopper on the live store meets them — but
they are not staged, and deleting a V5 product without deleting its discount would leave
an orphan. See *Not done* for the rest.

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
python verify_cart.py                        # price a real cart; --only <offer> for one
python restore_alts.py                       # shared photo alt text -> original names
python fix_variant_images.py                 # variant -> a photo of its own colour
```

The last two repair the **shared** media library, not V5 — see
[`docs/SHARED-MEDIA-AND-CART-IMAGES.md`](docs/SHARED-MEDIA-AND-CART-IMAGES.md). Every
product in this family is attached to the same 62 MediaImage records, so alt text is
global and renaming a colourway here changes it everywhere.

Everything above is dry-run by default. `prep_discounts.py --write` is the only one that
changes anything a shopper sees — read [`docs/DISCOUNTS.md`](docs/DISCOUNTS.md) first.
`verify_cart.py` builds a real cart on the live storefront and clears it again; it tags
its UA as CelesteQAbot, because an untagged run is counted as a shopper.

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

1. ~~Neither V5 offer is priced.~~ **Done 2026-10-27.** Both discounts exist and are
   ACTIVE (`1472142082099` and `1472142114867`), and both were verified on a real cart:
   Buy 1 Get 1 charges $49.95 for two pairs, Buy 2 Get 2 charges $99.90 for four, the
   pairs Shopify zeroes are the ones the page marked, and no other discount reaches
   either product. `python verify_cart.py` re-runs that check.
   See [`docs/DISCOUNTS.md`](docs/DISCOUNTS.md) for the settings, the bag's labelling
   rule and what is still worth a human look.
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
6. **The rendered pages are still unconfirmed by me**, though the cause is narrower than
   this file previously claimed. `celestelamour.com` sits behind Cloudflare, which throws
   a managed challenge at the **CelesteQAbot** UA after a few requests and escalates to a
   block that six minutes of backoff did not clear. Dropping the tag to get a 200 would
   feed the run into Shopify's sessions and add-to-carts, so it was not done.

   **Correcting the earlier note: it is not both domains.** `5k20rb-1r.myshopify.com` is
   not behind that edge and served a tagged cart run first time, which is how Buy 2 Get 2
   got verified. So a tagged QA script is not locked out of the store — use the myshopify
   origin. Nobody has yet loaded a V5 *page* and looked at it.

   What *is* verified: `build.py`'s assertions, `test_gate.js`, Shopify's acceptance of
   the files at `themeFilesUpsert` (which validates Liquid and section schema on upload),
   and both offers' pricing on a real cart. Open the preview URLs in a normal browser to
   confirm the render.
