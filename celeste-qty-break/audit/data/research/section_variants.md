## Option rows that cross products: Length, Leg Silhouette and plus sizes

> Provenance: every number in this section comes from the verified research pass dated **2026-10-08** (live theme `146022301747`, Admin API reads, measured carts under the `CelesteQAbot` UA). Re-pull before building — `audit/pull/` is stale, and the Straight pack's variant count sits on the storefront's 250 cap, so the live page and the Admin API disagree about what exists. Anything marked UNVERIFIED stayed unverified and must not be built on.

---

### 1. The general rule

True Classic has exactly one mechanism for cross-product option rows, and it is **not** a link. A Length or Hem chip is a `<label>` + `<input type="radio">` whose `value` is the **target product handle** and whose `data-product-id` is the target id. There is no `href` anywhere in the row. On `change`, `<product-style>` publishes `onStyleChange` → `product-info.handleStyleChange` → `handleDataUpdateBig` returns a closure → `renderProductInfo({requestUrl, callback})` aborts any in-flight request, serves from a `Map` cache or fetches `GET /products/<target-handle>?section_id=<sectionId>` (plus `&variant=<id>` when a size is already picked), DOM-parses it, and runs a fixed 42-step update array of which **19–20 subtrees are actually replaced** per switch, each via `insertBefore` + hide + `setTimeout(remove, 500)`. Then `history.replaceState` rewrites the URL and `product-style-updated` fires. A JS sentinel set before the click survives it: there is no first-party document request.

That mechanism is seductive and it is the wrong default for Celeste. The decision rule is about **what the shopper is being moved between**, not about how slick the transition is.

**Rule — three tiers, in order. Use the first one that applies.**

| Tier | Condition | Mechanism |
|---|---|---|
| **A. In-place variant swap** | Every option in the row is a value of a real option on the **current** product. | Plain variant swap. No fetch, no splice. |
| **B. In-place fetch-and-splice (the TC port)** | The options are different products, **and** all of: same offer family, same price ladder, same size ladder, a tier-matched sibling exists for every rendered chip, and a build-time-validated family JSON exists. | Section Rendering API fetch + splice, per TC. |
| **C. Navigate** | Anything else — different offer, different price, different size ladder, different fabric, or the shopper's selection cannot be resolved on the target. | A real `<a href>`, visually distinct from chips, with the target's own price and offer label on the tile. |

The reason Tier C is not a downgrade: an in-place splice *asserts* "same garment, different cut, your choices carried over." TC's own build breaks that promise in two measured ways — `keepSize()` matches on `variant.title`, so a 4XL shopper switching to a product that stops at 3XL lands with `data-variant-id=""`, no size checked, "Choose a size." and a disabled ATC reading "Select a Size", while `data-selected-size` is left stale at `4XL`; and pack tier survives only because TC authored a handle per tier, so a 6-Pack shopper switching Length landed on a **Single** with ATC "Sold Out". When nothing carries and the price and the deal both change, an in-place swap with a quiet `replaceState` is a page that silently became a different product. Navigation makes that legible, gives a back button, and keeps the analytics honest.

**Three sub-rules that are not optional.**

1. **Never disable a chip; omit it.** TC never disables: an unavailable sibling is simply absent from the row (the long-sleeve page renders only `[Regular, Tall]` — no Short chip exists), and a family with fewer than two members renders `<product-style style="display:none">` with zero children. Grep of all three rendered TC pages: 0 hits for `disabled|aria-disabled|unavailable|sold-out`. Copy this. It deletes a whole design state.
2. **Never resolve a cross-product target from a frozen variant id.** Resolve at click time from the live Colour + Length selection against the target's own matrix. Celeste's existing `pdp_plus_size_links` is a frozen id and is the proof of why (§4).
3. **Validate every family handle at build time.** TC tolerates a handle created from a pasted URL (`https-www-trueclassictees-com-products-all-black-tall-straight-hem-t-shirt-pack` returns 200; the clean slug 404s). A 404 on a family member yields a chip that fetches nothing and leaves the page half-updated.

