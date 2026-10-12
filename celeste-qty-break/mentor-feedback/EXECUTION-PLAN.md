# Execution plan — mix-and-match pack PDP (acting on Bronny's 10/09 review)

**Companion to:** `2026-10-09-bronny-pack-pdp-review.md`
**Written:** 2026-10-12. All state below was read live from Shopify and the repo, not from memory.
**Prime directive:** customer experience first. Every structural choice below is justified by *taps to purchase* and *moments of doubt removed*, not by implementation convenience.

---

## 0. Research findings that change the shape of this plan

**Most of Bronny's advice is already built.** On 10/10 — the day after the call — a mix-and-match build was staged. Verified in the repo and against the live store:

| Bronny asked for | Status | Evidence |
|---|---|---|
| Rename `3-Pack` → Buy 2 Get 1 Free | **done** | `clx-pack-mixmatch.liquid:223,228` — tiers read `Buy 3 / Get 2 Free`, `Buy 2 / Get 1 Free`, `Singles` |
| Top tier = 5 items, not 6 | **done** | `clx-pk__tierbadge` = "5 items" |
| Slots hold any item, leggings pre-selected | **done** | 3-product curated catalog, leggings default |
| Customize opens a catalog *first*, then size/colour | **done** | sheet title `Choose your item` → product → `← Back`; `clx-pack-mixmatch.js:89,94` |
| Two cheapest items free | **done** | `checkout/mixmatch.mjs` sorts by `cents` ascending, frees `floor(q/5)*2 + floor((q%5)/3)` |
| Everything stays on one URL | **done** | picker renders in-page; no navigation |
| One Function, no stacking | **done** | merged into the live function — `src/cart_lines_discounts_generate_run.graphql:31` reads `_clx_mixmatch`; unmatched lines fall through to the original per-product rule via `remainingLines` |

**What is genuinely missing** — and what this plan covers:

1. **Pre-made bundles are still colour-only legging packs.** `clx-pack-mixmatch.liquid:355–378` defines presets as colour lists (`["Black","Mood Indigo","Hot Fudge"]`) with legging-cascade art. There is no *outfit* preset — the thing Bronny actually described ("I want two sweatshirts to match it").
2. **No imagery for outfit bundles.** Every preset tile and hero points at `clx-pack-us-*pack-*.jpg` — legging cascades only.
3. **The slot catalog is 3 products.** `catalog.json`: the legging, one tank, one short. Bronny said "tops, bottoms, leggings, shorts".
4. **No cart unlock moment.** `clx-pack-mixmatch-cart.js` is 29 lines of transport; nothing announces "you unlocked 2 free items".
5. **Offer strings not propagated** — banner, `Bundle & Save` pill, cross-sell card labels.
6. **The product/template duplication you asked for is half-done and messy** (see §1).

### Live-store facts that constrain the plan

| Finding | Consequence |
|---|---|
| **20 themes exist; Shopify's cap is 20.** | We **cannot create a new theme.** Plan reuses `146288148531` ("UltraSculpt Mix and Match - Review Oct 10", UNPUBLISHED) or frees a slot first. |
| Original pack product `7999863226419` is **UNLISTED**, suffix `tc-pack`. | Safe to leave completely alone — it is the rollback. |
| Working copy `8007036370995` is **ACTIVE and published to Online Store**, handle `ultrasculpt™-high-rise-pocket-legging-packs-working-copy`. | A live, crawlable duplicate with a `™` in the URL. Must be fixed — it works against the brand-SERP effort. |
| Both products sit in `buy-2-get-1-free` (110 products) and `free-item-code-eligible` (309). | The new product must be **pulled out of these**, or legacy rules fight the Function. |
| **11 active `DiscountAutomaticBasic` PRODUCT rules** (`Buy 2 Save 10%`, `3-Pack price`, `6-Pack price`, `6-Pack Bundle`, four `Buy 2 For $59/$69` tiers…). None are Functions. | This is the real source of the discount mess — not the Function. |
| `6-Pack Bundle` targets the pack product **directly** (`DiscountProducts`, min qty 6). | Must not list the new product. |
| `3-Pack price` / `6-Pack price` target collection **`TC ladder - Leggings core` (1 product)**. | Keep the new product out of it. |
| Exactly **one** `DiscountAutomaticApp` is ACTIVE: `Buy 2, Get 1 Free (per product)`, `functionId 01a11024`, `discountClasses: [PRODUCT]`. | Good — one node already owns both rules. |
| `FALLSALE` code: `combinesWith.productDiscounts = true`. | It *does* stack on the Function today ($159.95 → $127.96). Decide deliberately whether that survives. |

