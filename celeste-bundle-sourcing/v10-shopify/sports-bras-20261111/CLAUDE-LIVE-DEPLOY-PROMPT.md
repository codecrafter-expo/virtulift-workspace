# Claude Code — scoped sports bra cart deployment

Copy the prompt below with this package. It is a draft implementation handoff, not authorization to publish before the reviewed update receives explicit live approval.

---

Update Celeste L'Amour's existing cart drawer with the reviewed UltraSculpt™ Sports Bras three-pack upsell. Package:

`C:\Users\keita\OneDrive\Desktop\celeste-bundle-sourcing\v10-shopify\sports-bras-20261111`

Read README.md, ARCHITECTURE.md, current QA artifacts and the user's latest instructions. Preserve the existing cart footer, total row, savings presentation and **CHECKOUT · $amount** button exactly. Do not restore the rejected checkout-total redesign.

## Phase 1 — verify current state and backups

1. Discover the currently published theme afresh. The reviewed draft is **147176914995**, preview `https://celestelamour.com/products/ultrasculpt-high-waisted-tummy-control-leggings-v10-0?preview_theme_id=147176914995`. Storefront: `celestelamour.com`; shop: `5k20rb-1r.myshopify.com`. The four draft files were uploaded and live-theme hashes were verified unchanged.
2. Download the four scoped files from live and draft. Save timestamped live backups, hashes and a readable diff before writes. Reconcile newer live changes; never overwrite unrelated work with a stale whole file.
3. Verify existing product **8065744306227**, handle **ultrasculpt-sports-bras-3-pack**, remains UNLISTED. It currently has Online Store **142076444723**, Microsoft Copilot **155926724659**, and Meta AI **162645049395** publications. Shopify auto-enabled the AI channels; removing only those two through the connector was rejected: “Unpublishing is blocked to prevent accidental storefront catalog removal.” Do not bypass this restriction or claim Online Store-only visibility. If desired, the owner can remove the two channels manually in Shopify Admin. Do not recreate the product, rename the tank or publish the DRAFT reference.
4. All 52 variants were verified with exact ASIN/pack/size, correct native media, $39.95 price and $69.99 compare-at; recheck against `catalog/shopify-autods-pack-map.csv` before release. Current automatic smart collections are Best Sellers **295580172339**, Products **295896711219**, and Free Item Code Eligible **305504780339**. Legacy B2G1 **300378325043** is absent and must remain absent. Other discount interactions require actual checkout QA. Do not invent stock, change inventory policy to CONTINUE or alter AutoDS to make a test pass.
5. Check final draft QA evidence. Local simulated UI review passed at 393px, 430px and 1440px with inspected screenshots (`qa-local/qa-results.json`; zero store requests), and the 17 local VM tests and Function fixtures passed. **Actual Shopify add acceptance, removal and checkout remain unverified.** The final 393px attempt confirmed the correct draft theme but failed to clear the isolated QA cart; all three cleanup attempts returned HTTP 429 (`qa-final/qa-393.json`). Cleanup was not confirmed, no order was placed and the browser context was closed. Recheck real add/remove/checkout behavior after the rate limit clears before proposing publication. Local presentation success is not Shopify transaction proof.
6. Individual image coverage is 4 of 12: Black (generated), Blue (exact supplier original at `images/individual/blue.jpg`), Green (generated), and Colony Blue (generated). The draft configuration maps these four. `grey.png` is misclassified supplier Black and must not be used for Grey. Eight colors remain pending: White, Grey, Light Grey, Brown, Red, Dark Blue, Plum Red, and Quetzal Green. The user confirmed matching poses are required; genuine supplier originals in different poses are not an approved substitute. A fresh White edit from the verified Blue original was also rejected at output (see `images/individual/latest-retry.json`). Hold missing images; do not substitute colors/poses or call the set complete. All 13 supplier pack heroes exist. Use `REVIEW.html` to inspect the four available individual images.

## Phase 2 — review exact four-file scope

Only these theme keys may change:

- `assets/sb-cart.js`
- `assets/sb-cart.css`
- `sections/sb-cart.liquid`
- `snippets/sb-bra-pack-config.liquid`

Reviewed source is under `after/`. Merge only the sports-bra changes into current live versions after the fresh diff. Authoring scripts/reports are not theme uploads. Any additional asset dependency must be explicitly identified and reviewed before adding scope.

Required behavior:

- **UltraSculpt™ Sports Bras**, actual selected supplier pack hero, fixed color-pack choice, explicit S/M/L/XL, Size chart, **BUY 1, GET 2 FREE**, **$39.95** and **$69.99** pack comparison, **+ Add**.
- Only 13 exact supplier color packs. No arbitrary combinations; no bra-size inference from leggings.
- One real native pack variant, quantity 1. Native server price controls the total.
- Three customer-facing component rows: first carries the actual pack amount; two show $0.00. They are visual rows, not extra Shopify items. Compare-at value counts once. All Remove bundle controls target the same native line.
- Keep leggings pricing, unrelated items and existing footer unchanged. Preserve legacy behavior in non-V10 carts.
- Require valid explicit size, disable unavailable variants, prevent duplicate requests, verify server identity/quantity/price and roll back only the attempted pack if invalid. If rollback cannot be confirmed, keep checkout blocked until a fresh cart establishes a valid state.
- Preserve exact supplier cup chart, mobile sheet/desktop dialog, focus trapping, Escape/close and focus restoration. Invent no measurement ranges.

Do **not** change/deploy Shopify Functions, discount apps/rules, product templates, theme settings, inventory policy or AutoDS. Do not activate the old staged tank-trio Function. Do not publish/swap the entire draft theme.

## Phase 3 — prove draft behavior

Use isolated test carts and **CelesteQAbot** for every storefront automation request. Do not place an order or charge payment.

1. Inspect 393px and 430px mobile widths and desktop: price alignment, card, chart, 3 bra rows, scrolling and unchanged footer. Save screenshots and console errors.
2. For 2/4/6-legging offers, select a supported pack/size, click + Add and inspect `/cart.js`. Confirm exactly one sports-bra native line at quantity 1/$39.95, and 3 visual rows with 1 paid / 2 $0.00 and correct colors/size.
3. Verify clean cart and actual checkout totals **$104.90 / $154.90 / $199.90**. Report any separately eligible tax/discount effects explicitly.
4. Verify removal through any bra row removes the single pack only; invalid/blank size cannot add; rapid double tap does not duplicate; failures do not leave an unverified payable pack; non-V10 behavior is unchanged.
5. Supplier option mapping does not prove all child stock. Recheck availability as required. Clear only isolated QA carts after testing.

## Phase 4 — live installation only after approval

Prepare the concrete fresh diff, backups, actual QA results, exact four-file scope and image limitations. Verify explicit user approval for **this sports-bra live installation**; an older cart approval is not automatically permission for this offer. If absent, provide the reviewed draft link and ask for final approval, explaining the workspace's publishing rule.

When approved, upload only the four reviewed keys to the **currently published theme**. Do not change theme roles. Re-read each uploaded file and verify hashes/content. Repeat focused CelesteQAbot add/remove/price/checkout QA on live without purchasing. If a regression appears, restore the backed-up four files and verify rollback; do not alter Functions to hide a theme failure.

Report theme ID, exact files, backups, actual QA outcomes, preview/live links and limitations. Commit/push only inspected non-secret files according to workspace rules and report repository/branch. Never stage credentials. The AutoDS CSV is a handoff, not proof that AutoDS is connected.
