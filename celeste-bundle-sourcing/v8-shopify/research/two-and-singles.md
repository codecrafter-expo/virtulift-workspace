# Two-pack and single fallback supplier audit

Verified read-only against Amazon on 2026-11-06. Four actual color presets can be used as **draft UI candidates**, but no claim that all current Shopify variants are fulfillable is supported.

| Preset | Live checked child | Selected size | Result | Exposed family size limits |
|---|---|---|---|---|
| All Black | B0DQP371HZ | Large-X-Large | In Stock | S-M, L-XL, XXL |
| Black + Navy | B0DSF3LXZF | Large-X-Large | In Stock | S-M, L-XL, XXL |
| Black + Grey | B0DSDVX2J3 | Small-Medium | In Stock | S-M, XXL; L-XL not in exposed child map |
| Black + Army Green | B0FDKPNQVM | Large-X-Large | In Stock | L-XL, XXL; S-M not in exposed child map |

The supplied two-pack is SINOPHANT Basics, plain-sided in the listing image, while the fallback listing expressly advertises **two outer pockets**. The models cannot be treated as the same product based on color names alone.

Single pocket-model Black, Navy, Grey and Army Green were independently opened in Large-X-Large / Full Length and showed In Stock. Exact child IDs are in JSON. Single Navy/Grey/Army Green do not expose 3XL/4XL; Black does. Two-pack exposes no 3XL/4XL. No XS or 7/8 choice was found. Combined S-M and L-XL sizes are not distinct S/M/L/XL supplier garments.

Other actual two-pack labels: Black/Red, Black/Leopard, Black/White, Black/Winered. Winered is absent from the single-family color options; Red is not a verified replacement. Brown exists as a single but not as a two-pack here.

Candidate Shopify labels: Black→Black; Carbon→Navy and Volcanic Ash→Grey per parent’s current Shopify observation; Grass Grey Green→Army Green. These are semantic candidates, **not verified shade equivalence**. Existing variants and fulfillment mappings were not changed.

All primary HTML, screenshots, full extracted ASIN matrices and selected-child evidence are retained in `v7-shopify/pack-selector-research/evidence/`; normalized audit is duplicated under `v8-shopify/research/two-and-singles.json`. Stock is location/time dependent and was not exhaustively checked across every child.
