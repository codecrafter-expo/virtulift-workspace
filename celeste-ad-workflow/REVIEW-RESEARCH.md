# Review research and provenance

Captured October 12, 2026 from the user-supplied UltraSculpt product page, with CelesteQAbot identification. Analysis covers the full deterministic selection configured by the page, not only the four initially visible cards.

## Coverage and method

- The page loads `celeste_reviews_leggings.csv` (1,000 records) and `celeste_reviews_batch2_leggings_with_images.csv` (3,000 records). All 4,000 have unique IDs and are retained unchanged in `sources/`.
- Every source row is labeled `csv_import` and uses the legacy handle `high-waisted-scrunch-butt-lifting-tummy-control-pocket-shaping-training-leggings`. The widget overrides its initial product filter to `all_reviews` for this category pool. That is not evidence each record originated from this exact SKU.
- Reconstructed the inspected page algorithm: sort unique IDs, FNV-style seed hash, Mulberry32 shuffle, cap 300. Seed: `7990595289139`. Compared the reconstruction's complete ordered ID list to the original inspected JavaScript result: exact match.
- All 300 selected bodies were read, including all 37 four-star entries. Each is also annotated by reproducible keyword matches. The rest of the pool is retained but not represented as individually read.
- On successful import the component replaces its fallback blocks. The five HTML fallback cards contain four unique texts, including a duplicate J. Cole card; they are not added to the 300 imported records.
- This is source-code/data reconstruction, not a claim that a browser rendered and clicked through 300 cards. Network failure or later source changes can change the visible result.
- Selected dates parse to March 2, 2024–June 1, 2026. Ratings: 263 five-star and 37 four-star; no one-, two- or three-star reviews in this selection. Fit metadata: 237 true to size, 24 runs small, 39 runs large. These are imported record values, not an independently validated fit study.
- Displayed 4.6 / 10,837 are separately hardcoded by the component. No rating/count changes were made. Do not infer that 10,837 testimonials were fetched, read, authenticated or shown here.

## Patterns across the complete 300

Counts below are overlapping title/body keyword matches, not representative customer percentages. The complete annotated CSV provides every ID, original text and tags.

| Pattern | Matched records | Practical implication |
|---|---:|---|
| Pockets / phone / keys | 115 | Show the actual pocket and a realistic phone fit; do not promise every phone fits. |
| Fit / shaping language | 106 | Show garment fit accurately; avoid body transformation claims. |
| Exercise situations | 78 | Investigate workouts and movement as a purchase context. |
| Softness / comfort | 55 | Show fabric drape and everyday use; tactile comfort remains subjective. |
| Daily life / travel | 49 | Test relevance of exercise-to-errands and long-day use. |
| Repeat purchase / color | 47 | BOGO may fit a desire for rotation or another color; customer mix-and-match terms remain unknown. |
| Waistband / staying put | 26 | Show waistband construction and actual movement evidence. |
| Washing / durability | 21 | Seek real wash evidence before durability guarantees. |

## Evidence limits and counterevidence

Eight records match fleece/lining references, and eight mention scrunch construction. Neither feature is established for the destination product by the inspected specifications. Five opacity/squat-related records need actual product/variant testing before an objective performance promise. Repetitive sentence structures, category-wide pooling, legacy handles and uniformly high ratings limit inference; they do not by themselves establish whether a review is authentic or inauthentic.

Do not select a praise quote and label it a verified UltraSculpt buyer solely because the CSV has a verified flag. Preserve the source wording and reviewer ID internally, confirm origin and product relevance before using a testimonial in an ad. Public image URLs likewise do not establish permission or an authentic reviewer-image relationship. All records remain part of the research, including mismatches.

The page's size guidance says “size up for more compression,” which needs clarification before it appears in fit advice. The fit metadata also includes both runs-small and runs-large reports. Do not promise universal true-to-size fit. No return-reason or low-rating source is present in the selected corpus; independent contrary evidence is a next-stage research gap, not something to invent.

## Preliminary audience synthesis

| Situation / job | Desired progress | Hesitation / alternative | Evidence and limitation | Creative implication |
|---|---|---|---|---|
| Workout followed by errands or a coffee stop | Practical carry, comfort and a versatile look | Existing leggings may lack useful storage; buyer may question phone fit | Pockets and exercise/daily-life themes recur; pool provenance limits exact SKU attribution | Prioritize pocket utility with an accurate garment demonstration. |
| Travel or a long day | Comfortable movement and somewhere to put essentials | Buyer may worry about compression over time; can keep current casual pants | Long-flight and shift/errand references occur; not independently verified performance | Investigate realistic daily-use scenes and comfort language. |
| Finding a supportive fit through waist and thighs | Support without uncomfortable restriction | Fit varies by body/size; returns and size selection matter | Fit language is common; 63 records have runs-small/large metadata | Clear size/fit information and accurate models; no universal fit promise. |

Recommended starting priority: workout-to-errands pocket utility, supported by the page's stated pockets and the most frequent practical feature theme. Softness and supportive fit are secondary research directions. Buyers needing proven thermal lining, scrunch construction or specialized high-impact/medical support are poor fits for claims currently supported here.

This remains a preliminary research direction. No competitor-ad audit, conversion forecast or final testimonial approval has been completed. Before production, add independent buyer evidence and inspect current competitor creatives for the chosen audience.