---

## 1. Phase 0 — isolation: new product, new template, original untouched

Your explicit requirement. Current state does not satisfy it cleanly: the "working copy" is published, has a `™` in its handle, and shares every collection with the original.

**Do this instead — a clean duplicate:**

1. `productDuplicate` from **`7999863226419`** (the original), `newTitle: "UltraSculpt™ Mix & Match Bundle"`, `includeImages: true`, `newStatus: DRAFT`.
2. Set `handle: ultrasculpt-mix-and-match-bundle` — ASCII only, no `™`.
3. **Remove it from all four inherited collections** (`avada-best-sellers`, `buy-2-get-1-free`, `free-item-code-eligible`; `all` is automatic). This is the single most important step for §2.
4. Duplicate the template: `templates/product.tc-pack.json` → **`templates/product.mm-bundle.json`** in theme `146288148531` only. Set the new product's `templateSuffix = mm-bundle`.
5. Leave `7999863226419` / `tc-pack` **byte-for-byte untouched**. Snapshot both to `celeste-qty-break/mixmatch/baseline/` before anything else and diff at the end.
6. Set the product **UNLISTED** and published to the Online Store — the posture the *original* already uses. Reachable by direct URL so the preview and QA work, but out of search, collections and the sitemap. (The plan first said DRAFT until the gate; that would have blocked every QA step, since a DRAFT product 404s on the storefront.) **Done 2026-10-12** — product `8009188376627`.
7. **Retire the old working copy** `8007036370995` → DRAFT, unpublished. **Done 2026-10-12**; its URL now returns 404 and every source reference was migrated to the new product first.

**Guard:** a `tools/isolation_guard.py` that fails the build if (a) the original product's `templateSuffix`, collections, status or variant prices changed, (b) `templates/product.tc-pack.json` changed in any theme, (c) the new product appears in any discount-targeted collection, (d) the target theme role is `main`. Run it before and after every deploy.

---

## 2. Phase 1 — "everything is a Function"

The flags from the review doc, and how each is closed. The answer is **isolation, not negotiation**: give the new product a clean room where exactly one Function decides every cent.

**Flag — legacy automatics collide with the Function.**
They collide because they're *collection-scoped* and the product is in those collections. Pull the product out (§1.3) and none of the 11 `AutomaticBasic` rules can see it. The Function becomes the only PRODUCT-class discount touching it. Nothing has to be deleted, so every other PDP keeps working.

**Flag — "cheapest two free" is Function arithmetic the PDP must mirror.**
Today the widget computes a preview price in JS and the Function computes the real one in Wasm — two implementations of one rule is how price lies get born. Fix: **one rule, one source**.
- Extract the allocator — *given [(price, qty)], which units are free* — into `checkout/free_allocator.mjs`.
- The Function imports it directly.
- The build step compiles the same module to an asset the widget imports (`clx-free-allocator.js`). No reimplementation in Liquid or inline JS.
- A contract test runs ~200 randomised baskets through both paths and asserts the PDP preview equals the Function output to the cent. This test is a release gate.

**Flag — top-tier unit economics.**
Build `tools/bundle_margin.py`: for every preset and for the worst-case custom bundle, compute revenue after the free items against landed cost, and fail the build under a floor you set. Known inputs: single $49.95, 3-item bundle $99.90, 5 leggings $149.85, mixed 3-item example $79.90. The cheapest-free rule is itself the margin guard — a shopper cannot make the two most expensive items free — but a $29.95 top in the catalog sets the realistic floor, so the floor is a *catalog* decision as much as a pricing one.

