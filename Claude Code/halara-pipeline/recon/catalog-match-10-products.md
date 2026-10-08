## A/B/C/D — Halara ↔ Celeste catalog reconciliation

**Key method finding (use this, not titles):** the store keeps the original Halara product name in the metafield **`custom.pdp_title_override`** (only "Halara " is stripped / rebranded). 211 of 408 products carry it. That is the reliable join key — handles are *not* reliable, because a chunk of the catalog was re-handled to short marketing slugs (`atelier-mid-rise-flare`, `low-rise-baggy-jean`, `ultrasculpt-everyday-legging-b2g1f-49-95` …) with no trace of the Halara slug. Live Halara `<title>` + the `ProductGroup` JSON‑LD (`hasVariant[].color/size/offers.price`) + the live promo badge gave an independent confirmation for every row.

### Summary table

| # | Screenshot (truncated) | Verdict | Store handle | Halara slug | Corroboration |
|---|---|---|---|---|---|
| 1 | Halara Flex™ DayStretch High Waisted… $39.95 B2G1F | **MISSING** (85%) | — | `ecocloudful™-fabric-high-waisted-plicated-side-pocket-straight-leg-work-pants` | live $39.95 + badge "Buy 2 Get 1 of them for Free", 35 colours |
| 2 | Halara UltraSculpt™ High Waisted Scrunc… $39.95/$44.95 B2G1F | **EXISTS** | `celeste-socinched-high-waisted-butt-lifting-tummy-control-side-pocket-shaping-training-ultrasculpt-leggings` | `socinched-high-waisted-butt-lifting-tummy-control-side-pocket-shaping-training-ultrasculpt-leggings` | live $39.95 + "Buy 2 Get 1 of them for Free"; 22 Halara colours vs 21 in store |
| 3 | Halara Flex™ Asymmetric Low Rise Zipper… $44.95/$54.95 B2 10%/B3 20% | **MISSING** | — | `Halara-Flex-Asymmetric-Low-Rise-Button-Zipper-Multiple-Pockets-Wide-Leg-Washed-Stretchy-Knit-Casual-Jeans-10-534` | live $44.95, badges 10% Off / 20% Off, 14 denim colours |
| 4 | Halara Flex™ DayStretch Mid Rise Side… $39.95/$44.95 B2/$59 | **EXISTS** | `atelier-mid-rise-flare` | `Halara-Flex-High-Waisted-Side-Zipper-Pocket-Work-Flare-Pants-10-566` | `tov` = "Flex™ DayStretch Mid Rise Side Zipper Pocket Work Flare Pants"; live $39.95 + "Buy 2 For $59, 4 For $118" |
| 5 | Halara UltraSculpt™ High Waisted Tummy… $34.95/$39.95 B2/$59 | **EXISTS** (dupes) | `ultrasculpt-everyday-legging-b2g1f-49-95` | `everyday-leggings-high-rise-full-length-side-pocket` | `tov` exact; live $34.95 + "Buy 2 For $59, 4 For $118"; 29 Halara colours vs 25 in store |
| 6 | Mid Rise Zipper Pocket Corduroy Casual… $34.95 | **EXISTS** | `celeste-mid-rise-button-zipper-side-pocket-corduroy-casual-pants` | `mid-rise-button-zipper-side-pocket-corduroy-casual-pants` | `tov` byte-identical to live title; live $34.95 |
| 7 | Halara Flex™ High Waisted Pocket Wide… $39.95 B2G1F | **MISSING** | — | `high-waisted-plicated-side-pocket-wide-leg-solid-palazzo-waffle-casual-pants` | live title "Halara Flex™ High Waisted Pocket Wide Leg Waffle Work Pants", $39.95 + "Buy 2 Get 1 of them for Free", 32 colours incl. Anemone/Meadow Mauve/Rose Tan (dusty pink) |
| 8 | One Shoulder Long Sleeve Thumb Hole… $39.95 B2G1F | **EXISTS** | `celeste-one-shoulder-long-sleeve-thumb-hole-curved-hem-high-low-quick-dry-yoga-sports-top-built-in-bra-10-918` | `one-shoulder-long-sleeve-thumb-hole-curved-hem-high-low-quick-dry-yoga-sports-top-built-in-bra-10-918` | `tov` byte-identical; live $39.95 |
| 9 | Halara Flex™ High Waisted Back Side… $34.95 | **EXISTS** | `celeste-high-waisted-back-side-pocket-slight-flare-work-pants` | `high-waisted-back-side-pocket-slight-flare-work-pants` | `tov` = "Flex™ High Waisted Back Side Pocket Slight Flare Work Pants"; live $34.95; only Halara product with that prefix |
| 10 | DayStretch High Waisted Pockets Straight… $34.95 | **EXISTS** | `celeste-high-waisted-button-multiple-pockets-straight-leg-casual-pants` | `high-waisted-button-multiple-pockets-straight-leg-casual-pants` | `tov` byte-identical; live $34.95; 32-colour × 6-size grid (XXS–XL) matches Halara's 35/XXS–XL |

