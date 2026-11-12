# Cart frame fix — local verification

The previous mobile `/cart?view=halara` styles made the panel static and the item area `overflow: visible`. A long cart extended the page, so both the header and checkout footer left the viewport.

`sticky-footer.css` now confines the open cart/page cart to the dynamic viewport. The header and savings banner occupy the top of the flex frame, the cart items scroll independently, and the existing footer occupies the bottom. Footer text, type sizes, spacing, prices, totals, and checkout labels are unchanged. The paid sports-bra component label is now `Buy 1, Get 2 Free`; the backend remains one native supplier pack.

## Verification

All cart HTTP is simulated locally. The script blocks Celeste storefront traffic. These results are rendering/UI evidence, not evidence of live Shopify checkout acceptance.

- 23 frontend behavior tests passed.
- Drawer and page mode tested at 393×852, 430×932, 375×667, 320×568, and 1440×1000.
- Each case tested initially, with items scrolled to the bottom and an attempted page scroll, and after a viewport-height reduction of 120px. The shortest viewport was 320×448.
- All 10 cases / 30 states passed: shipping, savings, total, checkout and returns note stay visible; header and savings banner remain visible and stationary; only items scroll; no overlap with the footer; totals remain unchanged.
- The final sports-bra row and the optional upsell Add control remain reachable.
- No runtime errors or real storefront requests.
- The same baseline fixture reproduces failure in all four mobile page-mode widths. Baseline drawers and desktop page mode pass.

Evidence: `qa-before/results.json`, `qa-after/results.json`, individual JSON bounds, and initial/scrolled/resized PNGs in those folders.

Run from the workspace root:

```text
python celeste-bundle-sourcing\v10-shopify\sports-bras-20261111\qa_footer.py
node celeste-bundle-sourcing\v10-shopify\sports-bras-20261111\tests\frontend-behavior.cjs
```

No live theme deployment, order, or payment was performed by this task.