**Flag — FALLSALE stacks on top.**
**Decided 2026-10-12: leave it on.** The stack stays (`combinesWith.productDiscounts = true`), so the PDP shows the bundle price *and* the FALLSALE line, as it does today. My recommendation was to turn it off; the call is made, so the work shifts to making the stack legible rather than removing it. Two consequences the build now owns:
- The PDP preview must show the **post-FALLSALE** total, not just the bundle total, or the price block understates what the shopper pays — the allocator gives the bundle price, the code's percentage applies on top of the remainder, and the widget has to render both lines in that order.
- The QA pack needs an explicit FALLSALE case per tier (3-item and 5-item, leggings-only and mixed), because the free items are chosen *before* the code applies and the two interact.

**Flag — eligible products are hardcoded.**
`mixmatch.mjs` has three product GIDs in a `Set`. Replace with a `custom.mm_eligible` product metafield (or a dedicated `mix-and-match-slots` collection) read through the Function's input query, so the catalog is merchandised in the admin and never needs a Wasm redeploy.

**Net result:** one Function, one discount node, one allocator module, zero legacy automatics in scope.

---

## 3. Phase 2 — the slot catalog and the pre-made bundles

422 active products exist (205 Leggings, 21 Shorts, 14 Tank Tops, 12 Bikers, 8 Sports Tops, …). Putting all of them in the picker would destroy the seamlessness Bronny asked for.

**Curate to ~16 SKUs across 4 rails** — "Leggings · Shorts · Tops · Sets" — chosen on three hard criteria: in stock across the full size ladder (incl. 1X–4X, since the PDP sells plus), has clean product photography on the shared grey, and sits above the margin floor from §2. Order each rail best-seller first.

**Pre-made bundles.** These are the default path — the shopper who taps nothing should still be able to buy in one tap.

| # | Tier | Name | Contents | Why it exists |
|---|---|---|---|---|
| 1 | 5-item | **The Everyday Five** *(Best Deal, default)* | 3 leggings (Black, Carbon, Almond Milk) + 2 tanks | Bronny's exact example — "I want two tops to match it" |
| 2 | 5-item | **All-Black Five** | 3 leggings + 1 short + 1 tank, all black | The highest-intent, lowest-decision bundle |
| 3 | 5-item | **Studio to Street** | 2 leggings + 1 short + 2 tanks | Proves the offer isn't just leggings |
| 4 | 3-item | **The Core Three** *(default for tier 2)* | 2 leggings + 1 tank | Entry outfit |
| 5 | 3-item | **Neutrals Three** | 2 leggings (Almond Milk, Buckskin) + 1 tank | Colour-led alternative |
| 6 | any | **Build Your Own** | empty slots | Keeps the existing Custom Pack behaviour |

Each preset is a data object (`products[] + variants[] + tile image + gallery images`) in the product's `custom.mm_presets` metafield — editable without a theme deploy.

---

## 4. Phase 3 — imagery (hero, gallery, tiles)

**Reuse `celeste-pack-hero-kit`.** It is already built for exactly this: True Classic-style invisible-mannequin cascade on warm light grey, driven through your ChatGPT via Claude in Chrome, with `jobs.json`, per-job prompts, retry handling, `tracker.csv` resume, and `tools/fit_to_site.py` + `contact_sheet.py` finishing. 49 jobs defined, all `todo`; `outputs/` is empty. **No fal.ai, no API spend** — it runs on your ChatGPT Plus seat.

What it does **not** cover: every existing job is a legging-only cascade. Outfit bundles need a new job set.

**New job set `phase6_jobs.json` — 20 renders:**

| Asset | Per preset | Spec |
|---|---|---|
| Tile | 1 | square, the pack as a tidy flat-lay/cascade, reads at 96px on mobile |
| Gallery hero | 1 | 2160×2700, ghost-mannequin cascade on `#E8E8E8`, matching the live grey |
| Gallery detail | 1–2 | the outfit worn, or a folded-stack shot echoing the existing Custom Pack tile |

