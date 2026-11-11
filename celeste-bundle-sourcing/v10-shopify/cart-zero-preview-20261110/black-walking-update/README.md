# Cart preview with the approved black walking pose

This version adds a cart-only image override to the approved $0.00 price and Pro/Pro Max spacing preview.

- Draft theme: `147176914995`, V10 Cart $0.00 Preview - Nov 10.
- [Open draft](https://celestelamour.com/products/ultrasculpt-high-waisted-tummy-control-leggings-v10-0?preview_theme_id=147176914995).
- `after/sb-cart.js` includes the numeric zero-price display and the black walking-pose change.
- `after/sb-cart.css` includes the approved responsive spacing. It was copied unchanged from the draft.
- `before/sb-cart.js` is the draft immediately before the walking-pose change. The original pre-zero-price baseline is in the parent package's `before/` directory.

The thumbnail override matches only product `8057659490355` and the exact structured Color/Colour option `Black`. It applies to paid and free rows. It changes only the local image source passed to the cart renderer; cart JSON, product/variant images, main gallery, other colors and tank upsell images are not mutated.

Existing approved image, reused unchanged:
https://cdn.shopify.com/s/files/1/0670/5181/4963/files/clx-v8-black-walking-reference.png?v=1793964678

The image is already used by Shopify's `clx-v10-pair-gallery.js`. Its original local file is `C:\Users\keita\OneDrive\Desktop\celeste-bundle-sourcing\offer-v3-bundles\assets\gallery\black\walking.png`. No generated or replacement concept was created.

`qa_preview.py` verifies every offer with an all-black selection, then the four-pair mixed selection at 393x852, 430x932 and 1440x1000. It checks paid/free black thumbnails, loaded images, nonblack thumbnails, unchanged main gallery image URLs during add-to-bag, unchanged upsell image selection, price/metadata geometry, totals and removal. All storefront traffic is CelesteQAbot-labelled and isolated; no order or checkout is submitted. Results are recorded in `validation.json`; screenshots remain under `qa/` locally.

Use **this folder's** `CLAUDE-PUSH-LIVE-PROMPT.md` and `after/` files for the next handoff, not the earlier parent copies that lack the walking-pose override. Deployment remains a two-asset change to the existing live theme; never publish the draft theme. Always take a fresh live backup before installing.