**7 EXISTS · 3 MISSING.**

---

### A — per-product live detail (EXISTS)

All seven share `templateSuffix = buy-2-get-1-free` and `vendor = Celeste L'Amour`.

**#2** `gid://shopify/Product/7844806524979` — "Celeste L'Amour UltraSculpt™ High Waisted Scrunch Butt Lifting Tummy Control Pocket Shaping Training Leggings" · ACTIVE · $39.95 · type `Leggings` · 105 variants · Color(21) × Size(5)
**#4** `gid://shopify/Product/7847387168819` — "Atelier™ Mid-Rise Flare" · ACTIVE · $39.95 · type `Pants` · 105 variants · Color(21) × Size(5)
**#5** `gid://shopify/Product/7984852140083` — "UltraSculpt™ Everyday Legging" · ACTIVE · $49.95 · productType **empty** · 125 variants · Color(25) × Size(5)
**#6** `gid://shopify/Product/7847399850035` — "Corduroy Mid-Rise Pant" · ACTIVE · $34.95 · type `Pants` · 80 variants · Color(16) × Size(5)
**#8** `gid://shopify/Product/7847449002035` — "One-Shoulder Yoga Top" · ACTIVE · $39.95 · type `Sports Tops` · 60 variants · Color(12) × Size(5)
**#9** `gid://shopify/Product/7847382810675` — "Atelier™ Kick-Flare Pant" · ACTIVE · $34.95 · type `Pants` · 105 variants · Color(21) × Size(5)
**#10** `gid://shopify/Product/7847383433267` — "Motion™ Straight Pant" · ACTIVE · $34.95 · type `Pants` · 192 variants · Color(32) × Size(6: XXS,XS,S,M,L,XL)

**Uncertainty to flag**

- **#1** — my two candidates, both plausible on garment (grey, side pockets, loose leg):
 1. `ecocloudful™-fabric-high-waisted-plicated-side-pocket-straight-leg-work-pants` → "Halara Flex™ DayStretch High Waisted Pocket **Straight Leg** Work Pants", live **$39.95**, badge **"Buy 2 Get 1 of them for Free"**, 35 colours (Silent Storm / Deep Red Grey are the greys). **MISSING from store** — confidence **~85%** (price *and* promo both match exactly, and it is the only $39.95 "Halara Flex™ DayStretch High Waisted" SKU with a B2G1F badge).
 2. `atelier-flare-pant` (store, `gid://shopify/Product/7847390412851`, $39.95, Color(22) × Size(5)) → `tov` "Flex™ DayStretch High Waisted Pocket Work Flare Pants". **EXISTS**, but Halara's live price is now **$49.95** and its badge is 10%/20% Off, not B2G1F — confidence **~15%**.
 I read #1 as MISSING, but if the grid screenshot is older than Halara's current pricing, candidate 2 flips it to EXISTS.
