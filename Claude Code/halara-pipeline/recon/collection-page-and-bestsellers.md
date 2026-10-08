# Collection-page recon — `best-seller-clone`

Theme on disk: `C:/Users/keita/OneDrive/Desktop/Claude Code/halara-pipeline/theme_merged_sep28` (theme id 146001920051, role **UNPUBLISHED**).
Live/MAIN theme is **145901649971** "GS-style PDP + gallery/swatch fix Sep 24" — verified via Admin API. I cross-checked the live storefront where it removed guesswork.

---

## ⚠️ READ THIS FIRST — the brief conflates three different collections

| handle | gid | type | sortOrder | templateSuffix | count | title |
|---|---|---|---|---|---|---|
| `best-sellers` | `gid://shopify/Collection/295165657139` | **MANUAL** (`ruleSet: null`) | `BEST_SELLING` | `canvas-sidebar` | **201** | "Best Sellers" |
| `bestsellers` | `gid://shopify/Collection/304924196915` | **MANUAL** | `MANUAL` | **`hl-bestsellers`** | **182** | "Bestsellers" |
| `avada-best-sellers` | `gid://shopify/Collection/295580172339` | **SMART** | `BEST_SELLING` | `canvas-sidebar` | 407 | "Best Sellers" |

The brief says "clone `best-sellers` (201 products)" **and** "copy `templates/collection.hl-bestsellers.json`". Those belong to two different collections. `best-sellers` renders `collection.canvas-sidebar.json`; the Halara-style bestsellers page (`collection.hl-bestsellers.json`) is used by exactly one collection, `bestsellers`, which has 182 products. **This needs a decision before build.** My recommendation: clone the `best-sellers` product set (201) but give the new collection the `best-seller-clone` template suffix modelled on `collection.hl-bestsellers.json` — that satisfies both halves.

### Which one does the shopper actually see?
**`bestsellers`** (182, `hl-bestsellers`). Verified two ways:

1. **Nav menus** (Admin API `menus`): every shopper-facing "Best Seller" entry points at `/collections/bestsellers`:
   - `halara-inspired-menu` → "Best Seller" → `/collections/bestsellers` ← **this is the menu the Halara header uses by default** (`snippets/hl-header.liquid:21` `assign hl_menu_handle = menu | default: 'halara-inspired-menu'`)
   - `main-menu` → "Shop Now" → `/collections/bestsellers`
   - `main-menu-copy` / `main-menu-first` → "Best Seller" → `/collections/bestsellers` (their "Shop"/"Sales" entries point at `/collections/best-sellers`)
2. **Live storefront** `https://5k20rb-1r.myshopify.com/collections/bestsellers` returns `200`, `<h1>Bestsellers</h1>`, and contains `cl-card` / `hl-hdr` / `data-hl-check-cart` markup → it is the halara-style grid.

`avada-best-sellers` is an app-generated SEO/system duplicate — it is explicitly in the skip list at `set_collection_headings.py:31` (`SKIP = {"avada-best-sellers", "all-product", "empty", "optimize", "all"}`). No menu links to it. **Not the real Best Sellers.**

`best-sellers` is also hardcoded in two places in the theme, so it is not dead:
- `snippets/hl-header.liquid:185` — `{%- assign hl_love = collections['best-sellers'] -%}` (the "More To Love" strip in the search layer)
- `templates/collection.canvas-sidebar.json` → section `celeste_shop_the_look_yRXYYf`, `"collection": "best-sellers"` (section is `disabled: true`)
- `templates/collection.offer.json` → block `pill_10`, `"link": "/collections/best-sellers"`

---

## TASK 1 — API facts and exact clone recipe

### `best-sellers` (295165657139) — full record
```
id            gid://shopify/Collection/295165657139
handle        best-sellers
title         Best Sellers
sortOrder     BEST_SELLING
templateSuffix canvas-sidebar
ruleSet       null          <-- MANUAL (CustomCollection)
descriptionHtml <p>Customer favorites that stay in the cart. These best-selling styles
                deliver reliable shaping, comfort, and repeat orders.</p>
seo.title       Best Sellers
seo.description Customer favorites that stay in the cart. These best-selling styles
                deliver reliable shaping, comfort, and repeat orders.
image.url     https://cdn.shopify.com/s/files/1/0670/5181/4963/collections/
              best-seller-hero-icon-with-women-laying-down-in-shapewear-smiling-and-reading-5489114.png?v=1780336083
image.altText "Best Sellers - CELESTELAMOUR"   (1248 x 832)
productsCount 201
published     true on Online Store (Publication/142076444723) + 8 more channels
```
Collection metafields: `global.title_tag`, `global.description_tag` (mirror the SEO fields) and a large `custom.pdp_swatch_hex_map` JSON (colour-name → hex; the grid reads this per-*product*, not per-collection, at `sections/halara-style-collection-grid.liquid:1180`-ish — the collection-level copy is incidental).