5 outfit presets × 3 + 5 retries ≈ **20 messages**. ChatGPT Plus allows ~18 attachment messages/day → **2 days**, resumable via `tracker.csv`.

**Hard rules, from what's already been learned here:**
- Ship the raw ChatGPT renders — **do not upscale** (upscaling previously resurrected a removed logo and looked worse).
- Source frames must come from Celeste's own product photography in `refs/celeste/`. A Celeste watermark on a frame does not make it owned footage.
- Colourway photos are one shoot recoloured and pixel-aligned — so a cascade can be composited across colours, but **Dawn Brown is a separate shoot** and must not be mixed into an aligned stack.
- Every render passes `tools/fit_to_site.py` so dimensions match the existing gallery exactly; a size mismatch is what makes a gallery jump on mobile.
- Verify no third-party logo survives on any waistband before upload.

**Gallery behaviour:** the hero follows the selected preset. Pick "Studio to Street" and the hero becomes that outfit. This already works for colour packs — it extends to outfits once the assets exist.

---

## 5. Phase 4 — the journey (the part that decides whether this converts)

Measured against **taps to purchase** and **moments of doubt**.

**Landing state — 1 tap to buy.** Page opens on *Buy 3, Get 2 Free* with **The Everyday Five** pre-selected and complete, size defaulted from the size picker. The CTA reads `Add To Cart`, not `Choose your items & sizes`. A shopper who agrees with the default never opens a sheet.

**The free items must be visibly honest.** Cheapest-two-free means the free items *change* as the shopper edits. Doubt is created when a shopper believes the $49.95 legging is free and checkout disagrees. So:
- Label the tier `Buy 3, Get 2 Free — your 2 lowest-priced items`.
- In the bundle summary, strike through the two currently-free lines and tag them `FREE`, live, recomputing on every edit via the shared allocator from §2.
- When an edit changes *which* items are free, animate the `FREE` tag moving. Never let it change silently.

**Customize = catalog first (already built, keep it).** `Customize` → `Choose your item` grid → product → size/colour → `Add` → next slot. `← Back` retains the draft; closing discards. Keep rails collapsed to one row with horizontal scroll so the grid never pushes the CTA below the fold.

**Sizing across categories.** One `My size` control at the top sets every legging slot. Tops and shorts carry their own ladders — default them from the legging size via a mapping table, and badge any slot the shopper has overridden so a manual choice is never silently reset. Untouched slots follow the main size; touched slots don't (this behaviour already exists for leggings — extend it across categories).

**Progress, not a form.** `2 of 5 chosen · 2 free unlocked` under the tiles. Never show a disabled CTA without saying what's missing.

**Cart unlock moment** (Bronny `20:01`). On add, the cart shows `You unlocked 2 free items` with the two free lines marked. If a shopper lands in the cart with 4 of 5 slots, show `Add 1 more — your 2nd item is free` with a one-tap picker. Build it into the existing `hl-bag` drawer — `/cart` already runs 5 incentive schemes and 18–22 exit links against 1 checkout button, so this **replaces** a slot rather than adding a sixth.

**One URL.** Everything above renders in-page. No navigation.

**Offer string, one source.** Put the string in a theme setting / metafield and render it in all four places Bronny named — announcement banner, the `Bundle & Save` pill, cross-sell card labels, and the social/ad copy export. The offer currently lives in four places that drift; this is the chance to stop that.

---

## 6. Phase 5 — QA gates

Extends the existing harness (`celeste-qty-break/audit/harness.py`, CelesteQAbot UA) and the 12 existing discount tests.

