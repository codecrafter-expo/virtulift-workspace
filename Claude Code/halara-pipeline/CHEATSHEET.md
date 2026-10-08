# Halara → Celeste Pipeline — Cheatsheet

## ⭐ Easiest: the `list` menu
```
list                 # (Windows, via list.bat)  — or:  python list.py
```
Opens a numbered menu: Status · Status (+live store) · NEW-vs-scraped · Runs · **Scrape a collection page** · Scrape reviews · Resolve swatches · Build import · Build review CSVs · Audit · **Push to Shopify** · Assign references · Guided pipeline. Loops until you pick 0. (Scrape auto-skips already-scraped collections/products; Shopify push always previews then asks to confirm.)

---


Run everything from the repo root with `PYTHONUTF8=1`. Shopify creds auto-load from `.env`.
Active run resolves from `config/active_run` (currently `main`); override per-command with `HALARA_RUN=<name>`.

---

## A. STATUS CHECKS

### One-glance status (start here)
```
python status.py            # per-collection table (discovered/scraped/reviews/%done) + overall + build state
python status.py --new      # which config/collections.txt handles are NEW vs already scraped
python status.py --store    # also query the live Shopify store (collections + product counts + celeste-* status)
```

### Run workspaces
```
python runs.py list          # all runs (* = active) with product/review/xlsx counts
python runs.py show          # active run + resolved data/output/log paths
```

### Scrape progress (data on disk)
```
# product + review counts, per collection
python -c "import halara_common as hc;from collections import Counter;p=hc.read_json(hc.HALARA_PRODUCTS,{});print('products',len(p));print(Counter(v.get('collection') for v in p.values()))"

# review files + total real reviews migrated
python -c "import halara_common as hc;f=list(hc.REVIEWS.glob('*.json'));print('review files',len(f));print('total reviews',sum((hc.read_json(x,{}) or {}).get('migrated_count',0) for x in f))"

# collection list sizes
python -c "import halara_common as hc;[print(c.stem, len(hc.read_json(c,[]))) for c in sorted(hc.DATA.glob('collection-*.json'))]"

# failures during scrape
type runs\main\data\failed-*.txt
```

### Background job logs (tail)
```
type runs\main\logs\scrape_products_run.log
type runs\main\logs\reviews_run.log
type runs\main\logs\swatch_batch120.log
type runs\main\logs\build_batch120.log
```

### Build / swatch / output state
```
dir runs\main\output                     # combined xlsx, index, report, by-collection, pdp, pilot, batch120
dir runs\main\output\batch120            # the 120-product import xlsx
type runs\main\output\pdp\swatch_review_queue.csv   # colors needing manual eyedrop
python -c "import halara_common as hc;d=hc.read_json(hc.OUTPUT/'pdp'/'pdp_swatch_hex_map.json',{});print('resolved swatch colors',len([k for k in d if not k.startswith('_')]))"
```

### Full validation reports
```
python audit.py            # full-run fallback / image / gap audit (reads output/generation-report.json + xlsx)
python pilot_validate.py   # leggings pilot proof (prices vary, https images, reviews own-spuId, header byte-exact)
```

### Live Shopify state (reads via Admin API)
```
# token scopes
python -c "import halara_common as hc,upload_shopify_draft as U;s,t=hc.require_env('SHOPIFY_SHOP','SHOPIFY_ADMIN_TOKEN');sp=U.Shopify(s,t,U.API_VERSION);print([x['handle'] for x in sp.call('{currentAppInstallation{accessScopes{handle}}}')['currentAppInstallation']['accessScopes']])"

# all celeste- products: status + a key metafield
python -c "import halara_common as hc,upload_shopify_draft as U;s,t=hc.require_env('SHOPIFY_SHOP','SHOPIFY_ADMIN_TOKEN');sp=U.Shopify(s,t,U.API_VERSION);[print(n['node']['handle'],n['node']['status'],(n['node'].get('metafield') or {}).get('value')) for n in sp.call('{products(first:60,query:\"handle:celeste-*\"){edges{node{handle status metafield(namespace:\"custom\",key:\"pdp_brand_name\"){value}}}}}')['products']['edges']]"

# metafield definitions present
python -c "import halara_common as hc,upload_shopify_draft as U;s,t=hc.require_env('SHOPIFY_SHOP','SHOPIFY_ADMIN_TOKEN');sp=U.Shopify(s,t,U.API_VERSION);print(sorted(e['node']['key'] for e in sp.call('{metafieldDefinitions(first:100,ownerType:PRODUCT,namespace:\"custom\"){edges{node{key}}}}')['metafieldDefinitions']['edges']))"
```

