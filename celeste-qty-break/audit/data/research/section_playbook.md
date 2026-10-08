## Standing rules (apply to every stage; no stage overrides them)

| Rule | What it means in practice |
|---|---|
| **Never publish a theme** | No stage in this playbook publishes. Build on a copy product + its own template, push to the DEV theme (`146164154419`), send a preview URL, wait for the owner to say the words. `tools/push_stage.py` re-queries `themes(roles:[MAIN])` at run time and aborts if the target is live; `tools/push_tc_pack.py` and `tools/upload_pack_assets.py` refuse a MAIN target unless `--i-know-this-is-live` is passed, which is **only** passed after owner approval. `tools/push_pack.py` is a landmine: it rewrites the shared `templates/product.buy-2-get-1-free.json`, i.e. puts the widget back on every B2G1F PDP. Use it for nothing except its `--revert` path. |
| **CelesteQAbot on every store request** | Any script that touches `celestelamour.com` or `5k20rb-1r.myshopify.com` starts with `import celeste_qa_ua  # noqa: F401`. `audit/harness.py`, `tools/price_guard.py` and all `audit/**/qa_*.py` already do. curl/`requests` one-offs append `(compatible; CelesteQAbot/1.0; +https://celestelamour.com/robots.txt)` to the UA. `trueclassictees.com` and `halara.com` need no tag. |
| **`python`, never `python3`** | `python3` on this machine is a Store alias stub that prints an error and exits 0, so a `python3` step looks like it passed and did nothing. |
| **Exclude The Bronx from analytics** | Any session / CVR / ATC number quoted in a stage report uses `WHERE human_or_bot_session = 'human' AND session_city != 'The Bronx'`. Bronx is the owner's own traffic (~33% of human sessions, 0 orders). |
| **ASCII scripts, UTF-8 stdout** | Write audit scripts ASCII-only; `set PYTHONIOENCODING=utf-8` before any run that prints non-ASCII. Never nest backticks in a workflow script. |
| **Never read `audit/pull/` as current state** | It is a point-in-time dump and is already stale (its `product.tc-pack.json` lacks `tcgallery,options` that live actually has). Re-pull with `tools/pull_theme_files.py` or query the Admin API. |
| **Source of truth for the widget** | `tools/push_tc_pack.py` reads `theme/snippets/clx-pack.liquid`. Every `audit/patch_v*.py` writes `theme/snippets/clx-pack.next.liquid`. They are byte-identical today (md5 `5ae6e10f0ef4cbe855b4a44b34b6cbdb`); if they ever diverge, the deployed file is `clx-pack.liquid`. Decide and diff before Stage 3. |
| **Theme ids** | LIVE `146022301747` (published, role MAIN). DEV `146164154419` (unpublished). The store has a 20-theme cap - do not create a theme per product. |

Repo root for every command below: `C:\Users\keita\OneDrive\Desktop\celeste-qty-break`. Read `PACK-README.md`, `PACK-GALLERY-PLAN.md` and `audit/MERGE-NOTES.md` once before Stage 0.

---

## Stage 0 - Pick the product and decide whether it qualifies

**Need before you start:** the product URL the owner gave you. Nothing else.

**Run**

```powershell
cd C:\Users\keita\OneDrive\Desktop\celeste-qty-break
set PYTHONIOENCODING=utf-8

# 0a. product shape, options, variant count, template, status, metafields
#     (write a throwaway probe modelled on the two files it produces)
python audit\qualify_product.py <handle>          # TO BE CREATED - see spec below

# 0b. what offer the product is REALLY in (discounts, not metafield copy)
python tools\offer_inventory.py                  # writes OFFER-INVENTORY.md
python tools\audit_offer_family.py               # offer_family vs collection truth
```

`audit/qualify_product.py` is **TO BE CREATED**. It must emit the same two shapes the existing audit already relies on - `audit/data/silhouette_products.json` (options, variant count, template suffix, status, price, collections, totalInventory, inventoryPolicy, media count + alt text) and `audit/data/silhouette_metafields.json` (`custom.pdp_size_chart_data`, `offer_family`, `pack_six_price`, `pack_colour_images`, `pack_config`, `pdp_axis_label`, `pdp_axis_order`, `pdp_variant_matrix`, `pdp_plus_size_links`) - using the read-only Admin helper:

```python
import os, sys
sys.path.insert(0, os.path.join(os.path.expanduser("~"), "OneDrive", "Desktop", "celeste-pdp-rebuild", "tools"))
from shopify_api import gql
```

**Qualification gate - all eight must be answered in writing before Stage 1**

| # | Check | Pass condition | Known failures |
|---|---|---|---|
| 1 | **Offer family** | `custom.offer_family` matches real collection membership *and* an ACTIVE discount exists | Bootcut `7844806590515` is `volume` (collections `offer-volume-break` + `buy-3-for-99`) while its `offer_primary_label` still says "Buy 2 Get 1 free" and `offer_collection` points at the dead `buy-3-for-99`. Fix the data before building. |
| 2 | **Widget gate** | product is in `buy-2-get-1-free` **and** its handle will be in `pk_handles` | `clx-pack.liquid` L95-101 (collection) AND L103-116 (handle allowlist) are ANDed at L117-120; a failure emits whitespace only - indistinguishable from a failed deploy. Bootcut fails the collection test. |
| 3 | **Variant count < 250** | Liquid/storefront cap | The straight pack has 270 variants; the live page cannot see Woodsmoke, Buckskin or Iceberg Green in Full Length. Split or trim under 250 *before* any switcher work. |
| 4 | **Length axis** | present (`7/8`/`Full`) or explicitly absent | Flare `7847409844275` and Bootcut `7844806590515` are Color x Size only. `clx-pack-guide.liquid` L209 attaches Compare to `.pdp-length-option-block`, which does not exist there. |
| 5 | **Size ladder width** | 4-5 chips | `clx-pack-options.liquid` L51-53 forces one row (`grid-auto-flow: column`). 4 (1X-4X) and 5 (XS-XL) are measured safe. 7+ chips or long labels like `2X (20W/22W)` must be re-measured. |
| 6 | **Size-chart metafield present** | `custom.pdp_size_chart_data` exists and is product-specific | `assets/pdp-size-chart-v2.js` L79-91 bakes a hard-coded XS-XL fallback table; a product with no metafield silently shows those numbers. 182 of 275 products share one placeholder blob (sha256 `8aad1638...`) - treat that blob as "no data". |
| 7 | **Photo supply** | at least one product-only (ghost-able) frame per colour, or budget a render | Bootcut: 0 product-only frames in 140 images. Flare: 1 in 113. Straight pack: 4 ghost frames in 211. |
| 8 | **Brand contamination** | zero "Halara" in alt text or baked into pixels | All 140 Bootcut alts read "Halara UltraSculpt(TM) ...". Plus media index 56 is a "Halara UltraSculpt" fabric card; Flare media index 4 is a "Regular vs Halara" comparison card. Hard blocker - clean before any gallery wiring. |

**Artifact:** `audit/data/<product-key>_qualify.json` plus a one-page verdict in `PACK-README.md`: QUALIFIES / QUALIFIES AFTER DATA FIX / DOES NOT QUALIFY, with the failing checks named.

**Gate:** checks 1, 2, 3, 6 and 8 must be PASS or have a named data-fix task with an owner. Checks 4, 5, 7 may be "accepted with a variation" and recorded. Worked verdicts as of 2026-10-08: **STRAIGHT pack** (`7999863226419`) qualifies, variant cap is its open item. **PLUS** (`7988999553075`, 1X-4X, `$34.95`, ACTIVE) qualifies as a second pack build - same offer family, same length codes, 4 size chips - subject to its own blockers in Stage 2. **FLARE** does not qualify as a pack build (no Length axis, 3 of 27 colour overlap, different fabric composition 79/21 vs 68/32). **BOOTCUT** does not qualify until its offer family is resolved (volume break, never a free legging, and 20% at qty 3 is strictly worse than every tier label the widget renders).

---

## Stage 1 - Audit the source product and the competitor page

**Need before you start:** Stage 0 verdict. The competitor reference URLs. Playwright installed in the active venv.

**Run**

