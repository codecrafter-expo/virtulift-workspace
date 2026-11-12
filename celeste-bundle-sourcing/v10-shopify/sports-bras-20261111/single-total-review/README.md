# Single-total cart footer — draft-only review

Historical review: this revision is superseded by the Total/compare layout in `../total-compare-review/README.md`. The evidence below describes this earlier revision and must not be presented as validation of subsequent changes.

The latest user-approved draft design shows the final total **once**, above the checkout button, at **20px / font-weight 600**. The checkout button reads exactly **Checkout Securely** and contains no price. This replaces the earlier repeated-total presentation. Pricing, shipping, savings, item amounts and checkout destination remain unchanged.

## Scope

This revision changes only presentation in:

- `../after/assets/sb-cart.css` — final total typography.
- `../after/assets/sb-cart.js` — dynamic checkout label, without repeating the total.
- `../after/sections/sb-cart.liquid` — matching initial checkout label.

The complete sports-bra handoff still has **five theme keys**, also including `snippets/sb-bra-pack-config.liquid` and the marked last-product tracker in `assets/theme.js`. Do not publish/swap the draft theme. The current approval is **draft only**, not permission to install any changes on live.

Preserve the pinned header, savings strip and footer, independently scrolling items, reachable upsell, **Buy 1, Get 2 FREE** paid-row wording, three recommended supplier packs, 12 image colors and one native pack line / three visible bra rows. Keep shopping continues to return to the last valid product and selected variant.

## Current status

| Check | Status |
|---|---|
| Current local UI at 393px, 430px and 1440px | Passed: three cases / nine scroll states |
| One final total; computed 20px / 600 | Passed in local browser checks |
| Exact Checkout Securely label | Passed in local browser checks; initial Liquid and dynamic JS verified |
| Pinned header/savings/footer; no overlap | Passed in local browser checks |
| Final draft file reread and checksum verification | Passed for all five scoped keys |
| Live theme unchanged | Verified: three touched live keys retain their previous hashes |
| Actual Shopify bra add/remove/checkout | Unverified; prior test limitations remain |

Evidence: `qa/results.json`, `theme-before.json`, `theme-after.json` and `deployment-verification.json`. Current local checks used **zero storefront requests**, placed no order and found no runtime errors or horizontal overflow. The **23 frontend behavior checks** also passed. Source `../footer-presentation.css` and updated `../qa_local.py` / `../qa_footer.py` are packaged. The three-file pre-revision baseline is retained under `before/`.

Draft **147176914995** remains **UNPUBLISHED**. Verified latest hashes: CSS `14abca2a7d5c7b9be20eb71e950ff8e0`, JS `e9e5af5a92ff2078b121ce5fbaf8dbdf`, Liquid `4dd3e7867c756dcf4e976f80a6c3873b`. The bra configuration and global navigation asset are unchanged. No live files were updated.

Earlier compact and sticky-layout simulations remain historical evidence. The last completed real Shopify test hit HTTP 429 before the bra action, and the later bounded sticky rerun emitted no QA result. Neither demonstrates actual Shopify acceptance. Pricing and checkout logic were not changed by this presentation-only revision.

`../DEPLOY-FILES.json` records current source/draft hashes. Use `../CLAUDE-LIVE-DEPLOY-PROMPT.md` for a later authorized, scoped installation; real Shopify transaction QA remains necessary before live deployment.
