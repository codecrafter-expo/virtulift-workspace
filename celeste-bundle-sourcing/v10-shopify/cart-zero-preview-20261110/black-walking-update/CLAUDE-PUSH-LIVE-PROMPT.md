# Deploy the reviewed cart update, including the black walking pose

Deploy this reviewed cart update to Celeste's current live theme. Install only the two cart assets below. Do not publish or replace the draft theme, and do not alter products, media records, pricing, discounts, checkout logic, membership, AutoDS or pack routing.

## Exact sources

Store: `5k20rb-1r.myshopify.com` / `celestelamour.com`.
Last verified MAIN theme: `146022301747`; refresh the active MAIN ID before writing.
Approved draft theme: `147176914995`, V10 Cart $0.00 Preview - Nov 10.

Use this **latest versioned package**:
`C:\Users\keita\OneDrive\Desktop\celeste-bundle-sourcing\v10-shopify\cart-zero-preview-20261110\black-walking-update`

Read its `README.md`, `deployment.json` and `validation.json`.

- Package `after/sb-cart.js` -> Shopify `assets/sb-cart.js`.
- Package `after/sb-cart.css` -> Shopify `asse# Deploy the reviewed cart update, including the black walking pose

Deploy this reviewed cart update to Celeste's current live theme. Install only the two cart assets below. Do not publish or replace the draft theme, and do not alter products, media records, pricing, discounts, checkout logic, membership, AutoDS or pack routing.

## Exact sources

Store: `5k20rb-1r.myshopify.com` / `celestelamour.com`.
Last verified MAIN theme: `146022301747`; refresh the active MAIN ID before writing.
Approved draft theme: `147176914995`, V10 Cart $0.00 Preview - Nov 10.

Use this **latest versioned package**:
`C:\Users\keita\OneDrive\Desktop\celeste-bundle-sourcing\v10-shopify\cart-zero-preview-20261110\black-walking-update`

Read its `README.md`, `deployment.json` and `validation.json`.

- Package `after/sb-cart.js` -> Shopify `assets/sb-cart.js`.
- Package `after/sb-cart.css` -> Shopify `assets/sb-cart.css`.

Do not use the parent folder's older `after/sb-cart.js`: it does not include the black walking image. Do not deploy the separate pending fixed-pack routing handoff.

Draft reference: https://celestelamour.com/products/ultrasculpt-high-waisted-tummy-control-leggings-v10-0?preview_theme_id=147176914995
Public product: https://celestelamour.com/products/ultrasculpt-high-waisted-tummy-control-leggings-v10-0

## Expected result

1. Zero-priced product lines display `$0.00` through `money(0)`; FREE promotional badges and FREE shipping remain unchanged.
2. Zero prices match paid prices in size and weight, retaining the existing red color. V10 badge/removal metadata has its own row below the title/variant and price, with no collisions on Pro/Pro Max widths.
3. Paid AND free Black V10 leggings use the existing approved walking-pose image in the cart:
   `https://cdn.shopify.com/s/files/1/0670/5181/4963/files/clx-v8-black-walking-reference.png?v=1793964678`
4. The image override requires product ID `8057659490355` and an exact structured Color/Colour option value `Black`. Other colors/products and black tank upsells retain their own photos. Main product gallery/thumbnail images and product media records remain untouched. Do not generate images.
5. Preserve the current cart, pricing and bundle behavior, including totals $64.95 / $114.95 / $159.95. This is a display update only.

The zero-price typography affects this shared cart renderer generally; the new row grid is V10-only. The black thumbnail override is V10 Black-only.

## 1. Refresh, back up and check for concurrent edits

Follow the Desktop AGENTS.md. Query the actual current MAIN theme and download its current `assets/sb-cart.js` and `assets/sb-cart.css` into a timestamped rollback folder. Record theme ID, role, hashes and timestamp. Use these fresh files for rollback, not cached package baselines.

Compare the fresh live source with the reviewed diffs. The parent package's `before/` contains the original pre-$0.00 baseline; this package's `before/sb-cart.js` contains the pre-walking-pose draft. This package's `after/` is the final desired version. Normalize only CRLF/LF and trailing final newlines for comparison.

