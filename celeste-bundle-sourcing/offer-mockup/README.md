# UltraSculpt offer mockup — 2026-11-01

Local, responsive design prototype. No Shopify API calls, checkout, trackers, orders, live-theme writes or live inventory integration.

Open `index.html` in a browser, or run `python -m http.server 8770 --bind 127.0.0.1` in this directory and visit http://127.0.0.1:8770. Desktop/Mobile controls switch between a full-width layout and a 390px mobile presentation. The layout also responds to a real narrow viewport.

## Offers

| Price | Delivered contents |
|---|---|
| $99 | One leggings pair |
| $139 | Two purchased pairs + one free pair + one complete eight-headband set |
| $169 | Three purchased pairs + one free pair + one complete eight-headband set + one beige tote |

The prototype allows per-pair colors, shared or individual size/length, duplicate colors, preserved selections on tier switches, gift unlocks, completion validation, and a simulated bag. Adding again replaces the simulated bundle. It never places an order.

All shown variants are illustrative options, not a verified sellable inventory matrix. Fit, shipping, returns, gift delivery costs and bundle discount allocation require verification before any production implementation. This is a Resilia-inspired design, not a pixel-identical clone. No fabricated review counts, discount reference prices, urgency or subscription terms.

## Images

Leggings: existing approved workspace product photos copied from `celeste-black-recreate/gallery-complete-20261014/mobile-final/`. Git excludes raster files under the root hard-deny rules. If local copies are absent, the app uses the corresponding public Shopify CDN files. It does not request the Celeste storefront. Gift references are the exact selected Amazon product photos (unbranded beige tote and eight-color headband set):

- https://www.amazon.com/dp/B0F7LCD5VS — https://m.media-amazon.com/images/I/71MaYlUH5WL._SX522_.jpg
- https://www.amazon.com/dp/B0DMS8VMGD — https://m.media-amazon.com/images/I/61xSgFA-PuL._AC_SX522_.jpg

Concept image generated with the built-in imagegen tool; illustrative only. The tested HTML is the authoritative representation of quantities and gift eligibility. Local screenshots are excluded by the workspace's raster policy.

## Verification

- JavaScript syntax checked with `node --check app.js`.
- Browser verified $139 with three distinct colors and shared M/Full Length; simulated bag contained three leggings and one headband set, total $139.
- Upgrade preserved three choices, added fourth pair, allowed L for that pair only, unlocked tote; simulated bag total $169 with four leggings, headband set and tote.
- Downgrade to $99 preserved first pair, showed one pair and locked all gifts.
- 390px mobile mode: no horizontal overflow and all photographs loaded.
- Reset, incomplete-selection handling, color copy and desktop/mobile switching are available for review.

## Concept image prompt

Built-in imagegen, ui-mockup: desktop and mobile Celeste L'Amour ecommerce preview side by side; Resilia-inspired forest green serif headings, warm ivory backgrounds and outlined offer cards; $99 one pair, $139 three pairs plus eight headbands, $169 four pairs plus headbands and beige tote; per-pair thumbnails, shared color swatches, size/length controls, gift strip and green purchase button; illustrative studio leggings model, no invented reviews or countdown.