**Row geometry and placement** (measured, identical at 1440 and 390 except chip width). One shared wrapper under Size and above Quantity/tiers, same order on both viewports: `display:flex; gap:10px`. Heading `display:flex; justify-content:space-between; align-items:center; height:25px`, label 16px/24px w400 letter-spacing 0.48px with the current value in `<strong>` at w700, compare link 14px/21px underlined. Switch `display:grid; gap:8px; height:39px`, equal-fraction columns. Chips 39px tall, padding 8px 16px, radius 5px, 1px solid; inactive white fill, border `#DDD`, text `#333`, 14px/21px w400; active solid `#333` fill, white text, w700; `transition: color .2s, background-color .2s, border-color .2s`. (TC's `rgb(12,10,9)` / `rgb(219,219,219)` re-mapped onto Celeste's live design system: white, `#333` text, `#DDD` rules, `#244317` green ATC.) Note the active state is a **solid fill**, which differs from the existing Celeste pack-tier tiles — reconcile that deliberately, do not ship both. Wrap the compare-link noun in a span on **every** compare link; TC's Hem link doesn't, so it reads "Compare Hems" at 390 while the Length link truncates to "Compare".

**Compare modal.** One baked image per comparison, labels burned into the artwork — TC's modal has no HTML copy at all beyond a visually-hidden "Close". Scrim `position:fixed; inset:0; z-index:1020; background:rgba(20,20,20,.55); display:grid; align-items:center`. Card `#FFF`, radius 8px, `width:min(620px, 100% - 24px)`, max-height expressed as a vh calc (measured 828px at 900vh, 776.48px at 844vh — it tracks viewport height, do not hard-code 828). Close button 36×36, radius 50%, `rgba(255,255,255,.85)`, `inset:16px 16px auto auto`. `role=dialog`, `aria-modal=true`, `aria-label="<Type> Comparison"`, starts `inert`; Escape closes and restores inert, scrim click closes, card click does not. TC does **not** scroll-lock the body — decide Celeste's lock explicitly, because `body{overflow-x:hidden}` already strands fixed chrome on iOS here.

**Two things from TC not to copy, and one not to trust.** Do not copy the cleanup that removes `.loading` from the *original* label — step 13 has already replaced that node, so the cleanup lands on a discarded element. Do not copy the "cache makes it instant" assumption: a genuine cache hit still blocked the main thread 2371–2903 ms against 5306–5386 ms uncached, still issued a `/search?section_id=recently-viewed-api` request and 96–100 same-origin loads, and the cache is wiped by `responseCache.clear()` on any cart event. And treat as **UNVERIFIED** the observation that the page scrolled to `scrollY 0` after a switch — cause not isolated; run one targeted check before porting, because a scroll jump would be a visible regression on Celeste's long PDP. Also UNVERIFIED: whether any live TC surface sets `data-options-poc="true"` (the branch exists in shipped code; `optionsPoc` read null in all 6 runs).

**QA note:** Playwright's `framenavigated` fires on `replaceState`, so it is useless as the "did it reload?" test. Use a `window` sentinel.

---

### 2. Case A — Length (7/8 vs Full): same product, Tier A

Applies to **STRAIGHT pack** `7999863226419` (UNLISTED, template `tc-pack`, 29 colours, Size XS–XL, $49.95) and **PLUS** `7988999553075` (ACTIVE, `buy-2-get-1-free`, 12 colours, Size 1X–4X, $34.95). Both carry a real `Length` option. Flare and Bootcut do not — see §3.

**Mechanism: Tier A.** A radiogroup, a variant swap, no fetch, no splice, no URL rewrite beyond the normal `?variant=`.

**Carries over:** colour, size, pack tier, scroll position, gallery state. Everything — it is one product.

**Cannot carry over:** combinations that do not exist as variants. Straight is missing 20: Buckskin, Majolica Blue and Tibetan Red have **no Full Length at all**; Fusion Coral has **no 7/8**. Plus is missing 15: **Full Length × 4X exists for no colour**, and Grass Grey Green has no Full Length at all. Separately, the pack product has 270 variants against the storefront's 250 cap, so the live page cannot see Woodsmoke, Buckskin or Iceberg Green in Full Length — split or trim the product under 250 before any resolver is reliable.

