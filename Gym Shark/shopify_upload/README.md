# Gymshark Demo Upload: celestelamour.com

All 169 scraped Gymshark women's leggings products are uploaded to your store as a **private demo**.

## Safety settings
- **Status:** every product is **Draft**, so none are visible on your storefront or in any sales-channel feed.
- **Channels:** none of the products or collections are published to any sales channel (Online Store, Shop, TikTok, Google, Facebook, Amazon…). The verification step re-checks this.
- **Tags:** every product has the tag `gymshark-demo`. In Shopify admin, go to Products and filter by that tag to see them all.
- **Collections:** handles start with `gymshark-demo-` and are unpublished.
- **Reviews:** stored as private entries with no storefront access. Nothing was imported into Judge.me or Air Reviews.

## What was uploaded

| Item | Where it lives in Shopify |
|---|---|
| Title, description (Gymshark HTML), vendor "Gymshark", type "Leggings", category Activewear Pants > Leggings | Product |
| Colour option + Size option, one variant per size: SKU, barcode, price, compare-at price, stock quantity (tracked, "deny oversell") | Variants (stock at your primary location) |
| All gallery images at full resolution, in Gymshark order | Product media |
| Gymshark details: style/colour SKU, colour family, range, season, fit, rise, length, features, activities, labels, popularity, % in stock, dates, star rating and counts, parsed Size & Fit / Materials & Care / model info, content blocks, fabric attributes, size guide (cm + in + fit guide), get-the-look, colour picker, Gymshark collection memberships, Spanish title/description, sort positions | Product metafields `gymshark.*` (Settings → Custom data → Products) |
| Gymshark filter values: Product Type, Features, Fit, Rise, Activity, Collection, Discount, Price bucket | `custom.filter_*` (the same fields as the Celeste filter draft) |
| Colour swatch family (Black, Pink, Grey…) | `shopify.color-pattern` |
| Colour siblings (other colours of the same style) | `gymshark.colour_siblings` (product references) |
| **9,073 English reviews** | One **Gymshark Review (demo)** entry per review (Content → Metaobjects), holding rating, title, text, author, location, date, recommends, sub-ratings, reviewer profile, photo links, Gymshark reply, helpful votes, reviewed colour SKU, Gymshark URL and product link. Each product lists its reviews in `gymshark.reviews` (continued in `gymshark.reviews_more` past 1,024). |
| Collections | `gymshark-demo-leggings-womens` (126, Gymshark's default order) · `gymshark-demo-leggings-womens-discount-high-to-low` (169) · 8 product-type collections (High-Waisted, Flare, Scrunch Butt, Seamless, Squat Proof, Pockets, Tall, Short) in Gymshark's order |

**Where reviews are stored:** each review sits on the exact colour it was written for when that colour is one of the 169 products. Otherwise it sits on the first product of the same style, and its "Linked by" field says so. Totals per style match Gymshark.

## Importing reviews into a review app later
`review_app_import.csv` has all 9,073 reviews with `product_handle`, rating, title, body, reviewer name and location, date, recommends, photo URLs, reply and reply date. Rename or map the columns to your review app's import template (Judge.me, Air Reviews, etc.).

## Commands
```bash
python upload_gymshark_demo.py                                        # dry run (no writes)
python upload_gymshark_demo.py --verify                               # read-only check against the store
python upload_gymshark_demo.py --apply --confirm celestelamour.com    # resume or finish an interrupted upload
python upload_gymshark_demo.py --delete-demo --confirm celestelamour.com   # remove ALL demo products, collections and review entries
```
`state/state.json` records every created ID, so re-runs skip what's already uploaded. Verification reports are saved as `state/verify_*.json`.

To run a deeper read-only audit, use `python audit/spot_check.py`. It compares 20 products field by field against the scrape, covering every variant, image and metafield. It also checks 60 review entries field by field, plus review totals and links. Reports are saved as `audit/spot_check_*.json`. Collection order and safety checks are in `audit/collections-safety/`.

## Notes
- Stock quantities are Gymshark's snapshot numbers at your primary location, so in-stock and out-of-stock sizes match the demo filters. They're Draft products, so nothing can be sold.
- Your apps (Judge.me, Google & YouTube, Facebook & Instagram) automatically attached their own metafields to the new products. That's normal, and Draft products are excluded from their feeds.
- Setting products to Active or publishing them to a channel would make Gymshark content public. Keep them as Draft for the demo.
