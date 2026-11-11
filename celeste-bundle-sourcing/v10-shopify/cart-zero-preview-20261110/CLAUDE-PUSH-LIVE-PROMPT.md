# Deploy the approved cart update to Celeste's existing live theme

Execute this deployment, not just a plan. The owner has approved this specific cart update. Install only the two approved cart assets into the existing live theme. Do not publish or replace the draft theme.

## Source of truth and scope

Workspace: `C:\Users\keita\OneDrive\Desktop`

Approved package:
`C:\Users\keita\OneDrive\Desktop\celeste-bundle-sourcing\v10-shopify\cart-zero-preview-20261110`

Read `README.md`, `deployment.json`, `responsive-deployment.json`, and `responsive-validation.json` in that package. The approved files are:

- `after/sb-cart.js` -> Shopify `assets/sb-cart.js`
- `after/sb-cart.css` -> Shopify `assets/sb-cart.css`

Store: `5k20rb-1r.myshopify.com` / `celestelamour.com`.
Last verified live MAIN theme: `146022301747`.
Approved draft: `147176914995`, named `V10 Cart $0.00 Preview - Nov 10`.

Live product: https://celestelamour.com/products/ultrasculpt-high-waisted-tummy-control-leggings-v10-0
Approved draft: https://celestelamour.com/products/ultrasculpt-high-waisted-tummy-control-leggings-v10-0?preview_theme_id=147176914995

Approved source commits: `d664ba7b` and `6397638a` in `codecrafter-expo/virtulift-workspace`, branch `main`.

The intended result is:

1. Zero-priced product lines display `$0.00` using the existing `money(0)` currency formatter.
2. Their price size and weight match paid prices: normally 16px/700, and 15px/700 at the existing short-height breakpoint. Keep the existing red price color.
3. V10 title/variant and price have separate grid columns. The BOGO badge and `Remove bundle` occupy a separate row below, without collisions or horizontal overflow on Pro/Pro Max screens.
4. Keep existing FREE promotional badges, dashed borders, product photos, free-shipping label, savings, upsell, totals, checkout behavior and bundle removal.

The JS label change applies to zero-priced product lines in this shared cart renderer. The new grid styling is scoped to V10 rows via `.sb-line__meta--v10`. Do not change shipping's `FREE` text or replace every occurrence of FREE.

Do not change products, variants, templates, pricing, discounts/Shopify Functions, AutoDS, pack routing, membership settings or unrelated theme files. Do not deploy anything from the separate `pack-routing-20261110` handoff. Preserve the current 2/4/6-legging cart behavior and totals of $64.95 / $114.95 / $159.95.

## Phase 1 — verify current live and save rollback

1. Follow the workspace AGENTS.md, especially bot-labelled traffic and scoped Git commits.
2. Query the store's themes now and identify the actual MAIN theme. Treat the ID above as last verified, not a substitute for this check. Confirm the approved source theme remains unpublished.
3. Download fresh copies of ONLY live `assets/sb-cart.js` and `assets/sb-cart.css` to a timestamped rollback directory under this package. Record the current MAIN ID, role, file hashes and timestamp. Do not use cached `before/` files as the live rollback backup.
4. Compare the fresh live files with `before/`, and the proposed files with `after/`. Ignore only CRLF/LF differences and trailing end-of-file newlines when comparing local snapshots with Shopify content.

Last verified Shopify MD5 values on November 10, 2026:

| Asset | Live baseline | Approved draft |
|---|---|---|
| assets/sb-cart.js | e41664f160831ad62765113934fb6bab | f91ce142fa4e0b189e53d88603a16bbf |
| assets/sb-cart.css | 633053182b59a9a639f3ae844035b811 | 12dafbbd968132b3efb593918fb0fccb |

If live already has the approved change, do not overwrite it unnecessarily. If live has other changes, preserve them and reapply only the approved JS/CSS diff to the fresh live source. Inspect the merged diff and validate it before deployment. If the changes conflict and cannot be safely separated, stop with the exact conflict; do not overwrite newer work. Likewise, a newly changed draft is not automatically approved: use the reviewed package/diff.

## Phase 2 — validate and install only the two assets

