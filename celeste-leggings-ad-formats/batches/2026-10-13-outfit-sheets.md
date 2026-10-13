# Four legging outfit reference sheets — 2026-10-13

Built as `@image_1` to `@image_4` for the UGC multi-look video. Same three-panel format as the
source article's own reference sheets: full-length front, full-length back, face close-up, on a
pale warm-grey backdrop with a diagonal window shadow and a grey floor.

**Model:** the red-haired woman from the supplied reference sheets, passed as an identity reference
so the face carries across all four.
**Product:** the UltraSculpt black legging (live PDP hero) passed as a third reference, so the
waistband, side pocket and seams stay constant.
**Model used:** `nano_banana_2` — the article's own static-image model. 2 credits each, 8 total.

## Why these four

Occasion weights read off the leggings ad library (768 lifestyle ads, 126 brands) cross-checked
against Celeste's own 2,602 reviews:

| Signal | Ad library mentions | Celeste reviews |
|---|---|---|
| squat-proof / gym | 26 / 20 | 27% of bodies |
| work | 18 | 9.1% |
| pockets | 10 | #1 keyword, 1,263 hits |
| mom / errands / walk | 8 / 3 / 5 | — |
| all-day / everyday | 7 / 6 | 11.1% |
| travel | 2 | 9.2% |

The four cover the top clusters without repeating a silhouette:

| # | Outfit | Cluster it serves |
|---|---|---|
| 1 | **Pilates studio** — black ribbed crop tank, open oatmeal cropped zip-up, cream grip socks, no shoes | gym / squat-proof, the largest demand signal |
| 2 | **School run & errands** — oversized cream borg fleece open over a white tee, white chunky trainers, tan crossbody | mom / errands / walk / all-day |
| 3 | **Work-casual** — fine black ribbed knit, long charcoal wool coat, black leather ankle boots, black tote | work, the third-largest signal |
| 4 | **Dinner, day to night** — black silk camisole, tailored longline blazer, heeled ankle boots, fine gold | "a must wear when going out" — the dressed-up legging |

Each layer is a different length and weight — cropped, hip, below-knee, longline — so the garment
reads as one legging across four lives rather than four variations on a theme.

## Reproduce

`batches/outfit-sheets-generate.sh`. Swap the OUTFIT line per sheet; the shared SHEET and LEGGING
blocks hold the format and the product constant.