```powershell
# 1a. add a harness site key for the new product (edit audit\harness.py URLS)
#     keys exist today: tc1 tc3 tc6 (True Classic), pk / pk_live, us / us_live, sc / sc_live
#     Celeste keys MUST carry ?preview_theme_id=146164154419&no_popup=1 for dev, bare + &no_popup=1 for live
python -c "import sys; sys.path.insert(0,'audit'); import harness as H; print(sorted(H.URLS))"

# 1b. the competitor option rows, measured (the reference build already done)
python audit\probe_tc_switchers.py
python audit\probe_tc_switchers2.py
python audit\probe_tc_switchers3.py

# 1c. the competitor gallery slot template
python audit\gallery\g01_discover.py <tc-handle> d ""
python audit\gallery\build_tc_media.py

# 1d. the size-chart source of truth (halara.com needs no QA tag)
python audit\adv_sizechart_probe.py
```

**Competitor facts already measured - do not re-derive**

- A True Classic Length or Hem chip is a `<label>` + `<input type="radio">` with **no href**, whose `value` is a *different product handle* and whose `data-product-id` is that product's id. `ProductStyles` publishes `onStyleChange` -> `product-info.handleStyleChange` -> `renderProductInfo()` -> `fetch('/products/<target-handle>?section_id=<host sectionId>')`, plus `&variant=<id>` whenever a size is already selected. No first-party document request fires; a JS sentinel set before the click is still alive after it. `history.replaceState` then rewrites the URL (twice per click) on a standalone PDP only.
- The update is `handleDataUpdateBig`: a fixed 42-step array of which 19-20 replacements actually execute per switch, each via `HTMLUpdateUtility.viewTransition` (insertBefore, hide, `setTimeout(remove, 500)`).
- `renderProductInfo` caches parsed HTML in a Map keyed by full request URL and aborts the in-flight request. A cache hit is **not** instant and **not** network-free: it still blocks the main thread 2371-2903 ms and issues a `/search?section_id=recently-viewed-api` request plus 96-100 same-origin loads. It saves ~3.5 s of a ~5.4 s switch. `responseCache.clear()` fires on any cart mutation.
- `keepSize()` matches `variant.title === data-selected-size` **exactly**. On a miss the fetch carries no `&variant=`, the page lands with `data-variant-id=""`, no size radio checked, "Choose a size." and a disabled "Select a Size" ATC - and `data-selected-size` is left stale. TC gets away with it because its products have one option; **every Celeste legging has Size plus (on Straight and Plus) Length, so `variant.title` is `"7/8 / M"` and a literal port never matches.**
- Chips are never disabled. An unavailable sibling is omitted; a family with <2 members renders `<product-style style="display:none">` with zero children. The switch does not gate on availability - the shopper can land on Sold Out.
- Row contract: wrapper `display:flex; gap:10px`; heading `display:flex; justify-content:space-between; align-items:center; gap:12px; height:25px`; label `16px/24px` weight 400, letter-spacing `0.48px`, current value in `<strong>` weight 700; compare link `14px/21px` underlined, right; switch `display:grid; gap:8px; height:39px`, equal-fraction columns. Chips: 39px tall, padding `8px 16px`, radius 5px, 1px solid; inactive `#FFF` / border `rgb(219,219,219)` / text `rgb(12,10,9)` / 400; active solid fill `rgb(12,10,9)` / white / 700; transition `color/background-color/border-color .2s`. Re-map to Celeste's live system: `rgb(12,10,9)` -> `#333`, `rgb(219,219,219)` -> `#DDD`, green ATC `#244317`.
- Compare modal: one baked image with the labels burned in - the entire modal's innerText is "Close". Scrim `position:fixed; inset:0; z-index:1020; background rgba(20,20,20,0.55); display:grid; align-items:center`. Card `#FFF`, radius 8px, `width: min(620px, 100% - 24px)`, max-height viewport-driven (828px at 900vh, 776.48px at 844vh - express as `vh`/`calc`, do not hard-code). Close button 36x36, radius 50%, `rgba(255,255,255,0.85)`, `inset: 16px 16px auto auto`. `role=dialog`, `aria-modal=true`, starts `inert`; Escape and scrim click close; card click does not. **TC never scroll-locks the body - decide Celeste's lock deliberately**, given the recorded `body{overflow-x:hidden}` iOS fixed-chrome trap.
- Row order, identical at 1440 and 390 on a pack page: CustomPack, Size, Length, Hem, Quantity, Colors, Form. Length and Hem share one `.js-your-cut-selector` wrapper (`display:flex; gap:20px; margin-bottom:20px`) between Size and Quantity.
- The family data ships as inline JSON: `<script type="application/json" class="js-pdp-product-context-json">` with `singles_data_json`, `packs_data_json`, `families_data_json`, `alternative_length_family_data_json`, `bundle_products_data_json`, `video_data`; each member `{id,title,handle,pack_size,url,price_ui,options,media,variants[]}`. **Celeste has no equivalent.**
- Two TC data defects not to copy: the Tall 6-pack target handle is `https-www-trueclassictees-com-products-all-black-tall-straight-hem-t-shirt-pack` (a handle made from a pasted URL), and the Hem compare link has no `<span class="liquid-pdp__compare-link-title">`, so it still reads "Compare Hems" at 390 while Length truncates to "Compare".
- `https://www.trueclassictees.com/products/classic-crew-neck-tee` is **404**. The single-with-both-rows reference is `black-short-classic-crew-neck`, and on it the Hem row is the `display:none` empty case - so the 6-pack, not the single, is the 3-row example.
- UNVERIFIED: a `scrollY 0` reset was observed after a switch but the cause was not isolated. Check it once before porting - a scroll jump would be a visible regression on Celeste's long PDP.
- UNVERIFIED: whether any live TC page sets `data-options-poc="true"`. The `renderOptionsPocLength()` branch exists in shipped code but was never observed active.

**Size-chart source facts**

- `GET https://api-proxy.halara.com/mall-goods-rest/api/v1/sizeChart?productId=<spuId>&bodyInseam=<group>&productInseam=<group>` is public (no auth, plain curl). The envelope double-wraps: `body.data.data`.
- `productInseam` (not `bodyInseam`) selects the garment rows and needs an **exact, case-sensitive** `sizeGroup[].groupName`. Any unmatched value - the visible label, wrong case, empty, omitted - returns the product's default group with HTTP 200 and `code 0`. **Always assert `sizeGroup[].currentChoose` / `productSizeGroup[].currentChoose` landed on the group you asked for**, and enumerate valid group names from an unparameterised call first.
- `GET /mall-goods-rest/api/v1/goodsDetail/sizeMeasurements?productId=` is the better single source: all group x size rows in cm and in, one call.
- The height x weight fit matrix is per-product and incomplete: bootcut source `303582` ships 5 length rows x 11 weight columns with 5 of 55 cells blank per unit and **no Ultra Tall row** although Ultra Tall is selectable; the flare source `190546` ships 3 rows; **the plus-size source `187337` ships no matrix at all** (`bodySizeGuide`, `inBodySizeGuideSort`, `cmBodySizeGuideSort` all empty). There is nothing to port to a 1X-4X page - derive it from the waist/hip table or omit it.
- Tab 3 ("What's My Size?") is a body-measurement capture form backed by `POST /mall-rest/api/v2/rec/sizeRecommend` and `/userInformation/getUserBodySizeInfo`. Not portable statically. Ship tab 1 only or the tab bar is a dead control.
- Halara A/B-serves two builds (CSS-module hashes vs Tailwind utilities, sometimes one tab). Re-pull tooling must key on `button[aria-haspopup=listbox]`, `button[aria-pressed]`, real `<table>` and text - class-based locators time out intermittently.
- Halara's own rendering: tables are real `<table>`, `border-collapse: collapse`, 12px Mukta, `th` background `#F6F6F6`, `td` `#FFF`, both `#121212` with `border-bottom: 1px solid #DDDDDD`, padding `0 16px`, every row 32px, **no zebra striping**. First column pinned 90px; everything else `table-layout:auto`. The 11-column matrix is 978.8px in a 357px wrapper at 390 - a ~2.7x horizontal scroll inside an already-scrolling sheet. Unit toggle slider is `#244317`, the same green as Celeste's live ATC.

**Celeste's own chart state - correcting the usual premise**

