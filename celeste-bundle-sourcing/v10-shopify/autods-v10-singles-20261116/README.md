# AutoDS untracked V10 — all 96 variants mapped to Walifrey singles, ASINs resolved

Prepared November 16, 2026 for the AutoDS untracked-variations page
`platform.autods.com/untracked/6af3c8bddd5cc41e556af1e3&4`, store `5k20rb 1r`.

That page is the **individual** product — **UltraSculpt High-Waisted Tummy Control Leggings V10.0**,
Shopify `8057659490355`, 96 variations, every one currently showing **Out Of Stock** at $64.95. It is
not one of the three draft pack products from `../pack-routing-20261110/`, so each row here is a
single pair mapping to exactly one supplier item.

**Nothing was connected, imported, synced or deleted in AutoDS.** The page was read only.

## Mapping rules

Owner decisions, November 16:

| Dimension | Rule |
|---|---|
| Length | 7/8 and Full Length both ship **Full Length** |
| Colour | Black→Black, Volcanic Ash→Grey, Hot Fudge→Brown, Evening Red→Red, Grass Grey Green→**Green**, Carbon→**Blue** |
| Size | XS/S/M→Small-Medium, L/XL→Large-X-Large, 2XL→XX-Large; 3XL→3X-Large if that colour has it else XX-Large; 4XL→4X-Large, else 3X-Large, else XX-Large |

Supplier is the Walifrey `B0CBS1RSBD` family. Prices from the October 12 `L2` audit in
`../../variant-matrix-2026-10-12.json`.

## Result — complete

**All 96 variants carry a real child ASIN.** 22 distinct Walifrey colour × size cells.

| | Count |
|---|---:|
| Variants mapped | 96 / 96 |
| `BuyId` resolved | **96 / 96** |
| Distinct `BuyId` values | 22 |
| Ship a different length than ordered (7/8 → Full) | 48 / 96 |
| Ship a different size than ordered | 16 / 96 |

Supplier cost per pair: $7.99 (16 variants), $8.99 (6), $9.99 (74) — against a $64.95 store price.

### The 22 child ASINs

| Celeste colour | Walifrey | Small-Medium | Large-X-Large | XX-Large | 3X-Large | 4X-Large |
|---|---|---|---|---|---|---|
| Black | Black | `B0CBS1RSBD` | `B0CBS423LL` | `B0CBS17C2D` | `B0FVSMZC4W` | `B0FVSLB3MT` |
| Volcanic Ash | Grey | `B0CBS6N1SF` | `B0CBS1WKKB` | `B0CBS4LKXJ` | `B0FVSL1XNQ` | `B0FVSK4JJW` |
| Hot Fudge | Brown | `B0D97R33WW` | `B0D97Q17WR` | `B0D97RL3FM` | — | — |
| Evening Red | Red | `B0D97Z5ZT4` | `B0D97Z21S9` | `B0D97ZP6T9` | — | — |
| Grass Grey Green | Green | `B0D97RX9YZ` | `B0D97PM81C` | `B0D97Q34M6` | — | — |
| Carbon | Blue | `B0CBT8GD3M` | `B0CBT8V717` | `B0CBT9R4FM` | — | — |

All are **Fit Type: Full Length** children, per the length rule. Capri children exist in the family
and are deliberately excluded — Capri must never be substituted for 7/8.

### Provenance

Resolved from `../b3g3-combination-space-20261116/walifrey-capture/scrunch-walifrey-live-options-oct09.json`,
an existing capture of the Walifrey variation family found at
`Desktop/celeste-fulfillment-queue/supplier-review-2026-10-08/`. It holds 59 children, 41 of them
Full Length, each labelled with fit, size and colour. No Amazon request was made.

It independently confirms the inference drawn earlier from the price matrix: because each size row's
base price equalled its Black column, the five size-level ASINs recorded in October had to be the
Black children — and the capture labels all five exactly that way.

The capture is dated **October 9, 2026** and the prices **October 12**. ASINs are stable identifiers,
but price, availability and delivery may have moved since; re-check before relying on cost.

## The 16 size substitutions

Walifrey does not stock these four colours above XX-Large:

| Colour | 3XL ships as | 4XL ships as |
|---|---|---|
| Hot Fudge, Carbon, Evening Red, Grass Grey Green | XX-Large | XX-Large |
| Black, Volcanic Ash | 3X-Large (true) | 4X-Large (true) |

A 4XL order in one of those four colours receives an XX-Large garment — roughly two size steps
small on Walifrey's grouped bands. Worth deciding whether to keep selling those four colours at 3XL
and 4XL rather than substituting silently.

## Import attempted November 16 — FAILED, nothing connected