**It is MANUAL, not SMART.** I enumerated all **201** product gids (saved to `C:/Users/keita/OneDrive/Desktop/Claude Code/halara-pipeline/_bs_manual_order.json`, and the display-order dump to `_bs_products.json`).

First 10 in **true manual position order** (`products(sortKey: MANUAL)`):
```
 1. 7827640811571  celeste-sculpt-scrunch-leggings-copy
 2. 7830848110643  high-waisted-scrunch-butt-lifting-tummy-control-pocket-shaping-training-leggings
 3. 7830848143411  celeste-sculpt-scrunch-leggings-copy-copy
 4. 7830848176179  celeste-sculpt-scrunch-leggings-buy-2-for-69
 5. 7830848241715  celeste-sculpt-scrunch-leggings-copy-copy-copy-copy
 6. 7830848307251  celeste-sculpt-scrunch-leggings-copy-copy-copy-copy-copy
 7. 7847460208691  celeste-highnecklongsleeveruchedasymmetrichemthermalcasualtop-10-729
 8. 7847459717171  celeste-ribbed-halter-strap-thumb-hole-cropped-yoga-sports-top
 9. 7847459029043  celeste-turtlenecklongsleevethumbholecasualwarmingtop-10-811
10. 7847458209843  celeste-solid-thumb-hole-yoga-sports-top
```
**Important:** manual position is currently *cosmetic* — `sortOrder` is `BEST_SELLING`, so the storefront renders by best-selling, not by position. In the collection's **display** order the first 10 are:
```
 1. 7925808660531  lamour-ultrasculpt-high-waisted-...-leggings-v1
 2. 7920198287411  kaching-cart-toggle          <-- note: an app/util product is in the collection
 3. 7844806492211  lamour-ultrasculpt-high-waisted-...-leggings
 4. 7847446249523  ultrasculpt-twist-tank
 5. 7830848110643  high-waisted-scrunch-butt-lifting-...-leggings
 6. 7847408730163  celeste-socinched-...-capri-training-ultrasculpt-leggings-10-660
 7. 7809138130995  wireless-supportive-shaping-bra-with-adjustable-straps-copy
 8. 7847440384051  celeste-high-waisted-elastic-waistband-drawstring-stacked-casual-shorts-3
 9. 7953126916147  lamour-ultrasculpt-...-leggings-lululemon
10. 7847437991987  celeste-softlyzero-...-yoga-biker-shorts-5-upf50-10-697
```
Product status mix across the 201: **182 ACTIVE, 17 DRAFT, 2 UNLISTED**. A shopper on the clone will therefore see **≤182 cards**, not 201 — worth saying out loud, because it happens to be the same number as the `bestsellers` collection.

### `avada-best-sellers` (295580172339) — SMART, exact ruleSet
```json
{
  "appliedDisjunctively": false,
  "rules": [
    { "column": "VARIANT_PRICE", "relation": "GREATER_THAN", "condition": "0" },
    { "column": "TYPE",          "relation": "NOT_EQUALS",   "condition": "mws_apo_generated" }
  ]
}
```
`descriptionHtml: ""`, `seo: {null, null}`, `image: null`, 407 products, `templateSuffix: canvas-sidebar`, `sortOrder: BEST_SELLING`. Cloning this would give you the whole catalogue — not what you want.

### Exact API recipe for a faithful clone

`SHOPIFY_ADMIN_TOKEN` + GraphQL Admin **2024-10** works from the repo root. I introspected the mutation surface: in 2024-10 there is **no `collectionAddProducts`** — the available mutations are `collectionCreate`, `collectionUpdate`, `collectionDelete`, `collectionReorderProducts`.

`CollectionInput` accepts (introspected): `id, handle, title, descriptionHtml, image, products: [ID], ruleSet, sortOrder, templateSuffix, seo, metafields, redirectNewHandle`.

`CollectionSortOrder` enum: `ALPHA_ASC, ALPHA_DESC, BEST_SELLING, CREATED, CREATED_DESC, MANUAL, PRICE_ASC, PRICE_DESC`.

**Step 1 — create** (one call; `products` takes the 201 gids, and *insertion order becomes position 1..201*, so passing the `sortKey: MANUAL` list from `_bs_manual_order.json` preserves manual order exactly):
```graphql
mutation($input: CollectionInput!) {
  collectionCreate(input: $input) {
    collection { id handle title sortOrder templateSuffix productsCount { count } }
    userErrors { field message }
  }
}
```
```jsonc
{ "input": {
  "handle": "best-seller-clone",        // URL contains "best-seller-clone"  ✅ handle is FREE (queried: null)
  "title":  "Best Seller",              // visible title — title and handle are independent in Shopify ✅
  "descriptionHtml": "<p>Customer favorites that stay in the cart. …</p>",
  "seo": { "title": "Best Seller", "description": "Customer favorites that stay in the cart. …" },
  "image": { "src": "https://cdn.shopify.com/s/files/1/0670/5181/4963/collections/best-seller-hero-icon-…5489114.png?v=1780336083",
             "altText": "Best Sellers - CELESTELAMOUR" },
  "sortOrder": "BEST_SELLING",          // byte-match the source; use "MANUAL" only if you want position to matter
  "templateSuffix": "best-seller-clone",
  "products": [ /* 201 gids, in _bs_manual_order.json order */ ]
  // no ruleSet -> stays a manual/custom collection
}}
```
**Step 2 — publish to Online Store** (a new collection is *not* automatically on every channel; `best-sellers` is on 9):
```graphql
mutation { publishablePublish(
  id: "gid://shopify/Collection/NEW",
  input: [{ publicationId: "gid://shopify/Publication/142076444723" }]  # Online Store
) { userErrors { field message } } }
```
**Step 3 (only if you set `sortOrder: MANUAL` and order drifted)** — `collectionReorderProducts(id, moves: [{id, newPosition}])`, async, poll the returned job.

