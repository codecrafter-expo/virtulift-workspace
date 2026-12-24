# Dog Muscle Arms product page
Original-content page in the Celeste store. Draft theme 148418756659, draft product 8187171143731, template `product.gym-dog`.
- Tiers are variants (Single / Duo / Trio), so no discount is involved. "Save" is always measured against the real single price.
- The star row only renders from `reviews.rating` / `reviews.rating_count`. Never hardcode a count.
- Unanswered rows show a "Needs supplier details" note on draft themes and are hidden on the live one.
- `python push.py` pushes `theme/` and refuses the live theme. `python qa.py <url> <out>` checks three widths.
- Draft products do not render on a draft theme. Open any active product with `?view=gym-dog&preview_theme_id=148418756659`: it shows this title and these tiers with empty photo slots, and buying is off.

## Second landing page: Tattooed Muscle Arms for Small Dogs
Active product 8187259912243, template `product.flex-dog`, sections `fd-*`, assets `flex-dog.css` / `flex-dog.js`. It shares the `theme.gym-dog` layout, the FAQ section and `gym-dog.js` with the first page.
- Options are Design (Deep, Light, Mixed) x Bundle (1, 2, 3 Units). Mixed bundles are their own variants, and the design of each pair is saved on the order line as `Unit 1`, `Unit 2`, `Unit 3`.
- Both sale countdowns run for 3 hours per shopper (`sale_hours` in the header section), from the first visit, and disappear at zero without restarting. On draft themes they start again on the next load. An optional real end date (store time) stops them for everyone. Prices do not change by themselves when a countdown ends.
- Delivery dates, the free gift strip and add-ons stay hidden on the live theme until they are filled in with real ones.
- The cart drawer lists everything in the shopper's Celeste cart, because Shopify has one cart per store. Its protection switch starts off and uses the Shipping Protection product below.
- Preview: `/products/dog-muscle-arms-costume?view=flex-dog&preview_theme_id=148418756659`.
- Add-ons: Mystery Box (8187296415795, $8.99, ships) and 60 Day Extended Warranty (8187296448563, $3.99, nothing ships). Both are unlisted and published to the Online Store only, so the page shows them but store search and collections do not. Setting one back to draft hides it from the page. The cart tells them apart by product type: `Add-on` and `Extended warranty`.
- Every 2 or 3 unit bundle carries `Unit 1`, `Unit 2`, `Unit 3` on the order line, so the cart, checkout and packing list agree. Removing the last costume removes its warranty; removing the last item removes package protection.
- Compare-at prices are set on every variant: $55.99, $111.99, $167.99. The cards' "You save", "SAVE x%" and the cart's "Discount" line come from them; "Get 15% Off" is against buying singles.
- Shipping Protection (8187315716147, $3.99, unlisted, Online Store only). If it goes back to draft, the cart offers the store's $2.99 Package Protection instead.
- Free worldwide shipping comes from its own shipping profile, "Tattooed Dog Arms - Free Worldwide Shipping" (98735685683), holding the 8 costume variants and the Mystery Box. New variants land in the General profile, so add them to this one. It reaches the countries in the store's active markets.
- Page settings: sale countdown hours and optional end date (drive both countdowns), cart timer minutes (0 hides it), free gift name, and delivery days (processing plus delivery, 9 to 13).
- Gallery: phones (up to 749px) show the square photos chosen in the product section's "Phone photo 1-10" settings, larger screens show the product's own photos. They pair by position, so if the product photos are reordered, reorder the phone photos too. The Dark and Light variants each have a photo, which also drives the small design pickers, the cart and checkout.
- Icons: Mystery Box, warranty, protection and gift icons are drawn into the page from `assets/fd-*.svg` (`snippets/fd-icon.liquid` picks one by product handle), so they never wait on a download. Changing the photo on the Mystery Box or warranty product changes checkout, not the page or cart; edit the SVG for those.
- The story and returns boxes use the square pug and "Why dog owners love it" photos, set in the story section.
