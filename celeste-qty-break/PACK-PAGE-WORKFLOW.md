# Celeste pack landing page - the whole build, for any product or URL

How the True Classic pack page was built, written so it can be run again from a product URL.
One config file per page (`config/pages/<id>.json`), seven phases, and a named gate at the end of
each one. `config/pages/straight-pack.json` is the page that is live; `config/pages/plus-pack.json`
is the 1X-4X page, measured but not built.

Three extra build-outs hang off the same spine and have their own sections at the end:
**B** the 1X-4X plus page, **C** the Leg Silhouette row, **D** the detailed size chart.

Everything in this file that reads like a fact was measured against the live store, not inferred.
Where a thing is unverified it says so.

---

## 0. What is already live (checked 2026-10-08)

Published theme is **146022301747**. It already carries the complete pack build, byte for byte:

```
snippets/clx-pack.liquid            snippets/clx-pack-guide.liquid
snippets/clx-pack-gallery.liquid    snippets/clx-pack-options.liquid
sections/clx-pack-boot.liquid       snippets/clx-pack-tcgallery.liquid
templates/product.tc-pack.json      + 52 assets/clx-pack-*
```

`tools/push_tc_pack.py` computes a zero-file diff against it, and the live render call carries the
full feature list `gallery,packpage,guide,tcgallery,options`. **There is nothing left to push for
this page.** Dev theme 146164154419 is not a source of pending work either - its only ten
differences from live are *older* cart and bag files (`hl-bag.*`, `hl-quick.*`, `base.css`,
`hl-pdp-parity.css`, `locales/en.default.json`, `gs-cart-drawer.liquid`, `hl-quick-data.liquid`),
which belong to the separate cart-simplify project. **Pushing dev to live would roll the live cart
backwards.** Never sync a whole theme; push the named file set.

Standing order, unchanged: stage, send the preview URL, wait for the owner. A commit is a backup
and needs no approval; a publish is gated.

---

## 1. The contract: one config file per page

A page is a config file plus seven phases. Copy `config/pages/straight-pack.json`, change the
values, and work down. The fields are not decoration - each one is something the build reads,
hardcodes or refuses without:

| group | why it exists |
|---|---|
| `source` | the product URL the owner gave, the donor PDP, the True Classic page being matched |
| `product` | id, handle, status, template suffix, unit price. The **copy vs re-template** decision lives here |
| `page` | template name, default tier, the exact `{% render %}` call, the deploy tool |
| `axes` | which option is Colour / Length / Size, the size ladder, whether the 250-variant cap is hit |
| `colours` | the list, photos per colour, aspect, background RGB, how many product-only frames exist |
| `lengths` | each value, its metafield key, its real inseam, which sizes it actually sells |
| `offer` | family, collection, the measured cart at 1 / 2 / 3 / 6 units, the promo-code class |
| `metafields` | which exist, which are absent, and **which key dialect** the size chart uses |
| `assets` | the 30-asset shape and the prefix |
| `image_kit` | the jobs key, the refs dir, the style anchors, the zip command |
| `qa` | harness keys, which QA scripts need extending |
| `guards` | the measured list of things that break without an error |

---

## 2. Phase 0 - Qualify the product (read-only)

Do not write anything in this phase. It exists because four of the five ways this build fails are
decided here, and all four fail **silently**.

1. **Resolve the URL to a product.** `?variant=` in the owner's URL is a variant, not the page.
   Pull id, handle, status, `templateSuffix`, option names in order, variant count, price,
   compare-at, collections and every `custom.*` metafield.

2. **Gate 1 - offer collection.** `snippets/clx-pack.liquid` sets `pk_eligible` by walking
   `pk_p.collections` for the handle `buy-2-get-1-free` (~L95). Not a member means the widget
   renders **nothing at all**: no markup, no error, a PDP that looks untouched. That reads exactly
   like a failed deploy and has cost a debugging session before.