1. **Isolation** — original product + `tc-pack` byte-identical; no theme with role `main` touched.
2. **Allocator contract** — ~200 randomised baskets: PDP preview == Function output, to the cent. Release gate.
3. **No legacy leakage** — assert the new product resolves to zero `AutomaticBasic` discounts; assert the Function fires.
4. **Live rule cases** — extend the 7 passing cases to outfit bundles: mixed 5, two independent bundles, 4-item (one free), removal below threshold, and FALLSALE behaviour under the §2 decision.
5. **Margin floor** — every preset and worst-case custom bundle above the floor.
6. **Journey** — taps-to-purchase for the default path (target: 1), 375/390/430/1440px, no horizontal overflow, CTA above the fold on iPhone SE, Escape + focus containment in the sheet.
7. **Imagery** — every asset fits the gallery box; contact sheet reviewed; no third-party logo.
8. **Pre-existing defects not to re-break:** `body{overflow-x:hidden}` strands fixed chrome on iOS; the mobile hero collapses to 0px without the JS `cl-active` class; the capture modal scroll-lock needs `&no_popup=1` in tests.
9. **Analytics** — the inherited `analyticsProcessingAllowed` console error reproduces on the untouched original too; log it, don't claim it fixed.

---

## 7. Phase 6 — approval and publish

Standing order: **never publish a Celeste theme or storefront change without explicit approval.**

Deliverable at the gate: preview URL on theme `146288148531`, a short walkthrough of the default path, the margin table, the QA report, and the named rollback (`celeste-checkout-functions-40` for the Function; `7999863226419` + `tc-pack` untouched for the page). Then you decide. Publishing the theme and switching the product to ACTIVE are two separate approvals.

---

## 8. Sequencing

| Step | Work | Blocked by |
|---|---|---|
| 1 | Isolation guard + baseline snapshot | — |
| 2 | Duplicate product + template; strip collections; retire old working copy | 1 |
| 3 | Extract shared allocator; contract test | — (parallel) |
| 4 | Metafield-driven eligibility; retarget Function | 2, 3 |
| 5 | Curate 16-SKU catalog; define 6 presets; margin pass | 2 |
| 6 | **Imagery run (2 days, ChatGPT Plus)** — start as soon as 5 lands | 5 |
| 7 | Widget: preset data, default-complete bundle, live FREE tags, cross-category sizing | 5 |
| 8 | Cart unlock module | 7 |
| 9 | Offer-string single source across 4 surfaces | 7 |
| 10 | Full QA sweep | 6–9 |
| 11 | Approval gate | 10 |

Step 6 is the long pole and the only one with a daily rate limit — kick it off the moment the preset list is fixed.

---

## 9. Decisions

Answered 2026-10-12:

1. **Theme slot** — reuse `146288148531`. No theme created or deleted; the cap is untouched.
2. **FALLSALE on bundles** — leave the stack on. See §2 for the two consequences this hands the build.
5. **Retire the old working copy** — done. `8007036370995` is DRAFT and unpublished; its URL 404s.

Still open, and both block step 5 (and therefore the imagery run):

3. **Margin floor** per bundle — what number should `bundle_margin.py` enforce? It gates the catalogue as much as the pricing: a $29.95 top in the slot list sets the realistic floor for a five-item bundle.
4. **Preset line-up** — are the six in §3 the right ones, and is "The Everyday Five" the default a shopper lands on?

## 10. Gated steps still to come

Not done, and each needs an explicit go-ahead:

- ~~**Function redeploy.**~~ **Done 2026-10-12** — app version `mm-handover-20261012` is live (previous active `mixmatch-review-20261010` is the immediate rollback; `celeste-checkout-functions-40` remains the older one). Built through the new WSL lane, since Smart App Control blocks javy on Windows. Released with `--allow-updates`, never `--allow-deletes`, so nothing could be removed.

  Verified before release: since the deployed commit `e615219`, the only changed files under `extensions/` are the discount Function's two (`free_allocator.mjs`, `mixmatch.mjs`) — all 13 other extensions byte-identical at source.

  Verified after release: `tools/price_guard.py` full suite, **all pass, 0 failures**, against live carts — the original pack page (3-Pack $99.90, 6-Pack $159.95, +FALLSALE $127.96/$79.92), quantities 4/5/7/9/12, Sculpt Scrunch, and mixed carts. The compiled wasm also freed exactly 2 × $29.95 on `fixture-five.json`.

  Live pricing QA of the new mix-and-match product is now unblocked.
- **Theme publish** and any change to the live page.