- **#5** — the store has **three ACTIVE clones** of this one Halara product plus ~20 DRAFT offer-test clones. Ranked: `ultrasculpt-everyday-legging-b2g1f-49-95` (Color 25 — closest to Halara's 29, 51 custom mfs) > `lamour-ultrasculpt-high-waisted-scrunch-butt-lifting-tummy-control-pocket-shaping-training-leggings` ($44.95, Color 20, `gid://…/7844806492211`, *no* `pdp_title_override`) > `seamless-scrunch-legging-image-test` ($49.95, Color 6). The new journey has to pick one deliberately; all three currently render.
- **#2** likewise has near-clones: `celeste-ultrasculpt™-high-waisted-scrunch-butt-lifting-tummy-control-pocket-shaping-training-leggings-copy` (ACTIVE $39.95, Color 18 × Size 6) and `high-waisted-scrunch-butt-lifting-tummy-control-pocket-shaping-training-leggings` (DRAFT).
- **#3 is not `low-rise-baggy-jean`.** That product's `tov` is "Flex™ Low Rise Zipper Pockets Washed Baggy Wide Leg Casual Jeans" = Halara spu 262297 (`halaramagic™-low-rise-button-zipper-multiple-pockets-washed-stretchy-knit-wide-leg-casual-jeans`, 12 colours — matches its 12 store colours). The **Asymmetric** variant (spu 272809) is a separate Halara SKU and is absent.

---

### B — metafield gap vs the reference

Reference `celeste-socinched-…-shaping-workout-ultrasculpt-leggings-10-556` (`gid://shopify/Product/7844806557747`) = **62 metafields total = 40 `custom` + 22 other** (`hl_filter`×9, `judgeme`×3, `air_reviews_product`×3, `allProduct`, `isEmpty`, `isOptimize`, `foxkit-discount`, `mc-facebook`, `mm-google-shopping`, `descriptors`).

| # | handle | total | custom | Missing vs reference |
|---|---|---|---|---|
| 2 | `celeste-socinched-…-training-ultrasculpt-leggings` | 51 | 38 | `custom.offer_collection`, `custom.pdp_community_title`, `custom.pdp_promo_collection`, **`hl_filter.activity/category/color/fabric/function/length/pattern/rise/size_type` (all 9)** |
| 4 | `atelier-mid-rise-flare` | 61 | 39 | `custom.pdp_fabric_description`, `custom.pdp_fabric_title`, `hl_filter.function` |
| 5 | `ultrasculpt-everyday-legging-b2g1f-49-95` | 73 | 51 | `custom.pdp_community_title` |
| 6 | `celeste-mid-rise-button-zipper-side-pocket-corduroy-casual-pants` | 60 | 39 | `custom.pdp_fabric_description`, `custom.pdp_fabric_title`, `hl_filter.function` |
| 8 | `celeste-one-shoulder-…-built-in-bra-10-918` | 56 | 36 | `custom.pdp_community_title`, `custom.pdp_designed_for_items`, `custom.pdp_fabric_description`, `custom.pdp_fabric_title`, `hl_filter.fabric`, `hl_filter.length`, `hl_filter.rise` |
| 9 | `celeste-high-waisted-back-side-pocket-slight-flare-work-pants` | 61 | 39 | `custom.pdp_fabric_description`, `custom.pdp_fabric_title`, `hl_filter.function` |
| 10 | `celeste-high-waisted-button-multiple-pockets-straight-leg-casual-pants` | 61 | 39 | `custom.pdp_fabric_description`, `custom.pdp_fabric_title`, `hl_filter.function` |