`custom.pdp_size_chart_data` exists and parses on all four silhouettes (pack 4370 B, plus 3687 B, flare 3907 B, boot 3907 B) with complete `body_measurements` and `product_measurements` matching each product's Size option. The XS+S-only data people point at is the **separate, dead** `custom.pdp_size_chart_body_measurements` (118 B, flare + boot only), which the renderer never reads because `json_metafield` wins in `resolveSizeChartConfig()` (`assets/pdp-size-chart-v2.js` L59-73). Delete it so it is not mistaken for truth. The real divergence is two structural dialects: pack+plus use `'7/8_length'`/`'full_length'`, 7 country ladders, `model_fit.title` as `{in,cm}`; flare+boot use `'full'`/`'78'`, 4 ladders, `model_fit.title` as a plain string plus `model_title`/`measure_title`/`model_fit.models[]`. `pdp-size-chart-v2.js` normalises both on purpose; **`snippets/clx-pack-guide.liquid` does not** (see Stage 7). Length codes are per-product data, not a property of the dialect - the pack-type family alone uses 10+ vocabularies across 63 products - so any consumer must iterate `lengths[]` and branch on structure, never match a literal code.

**Artifact:** `audit/data/research/<product-key>_*.json` (DOM + computed styles at 1440 and 390), `audit/data/research/halara_sizechart_<pid>.json`, and screenshots under `audit/shots/research/`.

**Gate:** the new harness site key opens at both viewports with `Shopify.theme.id` equal to `146164154419` (dev) or `146022301747` (live) - `harness.open()` refuses a Celeste page on any other theme. The size-chart pull asserts `currentChoose` per group. Nothing in this stage writes to Shopify.

---

## Stage 2 - Decide the pack ladder and price it

**Need before you start:** Stage 0 check 1 answered; `OFFER-INVENTORY.md` fresh from Stage 0.

**Run**

```powershell
python tools\offer_inventory.py                 # families + ladders from ACTIVE discounts
python tools\render_offer_preview.py            # what each tier will SAY, per product
python tools\set_pack_price.py                  # DRY RUN: the top-up arithmetic
python tools\price_guard.py --quick             # real carts, CelesteQAbot, never checks out
```

**The arithmetic the widget currently assumes, and where it is wrong**

- `theme/snippets/clx-pack.liquid` **L139** `assign pk3_total = pk_unit | times: 2` - hard-coded Buy-2-Get-1. **HARDCODED.**
- **L140-144**: the 6-Pack reads `custom.pack_six_price` when set, else `unit x 4`. Half data-driven. The plus product has no `pack_six_price` key at all.
- The only ACTIVE pack discount is `DiscountAutomaticBasic "6-Pack Bundle"`, `-$39.85` at minimum quantity 6, scoped to `products:[ultrasculpt-high-rise-pocket-legging-packs]`. **No other product can ever reach $26.65/unit.** A shared 6-Pack tile across products quotes a price only Straight can get.
- `tools/set_pack_price.py` `TARGETS` is a hard-coded `(handle, gid, target)` list and the tool refuses to size a bundle for a product outside the B2G1F family. **HARDCODED - add a row, do not edit the existing one.** Read its INCIDENT header before any `--write`: a hand-sized version of this discount once stacked with the combining B2G1F Function and sold six-packs for $60.19 for ~4h. Never size it to the full gap; only to the top-up the tool computes.
- `tools/price_guard.py`: variant ids typed at **L22-24** (`US`, `SC`, `PK`), and `expected()` at **L62-66** encodes exactly one offer model (every-3rd-free plus one 6-Pack Bundle per order). **HARDCODED.** It does read the page's own `data-six-price` at L86, which is the pattern to extend. Adding a product with a different discount family makes the daily scheduled guard report confident wrong numbers.
- Offers are strictly **per product**. A cart mixing silhouettes (2 Flare + 1 Bootcut, 2 Flare + 1 Straight) gets **zero** discount - any "mix any 3 across silhouettes" selector would charge full price. Measured.
- Two offers across the family, not three: Straight and Flare and Plus are percentage-identical at 2/3/4/5 units (0%, 33.33%, 25%, 20%); Straight diverges only at 6+ because of the stacking 6-Pack Bundle (46.63%). Bootcut is the odd one: 10% at 2, flat 20% from 3 up, measured identical at 3,4,5,6,9,12,20 units - it never yields a free legging.
- UNVERIFIED and must be re-checked in a real cart before quoting any new ladder: the account's 24 automatic discount nodes show the B2G1F `DiscountAutomaticBxgy` on collection `300378325043` as **EXPIRED** with no `DiscountAutomaticApp` node anywhere. Listing queries lie here - the live behaviour is a Function. Prove it with `tools/price_guard.py`, not the admin.

**Artifact:** a ladder decision row appended to `OFFER-FAMILY-AUDIT.md`: product, offer family, tier set, per-tier total, per-unit, compare-at, the discount object that grants it, and the cart proof line from `price_guard.py`.

**Gate:** `python tools\price_guard.py --quick` exits 0, with every tier total derived at run time from `/products/<handle>.js` and the widget root's `data-six-price` - not typed. If the product has no discount that matches the tier labels, **stop**: do not render tiers. Rendering a tier without a matching discount advertises savings the cart will not give.

---

## Stage 3 - Create the copy product + template

**Need before you start:** Stage 2 gate green. A decision on whether the page is a copy product (preferred: UNLISTED, like `7999863226419`) or the live product (gated change under the no-publish order - three of the four silhouette PDPs are live customer-facing).

**Run**

```powershell
# 3a. confirm live theme state - never trust audit\pull\
python tools\pull_theme_files.py 146022301747 templates\product.tc-pack.json templates\product.buy-2-get-1-free.json snippets\clx-pack.liquid

# 3b. keep dev mirroring live outside the pack page
python tools\sync_dev_from_live.py sections/shopdev-halara-legging-product-page-new.liquid
python tools\sync_dev_from_live.py sections/shopdev-halara-legging-product-page-new.liquid --write

# 3c. deploy the widget + its own template to DEV (dry run first)
python tools\push_tc_pack.py 146164154419
python tools\push_tc_pack.py 146164154419 --write
```

**What `push_tc_pack.py` writes** (and nothing else): `snippets/clx-pack.liquid`, `snippets/clx-pack-gallery.liquid`, `snippets/clx-pack-guide.liquid`, `snippets/clx-pack-tcgallery.liquid`, `snippets/clx-pack-options.liquid`, `sections/clx-pack-boot.liquid`, `templates/product.tc-pack.json`. It **reads** `templates/product.buy-2-get-1-free.json` and never writes it.

**HARDCODED to UltraSculpt - parameterise before the second product**

| File | Line | Literal | Required change |
|---|---|---|---|
| `tools/push_tc_pack.py` | L36 | `COPY_HANDLE = "ultrasculpt-high-rise-pocket-legging-packs"` | a per-target table |
| `tools/push_tc_pack.py` | L37 | `CALL` with `pk_features: 'gallery,packpage,guide,tcgallery,options', pk_default_tier: 6` | per-target features + tier |
| `tools/push_tc_pack.py` | L27 | `DST_TPL = "templates/product.tc-pack.json"` | per-target suffix, e.g. `product.tc-pack-plus.json` |
| `tools/push_tc_pack.py` | L70 | boot section setting `{"default_tier": "6"}` | **second, independent** copy of the tier - drifts from L37 and flashes the Singles gallery before the pack's photos |
| `tools/push_tc_pack.py` | FIT_FIX | `("size up for more compression", "size down for more compression")` | applied on the tc-pack template only; the live plus page still says "size up", which contradicts its own size chart |

As written, a second run with a different `COPY_HANDLE` **overwrites `product.tc-pack.json` and silently repoints the first page.** The required change is a module-level `TARGETS` table of `(handle, dst_template, features, default_tier, fit_cue)` plus a `--target <key>` argument - **TO BE CREATED** inside `tools/push_tc_pack.py`.

