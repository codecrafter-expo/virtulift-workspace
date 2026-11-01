# Celeste offer preview V2

Separate revision: http://127.0.0.1:8771/ . Original port 8770 and offer-mockup files remain unchanged.

Start with `python -m http.server 8771 --bind 127.0.0.1 --directory celeste-bundle-sourcing/offer-mockup-v2` from the Desktop repository.

Reference-style stacked offers with left imagery, center description and per-pair pricing, and right totals. Gifts sit directly below the offers. All selected pairs fit in one row on mobile; tap a pair and use the shared, labeled color editor or Next pair. Actual Celeste model imagery is retained. Incorporates the current PDP green banner, red FREE badge, length buttons, eight-size grid, shipping choices and guarantee copy. Gift images use the exact linked headband set and beige tote. No fabricated gift retail values or sale anchors.

$99 = 1 pair. $139 = 3 pairs + one eight-headband set. $169 = 4 pairs + headbands + tote. Free pair has its own color and fit. Shared fit is optional; toggling tiers preserves selections. Express adds $9.99 to the simulated total. No Shopify API, analytics, checkout, or live mutations. Delivery dates are deliberately not promised in this disconnected preview. Stock, fit guide, installments eligibility, and gift fulfillment require launch verification.

QA: browser-verified $139 three-pair cart, $178.99 four-pair express cart with independent L free pair and M paid pairs, and $99 single-pair cart without gifts. Checked mobile 390px container and desktop layout. Local source photos have public Shopify CDN fallbacks. Images and screenshots remain local due repository raster-file exclusions.

Compact revision QA: independent Black/Carbon/Evening Red selections produce the correct $139 cart. Three- and four-pair rows align on one row with no overflow at 390px. Original preview on port 8770 remains unchanged.

Generated offer art: three coordinated transparent PNG compositions replace the assembled model thumbnails. Built-in image_gen prompts and asset paths are recorded in IMAGE-PROMPTS.md. Raster assets remain in the local assets folder under the existing repository exclusion rules; source and prompts are backed up.
