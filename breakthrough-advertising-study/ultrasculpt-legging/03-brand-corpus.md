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

**3,124 unique reviews across 7 brands, 171 of them 1–2★.**

| Brand | Platform | Unique | 1–2★ | % negative |
|---|---|---|---|---|
| Beyond Yoga | Yotpo | 1,735 | 22 | 1.3% |
| Girlfriend Collective | Okendo | 555 | **94** | **16.9%** |
| Baleaf | Judge.me | 310 | 2 | 0.6% |
| CRZ Yoga | Judge.me | 303 | 0 | 0.0% |
| Set Active | Okendo | 167 | **39** | **23.4%** |
| AYBL | Judge.me | 40 | **12** | **30.0%** |
| Oner Active | Yotpo | 14 | 2 | 14.3% |
| **Total** | | **3,124** | **171** | **5.5%** |

Plus the two already held: **Gymshark 9,073** (Bazaarvoice, includes 1–3★) and
**Halara 495** (censored, no 1–2★). **Nine brands with review data.**

Raw fetched counts were far higher (Girlfriend 5,478 → 555). That is correct,
not loss: Okendo serves **one shared review set across every colourway**, so
the same review appears on dozens of product ids. Dedup on brand + text is
doing real work.

## ⚠ Negative-review visibility varies by STORE, not by platform

An earlier draft of this file claimed "Judge.me's PDP widget shows none at
all." **That was wrong**, and the fuller run disproves it: AYBL is Judge.me and
runs **30.0% negative** — the highest rate in the set.

What the data actually supports:

| Shows real distribution | Filtered or rating-sorted |
|---|---|
| AYBL (Judge.me) 30.0% | CRZ Yoga (Judge.me) 0.0% |
| Set Active (Okendo) 23.4% | Baleaf (Judge.me) 0.6% |
| Girlfriend (Okendo) 16.9% | Beyond Yoga (Yotpo) 1.3% |

Judge.me appears on both sides. So the determinant is **per-store widget
configuration** — sort order, display filters, whether negatives are surfaced
at all — not the vendor.

**The practical rule is unchanged and still important:** star distributions are
**not comparable across brands**, and no claim of the form "N% of customers
complain about X" can be computed over the pooled corpus. Rates must come from
stores that demonstrably surface negatives — currently Girlfriend, Set Active,
AYBL, and Gymshark. The other brands' text remains valid evidence for the
*vocabulary* of desire; it just cannot carry a rate.

For reference, the Okendo-only subset runs **18.4% negative (133 of 722)** —
a reasonable prior for what an unfiltered legging review pool looks like, and
a useful yardstick against Halara's 0% and Celeste's 0%.

## Brands that returned nothing, and why

Diagnosed rather than dropped. In three of four cases the plumbing was fine and
the **product selection** was wrong — products were ranked by title relevance,
which favours obscure colourways over the items people actually review.

| Brand | Cause | Outcome after re-run across 30 products |
|---|---|---|
| **AYBL** | Ranked products were obscure colourways reporting `data-number-of-reviews='0'` | ✅ **0 → 40 reviews, 12 negative.** Product selection, not plumbing |
| POPFLEX | Yotpo returns HTTP 200 `total=0` — **key is correct** | ❌ Still 0 across 30 products. The Yotpo instance is not keyed to their Shopify product ids; a mapping problem, not a key problem |
| Oner Active | Yotpo HTTP 200 `total=2` — **key is correct** | ⚠️ 12 → 14. Genuinely almost no Yotpo reviews; likely migrated platforms |
| **NVGTN** | **No Judge.me markup at all.** Uses **Globo** reviews | ❌ Deferred — needs its own integration |

The lesson for the ranking function: sorting products by *title relevance*
favours obscure colourways over the items people actually buy and review. A
better rank would use a review-count signal — Judge.me exposes
`data-number-of-reviews` on the PDP, and Yotpo has a bulk bottom-line endpoint.
