Recon complete. Full inventory:

# "Halara" AUDIT — complete inventory (read-only, nothing changed)

Shop `celestelamour.com` · 408 products · 91 collections · 9,171 metaobjects · 20,593 files · theme `theme_merged_sep28`

## HEADLINE

The user's framing ("keep all the product names the same but remove halara") assumed the problem is in product titles. **It is not.** Product titles/handles/vendor/type/SEO/body_html are 100% clean — the previous zero-titles check is **confirmed**, and `custom.pdp_title_override` has *already* been de-Halara'd (e.g. `Flex™ High Waisted Pockets Washed Casual Bootcut Jeans`).

The word survives in **three** shopper-visible places, and the dominant one is **image alt text**, which was never migrated alongside the titles.

| # | Surface | Volume | Verdict |
|---|---|---|---|
| **A1** | **Product media ALT text** | **4,737 files / 707 distinct alts / 59 product names; 3,397+ on 60 ACTIVE products** | **(a) visible — biggest surface by 100×** |
| **A2** | Collection `halara-ultrasculpt™-leggings` **title** | 1 | **(a) visible** |
| **A3** | `custom.celeste_reviews` → `[].b` review body | 2 strings, 78 occurrences, 26 products (all DRAFT/UNLISTED) | **(a) visible** |
| **A4** | `blocks/ai_gen_block_cab90a9.liquid:1099` schema default | 1 | **(a) latent** — currently shadowed |

Everything else — **524 of 525 theme hits**, all metafield URL hits, the 180-product tag, both collection handles — is internal and **must not be touched**.

---

## 1. PRODUCTS (408 queried via Admin API 2024-10)

### Clean — verified zero
| Field | Hits |
|---|---|
| `title` | **0** ← previous check confirmed |
| `handle` / `productType` / `vendor` | 0 / 0 / 0 |
| `seo.title` / `seo.description` | 0 / 0 |
| `descriptionHtml` (body_html) | **0** |
| `custom.pdp_brand_name` (210 products) | **0** — values already `Celeste L'Amour`, `Celeste L'Amour Flex` |
| `custom.pdp_title_override` (211) | **0** — already renamed |
| `descriptors.short_description` (182) | **0** |
| `custom.pdp_fabric_title` (107) | **0** |
| all 16 `hl_filter.*` keys | 0 |

### Tag — `hl-halara` on **180 products** → **(b) DO NOT RENAME**
It is a **routing slug**, not copy. Live tag-filter URLs depend on it:
- `templates/collection.hl-bestsellers.json:71` `grid_promo_link: /collections/shorts/hl-halara`
- same file `:223,:231,:239,:247,:255,:263,:271` → `/collections/{joggers,shorts,dresses-skirts,tops,denim,flare-leggings,yoga-pilates}/hl-halara`

**Verified it never renders as text.** `snippets/breadcrumb.liquid:86` *would* print `{{ current_tags | join: ' + ' }}`, but it is only reached from `sections/collection-page-header.liquid:170` under `layout == 'outside'/'outside_no_border'`; both in-scope templates set `layout: 'inside'` (`collection.canvas-sidebar.json`, `collection.hl-bestsellers.json`), and the `inside` branch at `collection-page-header.liquid:146-152` prints `{{ page_heading }}`. All eight linked collections use `templateSuffix=canvas-sidebar`. Renaming the tag breaks 8 live links for zero visible gain.

### Metafield VALUES — field-level breakdown
| namespace.key | JSON path | hits | URL? | Verdict |
|---|---|---|---|---|
| `custom.celeste_reviews` | `[].b` | **78** | no | **(a) COPY** |
| `custom.celeste_reviews` | `[].id` | 3,200 | no | **(b)** internal review key; `sections/celeste-product-reviews.liquid` never outputs `.id` |
| `custom.celeste_reviews` | `[].img` | 54 | `ci.halaracdn.com` | **(b) asset URL** |
| `custom.pdp_fabric_features` | `[].icon` | 497 | `mpi.halaracdn.com` | **(b) asset URL** |
| `custom.pdp_highlight_cards` | `[].image` | 328 | `mpir.halaracdn.com` | **(b) asset URL** |
| `judgeme.review_widget_data` | `.image_url` | 1 | `halarastatic` inside a Shopify CDN filename | **(b) asset URL** |

