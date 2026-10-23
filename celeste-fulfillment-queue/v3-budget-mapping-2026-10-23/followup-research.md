# V3.0 sourcing continuation, 23 October 2026

Read-only investigation. No new match accepted, no connection saved, no order placed, and no monitoring enabled. This is not an import file.

## Scope and result

Twelve additional listing families were inspected, with 14 selected-offer observations. A full child-by-child audit of each family was not completed. The existing 58 price-pass draft rows remain unchanged; the remaining 38 rows still lack a verified under-cap fit. The cap is $8.99 Amazon item price only, not landed cost. No ongoing purchase-price cap is configured.

The remaining rows are two lengths for Black, Hot Fudge, Volcanic Ash, Carbon and Grass Grey Green in 2XL/3XL/4XL, plus Evening Red in XL/2XL/3XL/4XL. Both storefront lengths may use supplier full length under the user's earlier approval.

Relevant store body measurements, inches:

| Store size | Waist | Hip |
| --- | --- | --- |
| XL | 34-36.5 | 43.5-46 |
| 2XL | 37-39.5 | 46.5-49 |
| 3XL | 40-43 | 49.5-53 |
| 4XL | 43.5-46 | 53.5-57 |

## Additional supplier checks

Links below are research entry points, NOT verified child-ASIN assignments. Amazon sometimes redirects to a different selection; the displayed product-details ASIN can also remain unchanged after size/color selection. All follow-up child identities are marked unverified. Prices are observations, not future guarantees.

| Listing family | Observation | Why not assigned |
| --- | --- | --- |
| [TNNZEET](https://www.amazon.com/dp/B0BZYWB3K9) | Pocketed Black 3XL and 4XL each $12.99 | Above cap. |
| [HLTPRO](https://www.amazon.com/dp/B0DB2BXS54) | Grey 4XL $7.49; Grey 3XL $13.99 | 4XL chart omits waist and lists hip 20-23 inches, apparently garment width, not verified body-fit coverage. Color equivalence also unapproved. |
| [NexiEpoch](https://www.amazon.com/dp/B0C38Z468N) | Opened White / with Pockets / 3XL at $13.52; displayed Black $11.72 | Observed selected offer above cap and wrong target color. |
| [GAYHAY](https://www.amazon.com/dp/B0FLP2FXWS) | Black XXL $7.91 | Chart waist 36-38, hip 45.5-47 does not cover store 2XL. No 3XL/4XL selector in the inspected offer. |
| [Leafigure](https://www.amazon.com/dp/B0F5H281D9) | Black XXL Plus $8.98 | Chart 2XL waist 34-38, hip 44-49 leaves a waist gap. Chart 3XL 37-42/49-54 and 4XL 41-46/54-59 also leave gaps against corresponding store sizes. |
| [USAUPUP](https://www.amazon.com/dp/B0F2DRRZL8) | Red Small / Full Length Two Pockets $7.19; Burgundy displayed $8.99 at Small | Not a target-size offer. Chart L waist 36-39/hip 42-44 and XL 40-43/45-47 cannot cover store XL with one size. Burgundy XXL price was not verified. |
| [iaoja](https://www.amazon.com/dp/B0FH6J1YJB) | Black XXL-3XL Full Length $8.99 | Chart waist 32-38/hip 42-46 does not cover store 2XL or 3XL. Red is not an approved Burgundy substitute. |
| [Blisset](https://www.amazon.com/dp/B0G4QKQWSY) | Selected Burgundy XXL Full Length Two Pocket $8.99 | Linked chart describes a 4.5-5.5 inch inseam, inconsistent with full-length leggings; no reliable body-fit verification. Displayed ASIN remained stale from an earlier selection. |
| [Cheerace](https://www.amazon.com/dp/B0GXFM6BN1) | Black XXL $8.99 | Image chart waist 16.5-19.5/hip 21.5-23 appears garment-width based. Body-fit range not verified. |
| [GYMGUN](https://www.amazon.com/dp/B0DGX6L5F2) | Full Length 2 Pockets / 4XL selection; buybox $7.18 but selected color and offer identity inconsistent | Chart 4XL waist 42-46/hip 51-56 misses store 4XL hip maximum 57. 3XL chart 38-42/46-50 also misses store 3XL. Price not certified for a target child. |
| [MOREFEEL](https://www.amazon.com/dp/B09DK7BCLC) | Black XXL-3XL $9.99 | Above cap; chart uses half-waist, lacks body hip measurements, and has inconsistent rise/inseam values. |
| [CHARMKING](https://www.amazon.com/dp/B0CZ41Q538) | Pocket Black XXL $8.98 | Chart waist 16.5-19/hip 21.5-23 appears garment-width based. Body-fit not verified; no 3XL/4XL selector. |

A low headline search price, multipack price divided by quantity, expired coupon, similarly named color, or flat garment width is not sufficient to assign a customer variant. No coupon was applied and no multipack fulfillment method was assumed.

## Monitoring and connection investigation

- Amazon US supplier defaults were visibly OFF at 2026-10-23T23:45:11.757Z, or 7:45:11 PM EDT. The structured receipt contains the two visible switch values. No settings were changed.
- Narrow layout had previously redirected Settings navigation to Marketplace. A separate desktop-width tab exposed Supplier Settings successfully. This corrects the earlier access limitation, not the historical monitoring discrepancy.
- The exact V3.0 desktop connection preview was inspected. An Amazon source was retrieved for preview only; no row mapping was saved and final Connect was never submitted. The inspected form has no pre-save Stock Monitoring or Price Monitoring override.
- Existing October 19 evidence showed an import enabling both monitoring flags despite OFF defaults. This was not reproduced, because the user prohibited even a temporary monitoring-on test.
- Official untracked-product documentation says supplier settings are used. That documentation does not resolve the observed account discrepancy or establish an OFF-throughout guarantee for this connection path.
- No AutoDS plugin was available in the connected-plugin search. The advertised AutoDS Claude MCP connector explicitly supports Claude, not Codex/ChatGPT, and its public scope does not document untracked variant mapping with atomic OFF flags. No new connector access was granted.
- Plans & Add-ons displayed Shopify Starter 500, $39.90/month, and Variations 1690/500. Treat this as a potential additional capacity constraint only. No plan changes or upgrades were made.
- The original user tab was restored to the target's Untracked detail page and visibly showed 96 variations and a Connect button. Zero connections were saved. No Shopify mutation was made.

The unresolved requirement is a connection method that explicitly preserves both OFF flags throughout creation, without relying on switching them off afterward. Neither the inspected UI nor the documented connector provides a verified method. Support contact remains unrequested/prohibited by the earlier instruction, so none was made.

## Evidence

- `followup-readonly-research.json`: sanitized timestamps, displayed selections/prices, unverified displayed ASINs, and monitoring receipt. No customer, cart, delivery-location, credential, or support-conversation content is included.
- Local screenshot: `C:\Users\keita\.codex\visualizations\2026\10\12\01a131e1-db82-76b3-9d59-135c3d9591ea\v3-amazon-monitoring-off-20261023.png`.
- [AutoDS untracked connection guide](https://help.autods.com/en/articles/13688541-untracked-products-connect-them-to-autods-automation)
- [AutoDS supplier settings guide](https://help.autods.com/en/articles/16666683-lister-and-supplier-settings-what-to-configure-before-uploading-products)
- [AutoDS Claude MCP scope](https://help.autods.com/en/articles/15505185-autods-claude-mcp-connector-connect-claude-to-your-autods-account-search-products-and-manage-your-store)
