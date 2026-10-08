
## Go-live audit + fixes — 2026-09-29

All 60 products switched to ACTIVE and published to Online Store (4,657 variants live).
A six-area audit (regression, catalog, journey, PDP, checkout, perf/a11y) found real blockers.

**Fixed and verified:**
- `assets/hl-drawer.js` — `isCartPage()` was re-evaluated per open and asked "is there a bag in the
  document?". After the first fill the drawer's OWN adopted bag satisfied that, so from the second
  add onward the drawer silently never opened. Now decided once at boot. Verified: add → close → add
  reopens.
- `assets/hl-drawer.js` — the checkout retarget lived in a `<script>` inside `<hl-bag>`, and an
  imported script does NOT execute, so every drawer checkout went to `?view=address` (the step the
  journey exists to skip). Moved into the drawer's own fill(), right after the appendChild.
- **32 of 60 handles still contained "halara"** — an explicit instruction that was missed because the
  rename only stripped titles. Renamed; Shopify auto-creates redirects. 50 link metafields that embed
  sibling handles repaired in the same pass. Zero "halara" references left in handles or links.
- All 60 had **no description and no SEO** while being live and in the sitemap. Written from the
  scraped fabric story / fit tags / materials / care, de-branded.
- 8 clearance variants priced $14.95 dragged the advertised "from" price down on $34.95–$44.95
  garments (that minimum is what feeds and collection cards show). Normalised to each product's modal
  price; no product has a price spread now.
- The `hl-src:<halara slug>` tag was shopper-visible and indexable on Shopify's auto tag pages —
  another place the competitor name leaked. Removed from all 60.

**Known, NOT fixed (decide before/after publish):**
- PRE-EXISTING: the bag advertises "Buy 2, Get 1 Free" but no such discount exists on the store, and
  the "$149 free gift" is charged $12.95. Not introduced by this work; highest money risk.
- Klaviyo `Started Checkout` never fires for journey traffic, because the journey skips
  `cart.address` where it is wired.