3. **Gate 2 - the near miss, which is worse.** Adding the product to `buy-2-get-1-free` makes the
   widget appear, and `pk3_total = pk_unit | times: 2` then advertises a 3-Pack at two units' price.
   That is only true if the Buy-2-Get-1-Free Function covers the product. On a **volume-break**
   product it is a lie that renders perfectly: measured on the bootcut legging, the page would
   advertise $79.90 while the cart charges $95.88 (20% off three at $39.95) - a **$15.98
   understatement on a live page**. `tools/set_pack_price.py` is the only thing that refuses loudly
   (it aborts when the product is missing from `buy-2-get-1-free`, and again when it is also in
   `offer-volume-break` - the stacking trap), and only when somebody runs it.

4. **Gate 3 - prove the offer with a real cart, never with a listing query.** Add 1, 2, 3 and 6
   units through `/cart/add.js`, read `/cart.js`, then `/cart/clear.js`, in a fresh context per
   case, with the `CelesteQAbot` UA. Record `original`, `total`, `per_unit` and the discount titles
   into the config. The Admin API reports the native BXGY **EXPIRED** while a per-product Function
   is what actually fires - listing queries lie about this. The plus product was measured this way
   and does give 33.33% at three units.

5. **Gate 4 - the metafield dialect.** `snippets/clx-pack-guide.liquid` reads literal keys
   `'7/8_length'` and `'full_length'` and assumes `model_fit.title` is an **object** (~L19-23).
   The straight and plus products use exactly that. **Flare and bootcut use `'78'` / `'full'` and a
   plain-string title.** The only guard checks that `body_measurements` is non-empty, so on those
   products the Size Guide **opens** and every waist, hip and inseam cell renders empty with a blank
   fit line. No Liquid error, no console error, and `audit/guide/qa_guide.py` cannot catch it either
   because it validates against a cached copy of the straight product's metafield using the same
   hardcoded keys.

6. **Gate 5 - axis discovery.** The widget finds its axes by regex -
   `axisOf(/colou?r/i, 0)`, `axisOf(/length/i, -1)`, `axisOf(/size/i, AXES - 1)` (~L1036). A missing
   Length axis is handled; the **Compare pop-up and the Length card are not**. A lengthless product
   needs the Length control to *disappear*, not grey out.

7. **Gate 6 - the variant cap.** Past 250 variants the section merges `custom.pdp_variant_matrix`.
   Rebuild it with `tools/fix_variant_matrix.py <product_id> --write`, **never** `bsc_matrix.py`,
   which only scans `handle:hl-*` and so has never corrected a duplicated product. A cross-wired
   matrix binds another product's variants to Add to Bag - that defect was real on the UltraSculpt
   product (270 rows, zero overlap with its own variants).

8. **Gate 7 - brand contamination.** Check every image alt and the image **pixels** for a donor
   brand name. Measured today on live Celeste PDPs: 140 of 140 bootcut alts say "Halara", the plus
   gallery has a fabric card with "Halara UltraSculpt" rendered into the pixels, and the flare
   gallery has a comparison card whose columns are labelled "Regular" and "Halara". None of that can
   ship on a new page.

**Gate 0 to pass:** the config file is filled in, including the measured cart table, and the
dialect, cap, axis and contamination answers are written down.

---

## 3. Phase 1 - The page itself

1. **Copy the product; do not re-template the live PDP.** The straight page is an UNLISTED copy
   (7999863226419) of a listed PDP, which is why the original kept its own widget and its own
   pricing when the owner asked for exactly that. UNLISTED keeps it out of search and collections
   while the URL still works.
2. Set the copy's `templateSuffix` to something containing `pack`. That both routes it to the new
   template and makes `clx-qty-break.liquid` stand down on its own.
3. **Derive the template, never hand-author it.** `tools/push_tc_pack.py` reads the theme's current
   `templates/product.buy-2-get-1-free.json`, rewrites the single `custom_liquid` quantity block to
   render `clx-pack` with the feature list, prepends the `clx-pack-boot` section, and asserts it
   found **exactly one** quantity block. It reads the source template and never writes it, so every
   other product on that template keeps its original widget.