### Background tasks you launched
```
# logs live under %TEMP%\claude\...\tasks\<id>.output ; or just tail the run log files above
```

---

## B. COMMANDS BY STAGE

### 0. Run management
```
python runs.py new <name>              # fresh empty run, switch to it
python runs.py new <name> --from main  # branch (copies main's data) — independent fork
python runs.py use main                # switch active run back
```

### 1. Scrape
```
python scrape_collection.py <handle>           # one collection (joggers|denim|dresses-skirts-1|leggings|tops|shorts-1)
python scrape_collection.py                    # all handles in config/collections.txt
python scrape_products.py                      # all collections (resumable)
python scrape_products.py --collection leggings
python scrape_products.py <slug> [collection]  # one product
python scrape_reviews_api.py                   # all products
python scrape_reviews_api.py --collection leggings
python scrape_reviews_api.py --cap 100 --force
```

### 2. Swatches (measured colors)
```
python resolve_swatch_map.py --sample          # sample the 15 PDP-batch colors + resolve
python resolve_swatch_map.py                    # resolve from cache (no network); degrades to interpreted
# (batch sampling for the 120 is invoked from the build flow; see notes)
```

### 3. Build Matrixify import
```
python build_import.py                                  # full catalog combined + per-collection
python build_import.py --collection leggings --outdir runs/main/output/pilot --name leggings-import
python build_import.py --slugs-file runs/main/output/preview/batch120_slugs.json --draft --no-per-collection --outdir runs/main/output/batch120 --name batch120-import
python build_import.py --slugs a,b,c --draft --name draft-test   # specific products as drafts
```

### 4. Reviews → per-product CSV
```
python build_reviews.py                                 # all products with reviews
python build_reviews.py --collection leggings --outdir runs/main/output/pilot
```

### 5. Validate
```
python audit.py
python pilot_validate.py
```

### 6. Shopify (Admin API)  — needs SHOPIFY_SHOP + SHOPIFY_ADMIN_TOKEN in .env
```
python upload_shopify_draft.py --dry-run                # parse + preview, no network
python upload_shopify_draft.py --xlsx <path> --max 5    # upload as drafts (idempotent)
python upload_shopify_draft.py --delete                 # delete products from the last upload
python assign_references.py --dry-run                   # plan the more-to-love/similar/offer/shop-this-look wiring
python assign_references.py --siblings 8 --shoplook 4   # run AFTER the Matrixify import (GIDs must exist)
```

### 7. Interactive orchestrator (does the gates for you)
```
python pipeline.py     # RUN gate -> STAGE gate -> SCOPE gate -> UPLOAD gate
```

---

## C. TYPICAL FLOWS

**Leggings pilot (proven):**
```
python scrape_reviews_api.py --collection leggings
python build_import.py --collection leggings --outdir runs/main/output/pilot --name leggings-import
python build_reviews.py --collection leggings --outdir runs/main/output/pilot
python pilot_validate.py
```

**120-product launch batch (current deliverable):**
```
python build_import.py --slugs-file runs/main/output/preview/batch120_slugs.json --draft --no-per-collection --outdir runs/main/output/batch120 --name batch120-import
# -> import runs/main/output/batch120/batch120-import.xlsx via the Matrixify app
python assign_references.py        # AFTER the import completes
```

**Fresh full run:**
```
python scrape_collection.py  ->  python scrape_products.py  ->  python scrape_reviews_api.py
->  resolve_swatch_map (--sample)  ->  python build_import.py  ->  python build_reviews.py  ->  python audit.py
```

---

## D. CONFIG / INPUTS YOU EDIT
- `config/collections.txt`     — collection URLs to crawl
- `config/pairing.yaml`        — source product + handle prefix
- `manual_overrides.json`      — eyedropper hex overrides + per-label crop (`{hex:{}, crop:{}}`)
- `.env`                       — SHOPIFY_SHOP / SHOPIFY_ADMIN_TOKEN / SHOPIFY_API_VERSION

## E. KEY OUTPUT LOCATIONS (active run = runs/main)
- `runs/main/output/batch120/batch120-import.xlsx`   — 120-product Matrixify import
- `runs/main/output/halara-import.xlsx`              — full combined import
- `runs/main/output/reviews/<handle>.csv`            — per-product review CSVs
- `runs/main/output/pdp/`                            — swatch map, resolution report, review queue, defs
- `runs/main/logs/`                                  — run logs

## F. BLOCKED / MANUAL (not commands)
- Publish to channels → needs `read_publications`+`write_publications` token scope.
- Matrixify import of the xlsx → done in the Matrixify app UI.
- Review-app import of the CSVs → done in the review app.
- Live theme edits backup/revert → `runs/main/theme_live/_orig/` (re-PUT to revert).
