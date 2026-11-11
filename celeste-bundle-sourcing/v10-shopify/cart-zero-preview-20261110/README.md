# Zero-price cart preview

Created 2026-11-10 at the owner's request by duplicating the current live theme.

- Source: `146022301747` (MAIN).
- New draft: `147176914995`, **V10 Cart $0.00 Preview - Nov 10**.
- [Open V10 in the draft](https://celestelamour.com/products/ultrasculpt-high-waisted-tummy-control-leggings-v10-0?preview_theme_id=147176914995), select an offer and size, then add it to the bag.
- `assets/sb-cart.js` changes zero-price product lines from the `FREE` label to the existing currency formatter's `money(0)` output.
- A follow-up `assets/sb-cart.css` fix gives zero prices the same size/weight as paid prices. V10 rows use a price column alongside the title/variant and a separate promotion/removal row, preventing the link from crowding the numeric price.
- The BOGO badges, free-shipping label, images, cart totals, discount logic and removal behavior are unchanged.
- No product, pricing, AutoDS, publication or live-theme changes were made.

`before/` contains the fresh source JS and CSS for rollback. `after/` contains the installed draft assets. `deployment.json` records the initial JS change, and `responsive-deployment.json` records the CSS follow-up. The copied CSS and V10 template matched MAIN before edits; readback confirmed MAIN was unchanged afterward.

`qa_preview.py` verifies the draft in an isolated CelesteQAbot browser context: all three offers, zero-price labels, existing FREE badges/shipping, totals and Remove bundle. The responsive follow-up covers 393x852, 430x932, 402x874 and 440x956 Pro/Pro Max widths, reduced usable heights of 393x700 and 375x620, and 1440x1000 desktop. Geometry checks assert equal price size/weight, no price/link overlap, no row overflow and single-line promotion/removal text. `validation.json` preserves initial checks; `responsive-validation.json` records the follow-up. These are browser viewport checks, not physical iPhone tests. No checkout or order is placed, and the script clears its own test cart. Screenshot outputs stay local under `qa-responsive/`.

Rollback is a write of `before/sb-cart.js` and `before/sb-cart.css` to **draft 147176914995 only**. No change needs to be reverted on the live theme.