Notes / gotchas:
- `products` on `collectionCreate` is capped at 250 per call — 201 fits in one.
- Do **not** copy `custom.pdp_swatch_hex_map` to the collection; it is per-product data and the collection-level copy is unused by the grid.
- If you want the grid's own heading override path instead of the collection title, also write `custom.collection_heading` = `"Best Seller"` (see Task 3a) — but that metafield is only read by `halara-style-collection-grid`, and on the hl-bestsellers layout that section's `show_header` is `false`, so it would have **no effect**.

---

## TASK 2 — `templates/collection.hl-bestsellers.json` structure

`order`: `["collection-header", "hl_bestsellers_grid", "hl_coll_extras"]` (3 sections, no disabled sections). I diffed against the live theme: identical structure and identical values for every setting I checked.

**1. `collection-header` → type `collection-page-header`**
- settings: `color_scheme: default`, `container: container-fluid`, `layout: inside`, `image_position: background`, `enable_parallax: false`, `parallax_direction: horizontal`, `text_alignment: left`, `text_color: black`, `upper_title: false`, **`show_desc: false`**, `collection_all_desc: ""`, `padding_top: 0`, `padding_bottom: 4`, `enable_bg_zoom_effect: false`
- one block `banner_XyDaRM` (type `banner`) with `settings.collection: ""` ← **collection-handle-bearing setting** (empty here, so no per-collection hero override; `sections/collection-page-header.liquid:12-17` matches `block.settings.collection` against `collection.handle` to pick `bg_image`)
- **This section prints the page's only `<h1>`** — `sections/collection-page-header.liquid:153-155`, fed by line 27.

**2. `hl_bestsellers_grid` → type `halara-style-collection-grid`**, `name: "Halara Style Collection"`, **132 settings**. The ones that matter for the clone:
- `"collection": ""` — the *fallback* collection (`schema` id `collection`, label "Fallback collection", `sections/halara-style-collection-grid.liquid:3638-3643`). Empty is correct on a collection template: `line 2-8` prefers the real `collection` object. **Leave empty in the clone.**
- `"offer_collection": ""` — schema at `:4204-4208`. Empty = the offer line shows on every card. **Leave empty.**
- `"grid_promo_link": "/collections/shorts/hl-halara"` ← **URL-bearing, and it is a `handle/view`-style path**. Inert today because `"show_grid_promo": false`, but it is the one hardcoded collection URL in this section's settings. `grid_promo_image` = `shopify://shop_images/ChatGPT_Image_May_6_2026_08_55_40_PM.png`.
- `"heading": "Bestsellers"`, `"subheading": ""`, no `heading_override` key at all
- `"show_header": false`, `"show_breadcrumb": false` ← **critical**: the grid prints no H1/breadcrumb here, `collection-header` owns them (comment at `:88-89` says exactly this)
- `"show_quick_add": false`, `"show_offer_quick_add": false`, `"show_quick_view": false` (all three confirmed `false` on the live theme too)
- `"sidebar": "leftColumn"`, `"show_filter": true`, `"show_sorting": true`, `"hidden_filters": "Availability, filter.v.option.color"`, `"pagination_limit": 12`, `"paginate_type": "load_more"`, `"load_more_text": "Load More"`
- `"desktop_columns": 5`, `"laptop_columns": 4`, `"tablet_columns": 3`, `"mobile_columns": "2"`, `"desktop_gap": 8`, `"mobile_gap": 3`, `"image_ratio": "45"`
- `"offer_text_all": "Buy 2, 10% Off | Buy 3, 20% Off"`, `"sale_badge_tag": "badge:sale"`
- a very large `"filter_layout"` string (18 newline-separated `param|Label|open/closed|values` lines driving the Halara sidebar, parsed at `:173-192`). **Copy verbatim** — it is the whole filter UX.
- `quick_add_bg: #244317`, `promo_color/sale_color: #b40a0a`, `image_background: #ececec`, etc.

