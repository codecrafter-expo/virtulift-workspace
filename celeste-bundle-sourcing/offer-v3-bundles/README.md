# V3 product page + leggings bundle preview

New URL: http://127.0.0.1:8774/ (append ?view=mobile for the mobile frame).
Previous preview remains at http://127.0.0.1:8773/ unchanged.

## Scope

Local simulation, not Shopify implementation. No live product, template, pricing, cart, inventory, payment, review or marketing-app writes.

Live reference: https://celestelamour.com/products/ultrasculpt-high-waisted-tummy-control-leggings-v3-0?variant=45111678894131

Reference successfully read with Edge/Playwright and `celeste_qa_ua` on November 5, 2026 (HTTP 200). Plain HTTP initially returned 429. Gallery/header, ratings, product title, description, benefit icons, fit UI, delivery layout and lower content were compared with the live page and the five supplied screenshots. Live HTML and screenshots stay local and are not committed because they include third-party runtime data.

## Preserved and changed

- Screenshot 1–2: white V3 shell, sticky header/promo bar, side-view main image, eight thumbnails, color swatches, rating and review count, title/subheading/body, four benefit icons and text.
- Screenshot 5: existing $109.99/$159/$189 offer cards, transparent art, expanding free-pair description and Gifts Unlocked. No changes to offer economics.
- Screenshot 3 replaces screenshot 4: two cards per row, paid pair beside corresponding free pair. Buy 1 = one row; Buy 2 = two; Buy 3 = three. Each card has eight photo selectors and its own six colors. This supersedes the earlier one-row-six-pair layout at the user's request for V3-style individual color controls.
- One shared size/length control by default; uncheck to choose fit per pair. Selections persist between offers; only the visible tier's pairs enter the simulated bag.
- Default selected offer is Buy 2, matching the prior preview; default colors are Black and length Full Length. Sizes require explicit choice.
- Size and length guides work without fabricating supplier measurements. Supplier catalog/mapping is preserved: Small/Medium share S–M, Large/X-Large share L–XL. Unsupported combinations remain disabled. Full Length/Capri remain instead of unverified 7/8 and XS from the old store.
- Delivery dates remain checkout-dependent. Old live-store $49.95 price is replaced by selected bundle totals. No invented crossed-out bundle values.
- Lower fabric/details, policy summaries, four existing live review examples and four related-style previews included. Full live feeds, recommendation algorithms, search/accounts, coupon popups and checkout are not integrated locally. Header search searches those four captured styles; account-shaped icon opens the fit guide and is labelled accordingly.
- Existing store claims/reviews/materials/model label are retained for design review, not newly verified against the SINOPHANT product. Supplier sample verification and a claim/copy reconciliation are required before storefront implementation. Edited full-length gallery caveats from the prior preview still apply, including seven alternate-framing slots.

## QA and running

### Compact sale module revision

Compared the live Resilia mobile layout (HTTP 200) and supplied screenshots on November 5. Removed the visible “Choose your offer” heading. Added Fall & Holiday Sale summary, narrower aligned offer rows, and a three-slot gift box with plus separators, red FREE labels, blurred locked contents and crisp padlock overlays. Green offer banner/instruction retained. Locks update with each selected tier.

Approved comparison basis: buying multiple $109.99 two-pair offers. Buy 2: $219.98 compared with $159, saving $60.98 (28% rounded). Buy 3: $329.97 compared with $189, saving $140.97 (43% rounded). These are bundle comparisons, not prior retail prices; the basis is shown beside each comparison and in the summary. Buy 1 has no invented compare-at price. User explicitly rejected hypothetical 70% discount anchors and retained these figures.

QA also verifies gift lock counts, one-row gifts, non-overlapping offer text/price columns and correct savings for every tier.

`python -m http.server 8774 --bind 127.0.0.1 --directory "C:\Users\keita\OneDrive\Desktop\celeste-bundle-sourcing\offer-v3-bundles"`

`python qa.py` validates 2/4/6 pairs, paid/free pairing, all six colors, mixed fit, bundle totals, guides, gallery interaction, and no overflow at 320/390/768/1440px. Screenshot artifacts are local only.

Assets are copied locally under assets/. Repository policy excludes raster images; code and reference manifests are backed up. Existing image sources and edit manifests remain in ../offer-leggings-only. Do not run the one-time base builder over manual refinements. Future Shopify work must use authorized theme/product source, preserve V3, implement real server-side pricing, and remain unpublished until approved.