4. The fit-cue fix (`size up for more compression` -> `size down`) is applied to the new template
   only. The donor PDP keeps its own wording, which is why the live plus page still carries the
   backwards direction.

**Blocked:** `push_tc_pack.py` hardcodes `COPY_HANDLE`, `DST_TPL` and `CALL`. A second page needs
these as arguments. Parameterise it once rather than editing it per page - an edited copy is how
the four-copies problem in section 13 started.

**Gate 1:** the page renders on a dev theme, the donor PDP is byte-identical to its pre-push backup,
and `backup/live-before-<version>/` exists.

---

## 4. Phase 2 - Packs from the colours available

The tiers are **quantity**-driven: a 3-Pack is three pairs, mixed or not. There are no per-unit
pickers in the shipped build (the earlier per-unit dropdown version is kept as
`theme/snippets/clx-qty-break.DROPDOWN-VERSION.liquid.bak`).

**Line-ups.** Curated combos come from `custom.pack_config.presets` when set. It is **not set on any
product today**, so the fallback is the hardcoded `case pk_p.handle` block in `clx-pack.liquid`
(~L392-425) plus a derivation from the product's own colour order:
`[c0]`, `[c0,c1,c2]`, `[c3,c4,c5]`, `[c6,c7,c8]`, `[c9,c10,c11]`, and a build-your-own tile. A new
product therefore gets sensible tiles with no data entry - but the curated version is better:

```json
{ "presets": [ { "colours": ["Black","Carbon","Volcanic Ash"], "badge": "Top Seller" },
               { "colours": ["Hot Fudge","Dawn Brown","Almond Milk"] } ] }
```

**Two rules worth obeying:**

- A preset whose colour list contains a name the product does not have is **dropped whole** -
  `mapPresets` requires every colour to resolve - and the tier just shows fewer tiles with no error.
- Tile art is sliced one column per distinct colour from the product's own media, matched on
  **media alt text == colour name**. The gallery, though, matches by alt **substring**
  (`a.indexOf(n) === -1` in `colourPhotos`, `a.indexOf(n) !== -1` in `singlesSet`). That is safe on
  the straight product and **fatal** on plus and bootcut, which both carry `Black` *and*
  `Hazelnut Black`: selecting Black pulls 14 photos from two colourways. **Any port must switch to
  an exact colour match.**

**"Top Seller" and "Most popular" are claims.** 71% of buyers take one pair, and the badge was false
once already. Earn it from order data or leave it off.

**Gate 2:** every tier's tiles render, every preset resolves, and no tile mixes two colourways.

---

## 5. Phase 3 - Lengths: one build-out per length

Length is its own axis and each value needs its own answer to three questions.

1. **Does the length sell in every size?** Write the real coverage into the config. On the plus
   product `Full Length / 4X` does not exist for **any** of the 12 colours, and Grass Grey Green has
   no Full Length at all. A 6-pack built at Full Length / 4X cannot be filled, so the editor has to
   refuse that combination rather than offer it.
2. **Does the length have its own photography?** On the straight product it does not: 7 to 11 frames
   per colour, every one ankle-cropped with the shoe visible, **one photo set serving both values**.
   The Compare pop-up picture carries the difference instead. Do not promise a Full-Length gallery
   that does not exist.
3. **What is the real inseam difference?** `clx-pack-guide.liquid` hardcodes the alt text
   *"Full Length is 2 inches longer"*, and `celeste-pack-hero-kit/tools/compare_overlay.py` (~L24)
   says the same. True for the straight product (25 vs 27). The plus product is 25 vs **28**, and so
   are flare and bootcut - three inches. **Make the string data from the config, not a literal.**

