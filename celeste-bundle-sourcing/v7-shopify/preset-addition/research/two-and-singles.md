# Refreshed two-pack and single fallback audit

Captured: 2026-11-06T22:52:03.227670+00:00 (UTC). Read-only; no orders or AutoDS/Shopify changes.

Four actual two-pack presets exist, but they are **not ready for automatic fulfillment mapping**. All ten exposed two-pack child variants below were opened individually and showed In Stock with the expected color and size.

| Preset | Supplier color | Small–Medium | Large–X-Large | XX-Large |
|---|---|---|---|---|
| Everyday Duo | Black/Navy | B0DSF2PPGS | B0DSF3LXZF | B0DSF6FTYV |
| All Black | Black | B0DQP1MKGK | B0DQP371HZ | B0DQP61C6F |
| Soft Neutrals | Black/Grey | B0DSDVX2J3 | Not exposed | B0DSF5GRW8 |
| Earth Tones | Black/Armgreen | Not exposed | B0FDKPNQVM | B0FDKM3369 |

The source two-pack is SINOPHANT Basics/plain-sided; fallback singles explicitly have two outer pockets. Exact product equivalence is not established. One supplier pack contains two garments in the same selected combined size.

## Single fallback matrix — Full Length

| Supplier color | Small–Medium | Large–X-Large | XX-Large | 3X-Large | 4X-Large |
|---|---|---|---|---|---|
| Black | B0CKZ4X9Z2 | B0CKZ4ZWYG | B0CKZ4RGVZ | B0F6CNLTXM | B0F6CMH6WV |
| Brown | B0DLG2C2CP | B0DLG8H6XJ | B0DLG7QDPC | Not exposed | Not exposed |
| Grey | B0CKZ4GC82 | B0CKZ3BL4B | B0CKZ4VCCK | Not exposed | Not exposed |
| Navy | B0CKZ571XH | B0CKZ45MCT | B0CKZ4S22K | Not exposed | Not exposed |
| Army Green | B0DLG7GJCZ | B0DLG6Z9YF | B0DLG634CG | Not exposed | Not exposed |
| Red | B0DLG92JZH | B0DLG2B4HN | B0DLG583NN | Not exposed | Not exposed |
| Heather Grey | B0FNW2ZXMX | B0FNW5W69S | B0FNW73BJM | Not exposed | Not exposed |

Black, Navy, Grey, Army Green and Red L–XL Full Length showed In Stock. Brown L–XL displayed price and purchase controls, but no explicit stock label. Other single-size rows are catalog evidence only.

## Store color mapping

Black→Black; Hot Fudge→Brown; **Volcanic Ash→Grey; Carbon→Navy**; Evening Red→Winered; Grass Grey Green→Army Green. All except the literal Black label are provisional shade aliases. Even Black does not establish model equivalence.

No Wine/Winered/Burgundy single is exposed. Red is separate and must not replace Evening Red silently. No brown two-pack exists in this family.

## Size, length and AutoDS limits

- Two-pack only S–M, L–XL and XXL; no XS/3XL/4XL.
- Single 3XL/4XL only appear for Full Length Black among relevant colors.
- Sources do not expose 7/8. Single Capri is not proven equivalent.
- Combined supplier sizes are not distinct S/M/L/XL garments. Do not install a mapping based on label resemblance.
- Keep one supplier pack per two-garment offer. Mixed-size customization needs a different sourcing route.
- Exact style/shade/fit, customer delivery, quantity semantics and stock for every final child need validation before AutoDS mapping. No mappings were changed.

Primary listings: [two-pack](https://www.amazon.com/dp/B0DQP371HZ?th=1&psc=1), [single fallback](https://www.amazon.com/dp/B0CKZ45MCT?th=1&psc=1). All child links and evidence paths are in `two-and-singles.json`.