**3. `hl_coll_extras` → type `hl-coll-extras`**, `name: "Collection FAQ + categories"`
- settings: `show_faq: true`, `faq_heading: "FAQs + Styling Tips"`, `show_related: true`, `related_heading: "Related Categories"`, `pills_visible: 8`, **`pill_view: "canvas-sidebar"`**, `padding_top: 40`, `padding_bottom: 48`
- 9 `faq` blocks (`faq_bs1`…`faq_bs5`, `faq_bs_offer`, `faq_bs7`, `faq_bs8`) — copy Q/A verbatim
- **8 `pill` blocks, every one carrying a hardcoded collection URL** — these are the settings that need repointing/auditing:
  | block | link |
  |---|---|
  | `pill_bs1` | `/collections/halara-leggings` |
  | `pill_bs2` | `/collections/joggers/hl-halara` |
  | `pill_bs3` | `/collections/shorts/hl-halara` |
  | `pill_bs4` | `/collections/dresses-skirts/hl-halara` |
  | `pill_bs5` | `/collections/tops/hl-halara` |
  | `pill_bs6` | `/collections/denim/hl-halara` |
  | `pill_bs7` | `/collections/flare-leggings/hl-halara` |
  | `pill_bs8` | `/collections/yoga-pilates/hl-halara` |
  `block_order` lists faqs first then pills.

### What `collection.best-seller-clone.json` must copy / repoint
**Copy byte-for-byte:** all three sections, their ids, `order`, every `hl_bestsellers_grid` setting (especially `filter_layout`, `show_header: false`, `show_breadcrumb: false`), all 9 FAQ blocks, the 8 pill blocks.

**Settings that carry a collection handle or URL:**
| where | setting | value today | action |
|---|---|---|---|
| `collection-header` › `banner_XyDaRM` | `collection` | `""` | leave empty, or set to `best-seller-clone` to give the clone its own hero |
| `hl_bestsellers_grid` | `collection` | `""` | **leave empty** — non-empty would pin the grid to a fixed collection and break `/collections/best-seller-clone` |
| `hl_bestsellers_grid` | `offer_collection` | `""` | leave empty unless the B1G1 offer must be scoped |
| `hl_bestsellers_grid` | `grid_promo_link` | `/collections/shorts/hl-halara` | repoint if you enable `show_grid_promo`; must carry journey scope if it does |
| `hl_coll_extras` | `pill_view` | `canvas-sidebar` | **change to `best-seller-clone`** (or `none`) — otherwise every related-category pill sends the shopper to `?view=canvas-sidebar`, i.e. **out of the journey**. `sections/hl-coll-extras.liquid:47-55` appends `?view=<pill_view>` to any link containing `/collections/` |
| `hl_coll_extras` › `pill_bs1..8` | `link` | 8 hardcoded `/collections/…` | each one leaves the journey; add journey scope or drop |

**Also inherited from `collection.canvas-sidebar.json`** if you base the clone on that instead: `cl_category_image_bar_69QFm9` has **9** `category_card` blocks each with a `collection` handle **and** a `link`, plus `collection_view: "canvas-sidebar"` (same `?view=` append at `sections/cl-category-image-bar.liquid:62-70`), and the disabled `celeste_shop_the_look_yRXYYf` has `"collection": "best-sellers"`. That template's `main`, `recent-viewed`, `celeste_shop_the_look_yRXYYf` are all `"disabled": true`.

---

## TASK 3 — heading, and the PDP links

### (a) Page heading — yes, overridable, in **two** independent places

**The H1 you actually see on the hl-bestsellers layout comes from `sections/collection-page-header.liquid`:**
```liquid
27:  assign page_heading = section.settings.heading_override | default: collection.title
…
146:          {% if show_breadcrumb and layout == 'inside' %}
147:            <nav class="hl-crumb" aria-label="Breadcrumb">
148:              <a class="hl-crumb__item" href="{{ settings.hl_home_url | default: '/collections/bestsellers' }}">Home</a>
149:              <span class="hl-crumb__sep" aria-hidden="true">/</span>
150:              <span class="hl-crumb__item hl-crumb__current">{{ page_heading }}</span>
151:            </nav>
152:          {% endif %}
153:          <h1 class="m-collection-page-header__title h2 {{ heading_color }}…">
154:            {{ page_heading }}
155:          </h1>
```
Schema: `"id": "heading_override"` at `sections/collection-page-header.liquid:422-424`, *"Wins over the collection title (offer landing pages)."* Confirmed empirically — the live page renders `<h1>Bestsellers</h1>` and breadcrumb `Home / Bestsellers`, i.e. `collection.title`, because `collection.hl-bestsellers.json`'s `collection-header` sets no `heading_override`.

