# AutoDS V10 — all 96 variants mapped to Walifrey singles and CONNECTED

Shopify product `8057659490355` (UltraSculpt High-Waisted Tummy Control Leggings V10.0), store
`5k20rb 1r`. Connected in AutoDS on **November 17, 2026** by manual per-variant mapping.

## Status: live

| | |
|---|---|
| AutoDS product | `platform.autods.com/products/6af3c8bddd5cc41e556af1e3&2` |
| Destination | Shopify `8057659490355` |
| Supplier | Amazon US, Walifrey `B0CBS1RSBD` family |
| Variants connected | **96 / 96** |
| In stock | 90 |
| On hold | 6 |
| Out of stock | 0 |
| Buy price | $7.99 – $9.99 |
| Sell price | $64.95 |
| Profit | $53.01 – $55.01 |

Auto Order, Stock Monitoring and Price Monitoring were **not** enabled. No order was placed and no
variation was deleted.

## How it was done

The CSV import route failed on November 16 (`#165272200`, `Internal Error`) because AutoDS
collapsed all 96 rows into one product and resolved to a Capri sibling. The working route is the
**Connect screen's per-variant mapping**, at `/untracked/<id>/connect`: a two-column view pairing
each Shopify variant with an Amazon variant dropdown. Each of the 96 was set individually, then the
page's own `Connect` button saved them.

Every selection was verified against the plan before saving — **96/96 matched, 0 mismatches** — and
read back afterwards from the live product's Variants tab.

## Rules applied

| Dimension | Rule |
|---|---|
| Length | 7/8 and Full Length both ship **Full Length**. No Capri anywhere. |
| Colour | Black→Black, Volcanic Ash→Grey, Hot Fudge→Brown, Evening Red→Red, Grass Grey Green→Green, Carbon→Blue |
| Size | XS/S/M→Small-Medium, L/XL→Large-X-Large, 2XL→XX-Large; 3XL→3X-Large if that colour has it else XX-Large; 4XL→4X-Large, else 3X-Large, else XX-Large |

## The live catalogue differs from the October audit

Reading AutoDS's own variant list (61 options) showed the Walifrey catalogue has moved since the
October 12 `L2` audit:

- **Brown now has 3X-Large and 4X-Large** (`B0FVSL6RXW`, `B0FVSNPY34`) — October said neither existed.
- **Blue now has 4X-Large** (`B0FVSL7S5H`) — October said it did not.
- **Grey has lost 3X-Large.** `B0FVSL1XNQ`, in the October capture, is no longer offered.

That cut the size substitutions from 16 down to **6**. Hot Fudge and Carbon now ship true size at
the top of the range where they previously fell back to XX-Large.

Remaining substitutions, all 3XL falling back to XX-Large: Volcanic Ash, Carbon, Evening Red (3XL
and 4XL) and Grass Grey Green (3XL and 4XL).

## The 6 on hold

AutoDS placed exactly the three newest ASINs on hold — the same ones absent from the October audit:

| Row | Celeste variant | Buy ID | Walifrey |
|---:|---|---|---|
| 77, 79 | Hot Fudge 3XL (both lengths) | `B0FVSL6RXW` | Brown 3X-Large |
| 78, 80 | Hot Fudge 4XL (both lengths) | `B0FVSNPY34` | Brown 4X-Large |
| 86, 88 | Carbon 4XL (both lengths) | `B0FVSL7S5H` | Blue 4X-Large |

They are connected but will not fulfil until AutoDS clears them. If they stay on hold, the fallback
is XX-Large for those six, matching the earlier October-based plan.

## The 22 Buy IDs in use

| Celeste | Walifrey | Small-Medium | Large-X-Large | XX-Large | 3X-Large | 4X-Large |
|---|---|---|---|---|---|---|
| Black | Black | `B0CBS1RSBD` | `B0CBS423LL` | `B0CBS17C2D` | `B0FVSMZC4W` | `B0FVSLB3MT` |
| Volcanic Ash | Grey | `B0CBS6N1SF` | `B0CBS1WKKB` | `B0CBS4LKXJ` | — | `B0FVSK4JJW` |
| Hot Fudge | Brown | `B0D97R33WW` | `B0D97Q17WR` | `B0D97RL3FM` | `B0FVSL6RXW` | `B0FVSNPY34` |
| Evening Red | Red | `B0D97Z5ZT4` | `B0D97Z21S9` | `B0D97ZP6T9` | — | — |
| Grass Grey Green | Green | `B0D97RX9YZ` | `B0D97PM81C` | `B0D97Q34M6` | — | — |
| Carbon | Blue | `B0CBT8GD3M` | `B0CBT8V717` | `B0CBT9R4FM` | — | `B0FVSL7S5H` |

## Files

- `AUTODS-READBACK-20261117.csv` — **the record of what is live**: all 96 rows with Buy ID, size
  band, substitution flag and AutoDS status.
- `AUTODS-MANUAL-MAPPING-PLAN.csv` — the plan that was executed, with the dropdown option index
  used for each row.
- `V10-SINGLES-MAPPING.csv` — the fuller mapping with store prices and supplier costs.
- `AUTODS-CONNECT.csv` — the CSV-import file. Superseded; that route does not honour per-variant
  Buy IDs. Kept as the record of why.
- `build_autods_mapping.py` — generator for the mapping.

## Still open

1. **Carbon→Blue and Evening Red→Red are approximations.** Carbon is `#243640`, a dark slate-navy;
   Walifrey Blue is brighter. Worth a visual check against the live PDP swatches now that real
   orders can route.
2. **XS has no true-size route.** It maps to Small-Medium by assumption; the Keepa sourcing note
   records that no supplier in this band sells XS.
3. **Monitoring and Auto Order are off.** Enable only after verifying one purchased unit means buy
   quantity 1.
4. **Prices are AutoDS's live read** ($7.99–$9.99). The family was `NOT_APPROVED` in
   `candidates.csv` on commercial grounds; that decision was not revisited here.
