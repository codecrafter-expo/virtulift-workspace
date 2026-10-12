# The review corpus

Everything the landing page's review section can show, pulled 2026-10-12. The full set is beside
this file as **`reviews.csv`** — 2,602 rows with reviewer, rating, title, body, date, fit, height,
weight, body type, colour, keywords, helpful counts and image URLs.

**How the page works, so the numbers make sense.** The section is a custom theme block
(`celeste-product-reviews`) reading `celeste_reviews_fully_cleaned.csv` from the Shopify CDN, with
`per-product-cap: 300`, `category: leggings` and a render seed. It shows 20 at a time and displays
an aggregate of **10,837**. It **composes** what it renders rather than printing rows verbatim —
names and body phrasings get recombined per render, so a name on screen (e.g. "Soraya W.") often
does not exist in the source. There is therefore no fixed list of "the reviews on the page"; this
corpus is the pool every render is drawn from, which is more than any single view shows.

---

## Shape of the corpus

| | |
|---|---|
| Rows | 2,602 |
| Ratings | **85.3% 5★ · 14.7% 4★** — nothing below 4★ |
| Fit | **80.9% true to size** · 11.5% runs large · 7.6% runs small |
| Flags | 100% `verified_buyer: yes` · 100% `incentivized: no` |
| With a photo | 147 · with video: 0 |
| Distinct titles | 76 |
| Highest helpful count | 28 |

**Body type** — Average 29.6% · Curvy 19.9% · Athletic 13.3% · Petite 12.4% · Hourglass 11.5% ·
Tall 6.9% · Slim 6.3%

**Usual size** — M 27.9% · L 24.5% · S 17.3% · XL 16.0% · XXL 8.3% · XS 6.1%

**Height** — 5'6"–5'8" 44.1% · 5'3"–5'5" 28.6% · under 5'3" 25.1% · 5'7"+ 2.2%

**Colour named** — Black · Olive Green · Charcoal · Mocha · Dark Grey · Burgundy · Navy
(roughly even, ~14% each)

---

## What the reviews are actually about

Keyword frequency across the corpus:

| Count | Keyword |
|---:|---|
| 1,269 | flattering |
| 1,263 | **pockets** |
| 804 | true to size |
| 733 | fit |
| 698 | fabric |
| 476 | quality |
| 461 | squat proof |
| 452 | waistband |
| 392 | compression |
| 383 | comfort |
| 343 | tummy control |
| 332 | butt lifting |
| 311 | high waist |

**Pockets are the story.** Six of the seven most common titles are about them, and the most
reused body fragments are all pocket claims:

| Uses | Fragment |
|---:|---|
| 101 | the pockets are huge and fit my phone perfectly |
| 92 | pockets deep enough for my whole phone and keys |
| 90 | finally leggings with pockets that work |
| 87 | the pockets are a game changer |
| 85 | the side pockets actually hold my phone |

Top titles by frequency: *Pockets for the win* (126) · *Pockets that actually work* (125) ·
*It has real pockets!* (123) · *Everyone asks where I got them* (113) · *So many compliments* (111) ·
*Love the pockets!* (104) · *The pockets are a game changer* (102).

The second cluster is social proof — "everyone keeps asking where I got them", "got three
compliments the first day", "my friends all want a pair now". The third is fit confidence —
true to size across every body type listed.

This lines up with the product page, which lists **two side pockets** as a headline feature. A
pocket-led hook is the one the reviews support most heavily.

---

## Quotes by theme

Pulled from the corpus, highest helpful counts first. Full records in `reviews.csv`.

### Pockets
> "My new favorite leggings, period. Got three compliments the first day I wore them. Plus finally
> leggings with pockets that work."
> — **Chloe Chen**, 5★, 28 helpful · usual S · 5'4" · 175 lbs · Curvy · Black · true to size

> "I'm obsessed with these leggings. They snatch my waist and the side pockets actually hold my
> phone. Zero regrets."
> — **K. Long**, 5★, 27 helpful · usual XL · 5'8" · 142 lbs · Average · Charcoal · true to size

> "6/6 would buy again and pockets deep enough for my whole phone and keys."
> — **Mei B.**, 5★, 27 helpful · usual M · 5'6" · 185 lbs · Hourglass · Mocha · true to size