Notes for the launch gap:
- The **reference is not the ceiling** — #5 carries 51 custom keys (12 keys the reference lacks). If "complete" means the richest PDP, `ultrasculpt-everyday-legging-b2g1f-49-95` is the better template.
- The systemic gap across the pants is exactly **two keys**: `custom.pdp_fabric_title` + `custom.pdp_fabric_description`, plus `hl_filter.function`. Cheap to close.
- **#2 is the worst offender**: it is missing the *entire* `hl_filter` namespace (9 keys), so it will not appear in any faceted collection filter — that matters directly if the `best-seller-clone` collection is filter-driven.
- **#5's `productType` is empty string** (reference is `Leggings`); `lamour-ultrasculpt-…-training-leggings` is also empty and additionally has no `pdp_brand_name` / `pdp_title_override`.

---

### C — the three MISSING products on halara.com

**#1 — Halara Flex™ DayStretch High Waisted Pocket Straight Leg Work Pants**
`https://www.halara.com/products/ecocloudful%E2%84%A2-fabric-high-waisted-plicated-side-pocket-straight-leg-work-pants` (slug contains a literal `™`)
Live $39.95 · badge "Buy 2 Get 1 of them for Free" · **646 JSON-LD variants** · **35 colours** · Size bases (9): XXS, XS, S, M, L, XL, 1X, 2X, 3X · **Length/inseam (5): Petite, Regular, Tall, Extra Tall, Ultra Tall** (plus-sizes 1X–3X carry no length).

**#3 — Halara Flex™ Asymmetric Low Rise Zipper Pockets Baggy Wide Leg Washed Casual Jeans**
`https://www.halara.com/products/Halara-Flex-Asymmetric-Low-Rise-Button-Zipper-Multiple-Pockets-Wide-Leg-Washed-Stretchy-Knit-Casual-Jeans-10-534`
Live $44.95 · badges 10% Off / 20% Off · **299 variants** · **14 colours** (Mottled Dark Blue Denim, Paint Blue Denim, Estate Blue Denim, Deep Ink Black Denim, Beige Denim, Light Khaki Denim, Drizzle Denim, Cool Gray Denim, Blue Flower Denim, Blue Spruce Denim, Blue Surf Denim, Light Azure Denim, Light Blue – Glacier Light Blue, Malibu Blue Denim) · Size bases (10): XXS, XS, S, M, L, XL, XXL, 1X, 2X, 3X · **Length (5): Petite, Regular, Tall, Extra Tall, Ultra Tall**.

**#7 — Halara Flex™ High Waisted Pocket Wide Leg Waffle Work Pants**
`https://www.halara.com/products/high-waisted-plicated-side-pocket-wide-leg-solid-palazzo-waffle-casual-pants`
Live $39.95 · badge "Buy 2 Get 1 of them for Free" · **538 variants** · **32 colours** (dusty pinks: Anemone, Meadow Mauve, Rose Tan; greys: Grisaille, Waffle Gray, Mink Ash) · Size bases (10): XXS, XS, S, M, L, XL, XXL, 1X, 2X, 3X · **Length (6): Extra Petite, Petite, Regular, Tall, Ultra Tall**.

All three carry a 3‑option structure (**Color × Size × Length**) that no store product has — every live Celeste product is **Color × Size only**. Importing them faithfully means either a third option or folding length into the Size value.