**What the UI must therefore do:** gate each chip on the live `(colour, length, size)` triple resolving to a real variant. Omit the chip; never strike it, never dim it. Critically, **"does not exist" is a different state from "sold out"** and must be handled separately: all 531 variants across the four products are `inventoryPolicy CONTINUE`, so `availableForSale` is `true` everywhere, nothing can ever render sold out, and 16 variants are already negative. The pack widget's struck tiles, inert Customize and "N Items Are Out of Stock" are dead code on these products.

**Exact copy.**

| Surface | String |
|---|---|
| Heading | `Length: **7/8 Length**` (bold the current value) |
| Compare link | `Compare <span class="clx-compare-noun">Lengths</span>` → `Compare` at 390 |
| Chips | `7/8 Length` · `Full Length` |
| Chip suppressed, size reason | `Full Length is not offered in 4X.` |
| Chip suppressed, colour reason | `Full Length is not offered in Dawn Brown.` |
| Modal aria-label | `Length Comparison` |

Derive the suppression line from the data, per colour and per size. Do not write "available in 1X–3X" as a blanket string: Grass Grey Green has no Full Length at any size.

**Three data defects that must be fixed before this row ships.**

1. **The live measurement strip is wrong and has two defects, not one.** `.bsc-size-measure` at `sections/shopdev-halara-legging-product-page-new.liquid:1410-1417`, filled by the inline script at 2280–2343. (a) Line 2304 reads the metafield's **static** `default_length` (`'7/8_length'` on both products) and never the shopper's selection. (b) `update()` has no refresh path on a Length change — its click delegate is scoped to `.pdp-size-option-block .pdp-size-btn` while Length lives in `.pdp-length-option-block`, and the `hl:variant-changed` / `variant:change` listeners do not fire on a length click (proven by blanking the strip to a sentinel and switching Length — the sentinel survived, both viewports, both products). Confirmed live: PLUS 1X at Full Length (variant 44935950630963) shows Inseam 25 / Outseam 35.5 where `full_length` holds 28 / 38.5. **Both** must be fixed, and the fix must resolve the bucket from the active Length button mapped onto the chart's own `lengths[].code` with `default_length` as the seed only — never a hard-coded key string.
2. **The compare image and its alt text are not data-derived.** `clx-pack-us-compare-lengths.jpg` and the alt "25-inch inseam vs 27-inch inseam. Full Length is 2 inches longer." are correct **on the pack today** (25 / 27). PLUS is **25 / 28 — a 3-inch step** — so copying the asset verbatim onto the plus page ships a false claim. Plus needs its own render, and `compare_overlay.py` must take its labels from `product_measurements` instead of the module constant `LABELS = (("7/8 Length","25” Inseam"),("Full Length","2” Longer"))`. Note there is **no plus-size ghost style anchor** in `refs/celeste/_style-anchors/` — all four are straight-leg UltraSculpt — so a plus render needs anchors pulled from the plus product's own photos first, or ChatGPT will generate the wrong silhouette.
3. **`pdp_axis_label` drifts:** `'Length'` on pack, `'Inseam'` on plus. Normalise it in the data. A snippet that reads the metafield will title the plus row "Inseam"; a snippet that hard-codes "Length" is the start of the fourth hand-maintained copy of this data.

Also: `snippets/clx-pack-guide.liquid` hard-codes `pg_l78 = '7/8_length'` and `pg_lfull = 'full_length'` at lines 19–20 and `pg_sc.model_fit.title.in` at line 22. That is fine for pack and plus (same dialect) and fatal for flare/boot (§3). The Compare dialog at lines 25–31 sits **outside** the `body_measurements.size > 0` guard at line 32, so it renders unconditionally — gate it on the product actually having a Length option.

**Ship: yes**, for pack and plus, after (1), (2) and (3).

---

### 3. Case B — Leg Silhouette (Straight / Flare / Bootcut): three products, Tier C

