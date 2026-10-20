# V3 — 30 featured customer photo reviews

Requested destination: public V3 product `8021469331507`, handle `ultrasculpt-high-waisted-tummy-control-leggings-v3-0`.

## State

- Thirty original review photos are uploaded to Shopify Files and READY.
- Thirty selected, exact review excerpts preserve their original authors, dates, ratings and photo associations.
- The visible heading is **Customer photos & reviews**. The wording rejected by the user is absent from the built section.
- Product-brand names do not occur in the selected excerpts, so no quote substitution was needed.
- Per the user's standing instruction, do not add Amazon links, original-review links, or new-tab source text to these customer-facing review cards. Internal evidence records retain their original source URLs for auditing only.
- The selected cards precede the existing review widget. Existing reviews, rating and review count are preserved.
- The two-file build is saved on the unpublished SQUARE HERO PDP theme `146535022643`.
- **This workflow has not applied the section to the public theme.** Browser security blocked opening a local source file and explicitly prohibited workarounds. The Shopify connector permits theme-file writes only on unpublished themes. The source package is prepared for a manual Shopify code-editor handoff.

## Public-page handoff

The live theme is `146022301747`. Its Shopify code editor is:
https://admin.shopify.com/store/5k20rb-1r/themes/146022301747

1. In the live theme, add `sections/clx-v3-featured-reviews.liquid` and paste the complete contents of `deploy/sections/clx-v3-featured-reviews.liquid`. Save the new section first.
2. In `templates/product.square-hero-v3.json`, add the new section object and its order entry described in `template-patch.txt`. This preserves any subsequent unrelated edits. The complete template in `deploy/templates/` is also available, but should only replace the current file if it still matches the captured baseline.
3. Save the V3 template. There is no need to publish or replace the entire draft theme.
4. Run `qa_featured.cjs --live` with the documented CelesteQAbot configuration and confirm the public theme ID, 30 matching photos, review order and preserved legacy reviews.

This build is gated to product ID `8021469331507`; adding the section elsewhere does not render reviews for another product.

The public V3 template changed independently during this work: its initial MD5 was `24ce4d2f21a2d7d962e20ba1c4d6f70c`; the later read returned `4acc54c9782ed6c421ce3534d3231be7`. No public-theme mutation or editor save was performed by this workflow. Use the minimal patch above instead of replacing the live template with the captured full-file build.

## Validation

Desktop (1440px) and mobile (390px) browser checks cover all 30 loaded photos, exact excerpt ordering, absence of external review links, six-card pagination through all 30 reviews, photo enlargement, keyboard focus and Escape behavior, and no horizontal overflow. The existing widget still loads 300 review cards with its original displayed rating and count. Test traffic is tagged CelesteQAbot; no product cart additions, changes or clears are performed. Final results are saved in `qa/draft-summary.json`.

## Evidence and recovery

- `baseline.json`, `before/live/`, `before/draft/`: captured original product/theme state and files.
- `evidence/featured-review-shortlist.json`: source records, exact excerpt handling, original media relationships and exclusions.
- `evidence/final-independent-audit.json`: independent review/metadata/template audit.
- `imagery/shopify-media.json`: all 30 Shopify file IDs, READY status, CDN URLs and original source URLs.
- `after/`: modular source files and generated cards.
- `deploy/`: self-contained two-file Shopify package.
- `build_featured.py`: reproducible builder; checks quote lengths, media hashes and unique review/photo counts.
- `qa_featured.cjs`: bot-labeled browser checks and screenshots.
- `editor-transfer.html`: local source-viewing document for human copy/paste. Browser automation was denied access to this local-file URL.

The shortlist uses photo reviews because no playable customer-review videos were archived. These are selected positive excerpts, not a representative sentiment sample or a new aggregate score. Original source metadata remains in the evidence files.

## Rollback

Remove `clx_v3_featured_reviews` from the V3 template's `order` and `sections` entries. The new section can remain unused. Restore the captured template only if it has no newer unrelated changes. No product, pricing, inventory, discounts or cart logic changes are part of this work.
