# V10 offer economics — November 9, 2026

Current offer prices: $64.95 for two pairs, $114.95 for four pairs, $159.95 for six pairs. No membership discount or future subscription revenue is included. Supplier snapshots below were captured November 6, not newly verified checkout quotes.

## Shipping-inclusive planning case

The owner's last explicit assumption was $25 for two leggings, including fulfillment. Four/six-pair budgets below prorate that assumption to $50/$75; they are not supplier checkout totals. Outbound shipping is not charged a second time.

Processing is an estimate of 3% + $0.30 per order. The conservative case also reserves 5% of revenue for returns. Actual merchant fees, refunds and overhead can differ.

| Offer | Revenue | Delivered cost budget | Max CPA after processing | Break-even ROAS | Max CPA with 5% reserve | Break-even ROAS with reserve | Contribution at $50 CPA with reserve |
|---|---:|---:|---:|---:|---:|---:|---:|
| Buy 1, Get 1 Free | $64.95 | $25.00 | $37.70 | 1.72x | $34.45 | 1.89x | -$15.55 |
| Buy 2, Get 2 Free | $114.95 | $50.00 | $61.20 | 1.88x | $55.45 | 2.07x | $5.45 |
| Buy 3, Get 3 Free | $159.95 | $75.00 | $79.85 | 2.00x | $71.85 | 2.23x | $21.85 |

Maximum CPA is the zero-contribution ceiling before fixed overhead, not a profitable target. To retain the earlier $25 / $40 / $40 contribution goals with the reserve, CPA must stay at or below **$9.45 / $15.45 / $31.85** respectively.

## Observed supplier pack prices

These are retail listing observations, not verified landed costs. Maximum CPAs below exclude unknown supplier sales tax, delivery, pick/pack and other fulfillment charges. Each additional $1 of cost reduces maximum CPA by $1. The smaller CPA in each range corresponds to the higher cost.

| Offer | Supplier | Observed pack price | Max CPA after processing | Break-even ROAS | Max CPA with 5% reserve | ROAS with reserve |
|---|---|---:|---:|---:|---:|---:|
| 2 pairs | SINOPHANT | $8.99–$12.59 | $50.11–$53.71 | 1.21–1.30x | $46.86–$50.46 | 1.29–1.39x |
| 4 pairs | CHRLEISURE | $19.99–$24.99 | $86.21–$91.21 | 1.26–1.33x | $80.46–$85.46 | 1.35–1.43x |
| 6 pairs | LZYVOO | $35.99–$41.39 | $113.46–$118.86 | 1.35–1.41x | $105.46–$110.86 | 1.44–1.52x |

- Two-pack: [All Black L–XL](https://www.amazon.com/dp/B0DQP371HZ?th=1&psc=1) $8.99; [Black/Navy S–M](https://www.amazon.com/dp/B0DSF2PPGS?th=1&psc=1), Black/Grey and Black/Armgreen $12.59. Captured November 6, 22:52 UTC. These are Basics/plain-sided leggings; equivalence to the photographed pocket style is unverified.
- Four-pack: [Black/Grey/Navy/Wine, Large](https://www.amazon.com/dp/B0H98PL5LQ?th=1&psc=1) $19.99; the other three presets $24.99. Selected child refreshed November 6, 23:01 UTC; other preset prices came from the earlier selected-size swatches.
- Six-pack: [Complete Palette XL](https://www.amazon.com/dp/B0DHGBBJSZ?th=1&psc=1) $35.99; [All Black XL](https://www.amazon.com/dp/B0DHG8X7K4?th=1&psc=1), [Daily Neutrals XL](https://www.amazon.com/dp/B0F1D3MWZM?th=1&psc=1), and [Core Rotation XL](https://www.amazon.com/dp/B0F1CXR8RN?th=1&psc=1) $41.39. Captured November 6, 10:21 UTC. These were promotional prices, with $39.99/$45.99 reference prices. The supplied B0F1D3NGD9 child was 3 Black + Gray + Brown + Cassis, XL, despite its URL slug.
- Custom colours/mixed sizes can require individual purchases and different costs. Single fallback snapshots were $7.99 Black and $9.99 for several other colours; no universal Wine/Burgundy fallback was verified. Do not apply pack costs automatically to every custom bundle.

Source records: `v7-shopify/preset-addition/research/two-and-singles.json`, `v7-shopify/preset-addition/research/four-six-current-evidence.json`, `v8-shopify/research/four-and-six.json`, and `v7-shopify/preset-addition/SUPPLIER-MAP.md`, all under `celeste-bundle-sourcing`. Current browsing returned cached pages or cache misses; no new customer-address delivery quote was obtained. No supplier, AutoDS, Shopify pricing or fulfillment configuration was changed.

## Formulas

- Fee-only maximum CPA = revenue × 0.97 − $0.30 − delivered cost.
- Maximum CPA with reserve = revenue × 0.92 − $0.30 − delivered cost.
- Break-even ROAS = revenue ÷ maximum CPA.
- CPA ceiling for a profit target = maximum CPA − target contribution.
- Contribution at a given CPA = maximum CPA − actual CPA.

Calculations use unrounded amounts and round only displayed results. They describe estimated contribution, not net business profit.