- An impossible colour × axis combination leaves the PREVIOUS variant bound with Add to Bag enabled.
- Family tiles collapse: 332 tiles across the 60 PDPs resolve to 174 destinations; 45 rows send every
  tile to one product (Halara's own mappingSpus do this for plus sizes — dedupe before shipping).
- 15 `hl-*` products are exact-title duplicates of existing ACTIVE products.
- The local mirror `theme_merged_sep28` is NO LONGER byte-identical to the live theme: six assets were
  written to 146001920051 after the mirror was taken, four of them a `cl-offers` workstream from
  outside this session. RE-PULL BEFORE THE NEXT PUSH.
- User decided 2026-09-29: leave the 48 sibling products findable/indexable — "real products with
  real PDPs".

Rollback: the pre-go-live live theme is pulled to
`theme_backups/MAIN-145901649971-pre-golive/` (439 files).

### Two PUBLISH blockers found by the audit's verifier and fixed (2026-09-29)

1. **`assets/hl-chrome.css` killed `.drawer__panel`** — generic MasterTheme markup, not a cart class.
   `sections/quick-view-drawer.liquid:19` uses it and that section is in footer-group, so it is on
   every page; and `layout/theme.liquid` now renders hl-header on the bare pages, so
   `body:has(.hl-hdr)` matched there too. Clicking "Quick add"/"Select options" on the HOME PAGE
   hid the panel while theme.js still ran lockScroll + trapFocus — a black overlay, scrolling
   locked, nothing visible to close. Removed `.drawer__panel` from that selector list; the four
   real cart surfaces still covered. Verified: panel now `display:flex`, visible, on `?bsc=0`.

2. **Checkout routed 100% of traffic to a never-used two-screen path.** MAIN's cart templates carry
   `checkout_step_url: /cart?view=hl-checkout`; MERGED dropped that key and reads `checkout_step`,
   which was absent -> schema default `'address'` -> bag → address (with a REQUIRED consent
   checkbox) → review, for everyone. Pinned `checkout_step: 'hl-checkout'` in BOTH
   `templates/cart.json` and `templates/cart.halara.json`, and made the journey's rewrite
   value-agnostic (any `view=` -> `review` when bsc-on) in `sections/hl-bag.liquid` AND
   `assets/hl-drawer.js`. Verified live: `?bsc=0` -> `/cart?view=hl-checkout` (today's behaviour),
   `?bsc=1` -> `/cart?view=review`.

MIRROR DRIFT IS REAL AND RECURRING: before this fix the local mirror was missing 4 `cl-offers`
files and had stale `layout/theme.liquid` + `collection.hl-bestsellers.json`, written by someone
else. Always re-pull the files you are about to touch before editing.

### The five remaining audit items — resolved 2026-09-29

1. **B2G1F promise vs no discount — ALREADY FIXED, not by me.** An ACTIVE `DiscountAutomaticBxgy`
   "Buy 2, Get 1 Free" now exists and matches the bag copy exactly: buy 2 / get 1 at 100% off,
   scoped to collection `buy-2-get-1-free` (84 products), usesPerOrderLimit 4 — which lines up with
   `b2g1_group_size: 3` and `b2g1_free_cap: 4`. The audit ran when only the expired
   "Buy 3, Get 2 Free" existed. NOTE: the 60 `hl-*` products are NOT in `buy-2-get-1-free`, so the
   discount does not fire on them even though they carry that template suffix — a revenue decision,
   left to the merchant.
2. **"$149 free gift" charged $12.95 — FIXED.** All 9 variants of "Free Gift — Everywhere Belt Bag"
   were $12.95; now $0.00. (The tote was already $0.00.)
3. **Klaviyo Started Checkout for journey traffic — FIXED.** Rebuilt as a STANDALONE listener on
   `hl:address-saved` in `sections/hl-review.liquid` (the in-closure version never reached its
   Klaviyo calls). Same metric and payload shape as `hl-address.js`; `$event_id` is the cart token
   ALONE because hl-address appends item_count, which this journey's BOGO upsell changes by design,
   so that form deduplicates nothing. Needed new schema settings `klaviyo_public_key` /
   `klaviyo_metric` on hl-review + `templates/cart.review.json`.
   **Testing gotcha, cost an hour:** `window.klaviyo` is a PROXY installed by Klaviyo's bootstrap.
   Assigning `window.klaviyo.track = wrapper` silently does nothing and reads return the proxy's own
   function, so interception ALWAYS shows zero calls. Verify with an execution sentinel
   (`window.__bscKlaviyo`), not by wrapping.
4. **Impossible colour x axis left the previous variant bound — FIXED.** `findVariant()` returns
   null on a sparse-matrix miss and the old code just did nothing, leaving a stale variant on the
   form with Add to Bag enabled. Added `bscSetCombo()` at both call sites: disables the button,
   blanks the hidden id, shows "That combination is not available", and recovers on a valid pick.
5. **Family tiles collapse — FIXED as far as is faithful.** 1X/2X/3X pointing at one plus-size
   product is Halara's own `mappingSpus` structure, so the tiles stay. What was missing is that they
   all landed with nothing selected; `bsc_tiles.py` resolved 174 tile destinations to a specific
   variant and the snippet now links `?variant=<id>`.

Also fixed in passing: SEO titles carried " | Celeste L'Amour" while the theme appends it too
("... | Celeste | Celeste L'Amour"). NOTE: `ProductInput.seo` REPLACES the whole object — sending
`{title}` alone nulls the description. `bsc_seo.py` always writes both.

### Swatch sold-out bug + offer assignment — 2026-09-29

**Swatches (FIXED).** The PDP proved a colour buyable by scanning `product.variants` for a matching
available variant. Liquid CAPS that list at 250, so on the 7 products with more variants, every
colour past the cut rendered with the sold-out strike. Measured across all 60: **59 swatches shown
sold out, ZERO genuinely unavailable** — 100% truncation. Fix: `custom.pdp_available_colors` (json,
computed over the Admin API by `bsc_swatch_fix.py`, exact because the API has no cap) + a membership
test in the swatch block, with the old loop kept as fallback. Verified live: 59 -> 0 struck.
This is the THIRD distinct bug caused by the same 250 cap (variant matrix, findVariant, swatches) —
suspect it first whenever a >250-variant product misbehaves.

**Offers (assigned, but display is gated).** Each product's real Halara offer was extracted from its
own PDP payload (`bsc_offers.py`) and cross-checked **12/12** against an independent scrape of the
bestsellers grid. Only **14 of 60 carry an offer on Halara** — 11 of the 12 bestsellers (one
genuinely has none) plus 3 siblings on "Limited Time Sale". The other 46, nearly all plus-size /
Capri / Warmth siblings, have none, so none was invented.
`bsc_assign.py` wrote the offer metafields and added each to its matching collection (0 mismatches):
buy-2-get-1-free 3, buy-2-for-59 4, buy-2-for-69 2, buy-2-10-off-buy-3-20-off 2,
limited-time-sale 3 (collection created + published).
NOTE the choice-validated metafields: `promo_text_short`, `offer_primary_label`, `offer_type`,
`offer_secondary_label` only accept values from fixed choice lists, so Halara's raw string fails.
`pdp_promo_text` is free text and carries Halara's exact wording.

**WHY SOME OFFER LABELS STILL DO NOT SHOW.** `snippets/cl-offer.liquid` (from the `cl-offers`
workstream, not this session) is the single source of truth for offer labels and deliberately only
renders offers backed by a LIVE automatic discount. It knows three families: b2g1f, volume, pack.
It reads `custom.offer_family`, synced by `set_offer_family.py` — which is NOT in this repo.
Currently offer_family is b2g1f on 3 products and 'none' on 57. So "Buy 2 for $59/$69" and
"Limited Time Sale" will NOT display until either a real Shopify discount exists for them or
cl-offer is extended. That is a pricing decision, not a bug.

Clone collection: https://celestelamour.com/collections/best-seller-clone  (213 products,
title "Best Seller", template collection.best-seller-clone, published to Online Store).

### Buy-box parity with Halara — 2026-09-29

Halara renders the middle of the buy box as TWO labelled groups, each showing its current value
beside the heading, plus the size group:

    Warmth  Standard
      [ Standard ]  [ Medium Warm (23F~41F) > ]
    Length  Regular
      [ Regular (5'3"-5'7") ] [ Petite (5'0"-5'3") ] ... [ Capri > ]
    Select Size (US)
      [ XS(0/2) ] ... [ XL(16) ] [ 1X > ] [ 2X > ] [ 3X > ]

Ours had collapsed that into one "Size Type" group with no sub-labels, in Shopify's encounter
order, with Capri and Medium Warm dropped out as tiny unlabelled orphan tiles underneath.

Data (all from Halara's own payload, `bsc_axis.py`, no network needed - reads halara_cache):
  colors[].sizeGroup[].otherLabel   -> the height range on a Length tile
  sizeGroupSpu[combinationType]     -> "Warmth" and "Length" families; items carry label,
                                       otherLabel (temperature), handle, current, soldOut
New metafields: custom.pdp_axis_label, pdp_axis_order (HALARA's order - Regular first),
pdp_axis_sublabels, pdp_warmth_links, pdp_warmth_current.

DELIBERATELY NOT canonicalised: some Halara PDPs show height ranges and some show none at all
(verified by scraping halara.com live - the waffle work pants show Regular/Extra Petite/Petite/
Tall/Extra Tall/Ultra Tall/Crop with NO ranges). Filling them in everywhere would be a DIFFERENCE
from Halara, not a fix. Warmth temperatures are per-product too: Light Warm is 41F~59F on some
products and 32F~50F on others.

Verified: 60/60 render the correct groups; 0 link tiles point at a non-live product.
CAUTION - two of my own verification probes produced FALSE NEGATIVES: `'pdp-warmth-option-block'
in html` is always true because the string is also in the CSS, and a strict
`class="pdp-option-heading">` regex misses pages where the element carries extra classes. Probe on
rendered HEADINGS with a loose regex, and never on a class name that also appears in a stylesheet.

### Click-through proof: which Length tiles navigate — 2026-09-29

Tested by clicking every Length tile on halara.com's ecocloudful straight-leg work pants and
recording the resulting URL:

  Extra Tall  -> /products/ecocloudful...-work-pants?variant=4400590&...&groupName=Extra+Tall
  Ultra Tall  -> /products/ecocloudful...-work-pants?variant=4315009&...&groupName=Ultra+Tall
                 SAME PATH both times. Only the query changes.
  Capri       -> a DIFFERENT product path (user's own earlier example:
                 /products/SoCinched-...-Capri-Training-UltraSculpt-Leggings-10-660)

So the fit-height lengths (Regular / Petite / Tall / Extra Tall / Ultra Tall, and 7/8 vs Full on
leggings) are IN-PRODUCT VARIANTS — Halara switches them with ?groupName=. Only the tiles Halara
lists in `sizeGroupSpu` (Capri, Pedal Pusher, Crop, 3/5/7/9 inches, the Warmth ladder) and
`mappingSpus` (1X/2X/3X/4X) are different products. That matches how this build renders them.

Link integrity, all 60: **276 cross-product tiles, 274 verified against a label/target keyword
heuristic, 0 dead, 2 "mismatches" that are FAITHFUL** — Halara itself maps "Medium Warm" on the
slight-flare work pants to `high-waisted-flare-work-pants-with-pockets-10-790`, whose title
("High Waisted Flare Work Pants with Pockets") carries no warmth word. The heuristic was wrong,
not the data. Effective result: 276/276 land exactly where Halara sends them.

### Hidden sibling tiles — found and fixed 2026-09-29

`bsc_axis.py` resolved each sibling's store handle with `handle_for(halara_slug)`. That recomputes
from the Halara slug and therefore returns the PRE-rename handle — but 32 handles had been renamed
to strip the competitor's name. Every tile pointing at one of those 32 resolved to a handle that no
longer existed, was marked `exists: false`, and SILENTLY VANISHED from the picker. It never showed
as a broken link because hidden tiles are skipped, so the earlier "0 dead links" check passed while
56 tiles were simply absent.

Symptom: the UltraSculpt training leggings showed 5 Length tiles where Halara shows 7 — Pedal
Pusher and 9 inches were missing.

Fix: `resolve_handle()` in bsc_axis.py applies `_handle_rename.json` after `handle_for()`.
Result: sibling tiles 276 rendered / 56 hidden -> **332 rendered, 0 hidden, 0 dead**.

LESSON: after any handle rename, EVERY derived reference must be re-resolved through the rename
map, and a "no broken links" check is not sufficient — also assert the expected COUNT of tiles,
because a silently-hidden link looks identical to a link that was never meant to exist.

Click-through proof, UltraSculpt training leggings:
  Full Length -> same path, ?groupName=Full+Length            (in-product variant)
  Capri       -> /products/SoCinched-...-Capri-...-10-660     (different product)
Verified parity: Halara and the clone both render Length [7/8, Full, Capri, Pedal Pusher,
5 inches, 7 inches, 9 inches] and Select Size (US) [XS(0/2)..XL(16), 1X, 2X, 3X].