**Mechanism: navigate.** Do not build this as a radiogroup, do not splice, and do not place it inside the option-chip wrapper. Build it as a "Shop this cut" block of `<a>` tiles below the ATC, each carrying the target's **own** price and its **own** offer label, each with `aria-label="opens a different product"`. The plus page already uses `aria-label="opens a different length"` on its Capri / Pedal Pusher tiles — reuse that affordance and make it consistent.

Every reason is an asymmetry the research found. None of them can be papered over.

- **Three base prices.** Straight $49.95, Flare $34.95, Bootcut $39.95. No single pack price can be quoted across the row.
- **Two offer families, not one.** Straight, Flare and Plus all run the same **Buy 2, Get 1 Free** product discount and are percentage-identical at 2/3/4/5 units (0% / 33.33% / 25% / 20%), `offer_family = b2g1f`, all in the `buy-2-get-1-free` collection. **Bootcut is different**: `offer_family = volume`, collections `buy-3-for-99` + `offer-volume-break`, a flat 10% at 2 units and 20% from 3 units up (measured identical at 3, 4, 5, 6, 9, 12 and 20). 20% is strictly below the 33.33% a free unit in three costs, so **Bootcut never yields a free legging**. Any tier label, slot-editor affordance or "Save $X" string from the pack widget is false on Bootcut.
- **The 6-Pack Bundle is product-scoped.** `DiscountAutomaticBasic '6-Pack Bundle'`, ACTIVE, `customerGets.items = DiscountProducts ['ultrasculpt-high-rise-pocket-legging-packs']`. $26.65/legging is unreachable on any other handle, forever, until someone creates a second discount. A shared 6-Pack tile across silhouettes quotes a price only Straight can get.
- **Every offer is per-product, so a mixed cart gets ZERO discount.** Measured: 2 Flare + 1 Bootcut, 2 Flare + 1 Plus, 2 Flare + 1 Straight all return full price. **Never build a "mix any 3 across silhouettes" selector.** The honest UI is one cut per cart line group, and the row must not imply otherwise.
- **Bootcut's own on-page offer copy is wrong.** `offer_primary_label = ["Buy 2 Get 1 free"]`, `offer_type = ["buy_x_get_y"]`, `offer_quantity_primary = 3`, `offer_collection` → the dead "Buy 3 for $99" — while the cart returns "Buy 3, Save 20%" ($95.88). Any renderer must read **`offer_family` only**, and the stale metafields must be fixed in the data, not routed around in the theme.
- **Flare is a different fabric composition.** 79% polyester / 21% elastane against 68/32 nylon on the other three, and a near-disjoint palette: 3 of 27 colours shared with Straight, 2 with Bootcut, 2 with Plus. "Same legging, new shape" copy and a shared fabric card would be false. (Correction to an earlier claim: Flare *is* a silhouette, not a fabric line, and the live flare PDP already self-labels UltraSculpt by theme fallback; palette-matched UltraSculpt flares exist — `ultrasculpt-lace-flare` at 88% palette containment, and the Bootcut itself at 85%. If the row matters more than this specific SKU, **re-point the Flare tile at a palette-matched UltraSculpt flare** and most of this asymmetry disappears.)
- **Flare and Bootcut have no Length option.** Colour × Size only (80 and 100 variants). The Length row must **disappear** on those pages, not grey out. `clx-pack.liquid:1036` already handles this generically — `axisOf(/length/i, -1)` returns -1 and the popup Length row self-hides — but the Length **card** inside the Size Guide still renders, and `clx-pack-guide`'s Compare link attaches to `.pdp-length-option-block` so it never appears at all.
- **Flare and Bootcut ship a byte-identical size chart** (3907 B, sha256 `8aad1638…`) that advertises a 7/8 vs Full toggle with distinct inseams (25 / 28) for a length neither product sells. That blob is a **site-wide placeholder shared by 182 of 275 products** across 20 product types including dresses and tank tops — it is not flare's data and it is not boot's data, it is nobody's. Both products also carry a contradictory second metafield `custom.pdp_size_chart_body_measurements` (2 rows, inseam 27, different waist/hip). **Honest UI: collapse their charts to one length and delete the toggle.** Real flare/bootcut garment measurements do not exist in any Celeste source today and must be measured before any inseam is printed for them.
- **Competitor branding is baked in.** All **140 of 140** Bootcut image alts read "Halara UltraSculpt(TM) High Waisted … Bootcut Leggings – `<Colour>`". Plus media index 56 is a fabric card reading "Halara UltraSculpt(TM)"; Flare media index 4 is a comparison card with a column labelled "Halara". This is a hard blocker: surfacing Bootcut in a Celeste gallery surfaces a competitor's brand in alt text and in pixels.
- **Bootcut has zero product-only photos in 140 images** (Flare has one, in Black). Every pack tile and cascade hero for those silhouettes is a new render — 16 Flare + 20 Bootcut on top of Straight's 29 — and per-colour photo sets are **not** pixel-aligned (mask IoU 0.06–0.42), so `recolour_aligned.py` cannot substitute for generation. Budget the hero-plus-library pattern **once per silhouette**; only the fabric-texture stills are reusable across cuts.
- **`clx-pack` renders nothing on Bootcut, silently.** `pk_show = pk_in_scope and pk_eligible` (lines 95–118): the collection test requires `buy-2-get-1-free`, which Bootcut is not in, and the `pk_handles` allowlist is the binding gate in production. The guard closes on the file's last line, so a failed gate emits whitespace — indistinguishable from a failed deploy. And the 3-Pack total is hard-coded BXGY arithmetic (`pk3_total = pk_unit | times: 2`, line 139), with the 6-Pack only half data-driven (`pack_six_price` else `unit × 4`, lines 140–144). The offer decision comes before any code: either teach the widget the volume ladder, or keep Bootcut out of the widget entirely. Adding Bootcut to `buy-2-get-1-free` while it sits in `offer-volume-break` hits the documented stacking trap.

