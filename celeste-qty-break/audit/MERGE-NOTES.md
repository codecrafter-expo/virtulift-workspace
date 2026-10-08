# v3 merge notes: what was applied from the six audits, and what was not

Snippet: `theme/snippets/clx-pack.liquid` (working copy `clx-pack.next.liquid`, backup of v2 `clx-pack.v2-before-audit.liquid.bak`).
Applied by `audit/patch_v3.py` (tiers / popup / tiles / buy CSS + markup), `patch_v3_js.py` (JS + config),
`patch_v3_type.py`, `patch_v3_behaviour.py`, `patch_v3_fix1.py` — each edit asserts it matches exactly once.
Deployed ONLY to the unpublished dev theme 146164154419 (`tools/push_pack.py`, read-back verified). MAIN untouched.

## Applied

| area | finding | change |
|---|---|---|
| tiers | T-01 | selected tier sub-line inherits Bold |
| tiers | T-02 | 20px above "Quantity:" (TC `--pdp-ui-gap`) |
| tiers | T-10 | `translate="no"` on Singles |
| tiers / tiles / popup | T-09, T-12, F16 | TC `anim-slide-up` on tiers (500ms desktop delay), colours, bundle, price row; JS-added class, off under reduced motion |
| popup | F01/F02 | CTA capitalize ("Select A Size", "Add To Bundle") and 56px (line-height 24px) |
| popup | F03 | "Size: Choose a size." placeholder (live value once picked - TC never updates it) |
| popup | F04/F05/F06 | 16px label→buttons; Size Guide line-height 1, top 1px, nowrap; label tracking .03em |
| popup | F08/F12 | gallery = TC's swiper: 2.25 slides per view, 4:5, 4px/8px gaps, shimmer skeleton |
| popup | F09 | progress bar over the photos' bottom 4px, (index+1)/N, hidden ≥500px |
| popup | F10 | desktop prev/next arrows (20×60, looped) |
| popup | F11 | desktop hover zoom ×3 following the pointer (photos fetched at 900w on desktop) |
| popup | F14/F15/F19 | close X stroke, CTA arrow glyph, solid pencil on slot hover |
| popup | F17/F18 | slot text padding, slot image centred |
| popup | F20 | desktop: 6-Pack slots one row of six, 3-Pack 5 columns (TC's desktop look) |
| popup / tiles | F22 / T-14 | per-tier line-ups: 3-Pack 6 packs, 6-Pack 5 packs (6-Pack Top Seller = six different colours) |
| tiles | T-01 | colours line counts repeats ("3x Black", "6x Black", expanded "2x Black, …") |
| tiles | T-02 | hook for one pack photo per tile (`image` per preset in `custom.pack_config`), Custom Pack photo hook (`custom_image` / `custom_image6`) |
| tiles | T-03 | single-colour packs show three garments |
| tiles | T-04 | Customize icon = U+270E text glyph at 14px (bar 25/27px) |
| tiles | T-05 | "+N More" no margin, underline offset auto |
| tiles | T-06 | Top Seller pill: no space after the flame; 15px keyed on the column |
| tiles | T-07/T-08 | Custom Pack ground #e1e1e0→#d7d7d7, label bold ink scaling with the tile |
| tiles | T-10 | tier change collapses "+", "+N More", swatch "More"; each tier opens on its own Top Seller |
| tiles | T-11/T-13 | tap highlight off; no native swatch tooltip |
| buy | B-02 | Singles price row stays per item (TC ignores the quantity select) |
| buy | B-03/B-10 | sticky bar restyled to TC's (white bar, full-width black "Add To Cart", no wrong single price), hidden ≥768px |
| buy | B-04/B-13 | "Ships Free" only at/above $75 (TC hides below); filled tick; basis = what the cart charges (BXGY-aware, after the code) |
| buy | B-05/B-07 | total regular (400) with a code row; Singles price on the left |
| buy | B-08 | FALLSALE row on one line at 390 (offer nowrap; wraps below a 350px column, as TC does at 375) |
| buy | B-09 | 88px blank band under the button closed (two theme `!important` rules out-ranked) |
| buy | B-11/B-12 | delivery row 26px, line-height 21px, "Arrives" margin, square truck icon with speed lines (own artwork) |
| buy | B-14 | Singles: no struck compare-at (TC's singles show the price alone; avoids two "was" bases) |
| buy | B-15/16/17 | Apply Code: `aria-busy`, copies FALLSALE to the clipboard, applied button disabled |
| type | TY-06 | **Figtree (OFL) with Sk-Modernist's vertical metrics** replaces DM Sans: TC's x-height, TC's baseline in 18/18 line boxes; +tracking on figures (§3.4); token on `:root` for the sticky bar |
| type | TY-01..15, 17 | capitalize, weights, line-heights (chips, ship rows), underline offset, custom label, `text-rendering: optimizeSpeed` |
| behaviour | BH-01/02/15 | "Select A Size" soft-disabled at .5; a click (or a click on a disabled button) shakes the size picker for 500ms, never submits |
| behaviour | BH-03 | "Mixed Sizes" in the main picker when filled slots differ or any is unsized; one shared size is pushed in |
| behaviour | BH-04/10 | Customize / Custom Pack scroll the bundle to centre; re-customizing keeps each slot's size |
| behaviour | BH-07 | "N Items Are Out of Stock" label in bundle mode |
| behaviour | BH-08 | packs unavailable at the chosen size: struck tile, Customize inert; a selected sold-out pack switches to the editor |
| behaviour | BH-11/12/13 | tier swap resets; "Hide" kept across tile changes |
| behaviour | BH-16/17 | arrow keys move + select in tiles / swatches / chips; one tab stop per group; radiogroup roles; `aria-expanded` on "More" |
| behaviour | BH-20 | tier in the URL (`?pack=3` / `?pack=6`, replaceState), read at load - ad links can open a pack directly |

## Not applied (and why)

| finding | reason |
|---|---|
| CTA bounce "once" (popup note) | **reverted** - TC's own TCustomPack source re-adds the bounce every time the header scrolls back in; Celeste already matched |
| popup F13 (no colour preselected on first add) | Celeste preselects the page colour (one tap fewer); the behaviour audit rated it better, and TC shows none only after a re-render |
| popup F21 | moot after F20 |
| behaviour F11 (focus wrap) | TC has none either |
| behaviour BH-21 (sticky tap on an unfinished pack) | Celeste's (scroll to the pack + shake) is better than TC's (scroll to the title) |
| tiers T-03 / tiles I-2 (cards 4px narrower) | theme page gutter (16px vs TC's 10px), outside the widget |
| tiers M-1 (tier loading spinner) | Celeste's switch is instant; a spinner would only add latency |

## Owner decisions (nothing built)

1. **Sk-Modernist web licence** ($25 ≤10k / $37.50 ≤25k / $50 ≤100k monthly visitors, seankanedesign.gumroad.com/l/sk-modernist) → the exact font; swap `--clx-pk-font` and drop the tracking block.
2. **Pack hero photos** (the kit) → add `"image"` to each preset (and `custom_image` / `custom_image6`) in `custom.pack_config`, or in the snippet's per-product defaults.
3. **Insiders Club** (paid membership upsell), **"Style It With"** cross-sell, **trust row** (TC's "Exchanges" copy is not true for Celeste), **notify-me**.
4. **Main gallery follows the bundle** (TC shows one photo per bundle colour).
5. **Scrunch "Top Seller"**: its sales data is thin (3 units since 2025-10-01).
6. **Outside the widget:** a second `POST /cart/add.js` adds a $0 "Black" line (variant 44925205282867) after pack adds; the bag router navigates to `/cart?view=halara` (TC opens a drawer).

## Round 2 (2026-10-06) - re-checks, fixes and pack photos

Re-check reports: `audit/r2/buy/REPORT.md` (138/138 prices), `audit/r2/behaviour/REPORT.md` (4 real carts), `audit/r2/visual/REPORT.md`
(every applied visual item PASS). Fixes merged by `patch_v3_r2buy.py`, `patch_v3_r2beh.py`, `patch_v3_r2vis.py`, `patch_v3_r2fix2.py`:
- code row: grid column `minmax(0,1fr)` + button 140→92px floor (Apply Code was cut off at 390 - regression from B-08)
- desktop slot labels back to 12px, size lines aligned when names wrap; arrow chevron 7×13; space before the CTA arrow
- theme margin under the widget removed; sticky bar lifted to TC's trigger point (offset measured without transforms) + .5s fade
- "Mixed Sizes" out-ranks the theme's ID-scoped active style; sold-out switch scrolls the editor in (not at boot)
- entrance animation set at parse time (no show-then-hide on desktop) and extended to the delivery + buy rows
- sticky guard registered at parse time, ahead of the theme's size gate (no toast; shakes the picker like the main button)
- Top Seller pill centred (no overhang onto the Custom Pack tile at 375)
Pack photos: `patch_v3_images.py` (BUILD agent) + `patch_v3_imghold.py` (5 held back on colour, per `audit/heroqc/qc.json`).
Deployed as v3.1 to dev theme 146164154419 (previous dev build kept as `theme/snippets/clx-pack.v3.0-deployed.liquid.bak`).

## Go-live (2026-10-06)

- 5 regenerated photos passed QC (`audit/heroqc/qc_retry.json`); all 22 pack photos + 2 Custom Pack photos wired (`patch_v3_imgunhold.py all`).
- Pre-flight: PDP section, hl-pdp-parity.css/.liquid, hl-bag-router, layout identical live vs dev; only the block's render call differed.
- 24 tile assets uploaded to MAIN (`tools/upload_pack_assets.py`, read-back size + MD5 24/24); `tools/push_pack.py 146022301747 --write
  --i-know-this-is-live` (backup `backup/146022301747__product.buy-2-get-1-free.BEFORE-PACK.json`, read-back OK).
- Live verification (`audit/golive/verify_live.py`, CelesteQAbot UA): widget on both PDPs, 0 page errors, all photos load, real widget
  adds: US 3-Pack $99.80, 6-Pack $159.99; Scrunch $79.90 / $159.80 (+ the bag's own $4.90 Shipping protection), right colours/sizes, no gift.
- The other session's `clx-qty-break` (live, updated 2026-10-06 05:39Z) is no longer rendered on these two PDPs; its snippet stays in the theme.

## Split (2026-10-06 evening) - the widget moves to its own page

- Owner: the two original PDPs must NOT use the TC widget; a renamed copy with its own URL is the only page that does.
- Live template reverted (`push_pack.py 146022301747 --write --revert --i-know-this-is-live`); byte-identical to the pre-push backup.
- Copy: `productDuplicate` of 7990595289139 -> 7999863226419 "UltraSculpt™ High-Rise Pocket Legging Packs",
  /products/ultrasculpt-high-rise-pocket-legging-packs, UNLISTED (noindex), Online Store, buy-2-get-1-free only,
  `templateSuffix: tc-pack`, `custom.pdp_variant_matrix` rebuilt (270/270 overlap) with `tools/fix_variant_matrix.py`.
- `templates/product.tc-pack.json` + snippet via `tools/push_tc_pack.py` (dev + MAIN); never writes product.buy-2-get-1-free.json.
- `6-Pack Bundle` rescoped from the original UltraSculpt to the copy; `set_pack_price.py` TARGETS now the copy.
- Delivery: "Arrives" uses the checkout's rule (ships today before 12:00 PM store time on weekdays, else next weekday; +3-5
  business days), recomputed in the browser against America/New_York every minute (`patch_v4_copy.py`).
- Per six leggings: NOT possible with native discounts alongside the Buy 2 Get 1 function (a legging can hold one native
  product discount, and the function already discounts 2 of every 6) - tiered automatics and a buy-5-get-1 BXGY were both
  tried on live, verified failing, and rolled back within minutes. Needs the function itself (celeste-checkout-functions).
- `tools/price_guard.py` now 16 cases (pack page + originals), scheduled daily (`celeste-daily-price-guard`, 9:07 AM).

## v5 (2026-10-06 night) - the gallery follows the pack (dev only)

- `snippets/clx-pack-gallery.liquid` (new), rendered by clx-pack only when the render call carries `pk_features` with
  `gallery` (templates/product.tc-pack.json: `'gallery,packpage'`). The widget emits `clx-pack:change` at the end of
  every render (`audit/patch_v5_gallery.py`, `patch_v5b_fix.py`).
- True Classic's slot template by colour count (tc_media.json -> template); roles per colour in
  `audit/gallery/role_map.json` (front / front2 / full / back / profile / crop media ids of product 7999863226419).
- Pack photos are THEME FILES (`assets/clx-pack-us-hero-*.jpg`, 1024x1188, `tools/make_heroes.py`,
  `tools/upload_pack_assets.py --gallery`), added as extra gallery nodes only while a pack shows - no product media,
  no 250 cap, no colour-alt collisions, the product's own photos untouched.
- The theme re-filters on every option click: a MutationObserver re-applies the pack set (microtask, before paint).
- Gotcha: that re-filter hides the slide the phone strip is snapped to, so scroll-snap jumps a slide. Until the shopper
  moves the strip (touch/pointer/wheel/key/focus/thumb), it is held at the first photo.
- `?pack=3|6`: `sections/clx-pack-boot.liquid` (first in the tc-pack template) hides the gallery from first paint; the
  gallery module paints the tier's first pack WHILE PARSING (the widget boots at DOMContentLoaded, 4-14 s in headless),
  so no single-colour frame ever shows. 4 s safety timer.
- Also: popup strip skips the 80x80 chips; Length "Capri" link tile hidden on the pack page (out-ranks hl-pdp-parity's
  ID-scoped rule); zoom of a pack photo has no model note.
- Dev synced to live for the original PDPs first (`tools/sync_dev_from_live.py`: buy-2-get-1-free.json + clx-qty-break).
- QA `audit/gallery/qa_gallery.py`: 54/54 (baseline `audit/data/gallery/baseline_singles.json`).
- Live: not pushed. When approved: `upload_pack_assets.py 146022301747 --gallery --write --i-know-this-is-live`, then
  `push_tc_pack.py 146022301747 --write --i-know-this-is-live`, then price_guard. Rollback: re-push
  `theme/snippets/clx-pack.v4-before-gallery.liquid.bak` and the previous template (the boot section is inert alone).

## v5c LIVE (2026-10-06, owner: "push the gallery to live pack page and add black's original front photos")

- Black's original studio front (`celeste-black-recreate/current-black/02_Black.png`) is Black's "front" in the pack
  galleries as a theme file (`assets/clx-pack-us-black-front.jpg`); the 3/4 shot is "front2". Theme files load through
  the CDN's `width=` resizing (920 gallery / 110 thumb / 1600 zoom); model photos from theme files carry the model note.
- Dev QA 56/56 -> uploaded 13 gallery files to MAIN (read-back 13/13) -> `push_tc_pack.py 146022301747 --write
  --i-know-this-is-live` (read-back OK; live tc-pack.json had no owner edits since the last push) -> live QA
  `qa_gallery.py --live` 56/56. Backups: `backup/live-before-gallery-20261006-133300/`, `theme/snippets/*.v5*-LIVE.liquid.bak`.
- Price guard after the push: the store-wide price-endings change (another session, 15:26Z: UltraSculpt $49.90 -> $49.95)
  left the 6-Pack Bundle sized for $49.90: the pack page shows $159.99, the cart charges $160.19 (FALLSALE $128.16 vs
  $128.00). Not caused by the gallery. Fix = resize the bundle to -$39.81 (`tools/set_pack_price.py`), OWNER-GATED.
  `tools/price_guard.py` now derives every expectation from live unit prices + the page's own data-six-price, so price
  changes alone never alarm; 11/16 pass, the 5 bundle cases fail until the resize.

## v6 (2026-10-06, DEV ONLY - awaiting the owner's OK)

- `audit/patch_v6_p3_photos.py`: Dawn Brown front (P3-ONM-01) + full body + side, Black side (original 01_Black), fabric
  close-ups last (Black / Hot Fudge), 3- and 6-legging Custom Pack bags as tile + gallery photo; desktop padding now goes
  before the fabric card.
- Dawn Brown full + side were made WITHOUT ChatGPT: Volcanic Ash and Black's originals are the same photograph in two
  colours (92% of pixels identical), so T = BK + (VA - BK) * k per linear channel, k from the photo-measured colours,
  reproduces the shading exactly (hue/chroma dE00 0.35 vs Dawn Brown's photos). Dawn Brown's own photos are a different
  shoot (not aligned). `celeste-pack-hero-kit/tools/finish_p3.py` builds every theme file.
- Phase-3 QC (`audit/heroqc/qc_p3.py` -> qc_p3.json): all 8 SHIP; bag Hot Fudge reads rich (4.6-4.8 vs photo, under 5).

## 2026-10-06 (owner: "you have my okay on everything", "use 159.95")

- 6-Pack $159.95: 6-Pack Bundle 1468772778035 resized in place -$39.61 -> -$39.85 (unit $49.95 after the store-wide .95
  change) + custom.pack_six_price 159.95; price_guard 16/16 (FALLSALE 6-Pack $127.96). set_pack_price.py TARGET = 159.95.
- v6 LIVE (photos): Dawn Brown x3, Black side, fabric last, 3/6-legging bags; live gallery QA 56/56.
- v7 (guide): `snippets/clx-pack-guide.liquid` ('guide' feature) - TC's Length "Compare"/"Compare Lengths" link +
  picture pop-up (assets/clx-pack-us-compare-lengths.jpg, kit tools/compare_overlay.py: "Find Your Length.", 25" / 2"
  Longer from the size chart, TC's 16/9 dashes at measured hems) and TC's tile "Size Guide" for leggings (IN/CM, waist +
  hip per size from custom.pdp_size_chart_data, Length card, TC's spacing/colours measured in audit/data/guide/tc_*.json;
  DM Serif Display stands in for TC's Perfectly Nineties). The theme's "Size Chart" link and size-measure line open it
  (window-capture click). Pack-page fit tip corrected: "size DOWN for more compression" (push_tc_pack FIT_FIX).
  audit/guide/qa_guide.py 32/32.
- v8 (DETAILS + fabric cards): kit tools/callout_overlay.py - DETAILS from P3-CAL-01 (Triple-Layer High-Rise Waistband,
  Two Side Pockets, No Front Seam, Double-Layered Gusset - all from descriptionHtml/series blocks), fabric cards from
  P3-FAB-01/02 (Four-Way Stretch, Sweat-Wicking, Breathable, 68% Nylon / 32% Elastane, own icons). Gallery slot 3 + last.
  LIVE after dev QA (gallery 56/56, guide 32/32). Backup backup/live-before-v8-*.
- v9 (dev): pk_default_tier 6 (TC's pack URLs open on their pack; ?pack=1 = Singles), top price follows the tier
  (MutationObserver re-applies after the theme's variant renders; Shop Pay instalments line hidden in pack mode).
- Image work still to generate: Desktop/celeste-pack-hero-kit-phase5.zip (P5-LEN-02 compare base, P5-6P-05 Earth with
  Woodsmoke; optional 10-Pack). Buckskin->Woodsmoke preset swap waits for P5-6P-05.
- v9 LIVE (default tier 6 + top price follows the tier): dev gallery 62/62 + guide 32/32 -> live 62/62 + 32/32.
- v10 LIVE (True Classic's gallery look, `snippets/clx-pack-tcgallery.liquid`, 'tcgallery'): desktop 608/608 columns,
  69x87 rail, one 527x659 photo, 20x60 looping arrows, hover zoom x3, no lightbox; phone full-bleed, first two photos
  paired (195+195, 244 tall -> 488), 4 px progress bar, no thumbs, model note hidden on the paired tiles.
  Gotchas: the panel carries Tailwind w-full (negative margins need width calc(100%+32px)); hl-pdp-parity's ID-scoped
  !important rules need 2-ID selectors; the gallery's scroll guard resets programmatic scrolls (tests must touch first).
  dev: tcgallery 16/16, gallery 62/62, guide 32/32 -> live: 16/16, 62/62, 32/32; price_guard 16/16.
  Backups: backup/live-before-v9-*, backup/live-before-v10-*.

## 2026-10-08 (owner: "fix the desktop version ... the price doesn't change when customer select lengths or sizes ... remove the Buy 2, Get 1 Free promo text and replace with Bundle & Save ... ensure size and length section looks like true classic")

- v11 **the pack price now survives a size / length click** (`snippets/clx-pack.liquid`, patch_v11_price_hold.py).
  `topPrice()` de-duplicated against the attribute it wrote LAST time (`data-pk-mine`), not against the element's
  current contents. The theme replaces those children on every variant update but leaves attributes alone, so the
  second identical pack render looked like a no-op and the theme's single-legging $49.95 was left on screen.
  Reproduced on live first (audit/data/fix3_probe.json: size click -> mobile summary $49.95, length click -> desktop
  $49.95). Fix: `if (el.innerHTML !== html)`. No render loop - the observer's records are drained by takeRecords().
- v11 **`snippets/clx-pack-options.liquid`** (feature `options`), pack page only:
  - Size / Length in True Classic's shape, measured on tc1 + tc6 at 1440 (audit/data/tc_opts2.json): heading row
    flex with the label left and the link right; label `Length:` / `Size:` 16/400 and the CHOSEN VALUE in 700 (TC
    bolds the value, Celeste bolded the label and greyed the value); link 14/400 underlined; chips ONE row of equal
    columns, 8 px gap, 40 px tall, radius 5, 1 px #DBDBDB, active = filled #0B0B0B / white / 700.
    Celeste had 5 sizes in a 3-column grid (a ragged 3 + 2, then 3 + 1 for the plus family) = four rows of buttons.
  - Desktop layout: `.m-product-info--wrapper` is capped by the theme at 449 px inside a 608 px track - released to
    100 %; and the MEDIA panel becomes the sticky column (top 84px, TC sticks `.liquid-pdp__gallery`, top 109px).
    Celeste had made the 2344 px info panel sticky, so nothing ever stuck and the left half of the desktop page was
    blank for ~1700 px.
  - This product's own offer label reads **Bundle & Save** (rating-row pill, mobile summary pill, "Our Offerings"
    card). Cross-sell and shop-the-look cards are OTHER products and keep their own "Buy 2, Get 1 Free".
  - The theme's variant re-render adds a SECOND offer pill inside `.pdp-block-price` (desktop only); hidden, so the
    pill shows once whatever you click.
- **Specificity gotcha (again):** hl-pdp-parity.css reaches these with `body.hl-pdp-page #MainContent .shopdev
  .pdp-size-btn` and friends, all `!important` - one class more than a plain section scope, so a first pass lost
  height / radius / weight / gap while the grid and active rules won. Every rule in clx-pack-options doubles the
  section class (and the target class where parity names it directly).
- QA: `audit/gallery/qa_options.py` (36 checks, `--live` supported) - layout, TC row parity, the price held across
  four size/length clicks plus a Singles round trip, one pill, phone one-row chips with no clipped labels.