Useful: all three are **already scraped locally** (`runs/main/data/raw/<slug>/next_data.json` + entries in `runs/main/data/halara-products.json` + `variant-images.json` with 32 / 13 / 29 colour image sets). The snapshots are **stale** (#3 recorded $54.95 vs live $44.95; #7 recorded $34.95/29 colours vs live $39.95/32 colours), so a re-scrape needs `--force`.

---

### D — the existing scraper (exact commands)

Everything from the repo root, `PYTHONUTF8=1`, credentials auto-loaded from `.env`; active run resolves from `config/active_run` (= `main`) — `CHEATSHEET.md:12`, `CHEATSHEET.md:103`, `CHEATSHEET.md:121`.

**1. Scrape one named Halara product** (`scrape_products.py:475-492`, docstring `:16-21`):

```
cd "C:/Users/keita/OneDrive/Desktop/Claude Code/halara-pipeline"
PYTHONUTF8=1 python scrape_products.py <halara-slug> [collection] [--force]
```

e.g. for #3:
```
PYTHONUTF8=1 python scrape_products.py Halara-Flex-Asymmetric-Low-Rise-Button-Zipper-Multiple-Pockets-Wide-Leg-Washed-Stretchy-Knit-Casual-Jeans-10-534 denim --force
```

It GETs `https://www.halara.com/products/<slug>` with browser headers (`scrape_products.py:36-48`), parses the `__NEXT_DATA__` script (`:44-45`, `:80-84`) at path `props.pageProps.dataResult.props.reqGoodsBasicInfo` (`:107-110`), and writes `runs/main/data/raw/<slug>/next_data.json`, an entry in `runs/main/data/halara-products.json`, and colour→image lists in `runs/main/data/variant-images.json` (`scrape_products.py:399-426`). **I verified the `__NEXT_DATA__` + `reqGoodsBasicInfo` contract is still live on halara.com today** — the scraper is not stale.

Two gotchas worth knowing before you run it:
- `scrape_products.py:404-406` **skips** any slug whose `next_data.json` already exists unless `--force` — all three MISSING products will silently no-op without it.
- The docstring at `scrape_products.py:20` advertises `<slug> [<slug> ...]`, but `main()` at `scrape_products.py:486-492` takes `positional[0]` as the slug and `positional[1]` as the **collection name**. Passing two slugs scrapes only the first and mislabels its collection. One slug per invocation.

**2. Build its Shopify (Matrixify) import** (`build_import.py:456-470`, `CHEATSHEET.md:121`):

```
PYTHONUTF8=1 python build_import.py --slugs <halara-slug> --draft --no-per-collection \
  --outdir runs/main/output/newbatch --name newbatch-import
```

Writes `runs/main/output/newbatch/newbatch-import.xlsx`. `--slugs` is a comma-separated list filtered against the **exact** keys of `runs/main/data/halara-products.json` (`build_import.py:464-465`, `:493-494`) — slugs are case- and `™`-sensitive, so `ecocloudful™-fabric-…` must be passed verbatim. `--draft` sets Status=Draft / Published=False (`:469-470`); the new handle is `celeste-<slug>` (`config/pairing.yaml:22`). All required inputs exist: `config/source-template.xlsx`, `config/field-map.yaml`, `config/pairing.yaml`.

Then, per `CHEATSHEET.md:120,139,164` and `CHEATSHEET.md:191`: import the xlsx via the **Matrixify app UI** (not scriptable), or `PYTHONUTF8=1 python upload_shopify_draft.py --xlsx runs/main/output/newbatch/newbatch-import.xlsx --max 5`, then `PYTHONUTF8=1 python assign_references.py` **after** the GIDs exist. Reviews are a separate pass: `python scrape_reviews_api.py` → `python build_reviews.py` → CSV import in the review app.

---

### Files / artifacts I produced (read-only recon; no project file was edited)

- `C:/Users/keita/OneDrive/Desktop/Claude Code/halara-pipeline/_store_full.json` — all 408 live store products with handle, title, status, templateSuffix, variant count, full option values, price, `pdp_title_override`, `pdp_promo_text`, and every metafield namespace/key. This is the lookup table for any further matching.
- `C:/Users/keita/OneDrive/Desktop/Claude Code/halara-pipeline/_ref_mf.json` — the reference product's 40 `custom` keys.

Best existing local asset for this subsystem, which I'd flag for whoever builds next: `C:/Users/keita/OneDrive/Desktop/Claude Code/halara-pipeline/runs/main/data/halara-products.json` holds **3,822 scraped Halara products** with slug, title, price, compare-at price, promo text, colours, sizes and reviews — enough to resolve any future screenshot offline before touching the network.