**What carries over on a navigate:** colour **by name, when it exists on the target** — and it usually does, outside Flare: Plus → Bootcut 12/12, Bootcut → Straight 17/20, Straight → Bootcut 17/29 (17/27 as the capped storefront sees it), Flare 2–3 of anything. Size by **letter** within XS–XL. Resolve the target variant at click time from the live selection; never pin a frozen id.

**What cannot carry:** pack tier (no tier siblings exist; the bundle is handle-scoped), length (two of three have no axis), price, offer, and any cart discount if the shopper mixes.

**What the tile shows when the colour is unavailable:** the target's own default image plus a visible line. Black is the only colour present on all four products *and* visible on the live pack page under the variant cap — it is the only safe fallback.

**Exact copy.**

| Surface | String |
|---|---|
| Block heading | `Shop this cut` |
| Tile, Straight | `Straight` · `From $49.95` · `Buy 2, Get 1 Free` |
| Tile, Flare | `Flare` · `From $34.95` · `Buy 2, Get 1 Free` · `Different fabric · 16 colours` |
| Tile, Bootcut | `Bootcut` · `From $39.95` · `Buy 2, 10% off · Buy 3, 20% off` |
| Colour cannot carry | `Dawn Brown isn't offered in Flare — showing Black.` |
| Cross-cart truth, under the block | `Each cut has its own offer. Mixing cuts in one order doesn't combine them.` |
| Tile a11y | `aria-label="opens a different product"` |

**Ship: Flare yes** as a plain "Also in Flare" card with its own price, no colour carry, and no "same legging" framing — or better, re-pointed at a palette-matched UltraSculpt flare. **Bootcut: hold** until the 140 Halara alts are cleaned, the offer metafields are corrected (or the renderer reads `offer_family` only), and the oversell is reconciled (`totalInventory -4`: Carbon/M −1, Black/M −1, Hazelnut Black/M −2, all `CONTINUE`, so it will keep selling and will never show sold out).

---

### 4. Case C — Size 1X–4X: a different product, Tier C by force