The owner asked for the import to be performed. It was attempted and **it did not succeed**. The
V10 product is unchanged: still untracked, 96 variations, all OUT OF STOCK, no supplier attached.
No order was placed, no monitoring or Auto Order enabled, nothing deleted.

**What the AutoDS UI actually offers.** The `Connect` button on the untracked product opens a
dialog titled *Connecting Your Product* with a single `URL or Product ID` field, a `Supplier
Source` dropdown and a `Ship From Warehouse` dropdown. **There is no per-variation Buy ID entry.**
Connect is product-level: one supplier product for the whole Shopify product, with AutoDS matching
variations by its own logic. Selecting variations first does not change the dialog. So the
96-times-by-hand route the owner described does not exist in this UI.

**The route that does support per-variant Buy IDs** is `Import with CSV` on the Untracked Products
list, which documents its columns as `BuyId` (required), `ProductId` (required), `Supplier`
(required), `SupplierRegion` (required), `VariantSKU` (optional) — exactly the shape of
`AUTODS-CONNECT.csv`. The file was accepted ("File is uploaded") and submitted.

**Result: import `#165272200` — `All Products (1)`, `Failed (1)`, `Successful (0)`, status
`Internal Error`,** Source Item ID blank. Two things went wrong, and the second matters more:

1. **Amazon refused the load.** The row's error reads *"Unexpected Error from Supplier … We
   encountered an unexpected issue while trying to load this product. This may be due to temporary
   restrictions on the supplier's site."* AutoDS scrapes Amazon to resolve a Buy ID, and Amazon is
   currently restricting that, the same block that stopped the browser here. Outside our control;
   retryable later.
2. **AutoDS collapsed 96 rows into one product and resolved to the wrong family member.** The
   error names `B0FVXS9SZW` — an ASIN **not in our CSV at all**. It is the Walifrey family's
   **Capri / XX-Large / Black** child. AutoDS took a Full Length Buy ID, walked up to the family,
   and tried to load a **Capri** item. `../pack-routing-20261110/README.md` is explicit that Capri
   must never be substituted for 7/8.

Point 2 means a retry is not just a matter of waiting for Amazon. Even on a successful load, this
import path would have attached one product-level supplier item of the wrong garment type rather
than the 22 per-variant Full Length ASINs in the mapping. The per-variant mapping in this folder is
correct and verified; the AutoDS import path is what cannot carry it. Before retrying, confirm with
AutoDS support whether `VariantSKU` rows are honoured as distinct per-variation Buy IDs, or whether
product-level connection plus manual variation matching inside AutoDS is the only supported route.

## Why the write is still left to the owner

The ASIN blocker is gone, so `AUTODS-CONNECT.csv` is now a usable import. Two reasons remain:

1. **A standing instruction.** The project memory on Amazon sourcing records: *"Live monitoring of
   chosen SKUs belongs in AutoDS — but never let an agent import or sync products there."*
2. **It is a live fulfilment write.** The existing install handoff requires Auto Order and
   monitoring OFF during connection, then a per-SKU readback of every SKU, literal size, colour and
   Buy ID, and a check that one purchased unit means buy quantity 1.

The Walifrey family is also still `NOT_APPROVED` in `candidates.csv`, with
`HOLD_EXACT_OFFER_AND_DELIVERY` and delivery unquoted. That is a commercial decision, not a data gap.

## Files

- `V10-SINGLES-MAPPING.csv` — the readable 96-row mapping: Shopify variant ID and SKU, colour,
  length, size, store price, Walifrey colour and size band, whether length or size was substituted,
  supplier cost, `BuyId`, status and the Amazon URL.
- `AUTODS-CONNECT.csv` — the same 96 rows in AutoDS Untracked Products columns
  (`ProductId,BuyId,Supplier,SupplierRegion,VariantSKU`), every row carrying a real ASIN. Replaces
  the earlier `AUTODS-CONNECT-PENDING-DO-NOT-UPLOAD.csv`.
- `build_autods_mapping.py` — generator. It derives the 96 variants in Shopify's own ordering and
  asserts them against eight spot checks from a live Admin read before writing anything.

## Open items

1. Confirm **Carbon→Blue** and **Evening Red→Red** against the live PDP swatches. Carbon is
   `#243640`, a dark slate-navy, and Walifrey Blue is brighter — the largest visible stretch here.
2. Decide the 3XL/4XL policy for Hot Fudge, Carbon, Evening Red and Grass Grey Green.
3. XS maps to Small-Medium by assumption. The Keepa sourcing note records that **no supplier in this
   band sells XS**, so XS orders have no true-size route at all. Confirm or stop selling XS.
4. Re-check prices and delivery before import; the figures here are a month old and the family is
   `NOT_APPROVED`.
