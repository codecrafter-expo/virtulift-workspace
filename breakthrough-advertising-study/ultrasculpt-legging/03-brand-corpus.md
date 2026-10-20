# Multi-brand review corpus — the high-waisted / tummy-control / compression legging market

**Built 2026-10-19. Cost: $0.** Public review-widget endpoints only — the same
data every visitor's browser receives.

## Why more than one brand

Ch. 1 asks what **the market** wants, not what one seller's customers say. A
single-brand corpus cannot answer it, and the two we had were both compromised
for this purpose:

- **Halara** — 495 retrievable against a displayed 24,135, and **zero 1–2★**.
  Positively censored, so useless for objections.
- **Celeste's imported pool** — 4,000 records, 263×5★ + 37×4★, **no 1–3★ at
  all**, carrying `ci.halaracdn.com` image URLs.

Objections are not a nice-to-have here. They are the raw material for Ch. 10
Redefinition, and the Ch. 3 sophistication read depends on knowing which claims
the market has stopped believing.

## The brand set

Chosen as leaders on the specific promise — high-waisted, tummy-control,
compression, and in several cases scrunch/butt-lift.

| Brand | Platform | In-scope products | Why it's in |
|---|---|---|---|
| **Gymshark** | Bazaarvoice | 169 (already on disk) | 9,073 reviews, scrunch-vs-seamless breakdown |
| **Halara** | own API | 1 | The subject product itself |
| **Girlfriend Collective** | Okendo | 53 | "Compressive High-Rise" is the category benchmark |
| **Set Active** | Okendo | 40 | "FormCloud" compression line |
| **Beyond Yoga** | Yotpo | 50 | Spacedye high-waisted midi, mass premium |
| **Oner Active** | Yotpo | 30 | Scrunch / sculpt, direct competitor |
| **POPFLEX** | Yotpo | 18 | Blogilates; high-waisted with pockets |
| **CRZ Yoga** | Judge.me | 61 | Huge in tummy-control, Amazon-adjacent |
| **AYBL** | Judge.me | 24 | Scrunch / shaping, direct competitor |
| **Baleaf** | Judge.me | 79 | Volume tummy-control player |
| **NVGTN** | Judge.me | 49 | The scrunch-legging brand |

Eleven brands beyond the subject product, 516 in-scope products catalogued.

## Method

Two scripts, both strictly serial with a 2.5 s floor between any two requests
and robots.txt honoured per host.

### `tools/brand_detect.py` — work out who uses what

At most two requests per brand:

1. **`/products.json?limit=250`** — Shopify exposes id + handle + title in one
   call, which is exactly what the Okendo and Yotpo review APIs need. Titles are
   filtered to leggings/shaping/compression and against bras, tops, accessories.
2. **One PDP's HTML** — scanned for ten review-platform signatures and the
   **public widget key** the page ships to every browser.

Where the first pass found a platform but no key, a second pass dug into the
loader asset. Yotpo is the instructive case: the PDP carries a *loader* key
(`FNfGOzu3EvRaSFitE-QGzw`), which is **not** the storefront app key and returns
404. The real 40-character app key is inside
`cdn-widgetsrepository.yotpo.com/v1/loader/<loader_key>`.

**Method validated:** the key recovered this way for Beyond Yoga
(`zKLdAz8WUNxYGgbSZxk9iD1hAbispWw64AeiGthy`) matches the one already hard-coded
in `Gym Shark/review-photo-reference/collect.py`, which was obtained
independently months earlier.

### `tools/brand_reviews.py` — harvest

Products are ranked by how squarely the title sits on this study's promise —
scrunch/butt-lift scores highest, then tummy/shaping/compression, then
high-waisted, then pockets — and the top N per brand are taken.

| Platform | Route |
|---|---|
| **Okendo** | `api.okendo.io/v1/stores/<store>/products/shopify-<id>/reviews` |
| **Yotpo** | `api-cdn.yotpo.com/v3/storefront/store/<app_key>/product/<id>/reviews` — `robots.txt` explicitly allows `/v3/storefront/store/*` |
| **Judge.me** | **no usable JSON endpoint** — `api/v1` returns 401 without a private token. Reviews are **server-rendered into the PDP HTML** as `.jdgm-rev` blocks, so the page is the public surface |

Everything normalizes to one schema — brand, platform, product, rating, title,
text, author, date — so the corpus is comparable across brands, and is deduped
on brand + text.

### Two parsing traps, recorded

- **Judge.me uses single-quoted attributes** (`data-score='5'`). Patterns
  written for double quotes silently match nothing and return an empty list,
  which looks exactly like "this product has no reviews." Every pattern is now
  quote-agnostic.
- **Judge.me renders each review twice** in the page (mobile and desktop
  variants), so deduping is required, not optional.

## Discipline

Earlier in this project I throttled a free, volunteer-run archive by firing too
many exploratory requests while diagnosing. The rule adopted after that, and
applied here: **budget exploratory requests against free services as carefully
as paid ones** — serial, fixed interval, robots honoured, everything cached to
disk so nothing is ever fetched twice.

## Running it

```bash
python brand_detect.py --dry-run     # 15 brands, ~2 min, $0
python brand_detect.py

python brand_reviews.py --dry-run    # ~9 brands, ~9 min, $0
python brand_reviews.py --per-brand 10 --pages 3
```

Both are resumable: anything already on disk is skipped unless `--force`.

## Output

```
data/brands/catalog/<brand>.json     in-scope products per brand
data/brands/platforms.json           brand -> platform + key + evidence
data/brands/reviews/<brand>/*.json   raw per product
data/brands/corpus.jsonl             normalized, one review per line
data/brands/summary.json             per-brand counts and star distribution
```

## Results

*(filled in on completion — see `summary.json` for the authoritative numbers)*

The figure that matters is **1–2★ count per brand**. Early smoke test:
Girlfriend Collective returned 98 reviews of which **28 were 1–2★** — in one
brand, more negative reviews than the entire Halara and Celeste corpora
combined contain.