Only `[].b` is copy. Every other hit is an image URL — **not rewritable**, as instructed.

---

## 2. COLLECTIONS (91)

| Handle | Field | Current | Verdict |
|---|---|---|---|
| `halara-ultrasculpt™-leggings` | **title** | `Halara UltraSculpt™ Leggings` | **(a) VISIBLE — rename** |
| `halara-ultrasculpt™-leggings` | handle | — | **(b)** route; referenced at `templates/collection.canvas-sidebar.json:9` as a `collection` setting |
| `halara-leggings` | handle | title is already clean (`Leggings`) | **(b)** route; 7 links + main-menu depend on it |
| `offer-volume-break` | descriptionHtml | `…See docs/halara-cart-drawer/discount-governance/DISCOUNT-GOVERNANCE.md` | **(b)** internal repo doc path — but it is an **operator note leaking into a rendered collection description**; worth deleting on its own merits, not as a Halara rename |

Both collection descriptions and all `seo.*` fields are otherwise clean.

**Handle-rename blast radius** (if you rename despite the advice): `collection.canvas-sidebar.json:9,46,100,154,556,580,604` · `collection.offer.json:200,224,248` · `collection.hl-bestsellers.json:215` · menu `main-menu` item `Collection → /collections/halara-leggings`.

---

## 3. THEME — 525 hits across 54 files → **1 is (a), 524 are (b)**

Classified with a per-file state machine over `{% comment %}`/bare `comment` (inside `{% liquid %}`), `{% doc %}`, `{% schema %}`, `<style>`, `<script>`, and `/* */`, then re-verified every candidate by character-offset mask.

### (a) — the ONLY shopper-visible theme hit
**`blocks/ai_gen_block_cab90a9.liquid:1099`**
```json
"default": "Curve-Hugging, Halara UltraSculpt™ Fabric"
```
Setting `tab2_title`, rendered at **`:509`** as
`<h3 class="ai-accordion-title-{{ ai_gen_id }}">{{ mf_fab_title | default: block.settings.tab2_title }}</h3>`

Currently **shadowed twice**: `mf_fab_title` = `custom.pdp_fabric_title` (`:443`, clean on all 107 products) and the only consumer already overrides it — `templates/product.buy-2-get-1-free.json:852` → `"tab2_title": "Curve-Hugging, Celeste L'Amour UltraSculpt™ Fabric"`. It renders the moment the block is added elsewhere or the field is cleared. Fix it as hygiene.

### (b) — 524 hits, DO NOT TOUCH
| Reason | Count | Representative |
|---|---|---|
| `{% comment %}` / bare `comment` blocks | 101 | `sections/hl-bag.liquid:833,913,1019,1120,1144,1624,1909`; `snippets/hl-header.liquid:30,45,55,71`; `snippets/hl-bag-line.liquid:52,70,166`; `sections/gs-cart-drawer.liquid:50` — all verified inside `comment`/`endcomment` inside `{% liquid %}` |
| CSS comments | 82 | `assets/hl-bag.css:2,52,114`; `assets/hl-pdp-parity.css:2-4`; `assets/celeste-capture.css:5,7,37,48` |
| JS comments | 63 | `assets/celeste-capture.js:5,195,846,…,2119-2121,2195` |
| Other comments | 57 | incl. **`blocks/ai_gen_block_cab90a9.liquid:40`** — inside `{% doc %}` `@prompt`, never renders |
| **CSS selectors / class names** | **138** | `.shopdev-halara-legging-product-page-new` × ~75 (`assets/pdp-size-chart-v2.css`, `sections/celeste-swatch-expander.liquid`); `.clc-cap[data-clc-skin="halara"]` × 8 (`assets/celeste-capture.css:93,108-114`); `.section-halara-style-collection` |
| Schema admin strings (`name`/`label`/`info`) | 16 | `sections/hl-bag.liquid:2231` "Halara bag"; `hl-checkout.liquid:602`; `hl-drawer.liquid:70`; `hl-quick-data.liquid:121`; `hl-size-guide.liquid:115`; `halara-style-collection-grid.liquid:3630,3925,4071,4176,4200,4681`; `config/settings_schema.json:1291,1296,1297`; `header-celeste.liquid:324` — merchant-facing theme editor only |
| Template-suffix / `?view=` route values | 6 | `assets/hl-drawer.js:47`; `assets/hl-checkout.js:374`; `templates/cart.hl-checkout.json:67`; **`sections/hl-drawer.liquid:77` `"default": "halara"`** (the `cart_view` suffix — functional, not copy); `snippets/gs-cd-scope.liquid:16` `when 'cart.halara'` |
| Route/handle refs in JSON | 21 | the `/collections/halara-leggings/*` and `/hl-halara` links above; `sections/header-group.json:100` `"menu": "halara-inspired-menu"` |
| Code identifiers | 9 | `halara-style-collection-grid`, `shopdev-halara-legging-product-page-new`, `_assets_index.json:893,1173,2123` |
| Data attribute (JS hook) | 1 | `sections/halara-style-collection-grid.liquid:30` `data-section-type="halara-style-collection"` |
| Asset URL host | 4 | `halaracdn`/`halarastatic` |