**The grid has its own, unused-here resolution chain** at `sections/halara-style-collection-grid.liquid:50-110`:
```liquid
55:      assign cl_heading = section.settings.heading_override
56:      if cl_heading == blank
57:        assign cl_heading = active_collection.metafields.custom.collection_heading.value
58:      endif
59:      if cl_heading == blank and collection != blank
60:        assign cl_heading = collection.title
61:      endif
62:      if cl_heading == blank
63:        assign cl_heading = section.settings.heading
64:      endif
65:      if cl_heading == blank
66:        assign cl_heading = active_collection.title
67:      endif
…
80:      assign cl_show_header = false
81:      if section.settings.show_header
…
99:        {% if cl_heading != blank %}
100:          <h1 class="cl-heading">{{ cl_heading }}</h1>
101:        {% endif %}
```
Schema entry at `:3718-3723`. Because `show_header: false` on this template, **none of this fires** — including the `custom.collection_heading` metafield (written by `set_collection_headings.py`).

**Three ways to get handle `best-seller-clone` + visible title "Best Seller", ranked:**
1. **Set the collection's `title` to `"Best Seller"` and `handle` to `"best-seller-clone"`.** Title and handle are independent Shopify fields. Fixes H1, breadcrumb, nav label, SEO, `<title>`, and anywhere else `collection.title` is used. Zero theme edits. **Recommended.**
2. Set `heading_override: "Best Seller"` on the `collection-header` section in `collection.best-seller-clone.json` (`collection-page-header.liquid:27`). Safe because the template is dedicated, but it leaves `collection.title` wrong everywhere else (nav, `<title>`, pill labels).
3. Flip `hl_bestsellers_grid.show_header: true` + `heading_override: "Best Seller"` and turn `collection-header`'s H1 off. **Do not** — it re-arranges the title block and risks two `<h1>`s; the comment at `:88-89` exists precisely to prevent this.

### (b) Product-card → PDP links (all of them)

`sections/halara-style-collection-grid.liquid` — the whole card is wrapped in one overlay link plus an image anchor, and the swatches are links too. **Every one is bare `product.url`, with no collection segment.**

```liquid
 978:                    <a class="cl-card-overlay" href="{{ product.url }}?variant={{ current_variant.id }}" data-cl-product-link tabindex="-1" aria-hidden="true"></a>
```
```liquid
 982:                        <a href="{{ product.url }}?variant={{ current_variant.id }}" class="cl-image-anchor" data-cl-product-link aria-label="{{ product.title | escape }}">
```
Swatch links (one per colour, up to `max_swatches`):
```liquid
1252:                                  <a
1253:                                    href="{{ product.url }}?variant={{ variant.id }}"
1254:                                    class="cl-swatch {% if swatch_count == 1 %}is-active{% endif %}"
…
1259:                                    data-cl-swatch-product-url="{{ product.url }}?variant={{ variant.id }}"
```
"+N more colours" link:
```liquid
1321:                              <a href="{{ product.url }}" class="cl-more-colors" aria-label="View more color options">
```
Per-variant URLs baked into the card's JSON blob:
```liquid
 972:  {"id":…,"url":{{ product.url | append: '?variant=' | append: variant.id | json }},…}
```
And the JS that rewrites the hrefs live when a swatch/size is picked:
```js
3228:    const updateProductLinks = (card, url) => {
3229:      if (!url) return;
3230:      card.querySelectorAll('[data-cl-product-link]').forEach((link) => { link.href = url; });
3231:    };
```
called at `:3276` (`selectVariantState`) and `:3506` (size click).

**For the journey these are the four edit points:** `:978`, `:982`, `:1253`+`:1259`, `:1321`, plus the JSON `url` at `:972` and `updateProductLinks` at `:3228` (otherwise a swatch click strips whatever scope you added to the static href). Note `:1321` has no `?variant=`, so an appender must handle both the `?`-present and `?`-absent cases.

The other collection card renderer, `snippets/gs-plp-card.liquid`, is the same story — `:121` `<a class="gs-plp-card__frame" href="{{ product.url }}" …>` and `:218` `<a class="gs-plp-card__title-link" href="{{ product.url }}">` — but it is only used by `sections/gs-plp.liquid` on the `gs-plp*` templates, not by this journey.

---

## TASK 4 — `hl-bag-router` and quick-add on the collection page

### Does the grid render `hl-bag-router`? **Yes.**
```liquid
3626:{%- render 'hl-bag-router', mode: 'collection' -%}
```
(last line before `{% schema %}` at `:3628`.)

But it is **also rendered globally** in the layout:
```liquid
layout/theme.liquid:289:  {%- render 'hl-bag-router' -%}
```
with the comment at `:282-289` explaining why ("the Halara bag is the only bag … every page … sends cart links and the header bag toggle to `/cart?view=halara`"). The snippet self-guards:
```js
snippets/hl-bag-router.liquid:52:  if (window.__hlBagRouter) return;
53:  window.__hlBagRouter = true;
```
so **only the first render wins** — and the layout's copy runs first, meaning `mode: 'collection'` is passed but never read (the snippet's own header comment at `:11-14` admits `mode` "is still read by nobody in this snippet"). Verified on the live page: `data-hl-check-cart` is present.