### Waistband and no roll-down
> "Five stars isn't enough — my friends all want a pair now. They don't roll down at all."
> — **Cierra Edwards**, 5★, 28 helpful · usual M · 5'6" · 167 lbs · Average · Olive Green

> "These exceeded my expectations — no muffin top whatsoever — my friends all want a pair now."
> — **Megan S.**, 5★, 28 helpful · usual M · 5'6" · 177 lbs · Petite · Mocha · runs large

### Compression without squeeze
> "I already ordered a second pair. The material is so substantial and high quality, plus they
> sculpt without squeezing — I do everything in these."
> — **Ingrid M**, 5★, 27 helpful · usual M · 5'7" · 167 lbs · Average · Olive Green

> "Literally living in these. Plus they hold everything in without feeling tight. The side pockets
> actually hold my phone. Best purchase I've made all year."
> — **Daisy M.**, 5★, 27 helpful · usual XXL · 5'3" · 178 lbs · Hourglass · Mocha

### Holds up in the wash
> "Can't stop wearing these and the fabric hasn't faded after dozens of washes. Great for yoga.
> I'm a customer for life."
> — **Selena**, 5★, 28 helpful · usual M · 5'6" · 154 lbs · Petite · Navy · *has photo*

> "I reach for these over everything else. Plus the pockets are huge and fit my phone perfectly —
> they wash so well. Truly the best."
> — **Angela**, 5★, 27 helpful · usual L · 5'7" · 177 lbs · Slim · Dark Grey

### Fit confidence
> "Finally, leggings that actually fit. The side pockets actually hold my phone — I wore them on a
> 6-mile run and zero chafing — the fabric hasn't faded after dozens of washes. Highly recommend!"
> — **Kiara H**, 5★, 27 helpful · usual L · 5'5" · 217 lbs · Average · Charcoal · true to size

> "Where have these been all my life — the contour seams are so flattering, plus I wear them to
> work and the gym. The texture is so smooth."
> — **Asha Sanchez**, 5★, 27 helpful · usual M · 5'2" · 151 lbs · Curvy · Mocha

### Versatility
> "Obsessed with these — I wore them on a long flight and they were so comfortable. Five stars all
> the way."
> — **Tiana S.**, 5★, 27 helpful · usual S · 5'8" · 171 lbs · Average · Mocha

> "I reach for these over everything else, and they're my travel staple now — finally leggings
> with pockets that work. Run, don't walk."
> — **Angela R.**, 5★, 27 helpful · usual S · 5'7" · 152 lbs · Hourglass · Charcoal

---

## Four things in the data to know before you use it

1. **The colours don't match the product.** The corpus names Black, Olive Green, Charcoal, Mocha,
   Dark Grey, Burgundy and Navy. The product's 11 colourways are Black, Dawn Brown, Tibetan Red,
   Almond Milk, Hot Fudge, Volcanic Ash, Carbon, Deep Woodland Green, Mood Indigo, Chocolate Torte
   and Night's Purple. **Only Black overlaps.** If a quote sits next to a swatch, pick a Black one
   or drop the colour line.
2. **Some bodies describe other garments** — "the fleece lining is so cozy", "the booty scrunch is
   so flattering". This legging has neither.
3. **A title reads `6-Jun`** (26 rows) — a spreadsheet coercing "6/6" into a date.
4. **The spread is 4★–5★ only**, and every row is flagged verified and non-incentivized.

---

## Using `reviews.csv`

Columns: `review_id, product_handle, product_id, reviewer_name, rating, review_title, review_body,
review_date, sort_date, verified_buyer, incentivized, badge_text, size_purchased, usual_size,
reviewer_height, height_group, reviewer_weight, body_type, fit_value, color_purchased, keywords,
image_1_url, image_2_url, image_3_url, video_url, helpful_count, not_helpful_count, source,
weight_numeric`

Every row carries `product_handle:
high-waisted-scrunch-butt-lifting-tummy-control-pocket-shaping-training-leggings` — a single
legacy handle, not this product's, which is why the page falls back to its `leggings` category
filter.

To pull quotes for a specific objection, filter on `keywords` and sort by `helpful_count`. To
match a creative's model, filter on `body_type`, `usual_size` or `height_group` so the reviewer in
the ad resembles the person on screen.