The previous price/spacing deployment may already be live. Preserve it and add only the missing walking-pose change if that is all that remains. Never overwrite newer unrelated edits. If live has drifted, apply the approved changes to fresh live files, inspect the merged diff and validate it. If a conflicting renderer change cannot be safely separated, stop with the exact conflict rather than overwriting it.

## 2. Install only the approved assets

Run `node --check` on the exact JS being uploaded. Inspect the final diff and verify that no pricing, cart-request or discount logic changed. Use an authenticated, supported Shopify method authorized to write live theme assets. Never print credentials; do not circumvent tool or policy restrictions.

Recheck MAIN identity and source hashes immediately before writing. Upload only `assets/sb-cart.css` and `assets/sb-cart.js` as needed, with an explicit filename allowlist. CSS first, then JS. Do not push a whole theme, publish the draft, delete assets or change the active theme.

Read both live assets back and compare with the exact intended content. Record final hashes; confirm the same theme is still MAIN.

## 3. Verify live, not the preview

Copy this package's `qa_preview.py` into a separate live QA script/output directory. Remove `preview_theme_id`, replace the hard-coded draft ID/unpublished role assertions with the refreshed MAIN ID/role, and use an isolated browser context without preview cookies. Preserve the draft QA file. Assert `window.Shopify.theme` before testing.

Every automated storefront request must be labelled CelesteQAbot:
- Python: `import celeste_qa_ua  # noqa: F401`.
- Node Playwright: install `celeste-qa-ua` per `C:\Users\keita\OneDrive\Desktop\celeste-qa-ua\README.md`.
- Other clients: append `(compatible; CelesteQAbot/1.0; +https://celestelamour.com/robots.txt)` to User-Agent.

Check all-black selections for all three offers: 2/4/6 displayed pairs, 1/2/3 `$0.00` rows, total 6495/11495/15995 cents. Confirm every paid/free Black row uses the walking asset and loads. Check a mixed four-pair bundle: only Black changes; other colors retain their images. Confirm the main gallery and black tank upsell retain their original images. Include a non-V10 item smoke check because these are shared cart files.

Inspect mobile screenshots at 393x852 and 430x932, also 402x874 and 440x956, shorter browser heights 393x700 and 375x620, and desktop 1440x1000. Verify equal price font size/weight, no overlap or horizontal overflow, correct FREE badges/shipping, working add-to-bag and whole-bundle removal. Confirm the checkout button retains its existing destination. Do not submit checkout, payment or an order. Clear only the isolated test cart.

The current QA assumes 2/4/6 actual component lines. If a separately approved single-pack backend has since been installed, preserve it and check the same visible rows plus the verified backend architecture; never alter fulfillment routing merely to satisfy an old test.

## 4. Finish or roll back safely

If this update breaks layout, cart controls or totals, restore only the affected assets from the fresh pre-deployment backup, provided another editor has not changed them in the meantime. Verify restoration; do not roll back the whole theme.

Save a deployment manifest, sanitized QA results and screenshots. Secret-scan, commit and push only scoped work to the workspace GitHub repository, per AGENTS.md. Do not stage tokens, cookies, credentials or unrelated files.

Report the actual MAIN theme ID, installed files, public V10 URL without preview parameters, live screenshots, validation results, rollback path and Git commit. Do not report completion until live readback and live storefront checks pass.
ts/sb-cart.css`.

Do not use the parent folder's older `after/sb-cart.js`: it does not include the black walking image. Do not deploy the separate pending fixed-pack routing handoff.

Draft reference: https://celestelamour.com/products/ultrasculpt-high-waisted-tummy-control-leggings-v10-0?preview_theme_id=147176914995
Public product: https://celestelamour.com/products/ultrasculpt-high-waisted-tummy-control-leggings-v10-0

## Expected result

1. Zero-priced product lines display `$0.00` through `money(0)`; FREE promotional badges and FREE shipping remain unchanged.
2. Zero prices match paid prices in size and weight, retaining the existing red color. V10 badge/removal metadata has its own row below the title/variant and price, with no collisions on Pro/Pro Max widths.
3. Paid AND free Black V10 leggings use the existing approved walking-pose image in the cart:
   `https://cdn.shopify.com/s/files/1/0670/5181/4963/files/clx-v8-black-walking-reference.png?v=1793964678`