What the router does, and why it matters for the drawer-cart requirement:
- `:60-75` — capture-phase `click` on `window`: any `a[href]` matching `/cart/?$` without a `view` param, or anything matching `[data-cart-toggle]`, is `preventDefault` + `stopImmediatePropagation` → `location.href = '/cart?view=halara'`. **It navigates; it does not open a drawer.** A drawer-on-add journey has to either bypass this or replace it for scoped sessions.
- `:126-128` — the Ajax add hijack is scoped: `form.closest('.shopify-section.shopdev, [data-hl-bag-scope]')` **and** `action` matching `/cart/add`. The collection grid's quick-add is **not a form**, so this path never applies to it.
- `:124` — `document.addEventListener('hl:bag:added', () => afterAdd(true))` — this is the collection grid's hook.
- `afterAdd` (`:110-121`) → `fetch('/cart.js')` → `bumpBadges()` → dispatch `cart:updated` (consumed by `snippets/hl-header.liquid` for the count) → `showBar(autoHide)` → dispatch `hl:pdp:added`.

### Quick-add on the collection page
**Markup exists but is switched OFF** on `collection.hl-bestsellers.json` (`"show_quick_add": false`, `"show_offer_quick_add": false`, `"show_quick_view": false`) — and I confirmed the same three are `false` on the live theme's copy of that template. (The live HTML does contain the strings `data-cl-quick-add-panel` ×3 and `data-cl-quick-add-trigger` ×1, but those are the JS *selectors* at `:3320`, `:3334`, `:3572` and `:3471`, not rendered elements — the counts match exactly.)

Schema defaults: `show_quick_add` at `:4272`, `show_offer_quick_add` at `:4284`, `show_quick_view` default **`true`** at `:4288-4293`.

**The flow when `show_quick_add: true`:**
1. Markup, gated at `:1031`:
   - `:1032` mobile trigger `<button class="cl-qa-mobile-trigger" data-cl-quick-add-trigger>` (bag icon)
   - `:1038` `<div class="cl-quick-add-panel" data-cl-quick-add-panel>` with close button `:1039`, heading `:1041-1043` (`data-default-heading` = `quick_add_heading`, default `"QUICK ADD:"`), size list `:1045-1089`, offer row `:1091-1103`, status `:1105`
   - Sizes: one `<button data-cl-quick-size data-size data-variant-id>` per `size_option.values`, resolved against the card's **currently selected colour** (`:1057-1062`); disabled when no matching available variant. If the product has no size option, a single button labelled `quick_add_text` ("Add to Cart") / `sold_out_text`.
   - Offer buttons (`:1091-1103`) only when `show_offer_quick_add` **and** `offer_primary_qty` was inferred from the promo text by the parser at `:840-891` (recognises "buy 2 … for $", "4 for", "mix … 3", etc.) — each carries `data-qty` + `data-label`.
2. Interaction, delegated on the section element so it survives Section-Rendering swaps:
   - `:3471` `data-cl-quick-add-trigger` → `openQuickAddPanel` (`:3334` adds `is-quick-add-open`); `:3479` close; `:3543`/`:3552`/`:3570` close on outside click / Esc / section swap. Desktop opens on card hover via CSS at `:2806`; `:2803` hides the panel + quick-view button entirely at some breakpoint; `:3622` forces `z-index: 2147483000` so later card images don't paint over it.
   - `:3495` size click → resolve variant → `updateProductLinks` `:3506` → `updatePrice` `:3507` → `updateSizeButtons` `:3508` → `addVariantToCart(card, variant.id, Number(card.dataset.offerQty || 1), sizeBtn)` `:3509`
   - `setOfferMode` (`:3374-3386`) toggles `card.dataset.offerQty` (click the same offer twice → back to 1) and rewrites the panel heading to `"<label>: choose size"`.
3. `addVariantToCart` (`:3340-3371`) — **direct JSON POST, no form**:
```js
3346:        const response = await fetch('/cart/add.js', {
3347:          method: 'POST',
3348:          headers: { 'Content-Type': 'application/json', Accept: 'application/json' },
3349:          body: JSON.stringify({ id: Number(variantId), quantity: Number(quantity || 1) })
3350:        });
…
3356:        if (status) status.textContent = quantity > 1 ? `Added ${quantity} to cart` : 'Added to cart';
3357:        await updateCartCount();
3358:        document.dispatchEvent(new CustomEvent('hl:bag:added', { detail: { variantId, quantity } }));
3359:        setTimeout(() => { …; closeQuickAddPanel(card); }, 1100);
```
   → `hl:bag:added` → router's `afterAdd(true)` → header count bumps + the fixed **"Check Your Cart →"** bar appears bottom-right for 6 s, linking to `/cart?view=halara`.

**Net for the new journey:** today an add-to-cart from the collection page produces a *bar*, not a drawer. The insertion point for a scoped drawer is the `hl:bag:added` event (already dispatched with `{variantId, quantity}`) — you can add a second listener without touching `addVariantToCart`, and suppress the bar for scoped sessions.

