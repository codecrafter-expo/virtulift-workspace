## BLOCKER — two reports are 60 products stale; verify this before reading either

The shop now holds **468 products, not 408**. Every count in the `products`, `variants`, `gallery` and `branding` reports comes from dumps taken before a 60-product import that is already live. Verified via Admin API `query:"handle:hl-*"`:

- **60 products, all DRAFT, all `templateSuffix: buy-2-get-1-free`.**
- Option tuples: **31 × (Color, Length, Size)**, **27 × (Color, `Size Type`, Size)**, 2 × (Title) — the last two are the `vars=0/0` rows in `C:/Users/keita/OneDrive/Desktop/Claude Code/halara-pipeline/_bsc_state.json`, i.e. failed variant creation.
- **7 products exceed 250 variants; max 541.**
- Local ledger nobody opened: `_bsc_state.json` (60 entries, product_ids, variants_made/expected, media_made), `_bsc_halara.json` (2.9 MB source), `_bsc_failed.json` (`[]`). The `bsc` prefix is this journey.

What that overturns:

| Claim | Report | Truth |
|---|---|---|
| "3 MISSING" (#1, #3, #7) | products | All three exist live, DRAFT: #1 `hl-ecocloudful-fabric-high-waisted-plicated-side-pocket-straight-leg-work-pants` gid 7988996767795, 541 var, Color 35 × Size Type 5 × Size 6; #7 `hl-high-waisted-plicated-side-pocket-wide-leg-solid-palazzo-waffle-casual-pants` gid 7988996800563, 442 var; #3 `hl-halara-flex-asymmetric-low-rise-button-zipper-…-10-534` gid 7988996866099, 257 var |
| "**No product anywhere has an option named `Length`. Not one.**" | variants §1 | 31 products have it, e.g. `hl-everyday-leggings-high-rise-full-length-side-pocket` = (Color 29, Length 2, Size 5), 270 var |
| "max 192 variants… none exceed 250… the 250 cap is untested on this theme" | variants §1 | 7 exceed it. The silent failure it predicted (`ProductJson` truncated at `shopdev…:1736`, `findVariant()` → null at `:2181`, tiles greyed by `updateSizeAvailability()` at `:2213`) is a live condition, not a hypothesis |
| "Only 2 products in the whole store have 3 options, both Amazon reference imports" | variants §1 | 58 more |

**New blocker nobody could have flagged:** 27 of the 60 name the third option **`Size Type`**, not `Length`. `sections/shopdev-halara-legging-product-page-new.liquid:1160` is an exact `option_name_lower == 'length'`. Verified `grep -i "size type\|size_type"` across `shopdev-…`, `gs-purchase.liquid`, `pdp-size-picker.liquid`, `hl-bag-line.liquid`, `hl-bag.js`, `hl-quick.js`, `hl-quick-data.liquid` → **zero hits**. So on those 27 products the third dimension renders no selector at all and `findVariant()` silently binds whichever Size Type sorts first. Either rename the option to `Length` on all 27 or widen the gate at `:1160`.

Also: all four I sampled are in `avada-best-sellers` + `all` only — **not** in `buy-2-get-1-free`, so per `shopdev…:19-32` `mf_promo_text` resolves blank and no offer pill renders.

---

## 1. CONTRADICTIONS

**C1 — how hl-drawer fetches the bag.** journey §7e: "the drawer fetches `/cart?view=<view>&sections=main`". drawer §2: full-page fetch, Section Rendering API unavailable. **drawer is right.** `assets/hl-drawer.js:47` `cartUrl()` returns `cfg.cartUrl + '?view=' + cfg.view` with no `&sections=`; `:74` `fetch(cartUrl())`; the file's own header `:9-14` records the measurement `?sections=main → {"main":null}`, full page ≈374 KB. journey's model understates every drawer open by ~374 KB.

**C2 — `assets/hl-chrome.css` selector list.** journey §7d gives 5 selectors; drawer §1d gives 6. **drawer is right** — `:25-29` is `cart-drawer`, `#CartDrawer`, **`.drawer__panel`** (line 27), `.gs-cd-section`, `.gs-cart-drawer`. `.drawer__panel` is generic MasterTheme; any new panel reusing it is `display:none` on every hl-header page.

**C3 — the entire `celeste-pdp-new-styles.liquid` citation set is invalid.** That file is **295 lines**. gallery §2/§6/§7 cite `:385`, `:397`, `:427`, `:441`, `:443-451`, `:537-549`, `:567` — all past EOF. Real locations, verified:
- `.pp-section-{{ section.id }} .pdp-media-item{position:relative}` → **line 193**
- `.pdp-shop-look-trigger--over{position:absolute;left:18px;bottom:18px;z-index:20}` → **193**; `z-index:30` → **199**; mobile `{left:12px;bottom:12px}` → **214**
- `.pdp-zoom-overlay` → **222-224**; its media query → **227**

The substance holds — I confirmed the `<style>` at `:192-195` is **not** gated on `shop_look_enable`, and `.pp-section-{{ section.id }}` is on `sections/shopdev-halara-legging-product-page-new.liquid:182`, an ancestor of `.pdp-image-grid` (`:270`) → `.pdp-media-item` (`:280`). But nobody can navigate from that report.

**C4 — whether `gs-cd-scope` matters on the clone collection.** journey implication 2 frames "new suffix falls to `else → 'gs'`, so gs-cart-drawer renders on it" as a problem to fix at `snippets/gs-cd-scope.liquid:16`. **drawer §1d is right and journey is misleading.** `sections/halara-style-collection-grid.liquid:22-24` renders `hl-header` whenever `template.name == 'collection'` — unconditional on suffix — and `assets/hl-chrome.css:28-29` kills `.gs-cd-section`/`.gs-cart-drawer` under `body:has(.hl-hdr)`. gs-cd is inert on the clone **iff** the clone template uses that grid section. Editing `gs-cd-scope.liquid` is unnecessary and would be a change to shared code.

**C5 — path error.** variants §6B cites `snippets/hl-bag.js:283` for `/^colou?r$/i`. It is `assets/hl-bag.js:283` (content exact). `snippets/hl-bag.js` does not exist.

**C6 — over-claim, not strictly a contradiction.** gallery calls the `product-media-gallery` badge path "already proven… 26 products of real data". `snippets/product-media-gallery.liquid:352` gates the element on `{%- if model_note != blank or model_notes_map != blank -%}`. With 0 of 192 `buy-2-get-1-free` products carrying `model_notes`, it is proven only on the 24 vuori DRAFTs. (The rest of gallery §2B checks out exactly: anchor `.pdp-gallery__main` `position:relative` at `:530` under the literal comment "Anchor for the model note in the corner." at `:529`; badge CSS `:541-559` incl. `pointer-events:none` at `:558`.)

---

## 2. GAPS

### The five named questions

**(a) session flag — half answered.** The key registry is complete and correct; I re-enumerated every `localStorage.(get|set|remove)Item` and every `sessionStorage` site. `hl-journey*` / `hl-bsc*` / `_hl_journey` are genuinely free. (`assets/hl-checkout.js:8` mentions sessionStorage in prose only — no key.) **Unanswered:**
- No server-side write point and no early synchronous read point exists. `layout/theme.liquid:55-64` branches only on `template.suffix` / `request.page_type`; the pre-paint block `:65-90` has no request-derived body hook. So the flag is JS-only, which means **every Liquid branch in the journey is unavailable** — the clone cannot get a different cart template, a different `offer_collection`, or a different `b2g1_group_size`, because all are `{% schema %}` settings resolved per `?view=`.
- **`sections/hl-drawer.liquid:39` publishes `"view"` from `section.settings.cart_view` (schema default `'halara'`, `:77`); `config/settings_data.json` has no `current.sections`; `assets/hl-drawer.js:47` reads `cfg.view` at IIFE time.** There is therefore **no per-session way to make the drawer load a B1G1 cart template.** The only hooks are mutating the `[data-hl-drawer-config]` JSON before the deferred script parses it, or overriding inside `cartUrl()`. Nobody named this.

**(b) badge anchor per gallery — answered for all six**, substance verified; only the line numbers are wrong (C3). One gap inside the answer: `celeste-pdp-new-styles.liquid` contains `.pdp-media-item.is-visible ~ .pdp-media-item.is-visible{display:none !important}`, so in at least one band only the **first** visible tile shows. The "every tile vs `forloop.first`" decision gallery §7 poses is already made by CSS in that band — identify which band before choosing.

**(c) hl-review inputs — answered, correct.** Verified `sections/hl-review.liquid` contains exactly five `<input>` (`:185`,`:186`,`:187` hidden; `:219` pay radio; `:249` coupon text), zero `<select>`, zero `<textarea>`, zero `contenteditable`. Email/name/address must be built.

**(d) BXGY generic over group size — answered, correct.** Every use of `b2g1_group_size`/`b2g1_group` is `sections/hl-bag.liquid:780,781,782,793,794` (arithmetic only) plus schema id `:2372`. Neither `snippets/hl-bag-line.liquid` nor `assets/hl-bag.js` reads it. **Gap inside the answer:** `sections/hl-bag.liquid:1720`'s own comment records that `b2g1_next` derives from `offer_qty`, which is **cart-wide** — one countdown against one divisor. Nobody addressed the mixed B2G1 + B1G1 cart, which the BOGO quick-look makes likely.

**(e) manual collection ORDER — answered, one step unverified.** I confirmed by introspection that 2024-10 `CollectionInput` accepts `products` (fields: `descriptionHtml, handle, id, image, products, ruleSet, templateSuffix, sortOrder, title, metafields, seo, redirectNewHandle`), and that `best-sellers` is `ruleSet:null` / `BEST_SELLING` / 201, `bestsellers` is `MANUAL` / `hl-bestsellers` / 182, `collectionByHandle("best-seller-clone")` → `null`. **Unverified:** that `products:` insertion order becomes position 1..201. Moot while `sortOrder: BEST_SELLING`; resolving check is a 2-product throwaway collection.

### Gaps nobody mapped at all

**G1 — where the free-shipping bar goes, and that it will go stale.** Bag DOM order: `<hl-bag data-hl-bag-root>` `:1202` → `.hl-layout` `:1213` → `.hl-body` `:1214` → trust carousel `:1218` → coupon cards `:1263-1287` → free-shipping text row `:1292`. The existing row is **not** at the top. Put the bar in the drawer chrome instead and it never updates: `assets/hl-drawer.js:70-99` `fill()` replaces only `scroll.innerHTML`; the sole chrome write is `setCount` at `:89-90`, which is already dead — `[data-hl-cart-count]` has exactly one occurrence in the entire theme, that line.

**G2 — `assets/hl-drawer.js` has no idempotence guard.** Verified: zero `window.__` in the file (contrast `assets/justuno-cart-sync.js:15-16`). It also never rebinds on `shopify:section:load`; `root` is captured once at `:31`. Theme-editor section reloads stack a second `window.fetch` wrapper, and the drawer dies in the editor.

**G3 — nothing suppresses `<hl-drawer>` on the confirmation route.** `assets/hl-chrome.css:25-29` and `assets/hl-review.css:212-214` both hide `cart-drawer`/`#CartDrawer`/`.gs-cd-section`; neither mentions `hl-drawer`. Safe today only by `layout/theme.liquid:308`.

**G4 — `coll_view` is never passed by any caller.** All four render sites omit it: `sections/halara-style-collection-grid.liquid:23`, `sections/hl-bag.liquid:1200`, `snippets/hl-pdp-parity.liquid:10`, `layout/theme.liquid:180`. So `snippets/hl-header.liquid:48` always resolves `'canvas-sidebar'`. The collection report treats the `?view=` append as configurable; it is not without editing the snippet or adding the param at all four sites.

**G5 — two ACTIVE non-gymshark products sit on `gs-pdp`:** `everyday-seamless-leggings-copy` ("UltraSculpt Everyday Seamless Leggings") and `power-regular-leggings-black-aw23`. This is the real source of the unreconciled 238-vs-240 count (`_catalog.txt` is 240 rows, no header; the agents filtered by vendor, not handle). `snippets/gs-purchase.liquid:107-136` cannot represent a third option, and `gs-cd-scope` sends `product.gs-pdp` to `'gs'` with no hl-header. Neither is currently in `best-sellers`, but any membership edit must exclude them.

**G6 — `sections/cart-drawer.liquid:127` renders the meter inside `{%- unless gs_cd_scope -%}` (`:36`).** So on `cart.halara` the meter is rendered *and* invisible (hl-chrome kills the container). "Reuse the meter" looks cheaper than it is.

---

## 3. RISK REGISTER (severity-ranked; each with the precise guard)

| # | Leak | File:line | Guard |
|---|---|---|---|
| S1 | hl-drawer already opens for **everyone** on every add, every non-cart page | `layout/theme.liquid:308-310`; `assets/hl-drawer.js:145-157` (fetch), `:158-166` (XHR), `:135` (`cart-drawer:open`) | Wrap `{%- section 'hl-drawer' -%}` in the scope condition (also drops the fetch/XHR patches and 4 asset requests from unscoped pages) **or** early-return in `open()` at `:104`. The Liquid option is itself a change to unscoped traffic — decide deliberately |
| S2 | Third `window.fetch` wrapper | `assets/hl-drawer.js:145-157`, `:158-166`; `assets/justuno-cart-sync.js:89-108` | Named `window.__` flag before wrapping; copy `justuno-cart-sync.js:15-16` |
| S3 | Duplicate Klaviyo `Started Checkout` | `assets/hl-address.js:112` `$event_id = cart.token + '-' + cart.item_count`, fired from `:187` and `:296` | Drop the `item_count` component **and** add a module-level `sent` flag. The BOGO add changes `item_count` by design, so this fires on the happy path |
| S4 | Spin-wheel opens 5 s into the clone landing page, `setInert`s siblings of `#clc-capture` | `snippets/celeste-capture.liquid:604` (`includePaths` has `/collections`), `:95-98` (`timer`/5000/minPV 1), `:160` (maxWidth 767) — all verified | Add the clone path to `excludePaths` at `:603` |
| S5 | `/cart` bag goes stale after a quick-look add | `assets/hl-quick.js:344-345` dispatch `hl:cart-added`/`hl:cart-changed`; **`assets/hl-bag.js` has zero `hl:cart` listeners** (verified). The comment at `hl-quick.js:343` "any bag on the page re-renders" is false | Add a scoped `hl:cart-changed → rerender()` listener in `hl-bag.js` |
| S6 | Nav rewrites the clone URL to `?view=canvas-sidebar` → wrong template | `snippets/hl-header.liquid:120, 150, 155, 181` (each `!= 'bestsellers'`); **`:151` child links have no exemption at all** | Extend the exemption, or pass `coll_view: 'none'` at all four render sites (see G4) |
| S7 | Router owns cart-link clicks site-wide (window capture, beats `gs-cart-drawer.js:143-149` and `theme.js:2685`) | `snippets/hl-bag-router.liquid:68-75`; bar made visible **only** at `:102-109` `showBar`, called from `afterAdd` `:117`; `:141` is the error path | Early-return in `showBar` only. Leaves `bumpBadges()` `:87-91`, `cart:updated` `:115`, `hl:pdp:added` `:120` byte-identical; `reserve()` `:94-97` self-neutralises while `bar.hidden` |
| S8 | Free-shipping basis silently changes | `sections/hl-bag.liquid:678` `cart.items_subtotal_price` vs `snippets/cart-progress-meter.liquid:70,74` `cart.total_price` | Do not render the meter inside hl-bag; build the bar on `items_subtotal_price` |
| S9 | Coupon strip/re-attach cross-talk across the three pages | `assets/hl-bag.js:725-740` strips CELESTE codes on every bag load; `assets/hl-review.js:314-327` re-attaches | Namespace, or scope `bootCoupon()` by the journey flag |
| S10 | Enabling the meter turns it on for `cart.purple-legacy` and the 5 theme-scope keys | `config/settings_data.json` has **zero** `cart_progress` keys (verified) → schema defaults `false` | Never flip the global; render a journey-scoped bar |
| S11 | Pills/tiles push the shopper out of the journey | `sections/hl-coll-extras.liquid:47-55` (verified `?view=`/`&view=` append from `pill_view`); `sections/cl-category-image-bar.liquid:62-70` | Set `pill_view: 'none'` in the clone template and audit all 8 `pill_bs*` links |
| S12 | Card links strip journey scope on swatch/size click | `sections/halara-style-collection-grid.liquid:978, 982, 1253, 1259, 1321` (`:1321` has no `?variant=`), JSON `url` at `:972`, `updateProductLinks` at `:3228` | Append in all six; note the `?`-present vs `?`-absent cases |

---

## 4. The 10-product match — now resolved, except one

The `hl-*` import settles the three that were open. Screenshot-vs-store discriminators are no longer needed for these:

- **#1 — RESOLVED, was MISSING, now exists.** `hl-ecocloudful-fabric-high-waisted-plicated-side-pocket-straight-leg-work-pants`, gid 7988996767795, DRAFT, `buy-2-get-1-free`, 541 var, `Color 35 × Size Type 5 × Size 6`, title "Flex™ DayStretch High Waisted Pocket **Straight Leg** Work Pants". This also kills the `atelier-flare-pant` alternative — and note the report's proposed discriminator (price + badge) could never have worked: both candidates are $39.95 (`atelier-flare-pant` gid 7847390412851, ACTIVE, `tov` "Flex™ DayStretch High Waisted Pocket Work **Flare** Pants"). The discriminator was always the hem.
- **#7 — RESOLVED.** `hl-high-waisted-plicated-side-pocket-wide-leg-solid-palazzo-waffle-casual-pants`, gid 7988996800563, DRAFT, 442 var, `Color 32 × Size Type 6 × Size 7`, title "Flex™ High Waisted Pocket Wide Leg Waffle Work Pants". The pre-existing `celeste-high-waisted-plicated-side-pocket-wide-leg-micro-waffle-work-pants-1` (ACTIVE, `buy-2-get-1-free`, **$39.95**, `tov` "Flex™ High Waisted Body Sculpt Waist-Slimming Pocket Wide Leg **Micro** Waffle Work Pants") is a different SKU — the report never mentioned it, and it would have been a plausible false match on price + template + garment class.
- **#3 — RESOLVED.** `hl-halara-flex-asymmetric-low-rise-button-zipper-…-10-534`, gid 7988996866099, DRAFT, 257 var, `Color 14 × Size Type 5 × Size 7`. (Independently, the MISSING verdict was sound: no store `tov` contains "Asymmetric" on a jean/pant; `low-rise-baggy-jean` is $54.95 and correctly ruled out.)

Still **UNCERTAIN**, one check each:

- **#5 — which of four now renders.** The report's own join key does not disambiguate: `ultrasculpt-everyday-legging-b2g1f-49-95` ($49.95, Color 25) and `seamless-scrunch-legging-image-test` ($49.95, Color 6) carry **byte-identical** `pdp_title_override` "UltraSculpt™ High Waisted Tummy Control Pocket Shaping Training Leggings"; `lamour-ultrasculpt-…-training-leggings` ($44.95, Color 25) has **no** `tov`; and `hl-everyday-leggings-high-rise-full-length-side-pocket` (gid 7988997029939, DRAFT, 270 var, Color 29 × **Length 2** × Size 5) now carries the same title. **Single check:** the colour-swatch count on the screenshot card — 29 (the new `hl-` one) / 25 / 6.
- **#2 — near-clone.** `celeste-ultrasculpt™-…-copy` gid 7930575224883, ACTIVE, $39.95, **Color 18 × Size 6** vs the chosen `celeste-socinched-…` gid 7844806524979, ACTIVE, $39.95, **Color 21 × Size 5**. Same price, same title stem. **Single check:** size-option count on the card, 5 vs 6.
- **#4, #6, #8, #9, #10** — `tov` matches are unique; no outstanding check. (#4's `atelier-mid-rise-flare` `tov` "Flex™ DayStretch **Mid Rise** Side Zipper Pocket Work Flare Pants" is distinct from `atelier-flare-pant`'s "…**High Waisted**…" — verified, so the #1/#4 pair does not collide.)

Two further facts the reports assert that I re-verified and that **hold**: `shop.resourceLimits` = `maxProductOptions 3`, `maxProductVariants 2048`; and `templates/collection.best-seller-clone.json` does not exist, `grep -rn "best-seller-clone"` across the theme returns nothing, and `grep -rn "within:"` returns nothing.