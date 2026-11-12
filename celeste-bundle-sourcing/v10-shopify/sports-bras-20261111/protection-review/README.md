# Optional package protection and V10 assurances — draft review

The newest approved draft revision adds an optional, default-on **$2.99 Package Protected** switch, with **Covers damage, loss & theft in transit.** and a details control. Celeste L’Amour handles claims; the existing $4.95 protection product is unchanged. The cart reassurance becomes a dollar icon and **30-day money-back guarantee**. V10 alone replaces the two under-Add-to-Cart bullets with four equal columns: **Secure Payments / Customer Support / 30-Day Guarantee / Free Shipping**, matching 24px green outline icons and no more than two text lines. Current draft readback matches the four newly changed files; draft **147176914995** remains **UNPUBLISHED** and the four checked live files in **146022301747** are unchanged (protection-review/theme-readback.json). **22 protection behavior simulations**, **31 existing cart behavior checks**, cart visual checks at **320/393/430/1440px**, and isolated V10 reassurance checks at those four widths passed. Actual Shopify transaction acceptance remains unverified; the completed browser run was blocked by HTTP 429 before an add request. No live-theme change or order is implied.

## Native product

- Dedicated product **8066080047155**, native variant **45331661324339**
- **$2.99**, nonphysical, UNLISTED, Online Store available
- One optional service line per order; no AutoDS fulfillment or Shopify Function change
- Existing kaching-cart-toggle $4.95 product remains unchanged and blocked by the custom cart safeguard
- UNLISTED is not draft-only product isolation; only the theme integration is restricted to the draft

## Required behavior

If an existing legacy protection line is present, the new $2.99 service is not added alongside it; do not double-charge protection. The legacy guard passed two additional simulations.

The visible switch defaults on for a new eligible cart, reflects the actual verified native fee, and permits immediate opt-out. Persist opt-out across repaint/reload. Do not add protection to an empty cart, duplicate the line, infer successful payment from a client total, or silently leave a fee after failure. Disable checkout during mutations or unresolved removal. Remove protection when merchandise is removed. Exclude the service from merchandise counts, recommendations and free-shipping thresholds. It contributes zero promotional savings; total includes the real fee once. The price displayed in the protection UI must match the native price.

The pinned cart header/footer, hidden scrollbar with working touch/wheel scrolling, 18px total typography, compact shipping-unlocked bar and Checkout Securely lock remain. Four PDP reassurances replace only the two V10 under-ATC bullets; the gallery, product form, selection controls, other versions and shared snippets remain unchanged.

## Current verification

- PDP source was built from the fresh draft section; only assurance markup plus V10-scoped CSS changed. Schema unchanged: pdp-assurances-build.json.
- PDP isolated responsive browser checks **passed at 320, 393, 430 and 1440px**: four equal columns, 24px green outline icons, exactly two text lines, 14px below the button and no overflow. Screenshots were visually reviewed at 320/393/1440. Evidence: qa-pdp/results.json and screenshots. This is an isolated local component test, not a complete Shopify-rendered PDP or checkout test.
- Cart behavior: **22 protection simulations and 31 existing cart checks passed**. Responsive cart checks passed at 320, 393, 430 and 1440px; evidence qa/results.json.
- Four changed draft files installed/read back with matching hashes; draft remains UNPUBLISHED and the four checked live file hashes are unchanged. Evidence: deployment.json and theme-readback.json.
- **Real browser acceptance is blocked:** The latest completed browser test loaded the correct draft and rendered the four PDP assurances at 393px. The initial isolated-cart clear returned HTTP 200; a background product prefetch and then /cart.js returned HTTP 429 before any /cart/add request was recorded. The final cleanup clear also returned 429, so empty-cart cleanup is unverified. No checkout or order was submitted; the 430px browser run was skipped and the isolated context was closed. See protection-review/qa-shopify/results.json and shopify-393.json. Actual protection/bra add, removal, checkout remain unverified; local simulations and theme readback are not transaction proof.
- The real 393px PDP screenshot predates the icon-color correction. The final section explicitly fixes SVG color/stroke to #07594b, passed local tests against conflicting theme rules, and was installed/read back at MD5 8bdb346c647402c28e348f4abde16c2d. No post-correction storefront visual rerun was attempted after the 429 block.

A later single-request CelesteQAbot check loaded the correct unpublished draft with HTTP 200 and verified the rendered protection config: enabled/available true, product 8066080047155, variant 45331661324339, price 299 cents. That check made no cart mutation or order. It stopped before native-cart testing because the HTML exposed only $64.95 variants and no $114.95 fixed-pack variant/config source; no variant was guessed. This verifies configuration only, not add/remove/checkout (protection-review/qa-sequential/config-results.json).

**Pre-live policy alignment:** the fresh current refund policy excludes sale items, which conflicts with the requested 30-day money-back wording for these sale bundles. The current shipping policy still states a $75 free-shipping threshold, while eligible draft offers promise free shipping. Resolve these customer-facing policy inconsistencies before live release; see policy-mismatch-evidence.json. No policy has been changed by this draft task. This is a concrete release gap, not a reason to stop the authorized draft work.

## Deployment scope

Six reviewed theme keys: assets/sb-cart.js, assets/sb-cart.css, sections/sb-cart.liquid, snippets/sb-bra-pack-config.liquid, assets/theme.js (marked last-product tracker only), and sections/clx-square-pdp-v10.liquid (under-ATC reassurance block/scoped CSS only). Do not publish the draft theme or modify live during this task.