There is also a full quick-view modal (`:1406-` `cl-qv-modal` / `cl-qv-dialog` / `cl-qv-grid`, `show_quick_view` off on this template) — that is the closest existing thing to the "quick-look popup" the new journey needs, though the brief puts that popup *inside the cart*, not on the PLP.

---

## TASK 5 — how the PDP learns which collection the shopper came from

**It doesn't. There is no mechanism today.**

- **No `within:` filter anywhere in the theme.** `grep -rn "within:" theme_merged_sep28/sections theme_merged_sep28/snippets` → zero hits. So no link uses Shopify's `/collections/x/products/y` form.
- **No `?collection=` / `from=` / journey param.** `grep -rn -E "best-seller-clone|hl_journey|journey_scope|\?collection=" theme_merged_sep28/` → zero hits. `sessionStorage` does not appear in `halara-style-collection-grid.liquid` at all.
- **No referrer sniffing for collection context.** The only `document.referrer` in the Halara surfaces is `snippets/hl-header.liquid:420-421`, and it is purely the mobile back button:
  ```js
  420:      const ref = document.referrer;
  421:      if (ref && new URL(ref).origin === location.origin && history.length > 1) history.back(); else location.href = {{ hl_home_url | json }};
  ```
- **Verified against the live storefront.** I fetched `https://5k20rb-1r.myshopify.com/collections/bestsellers` and extracted every product href. All 65 are of the form:
  ```
  /products/lamour-ultrasculpt-high-waisted-scrunch-butt-lifting-tummy-control-pocket-shaping-training-leggings
  /products/ultrasculpt-twist-tank
  /products/ultrasculpt-everyday-legging-b2g1f-49-95?variant=44922076659763
  ```
  **No `/collections/…` prefix, no extra params.** This is exactly what `{{ product.url }}` yields (collection-scoping needs `| within: collection`, which is absent).

**So the exact card-link shape today is:** `/products/<product-handle>?variant=<variant-id>` — plus one bare `/products/<handle>` from the `cl-more-colors` link at `:1321`.

### Where journey scope can be carried (all read from the code, all currently unused)
- **`COLLECTION_PATH`** — the section already knows its own collection URL:
  ```js
  2871:    const COLLECTION_PATH = {{ active_collection.url | default: '' | json }};
  ```
  used at `:3075` as the base for the Section-Rendering fetch.
- **Non-filter query params survive filtering.** `FILTER_KEYS` is narrow:
  ```js
  2996:    const FILTER_KEYS = (k) => k.startsWith('filter.') || k === 'sort_by' || k === 'page' || k === 'q';
  2999:    const buildParams = () => {
  3000:      const params = new URLSearchParams(location.search);
  3001:      [...params.keys()].forEach((k) => { if (FILTER_KEYS(k)) params.delete(k); });
  ```
  and `applyFilters` writes them back:
  ```js
  3084:        history.replaceState({ …, hlPages: 1, hlY: 0 }, '',
  3085:          query ? `${location.pathname}?${query}` : location.pathname);
  ```
  So a `?j=bsc`-style scope param **survives filter, sort and chip clicks**. `loadMore` (`:3114` `new URLSearchParams(location.search)`) preserves it too.
- **Two leaks to fix if you go the query-param route:**
  - `:666` `<a class="cl-reset-filters" href="{{ active_collection.url }}">Reset filters</a>` — bare collection URL, drops everything.
  - `:3446-3451` the `[data-cl-filter-reset], .cl-reset-filters, .cl-clear-filters` handler calls `applyFilters(params)` which *does* preserve non-filter keys — so the JS path is fine, only the raw `href` fallback (no-JS / middle-click) leaks.
- Since the URL path itself contains `best-seller-clone`, a **path-based** detector (`location.pathname.includes('best-seller-clone')`) on the collection page is the most robust entry signal; the hop to the PDP is what needs an explicit carrier (param, `sessionStorage`, or a cart attribute).

---

## TASK 6 — every collection template suffix, and who uses it

91 collections total. Grouped by `templateSuffix` (full dump saved to `C:/Users/keita/OneDrive/Desktop/Claude Code/halara-pipeline/_all_collections.json`):

