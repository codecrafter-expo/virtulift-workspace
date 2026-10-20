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
