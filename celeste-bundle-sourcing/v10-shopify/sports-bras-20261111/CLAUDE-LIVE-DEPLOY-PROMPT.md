# Claude Code — scoped sports bra cart deployment

Copy the prompt below with this package. It is a draft implementation handoff, not authorization to publish before the reviewed update receives explicit live approval.

---

Update Celeste L'Amour's existing cart drawer with the reviewed UltraSculpt™ Sports Bras three-pack upsell. Package:

`C:\Users\keita\OneDrive\Desktop\celeste-bundle-sourcing\v10-shopify\sports-bras-20261111`

Read README.md, ARCHITECTURE.md, current QA artifacts and the user's latest instructions. Preserve the existing cart footer, total row, savings presentation and **CHECKOUT · $amount** button exactly. Do not restore the rejected checkout-total redesign.

## Phase 1 — verify current state and backups

1. Discover the currently published theme afresh. The reviewed draft is **147176914995**, still **UNPUBLISHED**, preview `https://celestelamour.com/products/ultrasculpt-high-waisted-tummy-control-leggings-v10-0?preview_theme_id=147176914995`. Storefront: `celestelamour.com`; shop: `5k20rb-1r.myshopify.com`. The four files are installed; the compact CSS/JS and all 12 image URLs in the final configuration were verified. This revision leaves its cart section unchanged. The three checked live-theme files in **146022301747** retain their previous hashes (`compact-update/theme-before.json` / `theme-after.json`).
2. Download the four scoped files from live and draft. Save timestamped live backups, hashes and a readable diff before writes. Reconcile newer live changes; never overwrite unrelated work with a stale whole file.
3. Verify existing product **8065744306227**, handle **ultrasculpt-sports-bras-3-pack**, remains UNLISTED. It currently has Online Store **142076444723**, Microsoft Copilot **155926724659**, and Meta AI **162645049395** publications. Shopify auto-enabled the AI channels; removing only those two through the connector was rejected: “Unpublishing is blocked to prevent accidental storefront catalog removal.” Do not bypass this restriction or claim Online Store-only visibility. If desired, the owner can remove the two channels manually in Shopify Admin. Do not recreate the product, rename the tank or publish the DRAFT reference.
4. All 52 variants were verified with exact ASIN/pack/size, correct native media, $39.95 price and $69.99 compare-at; recheck against `catalog/shopify-autods-pack-map.csv` before release. Current automatic smart collections are Best Sellers **295580172339**, Products **295896711219**, and Free Item Code Eligible **305504780339**. Legacy B2G1 **300378325043** is absent and must remain absent. Other discount interactions require actual checkout QA. Do not invent stock, change inventory policy to CONTINUE or alter AutoDS to make a test pass.
5. Check final draft QA evidence. The newer compact selector passed simulated local UI checks at 393px, 430px and 1440px (`compact-update/qa-local/qa-results.json`; zero store requests). The 393px report confirms a 148.25px card, inline controls, compare-at above price, no overflow and the one-native-line/three-visual-row contract. **23 local frontend checks** and local Function fixtures passed. **Actual Shopify bra-add acceptance, removal and checkout remain unverified.** The latest 393px real attempt confirmed the correct draft theme and successfully cleared its isolated cart (HTTP 200), but the initial leggings `POST /cart/add.js` returned 429 before the bra Add action. There was no add retry or order. All three bounded final cleanup attempts returned 429; an empty cart could not be confirmed and the isolated context was closed (`compact-update/qa-draft/qa-393.json`). Recheck real add/remove/checkout behavior after the rate limit clears before proposing publication. Local success is not Shopify transaction proof.
6. Individual matching-pose coverage is **12 of 12**: Black, White, Blue, Green, Colony Blue, Brown, Grey, Light Grey, Dark Blue, Quetzal Green, Red and Plum Red. Blue is an exact supplier original; ten colors are generated edits. **White uses the user-authorized manual non-generative `white-manual.png` and is not a photographed white sample.** Its audit records 679 × 849 dimensions, 122,873 changed pixels and zero outside the garment mask; `manual-recolour.cjs`, preserved source and masks make the transformation reproducible. Grey must use **`grey-matching-pose.png`**, never `grey.png`. Earlier blocked attempts in the manifests are historical, not pending image gaps. Preserve these provenances and do not substitute other poses/colors. All 13 supplier pack heroes exist. Use `REVIEW.html` and recheck the final uploaded draft configuration before release.

## Phase 2 — review exact four-file scope

Only these theme keys may change:

- `assets/sb-cart.js`
- `assets/sb-cart.css`
- `sections/sb-cart.liquid`
- `snippets/sb-bra-pack-config.liquid`

Reviewed source is under `after/`. Merge only the sports-bra changes into current live versions after the fresh diff. Authoring scripts/reports are not theme uploads. Any additional asset dependency must be explicitly identified and reviewed before adding scope.

Required behavior:

- **UltraSculpt™ Sports Bras**, actual selected supplier pack hero, fixed color-pack choice, explicit S/M/L/XL, Size chart, **BUY 1, GET 2 FREE**, **$39.95** and **$69.99** pack comparison, **+ Add**.
- The catalog has 13 exact supplier color packs, but the selector shows **only three ranked recommendations** using first-legging color, color overlap and selected-size availability. No arbitrary combinations; no bra-size inference from leggings. Preserve the **36px inline controls** and approximately **150px compact card**, without restoring the long 13-option selector.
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