4. The image override requires product ID `8057659490355` and an exact structured Color/Colour option value `Black`. Other colors/products and black tank upsells retain their own photos. Main product gallery/thumbnail images and product media records remain untouched. Do not generate images.
5. Preserve the current cart, pricing and bundle behavior, including totals $64.95 / $114.95 / $159.95. This is a display update only.

The zero-price typography affects this shared cart renderer generally; the new row grid is V10-only. The black thumbnail override is V10 Black-only.

## 1. Refresh, back up and check for concurrent edits

Follow the Desktop AGENTS.md. Query the actual current MAIN theme and download its current `assets/sb-cart.js` and `assets/sb-cart.css` into a timestamped rollback folder. Record theme ID, role, hashes and timestamp. Use these fresh files for rollback, not cached package baselines.

Compare the fresh live source with the reviewed diffs. The parent package's `before/` contains the original pre-$0.00 baseline; this package's `before/sb-cart.js` contains the pre-walking-pose draft. This package's `after/` is the final desired version. Normalize only CRLF/LF and trailing final newlines for comparison.

The previous price/spacing deployment may already be live. Preserve it and add only the missing walking-pose change if that is all that remains. Never overwrite newer unrelated edits. If live has drifted, apply the approved changes to fresh live files, inspect the merged diff and validate it. If a conflicting renderer change cannot be safely separated, stop with the exact conflict rather than overwriting it.

## 2. Install only the approved assets

Run `node --check` on the exact JS being uploaded. Inspect the final diff and verify that no pricing, cart-request or discount logic changed. Use an authenticated, supported Shopify method authorized to write live theme assets. Never print credentials; do not circumvent tool or policy restrictions.

Recheck MAIN identity and source hashes immediately before writing. Upload only `assets/sb-cart.css` and `assets/sb-cart.js` as needed, with an explicit filename allowlist. CSS first, then JS. Do not push a whole theme, publish the draft, delete assets or change the active theme.

Read both live assets back and compare with the exact intended content. Record final hashes; confirm the same theme is still MAIN.

## 3. Verify live, not the preview

Copy this package's `qa_preview.py` into a separate live QA script/output directory. Remove `preview_theme_id`, replace the hard-coded draft ID/unpublished role assertions with the refreshed MAIN ID/role, and use an isolated browser context without preview cookies. Preserve the draft QA file. Assert `window.Shopify.theme` before testing.

Every automated storefront request must be labelled CelesteQAbot:
- Python: `import celeste_qa_ua  # noqa: F401`.
- Node Playwright: install `celeste-qa-ua` per `C:\Users\keita\OneDrive\Desktop\celeste-qa-ua\README.md`.
- Other clients: append `(compatible; CelesteQAbot/1.0; +https://celestelamour.com/robots.txt)` to User-Agent.

Check all-black selections for all three offers: 2/4/6 displayed pairs, 1/2/3 `$0.00` rows, total 6495/11495/15995 cents. Confirm every paid/free Black row uses the walking asset and loads. Check a mixed four-pair bundle: only Black changes; other colors retain their images. Confirm the main gallery and black tank upsell retain their original images. Include a non-V10 item smoke check because these are shared cart files.

Inspect mobile screenshots at 393x852 and 430x932, also 402x874 and 440x956, shorter browser heights 393x700 and 375x620, and desktop 1440x1000. Verify equal price font size/weight, no overlap or horizontal overflow, correct FREE badges/shipping, working add-to-bag and whole-bundle removal. Confirm the checkout button retains its existing destination. Do not submit checkout, payment or an order. Clear only the isolated test cart.

The current QA assumes 2/4/6 actual component lines. If a separately approved single-pack backend has since been installed, preserve it and check the same visible rows plus the verified backend architecture; never alter fulfillment routing merely to satisfy an old test.

## 4. Finish or roll back safely

If this update breaks layout, cart controls or totals, restore only the affected assets from the fresh pre-deployment backup, provided another editor has not changed them in the meantime. Verify restoration; do not roll back the whole theme.

Save a deployment manifest, sanitized QA results and screenshots. Secret-scan, commit and push only scoped work to the workspace GitHub repository, per AGENTS.md. Do not stage tokens, cookies, credentials or unrelated files.

Report the actual MAIN theme ID, installed files, public V10 URL without preview parameters, live screenshots, validation results, rollback path and Git commit. Do not report completion until live readback and live storefront checks pass.