`locales/` — **zero hits.** No JS DOM injection: grep for `textContent|innerHTML|innerText|insertAdjacent|createTextNode|setAttribute` + Halara returns nothing.

---

## 4. METAOBJECTS & FILES

- **Metaobjects: 9,171 across 27 definitions (incl. `gymshark_review` ×8,957, `product_highlights`, `pdp_fabric_features`, `pack_ladder`) — ZERO "halara"** in any handle, displayName or field value. Nothing to do.
- **Files: 4,737 with "Halara" in ALT TEXT → (a), see §5.** Separately 22 files carry `halarastatic` in the *filename* → **(b) asset path**.
- **Pages: 11, zero hits.** **Menus:** `main-menu` item URL (route, above) + menu `halara-inspired-menu` handle/title — **(b)**, handle is wired to `sections/header-group.json:100`; menu titles do not render on the storefront.

---

## 5. PROPOSED REPLACEMENTS

Rule `s/\bHalara\b//i` then collapse doubled spaces, tighten space-before-punctuation, trim. **Validated against the store's own prior work: 59 of 60 alt-derived names match `custom.pdp_title_override` byte-for-byte.**

### A1 — media alt text: 59 names, all uniform
Every one of the 4,737 alts has **exactly one** occurrence, always the **leading** word (`Halara ` prefix, 0 exceptions), and the format is `<name> - <Colour>`. So the whole job is: **strip the leading `"Halara "`, keep the colour suffix.** No double-space or trim hazard on any of the 59. Case is uniform (`Halara` ×4737 — no lowercase variants).

| Current | Replacement |
|---|---|
| `Halara Flex™ High Waisted Pockets Washed Casual Bootcut Jeans` (176 imgs) | `Flex™ High Waisted Pockets Washed Casual Bootcut Jeans` |
| `Halara UltraSculpt™ High Waisted Butt Lifting Tummy Control Pocket Shaping Workout Leggings` (171) | `UltraSculpt™ High Waisted Butt Lifting Tummy Control Pocket Shaping Workout Leggings` |
| `Halara UltraSculpt™ High Waisted Scrunch Butt Lifting Tummy Control Pocket Shaping Workout Biker Shorts 5''` (155) | `UltraSculpt™ … Biker Shorts 5''` |
| `Halara HeatCore Turtleneck Long Sleeve Thumb Hole Casual Warming Top` (80) | `HeatCore Turtleneck Long Sleeve Thumb Hole Casual Warming Top` |
| `Halara Ultrasculpt™ Heat High Waisted …` (57) | `Ultrasculpt™ Heat High Waisted …` (note: lowercase `s` in source — preserve it) |
| …all 59 follow identically | strip `Halara ` |