**Template insertion point - corrected.** There is no empty slot. `templates/product.buy-2-get-1-free.json` and `templates/product.tc-pack.json` carry the same 33-block `block_order` with the same block ids. The insertion point is block **`clx_qty_break`** at `block_order[9]` (DOM child [8] of `.m-product-info--wrapper`, between the size block and `add_to_bag`). On a B2G1F page it renders `{% render 'clx-qty-break', qb_section_id: section.id, qb_product: selected_product %}`; the pack page's `.clx-pk` comes from the **same block id** rendering `clx-pack` instead. It is a **replacement, not a fill**. Nothing visible is lost - the existing render is inert on the plus page today (no `[id^="clx-qb-"]` host, no `.volume-tiers`). The empty 0px `div.main-product__block` at child [7] is the `clx_fit_cue` block, equally empty on both pages, and is **not** the widget's position.

**Two more coupling facts.** (a) `clx-pack.liquid` L1005-1012 reads `ProductJson-<sid>`, `ProductOptionsJson-<sid>` and `ProductMatrixJson-<sid>`, emitted at L1948/1951/1963 of `sections/shopdev-halara-legging-product-page-new.liquid`; L1029 hides itself and returns when `VARIANTS` is empty. Any new template must keep that section as its main product section - the failure mode is an invisible widget, not an error. (b) `theme/snippets/clx-qty-break.liquid` L197-198 stands down for any `template_suffix` containing `'pack'`, so give every new pack template a suffix containing `pack` and the two widgets can never both render. `tools/render_offer_preview.py` L49 uses the same substring rule.

**Variant matrix:** only rebuild when the variant count demands it (>250). `pdp_variant_matrix` exists on the pack product only; plus (96), flare (80) and bootcut (100) do not need it. `clx-pack.liquid` L1018 has a 50%-overlap guard so a cross-wired matrix is ignored, not trusted. When you do need it:

```powershell
python tools\fix_variant_matrix.py <PRODUCT_ID>
python tools\fix_variant_matrix.py <PRODUCT_ID> --write
```

Always by product id - `bsc_matrix.py` scopes itself to `handle:hl-*`, so a product duplicated out of that family inherits the source's matrix and is never corrected by any scheduled run.

**Static check:** `tools/validate_snippet.py` **cannot validate `clx-pack.liquid`** - it defaults to `clx-qty-break`, stubs only `{{ qb_sid | json }}`, and its four invariants (L91-98) name the pack handle and `qb_` guards. Extend it or skip it knowingly.

**Artifact:** `templates/product.<suffix>.json` on theme `146164154419`, plus `backup/` copies written by the push tool, plus the read-back MD5 lines from the run log.

**Gate:** the dry run prints exactly the seven intended filenames and no others; the `--write` run's read-back MD5s match what was sent; the new preview URL renders `.clx-pk` markup (grep the HTML for `clx-pk-`; the pack PDP has 143 hits, a non-rendering page has 0). The live theme is untouched - re-run `python tools\pull_theme_files.py 146022301747 templates\product.tc-pack.json` and confirm the checksum is unchanged.

---

## Stage 4 - Colour and preset configuration

**Need before you start:** the product's real colour list from Stage 0; the owner's curated pack line-ups, if any.

**Decide one of two paths and record it.** Mixing them is how four copies of this data came about.

**Path A (recommended): the metafield.** `clx-pack.liquid` L382-385 already *prefers* `pk_p.metafields.custom.pack_config.value.presets / presets6 / custom_image / custom_image6`. **`custom.pack_config` is set on none of the four products**, which is why the per-handle `case pk_p.handle` fallback at L392-425 (34 lines naming UltraSculpt and Scrunch colours plus 24 `clx-pack-us-*`/`sc-*` asset names) is load-bearing. Write the metafield per product with a new tool, **TO BE CREATED: `tools/set_pack_config.py`** (dry run by default, `--write`, read-back), and the snippet needs no edit per page.

**Path B: keep adding `case` branches.** Every new product means a Liquid edit, a new patch script, and a redeploy.

```powershell
python tools\set_pack_config.py <handle>            # TO BE CREATED - dry run
python tools\set_pack_config.py <handle> --write
```

**If you configure nothing:** `autoPresets()` at L1140-1155 builds a "Top Seller" plus triples from the colour list with `img: ''`. That is genuinely generic - a new product gets working tiers and tiles with zero snippet edits, just without pack photography. This makes a staged rollout possible: wire the page in Stage 3, add images in Stage 5. Note the consequence for the gallery: `hero?` is 0 for every auto-derived preset, so the slot count drops by one (see Stage 6).

**Colour rules for a cross-product build**

- Do not reuse the Straight line-ups on another product. `6-Pack: Black, Carbon, Mood Indigo, Hot Fudge, Volcanic Ash, Almond Milk` and `Chocolate Torte, Hot Fudge, Thick Earthy Brown, Dawn Brown, Buckskin, Almond Milk` name colours the plus product does not carry (11 of 29 overlap; `Hazelnut Black` is plus-only).
- Colour carry-over across products: Plus -> Bootcut 12/12, Bootcut -> Straight 17/20, Straight -> Bootcut 17/29. Flare is the outlier (2-3 of 12-27). Carry the colour when it exists on the target, fall back when it does not. **Black is the only colour that both survives every switch and is fully visible on the live pack page** (the 270-variant cap hides Woodsmoke, Buckskin and Iceberg Green in Full Length), so Black is the only safe cross-product default.
- Missing combinations are a distinct state from sold out. 35 combinations do not exist: Straight has no Full Length for Buckskin / Majolica Blue / Tibetan Red and no 7/8 for Fusion Coral; **Plus has no Full Length 4X for any colour** and no Full Length at all for Grass Grey Green. Flare and Bootcut: 0 missing.
- Nothing is sold out anywhere - all 531 variants across the four products are `inventoryPolicy CONTINUE` and `availableForSale: true`, so the widget's struck tiles, inert Customize and "N Items Are Out of Stock" are **dead code** on these products, and every silhouette oversells silently (16 variants already negative; Bootcut `totalInventory -4`). Do not spend design time on sold-out states; do add the missing-combination state.
- Colour hexes: sample from product photos, never from the store swatch map. It is wrong for at least Woodsmoke (`#2C2D30`) and Carbon (`#263640`). Keep `hex` plus `hex_source` (a photo-position provenance string) per colour.

**Artifact:** `custom.pack_config` on the product (Path A) or a new `case` branch in `clx-pack.liquid` (Path B), plus a colour table in `PACK-README.md` with hex + provenance and the missing-combination list.

**Gate:** the dev page renders the intended number of tier tiles and colour tiles; every preset's colour list is a subset of the product's live colour option values (a preset naming an unoffered colour blanks both `hero` and `image` in `mapPresets`, silently); and the missing-combination set from Stage 0 check is represented in the UI as unavailable-not-soldout.

---

## Stage 5 - The image kit round trip through ChatGPT

**Need before you start:** Stage 4 colour table. The kit at `C:\Users\keita\OneDrive\Desktop\celeste-pack-hero-kit` (`START-HERE.md`, `RUNBOOK-FOR-CLAUDE.md`, `docs/WHY-AND-HOW.md`, `helpers/chatgpt-helpers.js`). ChatGPT Plus in Chrome with the extension.

**Division of labour - the rule that makes this auditable.** ChatGPT makes **garment pixels only**. Every word, number, line and icon is composited locally. `tools/compare_overlay.py` and `tools/callout_overlay.py` render text in headless Chromium (`set_content` -> `await document.fonts.ready` -> `SystemExit('web fonts did not load')` -> `page.screenshot(clip)`), so an unstyled-text render hard-fails instead of shipping. All 16 setup prompts ban text; every phase's `qc.every_image[0]` is "no text, letters, logos or marks anywhere". Two caveats: `tools/make_tiles.py` and `tools/contact_sheet.py` draw preview/QC text with PIL and `make_tiles.font()` L66-70 **silently falls back** to `ImageFont.load_default()` on a missing `C:/Windows/Fonts` TTF; and `.clx-pk__custom-brand` / `.clx-pk__custom-label` / `.clx-pk__tile-edit` are live DOM text from `clx-pack.liquid` L1278 in `"Clx Pk Sans", system-ui, ...`, which degrades silently. `tools/label_overlay.py`, named in `phase3_jobs.json` as `label_overlay_spec.tool`, **was never written**; `callout_overlay.py` shipped instead and reads no JSON at all, so the spec and the shipped pixels can diverge without warning.

**How many images you need**

