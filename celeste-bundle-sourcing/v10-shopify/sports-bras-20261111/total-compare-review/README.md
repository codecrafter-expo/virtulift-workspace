# Total and compare value — draft-only review

Historical revision: the current shipping-bar and Savings-row design is documented in `../shipping-unlocked-review/README.md`. The evidence below describes this earlier layout.

The approved presentation puts **Total first**, with the existing aggregate compare value crossed out immediately to the left of the final payable amount. **Shipping — FREE** follows on the next row. Remove the duplicate footer **You saved** row and retain the green savings strip above the items.

The final payable amount appears **once at 20px / font-weight 600**. The button remains exactly **Checkout Securely**, with no amount. The header, savings strip and footer remain pinned while items scroll between them. This changes presentation only; preserve item prices, total arithmetic, checkout destination and the one-native-pack fulfillment structure.

## Value calculation

Reuse the authoritative aggregate compare value already calculated by the cart. Do not sum component images or invent a new reference price. A sports-bra pack contributes **$69.99 compare value**, **$39.95 payable** and **$30.04 savings**, each exactly once, despite its three visible component rows. Preserve behavior for leggings and unrelated items.

## Scope

The current handoff still has five scoped theme keys: `assets/sb-cart.js`, `assets/sb-cart.css`, `sections/sb-cart.liquid`, `snippets/sb-bra-pack-config.liquid` and the append-only navigation addition to `assets/theme.js`. This footer revision is limited to the presentation files; no product, Function, AutoDS, inventory or publishing changes are authorized.

## Verification status

| Check | Status |
| --- | --- |
| Total/compare placement and Shipping order | Passed at 393px, 430px and 1440px |
| Aggregate compare/payable/savings counted once | 28 behavior checks passed; local UI arithmetic preserved |
| Single payable amount at 20px / 600; Checkout Securely | Passed; comparison is 16px and immediately before payable |
| Pinned header, savings strip and footer | Passed across three cases / nine scroll states |
| Draft deployment and readback | All five scoped source hashes match draft 147176914995; remains UNPUBLISHED |
| Live theme unchanged | Three checked footer files retain previous hashes in live 146022301747 |
| Actual Shopify bra add/remove/checkout | Unverified |

Current evidence: `qa/results.json`, `theme-before.json`, `theme-after.json`, `deploy-result.json` and `deployment-verification.json`. The three local cases cover 393px and 430px cart pages plus a 1440px drawer, with initial, scrolled and reduced-viewport-height checks. They made zero storefront requests, placed no order and found no overflow or runtime errors. Source and pre-revision backups are included. Current draft MD5s: CSS `c9d7b1fa4bd40b804ecee57ebc564ab2`, JS `825235dc1b54988bd9b0f38138d40af1`, Liquid `0c5d3c2a837d8d41a68f4bb12406cfeb`; navigation and bra configuration are unchanged by this footer revision.

Previous single-total and pinned-layout checks remain historical evidence. The last completed real Shopify attempt cleared its isolated cart (HTTP 200), then received 429 while adding leggings before the bra action; final cleanup was unconfirmed (`../compact-update/qa-draft/qa-393.json`). A later bounded rerun produced no viewport checkpoint or QA result and was stopped (`../sticky-footer/qa-draft/attempt-status.json`). No successful bra transaction or order was observed. Local simulations and theme readback cannot prove actual checkout acceptance.