The plus product is `7988999553075` (`hl-high-waisted-side-pocket-plus-size-shaping-training-7-8-leggings`, ACTIVE, template `buy-2-get-1-free`, 12 colours, Length [7/8, Full], Size 1X–4X, $34.95, `offer_family b2g1f`).

**Mechanism: navigate — there is no alternative.** There is **zero overlap** between 1X–4X and XS–XL, so nothing on the size axis can carry. And TC's `keepSize()` matches on `variant.title`, which on every Celeste legging is `"7/8 Length / M"`, not `"M"` — a literal port would never match on *any* Celeste switch. If Tier B is ever attempted here, the resolver must match on `selectedOptions` (Size value, then Length value) and degrade to Size-only when the target has no Length axis, with an explicit preserved-size banner rather than TC's silent drop into a no-variant state.

**Carries over:** colour when it exists on the target (11 of 29 from the pack: Black, Dawn Brown, Volcanic Ash, Carbon, Deep Woodland Green, Mood Indigo, Night's Purple, Aura Orange, Evening Red, Grass Grey Green, Iceberg Green; 12 of 12 coming back, one plus-only colour — Hazelnut Black); Length, since both products carry 7/8 and Full.

**Cannot carry:** size (by construction), pack tier, price, and offer parity at 6+.

**Four asymmetries, stated plainly.**

1. **The current link is a frozen variant id and discards everything.** The pack page's 1X href is `?variant=44935950499891` in all three states tested — default, after clicking Full Length, and after selecting Tibetan Red + Full Length. Admin API: `44935950499891 = Deep Woodland Green / 7/8 Length / 1X`; `…532659 = 2X`, `…565427 = 3X`, `…598195 = 4X`, all Deep Woodland Green / 7/8 Length. Colour and length are silently forced. **Fix: resolve the variant client-side from the live Colour + Length against the plus matrix.** Note the plus page emits **no `ProductMatrixJson`** today, so any ported colour-to-variant JS fails silently there until the matrix is added.
2. **18 of 29 pack colours have no plus equivalent**, so the fallback must be documented and visible, not silent. Fall back to Black.
3. **The price gap is 30% down on the single and the pack advantage vanishes.** XL: $49.95 single, or $159.95 / $26.65 per legging in a 6-Pack with compare-at $299.70 and an "Arrives 10/13–10/15 Ships Free" line. 1X: a flat $34.95, no per-unit, no Arrives, no tiers. The plus product has **no `pack_six_price`, no `pack_colour_images`**, and the ACTIVE 6-Pack Bundle is scoped to the pack handle only. **Honest UI: the plus entry point must not inherit the pack price, the per-unit figure or any "Save $171" string.** If the plus page is given the pack widget, ship it without tiers until a matching plus discount exists — tiers without a discount advertise savings the cart will not give. Also note the pack's own sticky bar already misreports (`$49.95` while the price block reads `$159.95`); a plus pack would inherit that defect.
4. **The round trip is broken and re-pointing it is a gated business decision.** The plus page's own `pdp_plus_size_links` point at a **third** product — `7988997029939` "Sculpt High-Rise Pocket Legging" (`hl-everyday-leggings-high-rise-full-length-side-pocket`, ACTIVE, $34.95) — which carries a **conflicting live offer**: `offer_family = pack59`, `pdp_promo_text = "Buy 2 For $59, 4 For $118"`, in the ACTIVE "Offer - 2 for $59" collection. Nothing on the live site links plus → pack. The pack product's copy of the metafield is byte-identical to the regular product's, i.e. inherited by the duplicate and never updated. Re-pointing plus → pack changes which offer that audience sees **and** exposes an UNLISTED page from a live one. Stage it, send the preview URL, and let the owner decide.

**Two more plus-page facts the build has to absorb.** The insertion point is template block `clx_qty_break` at `block_order[9]`, and it is **already occupied** by `{% render 'clx-qty-break' %}` — a 0px `<script>`+`<style>` pair that renders nothing visible. The build is a **swap** of that block's liquid to `clx-pack`, not a fill of an empty slot. (The 0px `div.main-product__block` nearby is the `clx_fit_cue` block, hollow on both pages.) And the plus page's fit cue is **backwards**: "Fits true to size - size up for more compression", contradicting its own size chart; the pack template fixes this via `FIT_FIX` in `push_tc_pack.py`. Fix the copy on plus as part of the build.

**Do not** swap the plus page's theme size-chart modal for `clx-pack-guide`: the guide's table is XS US 0–2 … XL US 16 with no 1X–4X rows. The theme modal is the richer surface here (7 country ladders, IN/CM, Body + Product tabs, How-To-Measure, and two working `button.pdp-size-chart-length-btn` pairs that rerender Product Measurements from Inseam 25 / Outseam 35.5–37.5 across 1X–4X to Inseam 28 / Outseam 38.5–40 across **1X–3X only**). Either feed `clx-pack-guide` from `custom.pdp_size_chart_data` or keep the theme modal and restyle only the trigger tile. Note the Height × Weight fit matrix **does not exist upstream for plus sizes** (`sizeGuideType 0` returns `bodySizeGuide` empty) — if Celeste wants one for 1X–4X it must be authored from the waist/hip table, or omitted. Do not invent it.

**Exact copy.**

| Surface | String |
|---|---|
| Entry point, from XS–XL pages | `Need 1X–4X?` + tiles `1X` `2X` `3X` `4X` |
| Return, from the plus page | `Need XS–XL?` + tiles `XS` `S` `M` `L` `XL` |
| Colour cannot carry | `Tibetan Red isn't offered in 1X–4X — showing Black.` |
| Length cannot carry (4X) | `Full Length is not offered in 4X.` |
| Tile a11y | `aria-label="opens a different product"` |

**Ship: yes**, after client-side variant resolution replaces the frozen ids, `ProductMatrixJson` is emitted on plus, the fit cue is corrected, and the owner signs off on where the return link points.

---

### 5. Prerequisites that gate all three cases

These are not per-row; nothing below should be rebuilt per page.

1. **One family JSON, authored once.** Celeste has no equivalent of TC's `js-pdp-product-context-json` (four arrays — `singles_data_json` 29, `packs_data_json` 19, `families_data_json` 4, `alternative_length_family_data_json` 3 — each member carrying `{id, title, handle, pack_size, url, price_ui, options, media, variants[]}`). Author it as a metaobject or product metafield list, emitted by `clx-pack-boot.liquid`, with build-time handle validation. **Do not hard-code four handles in Liquid** — that is exactly how the pack line-ups, the gallery role map, `role_map.json` and `qa_gallery.py`'s `PRESETS` became four hand-maintained copies of the same data, with 62/62 gallery QA proving only self-consistency.
2. **`custom.pack_config` is set on none of the four products**, so the per-handle `case` block in `clx-pack.liquid` (lines 392–425) is load-bearing. Pick one: populate the metafield everywhere, or keep editing Liquid per page. Mixing them is the failure mode above.
3. **Normalise `pdp_size_chart_data` before writing any renderer.** Two length-code vocabularies (`7/8_length`/`full_length` on pack+plus vs `78`/`full` on flare+boot — and catalogue-wide the pack-type family uses at least ten vocabularies), two country sets (7 vs 4), two `model_fit.title` shapes (object vs string). The live `assets/pdp-size-chart-v2.js` normalises both on purpose; `clx-pack-guide.liquid` does not. Any consumer must branch on **structure** and iterate `lengths[]`, never match a literal code. Also: `pdp-size-chart-v2.js` falls back to a **hard-coded XS–XL table baked into the asset** (lines ~79–91) when the metafield is absent — so a new silhouette shipped without `pdp_size_chart_data` displays another product's measurements **silently**. Treat the metafield as mandatory. Delete the dead `custom.pdp_size_chart_body_measurements` so it cannot be mistaken for truth.
4. **`push_tc_pack.py` deploys one page only** (`COPY_HANDLE`, the `pk_features` string, `DST_TPL = templates/product.tc-pack.json`, and a second independent `default_tier` literal in the boot section). A second run with a different handle silently overwrites the first page's template. Convert to a per-target table of `(handle, destination suffix, features, default tier, fit-cue wording)`. Never use `push_pack.py` for anything but its `--revert` path — it rewrites the **shared** `product.buy-2-get-1-free.json`, which would put the widget back on every B2G1F PDP, the exact change reversed on 2026-10-06.
5. **`price_guard.py` encodes one offer model** (every-3rd-free plus one 6-Pack Bundle, variant ids typed in). Adding a volume-break product makes the scheduled daily guard report confidently wrong numbers.
6. **`clx-pack-gallery.liquid` matches colours by alt substring** (lines 175, 234 — `a.indexOf(n) !== -1`). Bootcut and Plus both carry "Black" **and** "Hazelnut Black", so selecting Black pulls 14 photos from two colourways. Any port needs exact matching. Its role map is also gated behind the literal product id `7999863226419` (line 34) — generalise it to a per-product data file, and give `padOne()` the same `colourPhotos` fallback that `pick()` already has, or desktop loses its even-count pad.
7. **Standing order.** Three of the four products are live, customer-facing pages. Stage on a dev theme or an unlisted copy, send the preview URL, wait for approval. Never publish.

---

### 6. Decision table

| Row | Options | Mechanism | Preserved | Lost | Ship? |
|---|---|---|---|---|---|
| **Length — Straight pack** | 7/8 · Full | **In-place variant swap** (Tier A) | Colour, size, tier, gallery, scroll | Nothing, except 20 non-existent combos (no Full for Buckskin / Majolica Blue / Tibetan Red; no 7/8 for Fusion Coral) | **Yes** — after both measurement-strip defects are fixed and the compare art is data-derived. Trim the product under 250 variants first. |
| **Length — Plus 1X–4X** | 7/8 · Full | **In-place variant swap** (Tier A) | Colour, size at 1X–3X | Full Length at 4X (0 variants, any colour); Full Length for Grass Grey Green | **Yes** — with per-colour/per-size chip suppression, a new 3-inch compare render, plus-size ghost anchors pulled first, and `pdp_axis_label` normalised from "Inseam" to "Length". |
| **Length — Flare / Bootcut** | *none* | **Do not render** | n/a | n/a | **Nothing to ship** — and delete the two-length toggle from their size chart; it advertises a length they do not sell, over placeholder numbers shared with 182 unrelated products. |
| **Leg Silhouette — Straight ↔ Bootcut** | Straight · Bootcut | **Navigate** (Tier C) | Colour by name (17/20 and 17/29), size letter | Tier, price ($49.95 vs $39.95), offer (b2g1f vs volume), length, 6-Pack unit price | **Hold** — blocked on 140/140 Halara alts, the stale `offer_primary_label` / `offer_type` / `offer_quantity_primary`, and `totalInventory -4` under `CONTINUE`. |
| **Leg Silhouette — → Flare** | Flare | **Navigate** (Tier C) | Almost nothing: 2–3 colours of 27 | Colour (effectively), length, fabric parity | **Yes, as a plain "Also in Flare" card** with its own price and no "same legging" framing — or re-point at a palette-matched UltraSculpt flare (`ultrasculpt-lace-flare`, 88% containment) and most of the asymmetry goes away. |
| **Size 1X–4X ↔ XS–XL** | 1X 2X 3X 4X / XS S M L XL | **Navigate** (Tier C, forced) | Colour when present (11/29 out, 12/12 back), Length | Size (zero overlap), tier, price, offer parity at 6+ | **Yes** — after frozen ids are replaced by click-time resolution, `ProductMatrixJson` is emitted on plus, the backwards fit cue is fixed, and the owner decides where the return link points (today it goes to a third product on a conflicting `pack59` offer). |
| **In-place cross-product splice (full TC port)** | any | **Tier B** | Nothing reliably, today | Size (title-match never fires), tier (no siblings), colour (never), offer coherence | **No, not in v1.** Revisit only once all targets share one offer family, one size ladder, and a validated family JSON exists. |
| **"Mix any 3 across silhouettes"** | — | — | — | The entire discount: measured $0 off on every cross-silhouette cart | **Never.** Every Celeste offer is per-product. |