```
slots(preset) = hero? + 1 (c1 front) + 1 (DETAILS) + body(N) + fabric?
  N = uniq(colours).length
  body(1)=4  body(2)=5  body(3)=5  body(N>=4)=N-1
  desktop only (>=1024px): one pad photo from ['full','back','profile','crop','front2']
                           inserted before the fabric card when (slots + fabric) is odd
```

`hero?` is 1 only when the preset carries a `hero` or `image` - 0 for every auto-derived preset. `fabric?` is 1 whenever `CFG.fabric` resolves to a node not already in the list. `body(N)` is a **ceiling**: each slot is dropped when `pick()` finds no unused photo. Measured shipped totals - desktop 8 (N=1), 10 (N=2, N=3, N=6); mobile 8, 9, 9, 9. The formula does not describe Customize/Custom Pack (which uses `bundleList`) or Singles.

Generation demand, verified: **one unique hero per pack plus a per-silhouette shared library**, plus extra unique on-model shots for any pack that introduces a new colourway. The Celeste pack page is 13 galleries / 118 slots backed by 35 distinct images - 13 heroes, 15 reused library photos covering 50 slots, 7 missing generation jobs covering 55 slots. **The library does not carry across products**: Straight/Plus/Flare/Bootcut hold 235/95/113/140 media, the 7/8-vs-Full comparison is meaningless where there is no Length option, and 1X-4X needs a different model. Only fabric-texture stills reuse. Budget hero-plus-library **once per product**.

**Run - the kit cycle**

```powershell
cd C:\Users\keita\OneDrive\Desktop\celeste-pack-hero-kit

# 5a. classify every missing image: local (free) or chatgpt (quota)
python tools\recolour_aligned.py                 # local recolour where two colourways are ONE photograph

# 5b. build the manifest + prompts for the phase
python tools\build_phase5.py                     # pattern to copy; writes <phase>_jobs.json + prompts/

# 5c. pack the hand-off zip
python tools\build_kit_zip.py <phase>_jobs.json  # TO BE CREATED

# 5d. after the ChatGPT run: shape, tile, overlay
python tools\fit_to_site.py
python tools\make_tiles.py
python tools\compare_overlay.py
python tools\callout_overlay.py
python tools\contact_sheet.py
```

**Zip anatomy.** A phase zip is `<phase>-START-HERE.md` + `RUNBOOK-FOR-CLAUDE.md` + `<phase>_jobs.json` + pre-rendered `prompts/*.txt` + `refs/` + `helpers/chatgpt-helpers.js` + `outputs/_README.txt`. The exact invariant across all three existing zips is the **prompts** set: the zip's `prompts/` equals the declared `setup_prompt_file` + `prompt_file` values one-to-one (12/12, 73/73, 54/54). For refs the relation is one-directional containment: `union(setup_attach, attach)` is a **subset** of the packed `refs/` - 7 files are packed in the base and phase3 zips while referenced by no job and no prompt. So the builder must derive `refs/` as `union(setup_attach, attach, qc.colour_refs)` **plus an explicit extra-payload manifest**, validate every attached path exists on disk, and treat zip-only refs as intentional. (`phase3_jobs.json` attaches refs through that third field, `jobs[].qc.colour_refs`, one entry of which is a malformed path ending `" (heroqc ROI)"` - validate.)

`tools/build_kit_zip.py` is **TO BE CREATED** and must be committed to the repo. The phase-5 zip was built by `zip5.py`, a throwaway that lives only in session temp scratch (`...\scratchpad\zip5.py`) and can be purged; re-running its list logic reproduces the shipped 42 entries exactly. All three zips carry the Python-zipfile fingerprint (`external_attr=0x81b60000`), so hand-zipping is ruled out, but the builders for the base and phase-3 zips did not survive - UNVERIFIED which scripts made them. The committed version must take the phase jobs JSON as an argument, assert no missing file, prefix every path with `celeste-pack-hero-kit/`, `testzip()`-verify, and make `packaging.include_tools_when` explicit: **the phase-5 zip ships no `tools/` and no `docs/`, so its operator cannot finish anything locally.**

**Quota maths.** `jobs.json` sets `max_files_per_message = 8`; ChatGPT Plus allows roughly 18 attachment messages per day; phase 1 needed 19 and spilled to a second day. The builder must compute messages-with-attachments, split days, and mark text-only jobs as free. Local jobs (`recolour_aligned.py`) never consume quota - classify every missing image as `generator: 'local' | 'chatgpt'` first.

**HARDCODED to UltraSculpt in the kit**

| File | Literal | Required change |
|---|---|---|
| `tools/callout_overlay.py` | `# P3-CAL-01 (1024 x 1536)` then `POINTS = {'waist':(440,330),'pocket':(206,505),'seam':(366,445),'gusset':(362,600)}`, plus `LABELS`, `FABRIC_ROWS`, `COMPOSITION ('68% Nylon','32% Elastane')` | pixel literals valid for exactly one render; on any other base the leader lines point at nothing. Carry `feature_points` in the job keyed to the render they were measured on and rescale from a measured bbox |
| `tools/compare_overlay.py` | `W,H = 1200,1222`; `TOP,FULL_H = 377,541`; `CX = (395,805)`; `HEADLINE = 'Find Your Length.'`; `LABELS = (('7/8 Length','25" Inseam'),('Full Length','2" Longer'))`; `SystemExit` unless the pair has an empty gap column and the right garment ends lower | canvas, centres, headline, labels and dash pattern into the job's overlay spec; **compute the delta from `product_measurements`** - pack is 2in (25/27), plus and flare and boot are 3in (25/28) |
| `tools/recolour_aligned.py` | `VA_HEX = '#49494D'`; refuses below 60% identical pixels | test pixel alignment of two colourways **first**. Per-colour sets are not aligned recolours: garment-mask IoU between colourways is 0.06-0.42 (bootcut Carbon vs Black 0.384, pack Black vs Dawn Brown 0.098). Budget per-colour render work |
| `tools/finish_p3.py` | literal colour list `('black','hot-fudge')`, bags `('3','6')`, `clx-pack-us-*` names, and an absolute path into another project folder | per-target |
| `refs/celeste/_style-anchors/` | exactly four files, all `ultrasculpt-*-ghost` | **a plus / flare / bootcut run must first pull ghost anchors from that product's own photos, or the generated silhouette will be the straight-leg UltraSculpt** |
| both overlay tools | fetch woff2 from `fonts.gstatic.com` at render time, `SystemExit` if it does not load | no offline path. Add a local font fallback or accept the network dependency |
| `jobs.json` schema | `product` is free text (`'ultrasculpt'`/`'scrunch'`/`'both'`) with no Shopify product id outside a prose string; nothing encodes a size range or a silhouette axis | add `product_id`, `size_range`, `silhouette` |

Reference addressing today is bare repeated relative paths - `refs/celeste/ultrasculpt/carbon__front.png` appears verbatim in four manifests. The generalised schema in `audit/data/research/imagekit.json` introduces ref ids and three forms (`ref:`, `colour:<Name>/<role>`, `out:<job id>`) with a resolver that fails loudly on a missing file. Naming convention: `refs/celeste/<product-key>/<colour-slug>__<role>.<ext>`.

**Operator loop in Chrome.** Inject `helpers/chatgpt-helpers.js`, assert it returns `installed v4`, and assert `grab()` resolves before trusting a batch. The helper is pinned to ChatGPT's DOM and has already broken once (v3 only knew `/backend-api/estuary/content` URLs; v4 handles `blob:` object URLs with alt `Generated image N`). Results land in Downloads via `window.__CL.arm`. Re-verify the helper first on every new kit.

**Artifact:** `celeste-pack-hero-kit\<phase>_jobs.json`, `prompts/`, a committed `celeste-pack-hero-kit-<phase>.zip`, `outputs/final/`, `outputs/tiles/`, `outputs/gallery/`, `tracker.csv`, `outputs/contact-sheet.png`.

**Gate:** `contact_sheet.py` shows no wrong colour, no wrong order and no mismatched background tone; every generated base passes `qc.every_image` (no text, letters, logos or marks); both overlay tools exited 0 (meaning the web font loaded); and the uploaded file names match what the gallery snippet expects - which is Stage 6's problem.

---

## Stage 6 - Gallery wiring

