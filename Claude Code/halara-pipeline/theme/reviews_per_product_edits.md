# Celeste Reviews — per-product unique reviews (Path B)

Goal: each product page shows a **stable, distinct, deduped** set of up to **300** reviews
drawn from the merged category pool (batch1 + batch2), with the header count / star average /
rating-distribution bars all matching what's actually shown.

Apply these 4 edits to the `Celeste Product Reviews` section. CSS, HTML, and the `{% schema %}`
block are unchanged.

---

## Edit 1 — add a per-product seed + cap

**1a.** In the opening `{% liquid %}` block, immediately AFTER the `endcase` (the close of the
`case cr_category` statement, just before the closing `%}`), add:

```liquid
  assign cr_seed = product.id | default: product.handle
```

**1b.** In the opening `<section ...>` tag, add these two attributes right after the existing
`data-reviews-category="{{ cr_category | escape }}"` line:

```liquid
  data-reviews-seed="{{ cr_seed | escape }}"
  data-reviews-per-product-cap="300"
```

---

## Edit 2 — stop the random single-CSV pick; merge both files + select per product

FIND this block (just below the `const csvOptions = ...` declaration):

```js
      if (csvOptions.length && importConfig.source !== 'theme_app_snippet') {
        importConfig.source = 'csv_url';
        importConfig.csvUrl = csvOptions[Math.floor(Math.random() * csvOptions.length)];
        importConfig.limit = Math.max(importConfig.limit, 100000);
      }
```

REPLACE with:

```js
      importConfig.csvUrls = [];
      importConfig.perProductCap = Math.max(1, parseInt(section.dataset.reviewsPerProductCap || '300', 10));
      importConfig.productSeed = String(section.dataset.reviewsSeed || section.dataset.currentProductHandle || '');

      if (csvOptions.length && importConfig.source !== 'theme_app_snippet') {
        importConfig.source = 'csv_url';
        importConfig.csvUrls = csvOptions.slice();   // fetch & MERGE all, never random-pick one
        importConfig.csvUrl = csvOptions[0];
        importConfig.filterMode = 'all_reviews';     // pool is category-wide, not per-product tagged
        importConfig.limit = Math.max(importConfig.limit, 100000);
      }
```

---

## Edit 3 — fetch every CSV in the list, not just one

In `async function fetchImportedReviews()`, insert this block at the VERY START of the function
body (before the existing `let url = '';` line):

```js
        // Category pool: fetch and merge every CSV (batch 1 + batch 2).
        if (importConfig.source === 'csv_url') {
          const urls = (importConfig.csvUrls && importConfig.csvUrls.length)
            ? importConfig.csvUrls
            : (importConfig.csvUrl ? [importConfig.csvUrl] : []);
          if (!urls.length) return [];

          const merged = [];
          for (const csvUrl of urls) {
            try {
              importLog('Fetching reviews from:', csvUrl);
              const res = await fetch(csvUrl, {
                method: 'GET',
                credentials: 'same-origin',
                headers: { Accept: 'text/csv,*/*' }
              });
              if (!res.ok) throw new Error(`status ${res.status}`);
              merged.push(...parseCsv(await res.text()));
            } catch (err) {
              importLog('CSV fetch failed:', csvUrl, err);
            }
          }
          return merged;
        }
```

The existing `json_url` / `app_proxy` logic below it is unchanged — the early `return` skips it
for the CSV source.

---

## Edit 4 — the deterministic selector + apply it

**4a.** Add these three helpers among the other top-level functions (e.g. just above
`function dedupeReviews(reviews) {`):

```js
      function crHashSeed(value) {
        let h = 2166136261 >>> 0;
        const s = String(value || '');
        for (let i = 0; i < s.length; i += 1) {
          h ^= s.charCodeAt(i);
          h = Math.imul(h, 16777619) >>> 0;
        }
        return h >>> 0;
      }

      function crMulberry32(a) {
        return function () {
          a |= 0; a = (a + 0x6D2B79F5) | 0;
          let t = Math.imul(a ^ (a >>> 15), 1 | a);
          t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
          return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
        };
      }

      // Stable per product, different across products, unique within the page.
      function selectReviewsForProduct(reviews, seedValue, cap) {
        const pool = reviews.slice();
        // Canonical base order so the shuffle is reproducible regardless of fetch/row order.
        pool.sort((a, b) => (a.review_id < b.review_id ? -1 : a.review_id > b.review_id ? 1 : 0));
        const rng = crMulberry32(crHashSeed(seedValue) || 1);
        for (let i = pool.length - 1; i > 0; i -= 1) {
          const j = Math.floor(rng() * (i + 1));
          const tmp = pool[i]; pool[i] = pool[j]; pool[j] = tmp;
        }
        return cap > 0 ? pool.slice(0, cap) : pool;
      }
```

**4b.** In `async function loadImportedReviews()`, FIND:

```js
          const importedReviews = dedupeReviews(
            rawRows
              .map(normalizeReview)
              .filter(Boolean)
              .filter(reviewMatchesCurrentProduct)
              .slice(0, importConfig.limit)
          );
```

REPLACE with:

```js
          let importedReviews = dedupeReviews(
            rawRows
              .map(normalizeReview)
              .filter(Boolean)
              .filter(reviewMatchesCurrentProduct)
          );

          // Deterministic, per-product, capped selection (stable across reloads).
          importedReviews = selectReviewsForProduct(
            importedReviews,
            importConfig.productSeed,
            importConfig.perProductCap
          );
```

`updateImportedSummary(importedReviews)` is already called right after this, so the header count,
star average, and 5/4/3/2/1 distribution bars automatically reflect the actual ≤300 shown — the
count will match what's seen.

---

## Notes / limits

- Each product is seeded by `product.id` (stable), so the same product shows the same reviews on
  every visit, but every product gets a different shuffle → different set.
- Within a page: deduped by `review_id`, single pass → no repeats.
- Math ceiling: merged pool ≈ 4,000 reviews/category. 4,000 ÷ 300 ≈ **13 products** can get fully
  disjoint sets. Beyond 13 products in a category, individual reviews recur on *some other*
  product (never within a page). To push past it: lower `data-reviews-per-product-cap`, or add
  more rows to the pooled CSVs.
- Set the section's "Maximum imported reviews" high (≥ 4000) and leave "Reviews data source" on
  blocks/CSV — the dynamic CSV options force `csv_url` automatically.