| suffix | template file present? | # collections | collections |
|---|---|---|---|
| `canvas-sidebar` | ✅ `templates/collection.canvas-sidebar.json` | **75** | `3-shorts, 5-shorts, 7-shorts, 9-shorts, active-pants, active-shorts, all, all-product, avada-best-sellers, best-sellers, biker-shorts, butt-lifting-leggings, butt-lifting-shorts, buy-1-get-1-free, buy-2-for-59, buy-2-for-69, buy-2-get-1-free, buy-2-get-32-off, buy-3-for-59, buy-3-for-99, cargo-pants, casual-chic, casual-shorts, city-commute, crossover-leggings, crossover-shorts, daily-casual, dance, denim, denim-leggings, denim-style, dresses-skirts, empty, flare-leggings, flare-pants, flowy-shorts, golf, halara-leggings, halara-ultrasculpt™-leggings, high-waisted-jeans, high-waisted-leggings, high-waisted-pants, jean-shorts, joggers, joggers-1, leggings, leggings-similar-styles, linen-feel, linen-feel-pants, low-rise-jeans, optimize, party, plus-size, pocket-leggings, running-workout, seamless-flow-leggings, shop-all, shorts, skinny-jeans, softlyzero™-leggings, sport-wear, straight-leg-jeans, straight-leg-pants, super-flare-jeans, swim, tennis-pickleball, tops, tummy-control-leggings, ultrasculpt™-training, wedding, wide-leg-jeans, wide-leg-pants, work-commute, work-pants, yoga-pilates` |
| `gs-plp-shop` | ✅ `collection.gs-plp-shop.json` | 9 | all `gymshark-demo-*`: `flared-leggings, high-waisted-leggings, leggings-with-pockets, leggings-womens, petite-leggings, ruched-bum, seamless-leggings, squat-proof, tall-leggings` |
| **`hl-bestsellers`** | ✅ `collection.hl-bestsellers.json` | **1** | **`bestsellers`** (182, MANUAL sort) |
| `""` (empty string) | → `collection.json` | 3 | `all-whats-new, buy-2-10-off-buy-3-20-off, sales` |
| `null` | → `collection.json` | 3 | `gymshark-demo-leggings-womens-discount-high-to-low, offer-volume-break, tc-ladder-leggings-core` |

**Template files in the theme with ZERO collections assigned** (reachable only via `?view=`):
`collection.offer.json` (reached as `?view=offer`, e.g. `snippets/hl-header.liquid:57` `hl_offer_landing = routes.collections_url | append: '/leggings?view=offer'`), `collection.gs-plp.json`, `collection.apparel.json`, `collection.bundle.json`, `collection.editorial.json`.

**Conclusion: `best-seller-clone` is safe on both axes.**
- No collection uses suffix `best-seller-clone`.
- No file `templates/collection.best-seller-clone.json` exists.
- The handle `best-seller-clone` is free — `collectionByHandle(handle: "best-seller-clone")` returned **`null`**.

---

## Cross-subsystem blockers I found while reading (flagging, not fixing)

1. **`snippets/hl-header.liquid` hardcodes the handle `bestsellers` to skip the `?view=` append — four times.** Every collection link in the Halara header gets `?view=canvas-sidebar` glued on *unless* the handle is exactly `bestsellers`:
   ```liquid
   120:          {%- for link in hl_menu.links -%}<li><a href="{{ link.url }}{% if link.type == 'collection_link' and link.object.handle != 'bestsellers' %}{{ hl_view_q }}{% endif %}"…
   150:                <li><a href="{{ link.url }}{% if link.type == 'collection_link' and link.object.handle != 'bestsellers' %}{{ hl_view_q }}{% endif %}">All {{ link.title }}</a></li>
   155:            <a href="{{ link.url }}{% if link.type == 'collection_link' and link.object.handle != 'bestsellers' %}{{ hl_view_q }}{% endif %}">{{ link.title }}</a>
   181:            <li><a href="{{ link.url }}{% if link.type == 'collection_link' and link.object.handle != 'bestsellers' %}{{ hl_view_q }}{% endif %}">{{ link.title }} Leggings…
   ```
   with `hl_view = coll_view | default: 'canvas-sidebar'` at `:48-52`. **A nav link to `/collections/best-seller-clone` will be rewritten to `/collections/best-seller-clone?view=canvas-sidebar`**, which makes Shopify render `collection.canvas-sidebar.json` instead of the clone template. The URL still contains `best-seller-clone` (so a path-based journey detector still fires) but the page would be the wrong layout. Child links at `:151` are worse — no exemption at all.
2. **`sections/hl-coll-extras.liquid:47-55` and `sections/cl-category-image-bar.liquid:62-70`** do the same `?view=` append from `pill_view` / `collection_view` settings. Every related-category pill and category tile on the clone page will push the shopper onto `canvas-sidebar` unless those settings are changed.
3. **The `hl-bag-router` `window.__hlBagRouter` guard** means the layout's copy (`layout/theme.liquid:289`) always wins and the grid's `mode: 'collection'` is dead. Any scoped-drawer work must account for the router already having claimed capture-phase cart-link clicks site-wide (`snippets/hl-bag-router.liquid:68-75`) — that is the "ALL other traffic unchanged" risk surface.
4. **`hl_home_url` defaults to `/collections/bestsellers`** in four places (`sections/halara-style-collection-grid.liquid:93`, `sections/collection-page-header.liquid:148`, `snippets/hl-header.liquid:47`, and `config/settings_schema.json:1295-1297`). The breadcrumb "Home" on the clone page will point back at the *old* bestsellers collection, dropping the journey.
5. **`kaching-cart-toggle`** (product 7920198287411) is inside `best-sellers` and ranks #2 by best-selling — an app/utility product that will appear as a card on the clone. Worth excluding from the cloned product list.