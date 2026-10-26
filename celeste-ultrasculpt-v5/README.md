# celeste-ultrasculpt-v5 — UltraSculpt V5.0, Buy 2 Get 2 Free

V5.0 is V3.0 with four colour picks instead of two, and with the picks constrained to
colour combinations the Amazon supplier actually ships as one box.

**Nothing here is live.** The product is UNLISTED (reachable by URL, not in collections,
search or navigation) and the theme files sit on an unpublished theme. See *Not done* at
the bottom for what has to happen before it could go live.

## What exists

| Thing | Where |
|---|---|
| Product | `ultrasculpt-high-waisted-tummy-control-leggings-v5-0` — id `8034505982003`, UNLISTED, 96 variants |
| Template | `templates/product.square-hero-v5.json` (product's `templateSuffix` is `square-hero-v5`) |
| Section | `sections/clx-square-pdp-v5.liquid` |
| Picker | `snippets/clx-pdp-quad-script.liquid` |
| Staged on | theme **146566709299** "COPY FIXES from live Oct 21 (DO NOT PUBLISH)" |
| Preview | `https://celestelamour.com/products/ultrasculpt-high-waisted-tummy-control-leggings-v5-0?preview_theme_id=146566709299` |

Read [`docs/SUPPLIER-COLOUR-MAP.md`](docs/SUPPLIER-COLOUR-MAP.md) first — it is the
reasoning behind the six colours and the five allowed combinations, and it lists the
mismatches that still need a decision.
[`docs/GPT-IMAGE-PROMPT.md`](docs/GPT-IMAGE-PROMPT.md) is the prompt for the two colourways
whose photographs are still the wrong colour.

## How it is built

The V3 page is one 256KB section with the two rails — one paid pair, one free pair — hard
coded. Forking that by hand would have left two copies to maintain and they would drift.
Instead `build.py` rewrites the one block that assumes two rails into a loop over however
many picks the template asks for, and carries everything else across untouched:

```bash
python build.py                       # src/live + src/  ->  dist/
python test_gate.js                   # (node) the combination gate
python push.py 146566709299           # dry run
python push.py 146566709299 --write
```

`build.py` fails loudly if the live section has moved under it — it asserts on the markers
it cuts between and on the shape of what it produced, rather than producing something
subtly wrong. `src/live/` holds verbatim copies of the MAIN theme files it builds from;
re-pull them before rebuilding if the live page has changed.

`push.py` refuses the published theme on the role the API reports, writes only filenames
that do not exist on the host theme, and will not overwrite a file whose content differs
without `--force`.

### Why the picker never paints itself into a corner

Four rails over six colours is 126 combinations; the supplier sells five that we can use.
An exact-match rule alone would deadlock — from all-black, changing one rail gives a mix no
pack contains, so every swatch would grey out.

So a pick on rail *n* keeps rails 1…*n−1* and **refills** rails *n+1*…4 from whichever pack
still fits. Colours that cannot start a pack from the current state are greyed out and
unclickable. Every state the page can reach is therefore a box the supplier sells.
`test_gate.js` lifts the real `remainderFor` out of the built snippet and walks every rail ×
every colour three picks deep, asserting both that no reachable state is unshippable and
that no rail is ever left with nothing to pick.

The allowed sets live on the product at `custom.pdp_allowed_colour_sets`, not in the theme,
so a supplier change is a data edit. `data/allowed-colour-sets.json` mirrors what was
written. With that metafield absent the rails are unconstrained, which is what the
two-pick page wants — the same section serves both.

### The bag

Four lines of quantity 1, not one line of quantity 4: Shopify merges identical variants
into one line unless their properties differ, and the bag has to be able to name the free
pairs. Each line carries `_sb_pair` 1–4, `_sb_free` on the last two, `_sb_offer: b2g2f`,
and **`_sb_pack`** — the supplier pack that fills the order, so whoever buys the stock does
not have to work it out from four colour names.

## Not done — needed before this could go live

1. **There is no Buy-2-Get-2-Free discount on the store.** I paginated the whole discount
   list; it does not exist. `_sb_free` is a label, not a price, so without it the shopper
   is charged 4 × $49.95 = $199.80 instead of $99.90. Creating it changes live pricing, so
   it is left for the owner. It must also combine with nothing that would outbid it.
2. **Hot Fudge is not fulfillable** and so is permanently greyed out — drop it, or accept
   two packs per order. See the colour map.
3. **Sizes do not line up with the supplier**: no XS and no 4XL in the pocket line, 3XL in
   all-black only. V5 currently sells all eight.
4. **Two colourways show the wrong colour** until the recolour pass runs.
5. **No compare-at price**, so the promo pill stays hidden (it gates on compare-at *and*
   offer collection), and `offer_collection` still points at the Buy-2-Get-1-Free
   collection.
6. **The rendered page is unconfirmed, and not because of anything here.** Shopify is
   currently returning `429 local_rate_limited` (`retry-after: 60`, via Cloudflare) for the
   **CelesteQAbot** UA on *every* Celeste product page — the live V3 page included — with
   or without `preview_theme_id`, on both domains, and it does not clear after five
   minutes. `GET /robots.txt` with the same UA returns 200, so the storefront limiter is
   doing it per path, not blocking the address. Any test script that labels itself per the
   standing UA rule therefore cannot read a PDP at all at the moment; dropping the tag to
   get a 200 would feed the run into Shopify's sessions and add-to-carts, so it was not
   done. What *is* verified: `build.py`'s structural assertions, `test_gate.js` (14 checks),
   and Shopify's own acceptance of the five files at `themeFilesUpsert`, which validates
   Liquid and section schema on upload. Open the preview URL in a normal browser to
   confirm the render.
