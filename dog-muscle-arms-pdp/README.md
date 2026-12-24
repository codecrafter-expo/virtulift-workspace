# Dog Muscle Arms product page
Original-content page in the Celeste store. Draft theme 148418756659, draft product 8187171143731, template `product.gym-dog`.
- Tiers are variants (Single / Duo / Trio), so no discount is involved. "Save" is always measured against the real single price.
- The star row only renders from `reviews.rating` / `reviews.rating_count`. Never hardcode a count.
- Unanswered rows show a "Needs supplier details" note on draft themes and are hidden on the live one.
- `python push.py` pushes `theme/` and refuses the live theme. `python qa.py <url> <out>` checks three widths.
- Draft products do not render on a draft theme. Open any active product with `?view=gym-dog&preview_theme_id=148418756659`: it shows this title and these tiers with empty photo slots, and buying is off.

## Second landing page: Tattooed Muscle Arms for Small Dogs
Draft product 8187259912243, template `product.flex-dog`, sections `fd-*`, assets `flex-dog.css` / `flex-dog.js`. It shares the `theme.gym-dog` layout, the FAQ section and `gym-dog.js` with the first page.
- Options are Design (Deep, Light, Mixed) x Bundle (1, 2, 3 Pairs). Mixed bundles are their own variants, and the design of each pair is saved on the order line as `Pair 1`, `Pair 2`, `Pair 3`.
- The countdown needs a real end date (store time) in the header section. Blank or past means no countdown.
- Delivery dates, the free gift strip and add-ons stay hidden on the live theme until they are filled in with real ones.
- The cart drawer lists everything in the shopper's Celeste cart, because Shopify has one cart per store. Its protection switch uses the real product `celeste-package-protection-299` and starts off.
- Preview: `/products/dog-muscle-arms-costume?view=flex-dog&preview_theme_id=148418756659`.
- Add-ons: Mystery Box (8187296415795, $8.99, ships) and 60 Day Extended Warranty (8187296448563, $3.99, nothing ships). Both are drafts, and the page shows them for real once they are active or unlisted. The cart tells them apart by product type: `Add-on` and `Extended warranty`.
- Every 2 or 3 pair bundle carries `Pair 1`, `Pair 2`, `Pair 3` on the order line, so the cart, checkout and packing list agree. Removing the last costume removes its warranty; removing the last item removes package protection.