**Need before you start:** Stage 5 outputs in `celeste-pack-hero-kit\outputs\gallery\` and `outputs\tiles\`.

**Run**

```powershell
cd C:\Users\keita\OneDrive\Desktop\celeste-qty-break
python ..\celeste-pack-hero-kit\tools\make_tiles.py       # if not already run
python tools\make_heroes.py                               # gallery-size pack photos
python tools\upload_pack_assets.py 146164154419 --write            # tiles
python tools\upload_pack_assets.py 146164154419 --gallery --write  # gallery photos
python audit\gallery\qa_gallery.py --baseline             # BEFORE the gallery snippet goes on
python audit\gallery\qa_gallery.py
python audit\gallery\qa_tcgallery.py
```

**HARDCODED to UltraSculpt**

| File | Line | Literal | Required change |
|---|---|---|---|
| `theme/snippets/clx-pack-gallery.liquid` | **L34** | `{%- if pg_product.id == 7999863226419 %}` wrapping L35-63 (29 colours x 6 media ids) | make the role map a per-product data file keyed by product id/handle. It gates **which photo fills each slot**, not the slot template - with `roles={}` the TC slot order and count still hold, because `pick()` (L182-191) falls back to `colourPhotos(c)` for every role. What is lost: per-slot semantics (slots fill in product order, worst on the 1-colour template where five role slots become that colour's next five photos) |
| `theme/snippets/clx-pack-gallery.liquid` | L197-206 | `padOne()` reads `ROLES` with **no `colourPhotos` fallback** | give it the same fallback `pick()` has. Without it the desktop even-count pad fails: observed 10 -> 9 slots, leaving a half-empty last row. Desktop only |
| `theme/snippets/clx-pack-gallery.liquid` | L66-72 | `details` and `fabric` are the assets `clx-pack-us-details.jpg`, `clx-pack-us-fabric-card-*.jpg`, rendered **outside** the id gate | per-product assets, or the wrong product shows UltraSculpt's fabric card |
| `theme/snippets/clx-pack-gallery.liquid` | **L175, L234** | colour matched by alt **substring**: `a.indexOf(n) !== -1` with `norm()` lowercasing | **exact match required.** Bootcut and Plus both have `Black` and `Hazelnut Black` (7 photos each), so selecting Black pulls 14 photos from two colourways |
| `tools/upload_pack_assets.py` | L18 | `--gallery` globs `clx-pack-us-*` only; read-back is `filenames:["assets/clx-pack-*"] first:100` | 51 pack assets exist today; a second product's ~30 assets push past the 100-file read-back page and its `us-`-prefixed glob skips them entirely |
| `audit/gallery/role_map.json` + `role_map.snippet.txt` | whole file | a **second hand-maintained copy** of the snippet's data | generate both from product media with **TO BE CREATED `tools/build_role_map.py`**. Regenerating one without the other produces passing tests on a broken page |
| `audit/gallery/qa_gallery.py` | L30-36 | `PRESETS = {3: [["Black","Mood Indigo","Hot Fudge"], ...], 6: [...]}` re-typed | read presets from the page or from `pack_config`. 62/62 gallery QA green proves the page matches the script's copy of the data, not that the data is right |

`theme/snippets/clx-pack-tcgallery.liquid` (170 lines) and `theme/sections/clx-pack-boot.liquid` (35 lines) are **fully product-agnostic** and transfer unchanged - every selector is keyed on `{{ pg_sid }}` / `#pdp-media-grid-{{ pg_sid }}`; grep finds no handles, product ids or colour names. Boot's only input is a `default_tier` schema setting, which is the second copy of the tier literal flagged in Stage 3.

**Photography grammar that does transfer:** every catalogue photo on all four products is 2414x2800 (ratio 0.862) with corner background within a few RGB points ((215,219,222) / (213,217,220) / (211,215,218) / (217,221,224)), 7-11 photos per colour. A shared gallery template and a shared cascade background work. Only the ghost sources are missing.

**Artifact:** `assets/clx-pack-*` on theme `146164154419` with read-back MD5s all matching, a regenerated role map, `audit/data/gallery/qa_*.json`.

**Gate:** `qa_gallery.py` compares against a `--baseline` taken **before** the snippet was wired, and must report: every colour's Singles gallery unchanged; each pack's visible ids equal to the TC slot template with the pack photo first and loaded at full size; the 1 -> 3 -> 6 -> 3 -> 1 tier walk returning to the theme's own colour set; `?pack=6` never painting Singles photos first (the sampler is installed before any page script); 40 random size/length clicks never showing a non-pack set. Plus `qa_tcgallery.py` green at 1440 (two 608px columns, 69x87 rail, one 4:5 527px photo, 20x60 arrows) and 390 (full-bleed, first two photos paired at 195px, 244px strip, 4px progress bar, no thumbnails).

---

## Stage 7 - The TC option rows and popups

**Need before you start:** Stage 1 measurements. Stage 6 green. A decision on whether this product gets a cross-product row at all.

### 7a. Size / Length rows (within one product)

`theme/snippets/clx-pack-options.liquid` ports TC's heading row and chips. Generic parts of `clx-pack.liquid` that help: L1032-1036 discovers axes by regex (`axisOf(/colou?r/i, 0)`, `axisOf(/length/i, -1)`, `axisOf(/size/i, AXES-1)`), so `LA = -1` self-hides the popup Length row on a product with no Length axis.

- **HARDCODED:** `clx-pack-options.liquid` L51-53 (`grid-auto-flow: column !important; grid-auto-columns: minmax(0, 1fr) !important`) is tuned to 4-5 chips. Keep `qa_options.py` L164's no-clipped-label check in any new QA set.
- **Metafield drift:** `custom.pdp_axis_label` is `Length` on pack but `Inseam` on plus (both have `pdp_size_axis_name = 'Length'`). Flare and bootcut have **no** `pdp_axis_label`, `pdp_size_order`, `pdp_us_size_map` or `pdp_axis_order` at all. Porting `clx-pack-options.liquid` renames "Inseam" to "Length:" unless the snippet reads `pdp_axis_label` or the metafield is changed deliberately. Pick one and write it down.
- The plus page's Length row currently mixes option buttons with cross-product links in one grid: `7/8 Length`, `Full Length`, then `a.bsc-tile--link` "Capri" and "Pedal Pusher" (aria-labelled "opens a different length"). Decide whether those stay inline or move into the compare popup as separate silhouettes.

### 7b. Size Guide and Compare popup

`theme/snippets/clx-pack-guide.liquid` - **the single most likely silent failure on reuse.**

| Line | Literal | What breaks |
|---|---|---|
| L19-20 | `assign pg_l78 = '7/8_length'` / `assign pg_lfull = 'full_length'` | on flare/boot (`'78'`/`'full'`) every lookup resolves to nil |
| L22 | `pg_sc.model_fit.title.in` | flare/boot store `model_fit.title` as a plain **string**; the model line renders blank |
| L23 | `pg_sc.product_measurements.first.measurements` | always XS - the Length card never reflects the chosen size |
| L25-31 | the Compare dialog with `clx-pack-us-compare-lengths.jpg` and alt `"25-inch inseam vs 27-inch inseam. Full Length is 2 inches longer."` | sits **outside** the L32 guard, so it renders unconditionally. Correct on the pack (25/27). Wrong on plus (25/28 = 3in). Inapplicable on flare/boot (no Length option) |
| L32 | `if pg_sc and pg_sc.body_measurements.size > 0` | the only guard, and it **passes** for all four |
| L209 | `addCompare` targets `.pdp-length-option-block` | never attaches on a product with no Length option |

The failure mode is the dangerous one: the dialog opens and throws nothing. Size letters (XS S M L XL) and US conversions still render because `row.size` and `row.country_sizes.US` do not depend on the length keys. What goes blank is **every measurement** - 20 waist/hip in+cm values, both inseam numbers (the Length rows collapse to a bare `"″ inseam"`), and the model line (`"Fits true to size · "` with nothing after). It reads as a complete, intentional size guide with the numbers missing. Fix: resolve every bucket from the chart's own `lengths[].code`, branch on `typeof model_fit.title`, drive the compare labels and alt text from `product_measurements`, and gate the whole Compare control on the product actually having a Length option.

Keep the one pattern worth keeping: the pack guide shows **both** lengths' inseams side by side in one Length card, which is why it is the only surface on the page that states the delta correctly.

