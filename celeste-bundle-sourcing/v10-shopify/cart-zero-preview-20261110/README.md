# Zero-price cart preview

Created 2026-11-10 at the owner's request by duplicating the current live theme.

- Source: `146022301747` (MAIN).
- New draft: `147176914995`, **V10 Cart $0.00 Preview - Nov 10**.
- [Open V10 in the draft](https://celestelamour.com/products/ultrasculpt-high-waisted-tummy-control-leggings-v10-0?preview_theme_id=147176914995), select an offer and size, then add it to the bag.
- Only `assets/sb-cart.js` was edited, changing zero-price product lines from the `FREE` label to the existing currency formatter's `money(0)` output.
- The BOGO badges, free-shipping label, images, styles, cart totals, discount logic and removal controls are unchanged.
- No product, pricing, AutoDS, publication or live-theme changes were made.

`before/sb-cart.js` is the fresh source and rollback content. `after/sb-cart.js` is the installed draft asset. `deployment.json` records theme IDs and Shopify checksums. The copied CSS and V10 template matched MAIN before the edit; readback confirmed MAIN was unchanged afterward.

`qa_preview.py` verifies the draft in an isolated CelesteQAbot browser context: all three offers, mobile and desktop, zero-price labels, existing FREE badges/shipping, totals and Remove bundle. All checks passed; `validation.json` is the saved result. It never enters checkout or places an order, and clears its own test cart. Run from the Desktop Python environment; screenshot outputs stay local under `qa/`.

Rollback is a one-file write of `before/sb-cart.js` to **draft 147176914995 only**. No change needs to be reverted on the live theme.
