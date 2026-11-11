> SUPERSEDED: Historical SINOPHANT audit only. The user-selected replacement is documented in [leafigure-two-pack.md](leafigure-two-pack.md). Do not use these Buy IDs for the current two-pack routing.

# V10 two-pack source audit — 10 November 2026

All ten exposed child variants were opened individually today. Each selected the expected supplier colour/size and displayed **In Stock**. Stock/price are observations for the browser destination, not a customer-address fulfillment promise.

| V10 preset | Exact supplier colour | Small–Medium | Large–X-Large | XX-Large | Observed pack price |
|---|---|---|---|---|---|
| Everyday | Black/Navy | [B0DSF2PPGS](https://www.amazon.com/dp/B0DSF2PPGS?th=1&psc=1) | [B0DSF3LXZF](https://www.amazon.com/dp/B0DSF3LXZF?th=1&psc=1) | [B0DSF6FTYV](https://www.amazon.com/dp/B0DSF6FTYV?th=1&psc=1) | $13.99 |
| All Black | Black (two pairs) | [B0DQP1MKGK](https://www.amazon.com/dp/B0DQP1MKGK?th=1&psc=1) | [B0DQP371HZ](https://www.amazon.com/dp/B0DQP371HZ?th=1&psc=1) | [B0DQP61C6F](https://www.amazon.com/dp/B0DQP61C6F?th=1&psc=1) | $9.99 |
| Soft Mix | Black/Grey | [B0DSDVX2J3](https://www.amazon.com/dp/B0DSDVX2J3?th=1&psc=1) | No child exposed | [B0DSF5GRW8](https://www.amazon.com/dp/B0DSF5GRW8?th=1&psc=1) | $13.99 |
| Earth Mix | Black/Armgreen | No child exposed | [B0FDKPNQVM](https://www.amazon.com/dp/B0FDKPNQVM?th=1&psc=1) | [B0FDKM3369](https://www.amazon.com/dp/B0FDKM3369?th=1&psc=1) | $13.99 |

**Quantity:** one supplier unit = one two-pack = two garments. Supplier quantity must be **1** for one B1G1 order line, never 2.

## Fulfillment limits

- The supplied SINOPHANT two-pack is plain-sided in the main photo, and the captured features do not advertise pockets. It is not established equivalent to the storefront's pocket model.
- Store Carbon→Navy, Volcanic Ash→Grey and Grass Grey Green→Armgreen are provisional shade aliases, not verified physical matches.
- Supplier S–M/L–XL are combined sizes. Do not silently call them distinct physical Small/Medium/Large/XL sizes. No XS/3XL/4XL or explicit 7/8 option is exposed.
- The product appears ankle length; current selectors are only colour and size. No separate length selector or garment measurements were verified.
- Both garments in a pack share the chosen supplier size. A mixed-size or changed-colour bundle needs another routing rule.
- Prices exclude destination-specific tax/shipping. AutoDS mapping and ordering were not performed.

Evidence: `two-pack.json` provides the normalized child map; `two-pack-browser.json` contains current selected-label, price, availability, variation catalog and page-hash evidence. `two-pack-main.png` records the plain-sided product image. Browser GETs only; no cart/order, Shopify or AutoDS writes.
