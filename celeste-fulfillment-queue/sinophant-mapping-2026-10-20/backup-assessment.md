# Merchant-selected backup: Bluemaple

Requested source: https://www.amazon.com/dp/B0DKXNNLWR/ref=twister_B0D9PZ5BJB

**Result: 0 of the 20 nominal SINOPHANT coverage gaps closed. No backup mapping saved.**

The user authorized this listing as a backup for missing SINOPHANT variants. It contains No Pocket, Two Pocket, No Pockets Capri and Two Pockets Capri variations. That authorization does not make those styles interchangeable.

## What was observed

| Selection test | Freshly verified result | Evidence |
| --- | --- | --- |
| Select 3X-Large from the Black / Two Pocket product | Resolved to Black / No Pocket / 3X-Large, child B0DX9K1V1R. Only Black had an exposed featured offer after refresh. | [Fresh 3XL capture](backup-3xl-fresh.json) |
| Switch that selection back to Two Pocket | Resolved to Black / Two Pocket / Small–Medium, child B0DKXRK8YW. It did not retain 3XL. | [Fresh fallback capture](backup-two-pocket-fallback.json) |
| Select 4X-Large from the refreshed Black / Two Pocket product | Resolved to Black / No Pocket / 4X-Large, child B0DX9XCHYY. Only Black had an exposed featured offer after refresh. | [Fresh 4XL capture](backup-4xl-fresh.json), [screenshot](backup-4xl-proof.png) |

These results do not establish that no Bluemaple alternative exists anywhere. They establish that the inspected selection paths did not yield a compatible full-length, pocketed, nonblack 3XL/4XL child. No such child is approved for use.

Amazon left stale accessibility labels and selected-control states during variant changes. Initial transient captures are preserved as diagnostic evidence but are not final mapping evidence. The files containing `fresh` and `fallback` above were collected after a page refresh.

## Fit is a separate issue

The chart displayed for the selected No Pocket child states:

| Size | Waist (in) | Hip (in) | Inseam (in) |
| --- | --- | --- | --- |
| S–M | 24–28 | 32–36 | 25.5–26.5 |
| L–XL | 28–32 | 36–40 | 25.5–26.5 |
| XXL | 32–36 | 40–44 | 25.5–26.5 |
| 3XL | 34–38 | 43–47 | 25.5–26.5 |
| 4XL | 38–42 | 44–48 | 25.5–26.5 |

[Chart text](backup-size-chart.txt) · [chart screenshot](backup-size-chart.png)

Do not transfer this chart to every style without checking that style's selected child. Even this displayed chart differs markedly from SINOPHANT's 3XL and 4XL body ranges; matching printed size labels would not establish equivalent fit.

## Remaining requirement

The five nonblack colors still need verified full-length, two-pocket supplier children at the appropriate larger body-measurement ranges, for both storefront length aliases. Color equivalence and the eight-to-five size conversion remain unresolved independently of supply.

**No support messages:** the merchant explicitly instructed that no message be sent to AutoDS support until told to do so. The prepared request remains an unsent draft.