**The live measurement strip is broken and must be fixed here, not worked around.** `.bsc-size-measure` is a hidden `<button data-size-chart-open>` at `sections/shopdev-halara-legging-product-page-new.liquid` L1410-1417 with two empty spans `[data-bsc-measure-body]` / `[data-bsc-measure-product]`, filled by the inline script at L2280-2343 (writes at L2326-2327). **Two defects, both required:**

1. L2304 `var want = String(cfg.default_length || 'default').trim().replace(/\s+/g, '_').toLowerCase();` reads the metafield's static `default_length` (`'7/8_length'` on pack and plus, which itself diverges from the section's legacy `default_length` of `'full'`) and never the shopper's selected Length.
2. `update()` never re-runs on a Length change: the click delegate at L2332 is scoped to `.pdp-size-option-block .pdp-size-btn`, but Length lives in `.pdp-length-option-block` (L1313), and the `hl:variant-changed` / `variant:change` listeners at L2336-2337 do not fire on a length click. Proven by blanking the strip to a sentinel and switching Length - the sentinel survived at both viewports on both products.

Observed live: plus 1X with Full Length selected (variant `44935950630963`) shows Inseam 25 / Outseam 35.5 where `full_length` holds 28 / 38.5. Fix both, and resolve the bucket from the active Length button mapped onto `lengths[].code` with `cfg.default_length` as the seed only. **Never hard-code a length key.** Flare and bootcut render correctly today because they have no Length option.

### 7c. Cross-product rows (Leg Silhouette / size-range jump)

This is net-new. **TO BE CREATED: `theme/snippets/clx-silhouette.liquid`** plus a family-JSON emitter (**TO BE CREATED**, the Celeste equivalent of `js-pdp-product-context-json`, sourced from a metaobject or a product metafield list - hard-coding handles in Liquid will drift the way `celeste-offer-string-sync` documents).

Build rules, each from a measured TC behaviour:

1. Render a radiogroup whose `input value` is the **sibling product handle**, with `data-product-id`. Never an `<a href>` - a navigation throws away size and tier and resets the gallery.
2. Fetch `/products/{handle}?section_id={section.id}` (+ `&variant=` when a size is already chosen) and splice. Copy the `AbortController` + response cache; without the abort, rapid clicking races and lands on the wrong product.
3. Per-chip inline spinner (`.clx-silhouette-option.loading` + a `.loading__spinner` div). The chip shows the pending state, not a page overlay. `clx-pack` has no equivalent today.
4. **Resolve the target variant on `selectedOptions`, not `variant.title`.** Match Size, then Length, and degrade to Size-only when the target has no Length option. Add an explicit fallback - nearest-size mapping or a preserved-size banner - rather than the silent no-variant state TC drops into.
5. Emit a chip only when a tier+length-matched sibling exists; emit the wrapper with inline `display:none` when fewer than 2 qualify. No disabled styling is needed, which removes a whole design state.
6. Place the row immediately under Size and above Quantity/tiers, inside one shared wrapper, same order at both viewports. A Length row (7/8 vs Full) belongs in that same wrapper above the silhouette row.
7. Wrap the noun in a `<span>` on **every** compare link so the 390px truncation is consistent, or drop the truncation.
8. Validate every family handle at build time - **TO BE CREATED `tools/check_family_handles.py`**. A 404 on a family member silently yields a chip that fetches a 404 section and leaves the page half-updated.
9. The compare modal needs **one rendered image per comparison** with labels burned in, not an HTML table. That image is its own job in the Stage 5 kit.

**Hard decisions to record before this ships:**

- **PLUS (1X-4X) has zero size overlap with XS-XL.** A switch from Plus can never preserve size. Either hide the plus chip from the straight-size row entirely, or define an explicit XL->1X bridge. Decide, do not default.
- **Plus's round trip is broken today.** Its own `pdp_plus_size_links` point at product `7988997029939` ("Sculpt High-Rise Pocket Legging", ACTIVE, `$34.95`) which carries a **conflicting live offer** (`offer_family 'pack59'`, "Buy 2 For $59, 4 For $118"). Nothing on the live site links plus -> pack. Re-pointing changes which offer that audience sees - that is a gated change.
- **The pack page's 1X-4X links are frozen variant ids** encoding Deep Woodland Green / 7/8 Length (`44935950499891` = 1X, `...532659` = 2X, `...565427` = 3X, `...598195` = 4X). Colour and length are discarded on every jump; size survives. Resolve the variant client-side from the live Color+Length selection, with a documented fallback for the 18 of 29 pack colours plus does not carry.
- **Bootcut's chip would land on Sold Out** (`totalInventory -4`) and its offer bar copy would disagree across the switch. Either pre-check inventory from the family JSON and skip the chip, or fix the stock and the metafield first.
- **Three of the four pages are live and customer-facing.** Porting the row means either migrating three live templates or building a shared snippet both templates include. Gated under the no-publish order.
- **Flare is not the same garment.** 79/21 polyester/elastane vs 68/32 nylon/elastane; palette near-disjoint. Do not write "same legging, new shape" copy. Palette-matched UltraSculpt flares do exist (`ultrasculpt-lace-flare`, 88% containment; the bootcut itself, 85%) if a flare chip is wanted.
- **Flare and Bootcut ship in one length (Full Length).** Present them as a pre-set Full Length value on a shared axis, not excluded from it - but note "Full Length" is **not one inseam** across the family (Straight 27in; Plus, Flare, Bootcut 28in; all 7/8 = 25in), and the 28in figure for Flare and Bootcut comes from a placeholder blob shared by 182 unrelated products. **No current Celeste data source supports 28in for them - measure before publishing any comparison.**

### 7d. The detailed (Halara-depth) size chart

Decide this before writing Liquid: **today's data cannot back it.** Body rows carry only `waist` and `hip`; garment rows only `inseam` and `outseam`; every value `{in, cm}`. Nothing anywhere carries thigh, front rise, hem opening or waistband height. Extra columns require new measurements, not a new renderer. Nothing models the height x weight fit matrix, and Halara has no matrix for plus sizes to copy.

Normalisation work needed first (**TO BE CREATED: `tools/normalise_size_chart.py`**, dry run + `--write` + read-back):

- one length-code vocabulary and one `model_fit.title` shape across every product in the build;
- product-specific measurements written for any product currently on the shared placeholder blob;
- `lengths[]` reduced to one entry on no-Length products;
- `custom.pdp_size_chart_body_measurements` deleted on flare and boot (it is dead - `json_metafield` wins - and it contradicts the payload);
- the section's `data-default-length` attribute made to follow the metafield, or dropped (today the drawer says `'full'` while the pack metafield says `'7/8_length'`; harmless but a debugging trap);
- **plus 4X `full_length`** either filled or the row suppressed - it is absent from both `body_measurements` and `product_measurements`, correctly, because zero 4X/Full Length variants exist (81 plus variants = 48 at 7/8 across 4 sizes + 33 at Full across 1X-3X only). A chart that renders a 4X row under Full Length invents a row that does not exist upstream.

Render rules from the measured source: tables are real `<table>`, first column pinned 90px, everything else auto, 32px rows, header `#F6F6F6`, 1px `#DDD` rules, no zebra. Both units ship per row - the toggle is pure presentation, no refetch. The country ladder rewrites **column 2 only** (waist/hip are identical across all 7 ladders), so it is a one-column swap. Persist unit and country (Halara uses cookies `halara_size_unit`, `halara_country_size`); reset the length pill to the product default on open. Bind both pill rows to one state value or they drift. Escape must close at both breakpoints. **Do not copy Halara's mobile scroll lock** (`position:fixed; top:-947px`) - that is the freeze-and-restore pattern already recorded as stranding iOS fixed chrome.

**Artifact:** `theme/snippets/clx-pack-options.liquid` + `clx-pack-guide.liquid` updated, `theme/snippets/clx-silhouette.liquid` + the family-JSON emitter (if in scope), normalised `custom.pdp_size_chart_data`, and the fixed strip in `sections/shopdev-halara-legging-product-page-new.liquid`.

