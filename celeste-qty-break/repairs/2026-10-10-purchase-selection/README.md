# Capri and product-selection fixes — October 10, 2026

Applied to the published Shopify theme `146022301747` and Luxe Sculpt Capri product `7988999585843`.

## Changes

- Restored the previously approved `CONTINUE` inventory policy for all 45 Luxe Sculpt Capri variants. A subsequent independent Admin read confirmed 45/45 available for sale. Inventory quantities were not altered; continued selling allows orders at zero/negative stock.
- Corrected the variant event bridge to send a full variant object from the volume-tier element, with bubbling. The theme price listener also safely handles events originating from `document`.
- Made option availability follow the option sequence. Choosing a new color clears only incompatible later choices instead of silently replacing a size. Unavailable lengths/sizes are indicated and rejected. The form cannot keep an old variant ID when a required choice is missing.
- Disabled incompatible bundle colors and blocked incomplete/unavailable three-pair bundles. Such a bundle cannot fall back to the native single-pair form. A valid mixed-color bundle and returning to one pair both work.

## Verification

- All three live theme file checksums exactly match the tested files.
- A CelesteQAbot-labelled storefront request returned HTTP 200 and contained both new selection and bundle code.
- DOM regression tests passed using the real product-page HTML and all 270 current UltraSculpt variants, then passed again against the newly served page scripts. Covered the Majolica Blue / Full Length case, preserving XL, selecting 7/8 Length, document-origin variant events, incomplete bundles, invalid bundle colors, corrected three-pair form data, and switching back to one pair. No JavaScript errors were captured.
- Isolated CelesteQAbot cart API checks passed:

| Case | Add | Quantity | Cart total | Cleanup |
|---|---:|---:|---:|---:|
| Capri Black / XS | 200 | 1 | $39.95 | 200 |
| Capri Black / S, negative tracked stock | 200 | 1 | $39.95 | 200 |
| Main UltraSculpt mixed colors | 200 | 3 | $99.90 | 200 |
| Scrunch mixed colors | 200 | 3 | $79.90 | 200 |

No checkout or purchase was placed. These checks establish deployed code, selection/form behavior, and cart API results; they are not a full visual browser/device matrix.

## Files and rollback

The repair archive contains the exact pre-change and deployed versions of:

- `assets/theme.js`
- `sections/shopdev-halara-legging-product-page-new.liquid`
- `snippets/clx-qty-break.liquid`

The three matching deployed MD5 checksums are respectively `04145f7c13539dad9ccc7f79a2939c9c`, `ea4a5597286252a7eae972913ea378b7`, and `288fe279945979e549c63ee34e260bda`.

Rollback requires first checking for intervening edits, then restoring only these backed-up files. The reason Capri's inventory policy reverted before this repair remains unproven; no supplier-sync settings were changed.