1. Run `node --check` on the exact JS that will be uploaded. Inspect the two-file diff: no price logic, discounts, cart requests or product identities should change.
2. Use an authenticated, supported Shopify deployment method with permission to write these assets to MAIN. Do not print credentials. If your tool or policy forbids live-theme writes, report that block and stop; do not circumvent it.
3. Recheck the destination MAIN role and source hashes immediately before writing so concurrent edits are not overwritten.
4. Upload `assets/sb-cart.css`, then `assets/sb-cart.js`, using an explicit two-file allowlist. CSS-first avoids briefly applying the numeric price with the old oversized FREE styling.
5. Do not run a whole-theme push, delete unrelated assets, invoke theme publishing, change the MAIN designation, or switch the storefront to draft `147176914995`.
6. Read both assets back from MAIN. Confirm they match the exact intended upload, record their hashes, and confirm the active theme is unchanged. Local line-ending normalization can make file hashes differ from the historical table; validate against what you actually uploaded.

## Phase 3 — verify the actual live storefront

Adapt a copy of `qa_preview.py` into a separate live QA script; preserve the original draft QA script. Change the URL to the public product URL with NO `preview_theme_id`. Replace the hard-coded draft-theme and unpublished-role assertions with the freshly confirmed MAIN ID and live role. Otherwise a test could falsely pass against the draft. Use a new isolated browser context with no preview cookies; assert `window.Shopify.theme.id` and `role` before testing.

All automated storefront requests must identify as CelesteQAbot:

- Python: `import celeste_qa_ua  # noqa: F401`.
- Node Playwright: install `celeste-qa-ua` immediately after loading Chromium, per `C:\Users\keita\OneDrive\Desktop\celeste-qa-ua\README.md`.
- Other clients: append `(compatible; CelesteQAbot/1.0; +https://celestelamour.com/robots.txt)` to the User-Agent.

Use the existing approved supplier presets and size selections through the UI. Check all three offers and a mixed-color preset with longer color names:

| Offer | Pairs in current cart | Zero-priced rows | Total |
|---|---:|---:|---:|
| Buy 1, Get 1 FREE | 2 | 1 | $64.95 |
| Buy 2, Get 2 FREE | 4 | 2 | $114.95 |
| Buy 3, Get 3 FREE | 6 | 3 | $159.95 |

Check 393x852, 430x932, 402x874 and 440x956 viewports, plus shorter browser heights 393x700 and 375x620, and desktop 1440x1000. Reuse the geometry assertions for equal price size/weight, single-line badge/removal metadata, no overlaps and no overflow. Inspect screenshots, not only assertions. Confirm the served CSS includes the new grid rules.

The existing QA script assumes 2/4/6 real Shopify component lines. Confirm that architecture still matches fresh live before reusing the assertion. If a separately approved pack-routing deployment has happened, preserve it and validate its one-line backend plus the same 2/4/6 visible rows. Do not change routing merely to make an old assertion pass; stop and report any incompatible renderer change.

Verify add-to-bag, correct zero-price rows and FREE badges, shipping label, totals, and whole-bundle removal. Confirm the checkout button still points to the existing checkout flow, but do not submit payment or place an order. Clear only the isolated test visitor's cart afterward; never clear the owner's existing browser cart. Because this is a shared cart asset, also inspect an ordinary non-V10 paid line to ensure its layout and price remain unchanged.

## Phase 4 — rollback if necessary, then report

If this deployment causes a broken cart, incorrect total, missing controls or layout collision, restore ONLY the affected two files from the fresh timestamped backup, provided they have not since been changed by another editor. Verify restoration. Do not roll back a whole theme or overwrite concurrent changes.

When successful, save the deployment manifest, sanitized validation results and screenshots in the package. Commit and push only the scoped files to the workspace repository after checking staged scope and scanning for secrets. Do not stage credentials, cookies, tokens or unrelated work. Respect ignored screenshot/output directories.

Final report must state:
- Actual live MAIN theme ID and the two installed filenames.
- Public V10 product link, with no draft preview parameter.
- Whether all offers, Pro/Pro Max widths, desktop, totals and bundle removal passed.
- Screenshot links and the rollback directory.
- Git commit/repository and any unresolved issue.

Do not call it live or finished until live readback and storefront QA succeed.