**Gate:** `python audit\guide\qa_guide.py` green at 390 and 1440 - with its expectations read **live**, not from `audit/data/gallery/pack_product_metafields.json` (L20-21) and not as the literal strings `"7/8 Length 25″ inseam"` / `"Full Length 27″ inseam"` (L102). Plus a new **TO BE CREATED `audit/gallery/qa_silhouette.py`** asserting: a chip click fires exactly one product-section fetch and **no document load** (test with a `window` sentinel - Playwright's `framenavigated` fires on `replaceState` and is not a valid reload test); size survives or the fallback banner shows; no chip ever lands on a no-variant state; the row self-hides below 2 members.

---

## Stage 8 - QA suites

**Need before you start:** everything above green on dev.

**Run, in this order**

```powershell
set PYTHONIOENCODING=utf-8
python tools\validate_snippet.py theme\snippets\clx-qty-break.liquid   # see caveat
python audit\gallery\qa_gallery.py
python audit\gallery\qa_tcgallery.py
python audit\gallery\qa_options.py
python audit\guide\qa_guide.py
python audit\gallery\qa_silhouette.py                                  # TO BE CREATED
python tools\price_guard.py
```

**Fix these before reusing any suite on a second product**

| File | Line | Problem |
|---|---|---|
| `audit/gallery/qa_options.py` | L121 | `six = "$159.95"` typed. `tools/price_guard.py` L86 reads `data-six-price` off the page - do that instead |
| `audit/gallery/qa_options.py` | L102-103 | asserts the plus family is "one row of 4" |
| `audit/gallery/qa_options.py` | L124-131 | clicks chips by **ordinal** (`>> nth=1`, `nth=3`) - name values instead |
| `audit/gallery/qa_guide.py` | L20-21 | loads a **cached** metafield dump (`audit/data/gallery/pack_product_metafields.json`) |
| `audit/gallery/qa_guide.py` | L102 | asserts literal inseam strings |
| `audit/gallery/qa_gallery.py` | L30-36 | `PRESETS` re-typed (see Stage 6) |
| `tools/validate_snippet.py` | L91-98 | four invariants naming the pack handle and `qb_` guards; defaults to `clx-qty-break`; **cannot validate `clx-pack.liquid`** |
| `audit/harness.py` | `URLS`, `DEV_THEME`, `LIVE_THEME` | a site key per product must be added; `open()` refuses a Celeste page on any other theme (that is a feature) |

Two environment gotchas: parallel agents share one Playwright tab if you use the browser pane or the Playwright MCP - `harness.session()` gives each caller its **own** headless Chromium for exactly that reason. And `?preview_theme_id=` pins the session cookie - always assert `Shopify.theme.role` before believing which theme you measured.

**Artifact:** `audit/data/gallery/qa_*.json`, `audit/data/guide/*.json`, screenshots under `audit/shots/`, and a QA summary table in `VERIFICATION.md` naming each suite, its pass count, and what it did **not** cover.

**Gate:** every suite exits 0 **and** the summary states explicitly which assertions were read live versus typed. A suite that validates against its own copy of the data proves self-consistency only - say so rather than claiming the page is right.

---

## Stage 9 - Staging and the live gate

**Need before you start:** Stage 8 green. A preview URL.

**Run**

```powershell
# stage single files to DEV (refuses MAIN by design)
python tools\push_stage.py 146164154419 theme\snippets\clx-pack.liquid snippets\clx-pack.liquid --write

# re-verify dev mirrors live everywhere except the pack page
python tools\sync_dev_from_live.py <file> ...
python tools\sync_dev_from_live.py <file> ... --write

# live read-only confirmation suites (AFTER approval only)
python audit\gallery\qa_gallery.py --live
python audit\gallery\qa_options.py --live
python audit\guide\qa_guide.py --live
```

**The live gate, in order:**

1. Post the dev preview URL (`https://celestelamour.com/products/<handle>?preview_theme_id=146164154419&no_popup=1`) plus the Stage 8 summary and the Stage 2 cart proof.
2. **Wait for the owner to say to publish.** Standing order 2026-10-06: stage, send the preview URL, wait. This applies to the theme, the Klaviyo flow, the Meta campaign and any storefront change.
3. Only after that: `python tools\push_tc_pack.py 146022301747 --write --i-know-this-is-live`, then `python tools\upload_pack_assets.py 146022301747 --write --i-know-this-is-live` and the same with `--gallery`.
4. Immediately re-run the `--live` suites plus `python tools\price_guard.py`.
5. Pushing to the private GitHub repo is **not** publishing and needs no approval. Do it at the end of the build: `git status --porcelain` first, secret-scan the staged set for `.env`, `*.pem`, `*.key`, `*token*.json`, `credentials*.json`, commit with a message naming the project and the surface, push to the current branch's upstream, and state what was pushed and where. `celeste-qty-break` is part of the root Desktop repo unless the README index says otherwise. Watch for Windows reserved device filenames (`com2.py`, `NUL`) - one aborts the whole `git add`.

**Known live defects you will inherit and should fix as part of the build, not after:**

- The third-party sticky bar (`div.pp-sticky-atc`, mobile only, z 999) already shows `$49.95` on the pack page while the price block reads `$159.95`. A second pack page inherits it.
- The plus page's fit cue reads "size up for more compression" - backwards, and it contradicts its own size chart. `push_tc_pack.py`'s `FIT_FIX` corrects this on the tc-pack template only.
- An app auto-adds an **unlisted $12.95 belt bag** to carts and charges for it. Check the cart before quoting any tier total.

**Artifact:** the preview URL, the approval message, the live read-back MD5s, the `--live` suite JSON, and a commit.

**Gate:** nothing is published without a recorded owner approval, and `price_guard.py` exits 0 against real carts after the push. If the cart disagrees with the page by one cent, roll back - `backup/` holds byte-exact copies and `push_tc_pack.py` wrote them before upserting.

---

## Stage 10 - Post-launch guards

**Need before you start:** a live page.

**Run (scheduled)**

```powershell
python tools\price_guard.py                     # daily; exit 1 on any mismatch
python tools\audit_offer_family.py              # offer_family vs real discount membership
python tools\offer_inventory.py                 # rewrites OFFER-INVENTORY.md
python tools\pull_theme_files.py 146022301747 snippets\clx-pack.liquid templates\product.tc-pack.json
```

**What each guard is actually guarding, and its blind spot**

- `tools/price_guard.py` builds **real carts on the live store** with the CelesteQAbot UA, clears after each case and never checks out. It derives expected totals at run time from `/products/<handle>.js` and the widget's own `data-six-price`, so a store-wide price change does not raise false alarms. **Blind spot:** `expected()` (L62-66) encodes one offer model and `US`/`SC`/`PK` variant ids are typed at L22-24. Add a product on a different discount family and it reports confident wrong numbers. Parameterise before scheduling a second product.
- `tools/audit_offer_family.py` + `tools/fix_offer_family.py` (dry run by default) catch the pill-vs-cart divergence. The discount comes from **collection membership**; `custom.offer_family` is only copy. Where they disagree the pill promises what checkout will not honour.
- `tools/pull_theme_files.py` against the live theme is the only honest answer to "what is deployed". Diff the MD5 against the repo after any theme-editor session by the owner.
- `custom.offer_family` drives every offer label and a **stale value is trusted forever** - fix it in the data, not the theme. The bundle offer string also lives in four places (Kaching, the PDP pill, the JS scrubber, the announcement bar) and they drift.
- Add a weekly check that the **four** data facts this build depends on have not rotted: the product's variant count is still under 250; `custom.pack_config` still parses; the size-chart payload is still product-specific (not the 182-product placeholder blob); and no new media alt text contains "Halara".
- Any analytics read in a post-launch report - sessions, CVR, ATC rate - uses `WHERE human_or_bot_session = 'human' AND session_city != 'The Bronx'`. Also check Events Manager integrations before trusting Meta ATC/IC: there are two Meta senders plus Bronx and bot traffic inflating them.
- Review counts on these PDPs are fabricated (193 orders ever against 10,837 on a hero). Never render a pack page card as a review count.

**Artifact:** a scheduled-run log, `OFFER-INVENTORY.md` refreshed, and a dated row in `VERIFICATION.md` per run.

**Gate:** `price_guard.py` exit 0. On exit 1, treat it as a live pricing incident: read the cart, not the admin; do not resize a discount to close the full gap (that is how six-packs sold for $60.19 for four hours); and roll back from `backup/` before investigating.