Also: `custom.pdp_axis_label` is honoured on both pages, and the two pages disagree - the straight
page prints `Length:` (TC's colon form, from `clx-pack-options.liquid`) and the plus page prints
`Inseam`. Porting the TC rows changes the visible word unless the snippet is made to read the
metafield.

**Gate 3:** each length value shows only the sizes it sells, the inseam copy comes from the config,
and the axis label matches the product's own metafield.

---

## 6. Phase 4 - Images: the ChatGPT kit zip and the Chrome run

The images are generated in ChatGPT, driven by Claude through the Chrome extension, from a zip you
hand over. The kit lives at `C:\Users\keita\OneDrive\Desktop\celeste-pack-hero-kit`.

**30 assets per product:** 11 tile JPEGs 600x696, 2 Custom Pack tiles, 11 gallery heroes 1024x1188,
2 Custom Pack heroes, 1 compare picture 1200x1222, 1 DETAILS callout, 2 fabric cards, plus any
per-colour role overrides where the product's own photo is wrong for a gallery slot (the straight
product needs 5).

**What the kit needs before it can be zipped:**

- `refs/celeste/<product>/<colour>__front.*` and `__swatch.*` for every colour in any preset
- at least one ghost/style anchor in `refs/celeste/_style-anchors/` - without it ChatGPT draws a
  True Classic garment
