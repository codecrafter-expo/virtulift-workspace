# BicePup Muscle Arms product page
Product 8187171143731, handle `dog-muscle-arms-costume` (unchanged when the title became "BicePup Muscle Arms"), template `product.gym-dog`. Built and tested on draft theme 148418756659, then copied to the live theme.
- Tiers are variants (Single / Duo / Trio), so no discount is involved. "Save" is always measured against the real single price.
- The star row (`gd-rating`) and the reviews section (`gd-reviews`) print the product's own Judge.me data. Without reviews they show empty stars and an invitation. "Write a review" (`gd-review-link`) opens Judge.me's hosted page for that product, so no Judge.me script loads here. Never hardcode a rating or count.
- Unanswered rows show a "Needs supplier details" note on draft themes and are hidden on the live one.
- `python push.py` sends `theme/` to the draft. `python push.py --live` (`--dry-run` first) copies what the draft holds to the live theme: only this project's own files, read back afterwards. Use it only with the owner's OK for that change. `python qa.py <url> <out>` checks three widths.
- Taking the pages off the live store: clear the template on the five products (they fall back to the standard product page). The files can then stay or be deleted.
- Story clip: `assets/gd-story.webp` is the moving file (57 frames). It has to be a theme asset, because Shopify Files turns uploads into one still frame. Git ignores `*.webp`, so the only copies are in the themes and on the owner's disk. The section's "clip" setting turns it off and shows the chosen image; shoppers who ask for reduced motion always get that image.
- The two waves above the FAQ, the paw by the brand name (`gd-paw`) and the line icons (`gd-icon`) are inline SVG. The phone bar with "Add to cart" appears after the main button scrolls away on page 1 and is always up on page 2.
- Draft products do not render on a draft theme. Open any active product with `?view=gym-dog&preview_theme_id=148418756659`: it shows this title and these tiers with empty photo slots, and buying is off.

## Second landing page: Tattooed Muscle Arms for Small Dogs
Active product 8187259912243, template `product.flex-dog`, sections `fd-*`, assets `flex-dog.css` / `flex-dog.js`. It shares the `theme.gym-dog` layout, the FAQ section and `gym-dog.js` with the first page.
- Options are Design (Dark, Light, Mixed) x Bundle (1, 2, 3 Units). Mixed bundles are their own variants, and the design of each pair is saved on the order line as `Unit 1`, `Unit 2`, `Unit 3`.
- Both sale countdowns run for 3 hours per shopper (`sale_hours` in the header section), from the first visit, and disappear at zero without restarting. On draft themes they start again on the next load. An optional real end date (store time) stops them for everyone. Prices do not change by themselves when a countdown ends.
- Delivery dates, the free gift strip and add-ons stay hidden on the live theme until they are filled in with real ones.
- The cart drawer lists everything in the shopper's Celeste cart, because Shopify has one cart per store. Its protection switch starts off and uses the Shipping Protection product below.
- Preview: `/products/dog-muscle-arms-costume?view=flex-dog&preview_theme_id=148418756659`.
- Add-ons: Mystery Box (8187296415795, $8.99, ships) and 60 Day Extended Warranty (8187296448563, $3.99, nothing ships). Both are unlisted and published to the Online Store only, so the page shows them but store search and collections do not. Setting one back to draft hides it from the page. The cart tells them apart by product type: `Add-on` and `Extended warranty`.
- Every 2 or 3 unit bundle carries `Unit 1`, `Unit 2`, `Unit 3` on the order line, so the cart, checkout and packing list agree. Removing the last costume removes its warranty; removing the last item removes package protection.
- Compare-at prices are set on every variant: $55.99, $111.99, $167.99. The cards' "You save", "SAVE x%" and the cart's "Discount" line come from them; "Get 15% Off" is against buying singles.
- Shipping Protection (8187315716147, $3.99, unlisted, Online Store only). If it goes back to draft, the cart offers the store's $2.99 Package Protection instead.
- Shipping for both costumes and the Mystery Box comes from one shipping profile, "Dog Muscle Arms - Free Shipping / Expedited $8.99 US, $15.99 International" (98735685683). US zone: free or $8.99. International zone (rest of world, so every other country the store's markets allow): free or $15.99, shown in the shopper's currency. New variants land in the General profile, so add them to this one. A cart that also holds leggings shows a single combined "Shipping" price instead of the two choices.
- Page settings: sale countdown hours and optional end date (drive both countdowns), cart timer minutes (0 hides it), free gift name, and delivery days (processing plus delivery, 9 to 13).
- Gallery: phones (up to 749px) show the square photos chosen in the product section's "Phone photo 1-10" settings, larger screens show the product's own photos. The picked design's photo comes first, then the other designs, then the rest. Phone photos pair with the product photos by position, so if the product photos are reordered, reorder the phone photos too. The Dark and Light variants each have a photo, which also drives the small design pickers, the cart and checkout.
- Icons: Mystery Box, warranty, protection and gift icons are drawn into the page from `assets/fd-*.svg` (`snippets/fd-icon.liquid` picks one by product handle), so they never wait on a download. Changing the photo on the Mystery Box or warranty product changes checkout, not the page or cart; edit the SVG for those.
- The story and returns boxes use the square pug and "Why dog owners love it" photos, set in the story section.
- Add-on pages: the Mystery Box, warranty and Shipping Protection use `product.flex-dog-addon`, a small page in the same style whose button leads to the costume page.

## Free gift at checkout

- Product **FREE Surprise Gift** (`dog-costume-free-surprise-gift`, 8187588640819, variant 46006667739187): $35.00, unlisted, Online Store only, ships, on the dog shipping profile.
- Automatic discount **WELCOME GIFT** (1483777179699): buy any costume, one gift 100% off, once per order. The gift alone costs $35, so nobody can order it free by itself.
- The carts add it (`snippets/gd-gift.liquid` says what is wrong, `gym-dog.js` fixes it): one per order whatever the bundle, last in the add request so checkout lists it first, and gone with the last costume.
- The gift steps aside when it would be charged or would cost the shopper another offer. These leggings offers do not combine with other product discounts: 2/3/4/6-Pack price, Buy 2 For $59, V5 BOGO, V5 Buy 2 Get 2. A shopper who adds one of those *after* the gift and checks out from the main store bag can still see it at $35. Allowing them to combine with product discounts removes that case.
- Shopify gives a cart line a new key when its discounts change. Never reuse a key from before a cart call.
- Orders placed in Shop, TikTok, Amazon or other channels skip our cart, so they have no gift.

## Product info and ratings (on the draft, not live yet)

- `gd-details` prints the product info on both pages; all of it is editable blocks. `descriptions/*.html` holds the matching Shopify descriptions, not applied yet.
- The text describes a mesh vest with a buckle and straps, from the owner's own copy. Page 2's three info pictures say "No straps, no buckles" and "One solid, lightweight 3D-printed piece". Settle which one the supplier ships before this goes live. The single-piece wording is in commit a38b4017.
