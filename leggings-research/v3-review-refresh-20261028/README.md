# V3 existing-review-section refresh

Status: prepared and desktop/mobile tested; NOT LIVE. The user explicitly approved making the review-only changes live. A fresh API read confirmed that the live theme, product template, and section checksum still match the tested snapshot. The subsequent save was blocked by the Shopify connector's server safety policy: all published-theme file writes are restricted, even with user approval. See install-status.json. Do not bypass that restriction.

Target product: `ultrasculpt-high-waisted-tummy-control-leggings-v3-0` (8021469331507).
Target live theme: 146022301747.
Only theme file changed: `sections/celeste-product-reviews.liquid`.
Original API checksumMd5: `fd571bc5b71987e5b82c4f7083893466`. Local text-file newline normalization can produce a different checksum; compare remote content before installation.

## Selection and scope

Ten five-star reviews, all retaining original 2026 dates, with 16 original photos. All refer to Black / Full Length variants in supplier anchor B0CKZ4ZWYG. The research workspace README and product-facts-and-assumptions.json identify that listing as the selling-product source. Supplier sizing is retained; it is not remapped to Celeste sizes. No Celeste verified-purchase claim is added.

| Rank | Reviewer | Original date | Review ID |
|---|---|---|---|
| 1 | CrazyKay | 2026-06-02 | R1MVNW9EELNKNM |
| 2 | Melissa Plotnick | 2026-07-04 | RHNBCBUODU9SQ |
| 3 | Kelly Ricard | 2026-08-26 | R2UELWLKAN5CN9 |
| 4 | Michele Compton | 2026-08-23 | R29Z7RTKEX1ADR |
| 5 | Brentnel | 2026-07-12 | ROZNCGZYMRVI0 |
| 6 | Jennie vinroe | 2026-04-03 | R2SBD7XT150FYP |
| 7 | MissRedd | 2026-09-14 | R3BDQYII04Z1GJ |
| 8 | Karena Kramer | 2026-01-13 | R34OC2VJ6LZRGS |
| 9 | Lou Ann | 2026-02-06 | RVITX32KEFTOJ |
| 10 | ANGIE | 2026-09-01 | R1BJ7CR7KHQWK2 |

The original wording and caveats remain intact. Only the captured interface text “Click to play video” is removed. Photos remain associated with their original review ID; original full-resolution source URLs are used. Source evidence remains internal; no source-link UI is added. Availability of externally hosted media may change.

The existing first ten review IDs are replaced, leaving 290 existing reviews untouched and the total at 300. The image-first sort pins this selection; explicit recent/rating/helpful sorts continue to work normally. Other product handles bypass the selection. No section, CSS, offer, product media, price, or product data is added or changed. The patch refuses replacement if the expected ten old IDs no longer exist in the feed.

## Files and verification

- `before/`: rollback source read from the live theme.
- `after/`: replacement section.
- `selected-reviews.json`: the ten records used by the section.
- `evidence.json`: source record hashes, original bodies, dates and photo associations.
- `build.py`: reproducible, assertion-guarded patch builder.
- `qa.py`: CelesteQAbot browser test using a local response override; it does not deploy.
- `qa/results.json`: passing desktop (1440px) and mobile (390px) results, image loads, 290 unchanged rows and no horizontal overflow.

The rendered HTML outside the existing section is asserted identical. Desktop/mobile screenshots are local QA evidence. Local preview success does not establish live deployment.

## Manual installation in Shopify admin

Live approval has already been given. The remaining blocker is the connector's published-theme restriction, not missing user consent. In the current theme's code editor, the merchant can replace only `sections/celeste-product-reviews.liquid` with the contents of `after/sections/celeste-product-reviews.liquid` and save. The saved before/ file is the rollback. Do not alter the template or add a new section.

Re-read the live section and compare against the saved API snapshot before applying the three guarded replacements in patch-fragments.json. If the file has changed, rebase and rerun QA; do not blindly overwrite newer work. Save only this section file. Re-read it and verify the live product on desktop/mobile with CelesteQAbot. Do not publish an unrelated draft theme. Restore the original section source to roll back.
