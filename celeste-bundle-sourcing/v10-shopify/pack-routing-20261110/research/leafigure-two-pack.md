# V10 Leafigure pocketed two-pack audit - 10 November 2026

This is the replacement two-pack supplier selected by the user. It supersedes the historical SINOPHANT audit in `two-pack.json` / `two-pack.md`.

All four desired color combinations exist in all three supplier sizes. All 12 child pages were opened individually and their visible color, size and Regular selection matched the catalog. Each showed **In Stock** in the observed browser session. No Shopify or AutoDS state changed.

| V10 preset | Exact supplier color | Small-Medium | Large-X-Large | XX-Large | Observed price for one two-pack |
|---|---|---|---|---|---|
| two-1 Everyday | Black/Navy Blue | [B0DG27B6M6](https://www.amazon.com/dp/B0DG27B6M6?th=1&psc=1) | [B0DG28C7C2](https://www.amazon.com/dp/B0DG28C7C2?th=1&psc=1) | [B0DG2NGFBJ](https://www.amazon.com/dp/B0DG2NGFBJ?th=1&psc=1) | $14.99/$14.99/$14.99 (S-M / L-XL / XXL) |
| two-2 All Black | Black | [B0D6B1RTF4](https://www.amazon.com/dp/B0D6B1RTF4?th=1&psc=1) | [B0D6B1PGNH](https://www.amazon.com/dp/B0D6B1PGNH?th=1&psc=1) | [B0D69X35QQ](https://www.amazon.com/dp/B0D69X35QQ?th=1&psc=1) | $12.99/$13.99/$14.99 (S-M / L-XL / XXL) |
| two-3 Soft Mix | Black/Grey | [B0DG28932G](https://www.amazon.com/dp/B0DG28932G?th=1&psc=1) | [B0DG24M3VB](https://www.amazon.com/dp/B0DG24M3VB?th=1&psc=1) | [B0DG2DSY4Z](https://www.amazon.com/dp/B0DG2DSY4Z?th=1&psc=1) | $14.99/$14.99/$14.99 (S-M / L-XL / XXL) |
| two-4 Earth Mix | Black/Army Green | [B0F1CN2GWF](https://www.amazon.com/dp/B0F1CN2GWF?th=1&psc=1) | [B0F1CQM3Z4](https://www.amazon.com/dp/B0F1CQM3Z4?th=1&psc=1) | [B0F1CNYQW6](https://www.amazon.com/dp/B0F1CNYQW6?th=1&psc=1) | $14.99/$14.99/$14.99 (S-M / L-XL / XXL) |

One supplier unit is **two leggings**. Use **one Shopify order line, quantity 1**, tied to the exact child ASIN for the pack color and supplier size. Both garments are the same supplier size. The generic details ASIN `B0DJ4N6D76` is a family identifier, not the orderable child Buy ID.

## Product and fit evidence

- Product title: Leafigure 2-Pack High Waist Leggings with Pockets for Women.
- Two side pockets are explicitly advertised and visible in the primary image.
- Fabric: 92% polyester, 8% elastane (the brand comparison table calls the same share spandex).
- Regular style, Ankle length in the brand comparison table. Subtitle says Ankle-Length Full Cut. Route Regular only; Capri is a separate option.
- Supplier size-chart inseam: 26-26.5 inches for all three sizes. No separate 7/8 and Full Length variants were established.
- Machine wash, imported, elastic waistband; feature copy advertises a 5-inch high waistband.

| Supplier size | Supplier chart brand label | Waist (in) | Hip, first chart column (in) | Inseam (in) |
|---|---|---|---|---|
| Small-Medium | S-M | 24-28 | 32-37 | 26-26.5 |
| Large-X-Large | L-XL | 29-32 | 37-41 | 26-26.5 |
| XX-Large | XXL | 32-38 | 41-45 | 26-26.5 |

The raw Amazon table repeats Hip headings; ambiguous extra columns are preserved in JSON without reinterpretation. S/M and L/XL are combined supplier sizes, not separately verified garments. XS, 3XL and 4XL were not exposed.

## Color and operational limits

No preset color-combination changes are required. Existing store color-name candidates are Navy Blue -> Carbon, Grey -> Volcanic Ash and Army Green -> Grass Grey Green. These are proposed name crosswalks only, not proof that the shade, fabric or silhouette shown in the current store photos is identical.

The mapping is suitable for preparing fixed-pack routes. It is **not yet an activated or end-to-end tested AutoDS fulfillment connection**. Custom colors or mixed sizes cannot be sent to a fixed two-pack Buy ID. Customer-address availability, final shipping, taxes and seller must be checked at fulfillment; observed destination was The Bronx 10462.

Evidence: `leafigure-two-family.json`, `leafigure-two-children.json`, `leafigure-two-targets.json`, `leafigure-two-main.png`, and the captured source HTML. JSON contains capture times and per-page SHA-256 hashes.