The 60 affected products are all **ACTIVE**: `atelier-flare-pant`, `atelier-mid-rise-flare`, `luxe-bootcut-jean`, `luxe-denim-legging`, `flex-{bootcut,skinny,slim,straight,wide-leg}-jean`, `low-rise-{baggy,bootcut,flare}-jean`, `mid-rise-{bootcut,straight}-jean`, `crossover-flare-jean`, `relaxed-wide-leg-jean`, `rolled-wide-leg-jean`, `striped-wide-leg-jean`, `denim-{bermuda-short,midi-skirt,overalls}`, `flex-{a-line,denim}-short`, `sculpt-denim-short`, `sparkle-denim-sweatpant`, `ultrasculpt-{biker-3,biker-9,lace-flare,leopard-legging,pedal-pusher,ruched-legging,twist-tank}`, `lift-biker-{5,7}`, + 26 `celeste-*` handles.

**Two caveats:** (i) my per-product `media(first:60)` hit the page cap on ~40 products, so 3,397 is a floor — the Files-level 4,737 is the true total; (ii) one product's `pdp_title_override` keeps a brand prefix, so match alt to override rather than blind-stripping if you want them identical:
```
celeste-socinched-high-waisted-butt-lifting-tummy-control-side-pocket-shaping-training-ultrasculpt-leggings
  alt-derived        : UltraSculpt™ High Waisted Scrunch Butt Lifting … Training Leggings
  pdp_title_override : Celeste L'Amour UltraSculpt™ High Waisted Scrunch Butt Lifting … Training Leggings
```

### A2 — collection title
`Halara UltraSculpt™ Leggings` → **`UltraSculpt™ Leggings`**
Leave handle `halara-ultrasculpt™-leggings` alone (route; note it also contains a raw `™` — already URL-hostile, but changing it breaks `collection.canvas-sidebar.json:9`).

### A3 — review bodies (26 products, DRAFT/UNLISTED; UNLISTED is still reachable by direct URL)
Blind deletion breaks the grammar — these need a **rewrite**, not a strip:

| Current | Naive strip (broken) | Proposed |
|---|---|---|
| `Perfect fit! Thank you, Halara!` | `Perfect fit! Thank you,!` ✗ | `Perfect fit! Thank you, Celeste!` |
| `So satisfied with these pants — Halara is my new favorite place for pants. Definitely worth the money.` | `So satisfied with these pants — is my new favorite…` ✗ | `So satisfied with these pants — Celeste is my new favorite place for pants. Definitely worth the money.` |

### A4 — theme
`blocks/ai_gen_block_cab90a9.liquid:1099` → `"default": "Curve-Hugging, Celeste L'Amour UltraSculpt™ Fabric"` (aligns the default with the live override at `templates/product.buy-2-get-1-free.json:852`).

### Explicitly NOT rewritten
`halaracdn.com` / `halarastatic.com` image URLs (880 metafield occurrences + 22 filenames) · tag `hl-halara` · collection handles · `?view=halara` / `cart.halara.json` · `.shopdev-halara-legging-product-page-new` and `[data-clc-skin="halara"]` CSS · `data-section-type="halara-style-collection"` · section/menu/file identifiers · every comment.

---

## Note for the wider build

`_recon_products_full.json`, `_recon_collections.json`, `_recon_metaobjects.json`, `_recon_files.json`, `_recon_media_alt.json`, `_recon_pages.json`, `_recon_menus.json`, `_recon_mo_defs.json` were written to `C:/Users/keita/OneDrive/Desktop/Claude Code/halara-pipeline/` as API dumps for reuse. No theme or Shopify data was modified.

Two things another subsystem should know: the `hl-halara` tag and the `halara-leggings` / `halara-ultrasculpt™-leggings` handles are load-bearing for the collection→tag-filter links in `templates/collection.hl-bestsellers.json`, so the `best-seller-clone` collection work must not assume they can be renamed. And `offer-volume-break`'s collection description currently renders an internal repo path (`docs/halara-cart-drawer/discount-governance/DISCOUNT-GOVERNANCE.md`) to shoppers — unrelated to the rename, but it is a real copy leak worth fixing while you are in there.