- pose references for the on-model slots (`refs/celeste/p3`, `p4`)
- the hex **measured from the photo**, not `custom.pdp_swatch_hex_map`, which has been wrong
  (Woodsmoke measured `#A27962` against the map's `#2C2D30`)
- a chats + jobs block in a jobs file, and prompts for each

**Build the zip** (this is new - `tools/make_kit_zip.py`):

```bash
cd C:\Users\keita\OneDrive\Desktop\celeste-pack-hero-kit
python tools/make_kit_zip.py --product <key> --phase 1              # dry run
python tools/make_kit_zip.py --product <key> --phase 1 --write
```

It resolves **every** path named by `jobs.json` (`setup_attach`, `attach`, `prompt_file`,
`setup_prompt_file`), refuses to build if one is missing, prunes `refs/` to exactly what the
selection references, rewrites `jobs.json` and `tracker.csv` for that slice with a `-SETUP` row at
the head of each chat, ships `START-HERE.md`, `RUNBOOK-FOR-CLAUDE.md`, `docs/`, `helpers/` and the
finishing tools, writes `MANIFEST.txt`, and zips deterministically so the same selection always
produces the same bytes. `outputs/` never travels.

Why the refusal matters: a kit that ships with a dangling reference does not error. ChatGPT simply
**invents the colour**, and the defect only surfaces in the colour check hours later.

**Order of phases for a product with no product-only frames.** Phase 2 (one ghost legging per
colourway) must run **first** when the catalogue has nothing to cut from. Measured: the straight
product has 4 usable product-only frames of 211, flare has 1 of 113 - a single flat Black frame -
**and bootcut has 0 of 140**; every bootcut photo has a model in it. Per-colour sets are also not
pixel-aligned recolours of one shoot (garment-mask IoU 0.06-0.43, all well under 0.5), so one render
cannot simply be recoloured 20 times.

**Run it.** In Claude Code: *"Run the Celeste pack hero kit in `<path>`. Follow
RUNBOOK-FOR-CLAUDE.md, phase 1 only."* Claude opens a ChatGPT tab, works `jobs.json` chat by chat,
uploads the right photos, checks each result, retries defects, and saves each image under its final
name. Start a **new chat at every `-SETUP` row** - the setup message is what carries the style
anchors. Budget: ChatGPT Plus allows roughly 18 attachment messages a day and the whole kit needs
39, so plan three days; `tracker.csv` makes a stopped run resumable.

**Finish and upload.**

```bash
python tools/fit_to_site.py        # crop to 2414x2800's shape; flags images the 4:5 display crop would cut
python tools/contact_sheet.py      # one sheet for the eyeball pass
cd ..\celeste-qty-break
python tools/upload_pack_assets.py <dev_theme_id> --gallery --write
```

Do not upscale the renders. Shipping them raw has already been settled - upscaling looked worse and
resurrected a logo that had been removed.

**Gate 4:** every generated image passes the colour check, `fit_to_site.py` flags nothing, no frame
carries a donor brand mark, and the assets are on the dev theme.

---

## 7. Phase 5 - Price and discounts

The widget **grants nothing**. It only puts N units in the cart so the store's own discounts fire,
by shaping the PDP form that `snippets/hl-bag-router.liquid` already posts to `/cart/add.js`:
Singles leaves the native `name="id"` input alone; 3 and 6 disable it (FormData skips a disabled
field) and write hidden `items[0..N][id]` / `[quantity]` inputs carrying
`form="pdp-product-form-<sid>"`. One request, one add, the router's error handling intact. The form
is re-synced on tier change, preset change, listbox change, main-picker clicks and on
`pointerdown`/`keydown` of Add to Bag, so it is correct at the instant the router reads it.

- The **3-Pack** price comes from the Buy-2-Get-1-Free Function. If it does not cover the product,
  the advertised 3-Pack is wrong (Gate 2 above).
- The **6-Pack** price comes from one fixed automatic discount per page, created by
  `tools/set_pack_price.py`, with `combinesWith.productDiscounts: true`, minimum quantity 6, scoped
  to that product only, written in the **same run** as `custom.pack_six_price` so the advertised and
  charged prices cannot drift. Without the metafield the widget falls back to `unit x 4`.
- Give it a **customer-facing title distinct from "6-Pack Bundle"**, or two pages show the same
  wording in one cart.
- The promo code must stay **ORDER** class or "Apply Code" changes nothing - codes are ORDER class
  and automatics are PRODUCT class, and the two never coexist, so a PRODUCT-class code is $0 on a
  multi-buy cart.
- Any change to the legging's base price needs the bundle resized: `tools/set_pack_price.py`.

**Gate 5:** displayed equals charged in a real cart at 1, 2, 3 and 6 units, and
`tools/price_guard.py` has a case set for this product.

---

## 8. Phase 6 - QA

- Add a `audit/harness.py` URL key per page, dev and live, so the `CelesteQAbot` UA is applied.
  Bronx-geolocated sessions are internal traffic and 33% of human sessions; untagged test runs
  inflate sessions and add-to-carts and drag the conversion rate down.
- Run `audit/gallery/qa_gallery.py` (62), `audit/guide/qa_guide.py` (32),
  `audit/gallery/qa_tcgallery.py` (16) and `tools/price_guard.py` (16 real carts). `--live` makes
  them read-only against the live page.
- Measure at 390, 375 and 1440. The widget must fill its column with no horizontal overflow.
- **Extend, do not trust.** `qa_gallery.py` carries its own copy of the presets and `role_map.json`
  its own copy of the gallery roles, so both will happily pass a page whose real data has changed.

**Gate 6:** all four suites green on dev, screenshots at three widths, zero widget console errors.

---

## 9. Phase 7 - Stage, preview, approval, live

1. Build on a copy. Theme count is capped at 20; delete a stale copy rather than skipping this.
2. Check `Shopify.theme.role` on the page you are measuring. `?preview_theme_id=` pins the session
   to that theme, so a "live" reading can silently be a dev reading.
3. Send the owner the preview URL and **wait**. Never publish a Celeste theme unasked.
4. On approval, push the named file set to the published theme - never a whole-theme sync:

```bash
python tools/push_tc_pack.py <live_theme_id>                              # dry run, prints the diff
python tools/push_tc_pack.py <live_theme_id> --write --i-know-this-is-live
```

The script refuses a MAIN theme without that second flag, writes snippets and the boot section
before the template (so the template never names a snippet that is not there), reads every file back
and compares, and asserts the donor template is untouched.

5. Rollback: re-upsert `backup/live-before-<version>/...` or
   `backup/LIVE-<theme>__product.buy-2-get-1-free.ORIGINAL.json`. The snippets can stay - nothing
   renders them once the block no longer calls them.
6. Commit and push inside the project folder, and say what went where.

---

## 10. Build B - the 1X-4X plus page

Config: `config/pages/plus-pack.json`. Product 7988999553075,
`hl-high-waisted-side-pocket-plus-size-shaping-training-7-8-leggings`, "Sculpt Pocket Legging Plus",
$34.95 / compare $39.99, 12 colours x 2 lengths x 4 sizes = 81 variants.

**This is the one two-way pairing that works.** Straight and Plus share the offer family, the Length
axis, 11 colours, and the same photography grammar (plain colour-name alts, 7-8 photos per colour,
the same 2414x2800 grey studio). Measured on real carts, plus gives $69.90 at three units and
$139.80 at six - so **a 3-Pack and a 6-Pack are already truthful today with no new discount**. Only
a deeper 6-Pack price needs a new fixed automatic.

**What the plus page is missing against the pack page**, measured feature by feature: the TC gallery
look (MISSING), the Compare Lengths pop-up (MISSING), pack quantity tiers (MISSING - the block that
would host them exists and is 0px tall), colour line-up tiles (MISSING), the per-unit price line
(MISSING), the Arrives/Ships Free line (MISSING). It has the TC Size/Length rows only PARTIALLY -
theme copy `Select Size (US)` + `Size Chart` and `Inseam 7/8 Length` instead of TC's
`Size: Select a size` + `Size Guide` and `Length: ... Compare Lengths`. The sticky ATC bar is
present on both (a third-party app).

One thing the plus page already does **better**: its `custom.pdp_size_chart_data` is the richer
table - US/UK/EU/AU/JP/KR/FR, IN/CM, Body and Product measurements, 7/8 and Full tabs, and the real
1X-4X ladder. It just opens in the theme modal rather than the TC rebuild.

**Guards specific to this build** (all measured):

- `Full Length / 4X` does not exist for any colour; Grass Grey Green has no Full Length.
- Only 11 of the straight page's 29 colours exist here, so a colour-aware cross-link needs a
  documented fallback for the other 18.
- The axis label is `Inseam`, not `Length`.
- There is no `script#ProductMatrixJson` on the plus page - ported JS that reads the matrix needs it.
- The fit cue is backwards ("size up for more compression") and contradicts its own size chart.
- A fabric card has "Halara UltraSculpt" in the **pixels**.
- Zero product-only frames, so phase 2 ghost renders must run first.

**And fix the jump while you are here.** The 1X-4X links on the straight pack page are
server-rendered from `custom.pdp_plus_size_links` and never rewritten by JS - all four point at
`Deep Woodland Green / 7/8 Length` no matter what the shopper selected. Proven three ways: the href
is byte-identical with Black selected, with Full Length selected, and with Tibetan Red + Full Length
selected; following the 2X link lands on Deep Woodland Green / 7/8 Length / 2X. **Size survives;
colour and length are silently reset.** The round trip back from plus to the straight family is
confirmed to have the same shape.

**Deliberate non-goal:** crossing XL to 1X today drops the single price $49.95 -> $34.95 but raises
the per-unit price against the 6-Pack $26.65 -> $34.95, and a 1X-4X shopper cannot buy a pack at any
price. That asymmetry is the reason to build this page, and it is also the number to quote when
deciding the 6-Pack price.

---

## 11. Build C - the Leg Silhouette row (and why it is not a switcher)

True Classic's Length and Hem controls are not links. Each is a `<product-style>` custom element
holding a radiogroup whose radio **value is the target product handle**; on change it fetches the
target through the Section Rendering API, replaces about 40 subtrees in place, and
`history.replaceState()`s the URL. No `<a href>`, no document load. `keepSize()` carries the chosen
size across by finding the target product in one of four JSON blobs
(`singles_data_json`, `packs_data_json`, `families_data_json`,
`alternative_length_family_data_json`, inside `script.js-pdp-product-context-json`) and matching
`variant.title === size`. Responses are cached per URL, so a second click on the same target is
instant. An unavailable sibling is **omitted from the row, never disabled** - there is not one
`disabled` or `aria-disabled` in any of the three pages measured - and a family with fewer than two
members renders the element with `display:none` and no children.

That pattern works for True Classic because the colour carries over. **Here it does not**, and the
measurements say a three-way Straight / Flare / Bootcut switcher inside the pack widget would
mislead:

- **Colour cannot survive the switch.** Only **2** colours exist on all three (29 / 16 / 20 colours;
  11 shared between straight and plus). One tap destroys 93% of the colour choice.
- **The offer changes shape, not just size.** Straight and flare are buy-2-get-1 (every third unit
  free); bootcut is a flat volume break with no free unit - measured: `Buy 2, Save 10%` and
  `Buy 3, Save 20%`. A row saying "3-Pack / 6-Pack - Save $171" is untrue on bootcut, and at six
  units bootcut costs **$31.81 more** than straight.
- **Length is a different axis from silhouette.** Straight sells 7/8 and Full as a real choice;
  flare is fixed Floor Length, bootcut fixed Long Length, and neither can be bought at 7/8.
  Rendering them as peers of a Length value asserts a choice that does not exist.
- **Photography is not there.** Bootcut has zero product-only frames in 140 images; flare has one.
- **Three base prices** ($49.95 / $34.95 / $39.95) mean no single pack price can be quoted.

**Ship instead:** a "Shop the family" row of navigation cards under the buy box - photo, name, own
price, own offer label read from `custom.offer_family` (never `offer_primary_label`, which is stale
on bootcut) - linking to their own PDPs. No shared cart state, no shared colour, no shared length.
That is True Classic's own pattern for products that are not the same garment. Keep the pack builder
on Straight, and add Plus as the second build.

**Blockers to clear before any version of this ships:** strip "Halara" from all 140 bootcut alts,
from the plus fabric-card pixels and from the flare "Regular vs Halara" comparison card; fix the
cloned flare/bootcut size chart; fix bootcut's offer metafields, which still describe B2G1F and
point `offer_collection` at the dead "Buy 3 for $99"; and switch the gallery's colour matching from
substring to exact.

If a real same-garment family ever exists (it does for Straight <-> Plus), the data contract to copy
is True Classic's: one JSON blob per family carrying **every tier of every sibling**, each entry with
`{id, title, handle, pack_size, url, price_ui, options, media, variants[{id,title,available,...}]}`,
and the Liquid picking the member whose `pack_size` matches the current tier. Note their own bug
while copying it: Length has no Short 6-Pack member, so the Short chip on a 6-pack page points at a
Single and silently drops the shopper from 6-Pack to Single. Gate the chip on a member of the same
tier existing, or omit it.

---

## 12. Build D - the detailed size chart

Teardown captured 2026-10-08 into `audit/data/research/halara_sizechart.json` - structure and
behaviour only. Halara's own diagram artwork must not be reused; the illustrations have to be
redrawn.

**Structure inside the Size Chart tab, in order:**

1. **Size Guide** - a Height x Weight fit matrix, shown only when `sizeGuideType != 0`
2. **Body Measurements** - a length pill group, a table, a tip
3. **Product Measurements** - the same pill group, kept in sync, a table, a tip
4. **Model Fit** - avatar thumbnail, one strong line, then Bust / Waist / Hip
5. **How To Measure** - two line-art diagrams with numbered callouts

**The facts that make it buildable:**

- The country ladder (`US UK EU AU JP KR FR`) changes **column 2 only**. Waist and hip values are
  identical across all seven ladders. One table, one swapped column.
- Across all six bootcut length groups the **Body Measurements rows are identical**; only Product
  Measurements change (inseam 28 / 29 / 31 / 33 / 35 / 37 in). So the length selector only has to
  swap the garment table.
- Each length group carries a hidden height band (Extra Petite 4'9"-5'0" through Ultra Tall
  6'3"-6'7") - that is what ties the pills to the fit-matrix rows.
- Halara's fit matrix has **five** rows against six length pills: there is no Ultra Tall row. Do not
  invent a sixth.
- The owner's plus ladder is exactly what Halara ships: 1X=18W, 2X=20W-22W, 3X=24W-26W, 4X=28W-30W.
  **Full Length ships only 1X / 2X / 3X** - a Celeste chart rendering 4X under Full Length would be
  inventing a row.
- Design: real `<table>`, `border-collapse: collapse`, 32px rows throughout, 12px text everywhere,
  `th` on `#F6F6F6` with `border-bottom 1px solid #DDDDDD`, section headings 14px/600 `#121212`,
  tab labels 16px/700, pills 28px desktop / 24px mobile with `border-radius 20px` and
  `1px solid #ECECEC`, unit toggle 24px in a pill track with an animated slider on
  **`#244317`** - the same green as Celeste's live ATC button. Desktop panel 1028px wide, radius
  5px; mobile is a bottom sheet with a 5px top radius.
- Halara A/B-serves two builds of this component (CSS modules vs Tailwind utilities) and one arm
  renders a single tab. **Any scraper must use structural selectors** -
  `button[aria-haspopup=listbox]`, `button[aria-pressed]`, real `<table>` - never the hashed class
  names.
- Their API gotcha, if it is ever queried again: `bodyInseam` / `productInseam` take
  `sizeGroup[].groupName` (`Regular`, `Petite`, `Tall`, ...), **not** the translated label. Passing
  "Extra Petite" returns HTTP 200 with the **Regular** rows - a silent wrong answer.

**Celeste side.** The data already exists in `custom.pdp_size_chart_data`, in two dialects:

| product | length keys | country codes | sizes | fit matrix |
|---|---|---|---|---|
| straight pack | `7/8_length`, `full_length` | US UK EU AU JP KR FR | XS-XL | none |
| plus | `7/8_length`, `full_length` | US UK EU AU JP KR FR | 1X-4X (Full: 1X-3X) | none |
| flare | `78`, `full` | US UK EU AU | XS-XL | none |
| bootcut | `78`, `full` | US UK EU AU | XS-XL | none + a legacy metafield still populated |

So the rebuild is: one snippet that reads **either** dialect, renders the five sections, drives the
country column and the IN/CM toggle off one table, and shows a length pill group only for the
lengths the product actually sells. No product has a fit matrix yet - that is new data the owner has
to supply (height band per size), and until it exists the Size Guide section must not render.

**And fix the clone.** Flare and bootcut ship the **same** `custom.pdp_size_chart_data` -
byte-identical, 3907 bytes, md5 `dabb4ea3ae70aab86451b01f08f9f8ec`, down to the model card
("Model is 5'8", wearing: S", model named Yoyo). Both expose a `7/8 Length` tab at 25in that
**neither product sells**, and both claim 28in at Full where straight's Full is 27in. Inseam is also
flat across XS-XL in every chart, which cannot be right.

---

## 13. Tooling debt this workflow depends on

Three things make a second page harder than it should be. Fix them once:

1. **`tools/push_tc_pack.py` is single-page.** `COPY_HANDLE`, `DST_TPL`, `CALL`, `pk_default_tier`
   and the fit fix are constants. Take a config id instead.
2. **The line-ups and gallery roles exist in four hand-maintained copies**: `clx-pack.liquid`
   (~L392-425), `clx-pack-gallery.liquid` (~L34-71, behind `pg_product.id == 7999863226419`),
   `audit/gallery/role_map.json`, and `qa_gallery.py` (~L30-36). Pointed at a different product the
   gallery's role map evaluates to `{}` and every pack falls back to product-order photos, so True
   Classic's slot template silently stops being followed - and the QA cannot catch it because it
   validates against its own copy. `custom.pack_config` is the metafield the snippet is already
   written to prefer: populate it and delete the other three copies.
3. **A fifth, misleading copy:** `audit/pull/` is a point-in-time dump. Its `product.tc-pack.json`
   says `pk_features 'gallery,packpage,guide'` while live says `'...,tcgallery,options'`. Reading
   `audit/pull/` as current state gives the wrong answer - always re-query the theme.

File classification across the two repos, if you need to know what travels: **19 generic,
20 parametric, 46 hardcoded**.
