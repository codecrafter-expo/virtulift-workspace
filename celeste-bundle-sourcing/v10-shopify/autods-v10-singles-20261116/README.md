# AutoDS untracked V10 — all 96 variants mapped to Walifrey singles

Prepared November 16, 2026 for the AutoDS untracked-variations page
`platform.autods.com/untracked/6af3c8bddd5cc41e556af1e3&4`, store `5k20rb 1r`.

That page is the **individual** product — **UltraSculpt High-Waisted Tummy Control Leggings V10.0**,
Shopify `8057659490355`, 96 variations, every one currently showing **Out Of Stock** at $64.95. It is
not one of the three draft pack products from `../pack-routing-20261110/`, so each row here is a
single pair and maps to exactly one supplier item. That makes this a far simpler problem than the
462-colour-set bundle question in `../b3g3-combination-space-20261116/`.

**Nothing was connected, imported, synced or deleted in AutoDS.** The page was read only. See
*Why the write is not done here* below.

## Mapping rules

Owner decisions, November 16:

| Dimension | Rule |
|---|---|
| Length | 7/8 and Full Length both ship **Full Length** |
| Colour | Black→Black, Volcanic Ash→Grey, Hot Fudge→Brown, Evening Red→Red, Grass Grey Green→**Green**, Carbon→**Blue** |
| Size | XS/S/M→Small-Medium, L/XL→Large-X-Large, 2XL→XX-Large; 3XL→3X-Large if that colour has it else XX-Large; 4XL→4X-Large, else 3X-Large, else XX-Large |

Supplier is the Walifrey `B0CBS1RSBD` family, priced from the October 12 `L2` audit in
`../../variant-matrix-2026-10-12.json`.

## Result

**All 96 variants have a supplier target.** 22 distinct Walifrey colour × size cells are needed.

| | Count |
|---|---:|
| Variants mapped | 96 / 96 |
| `BuyId` confirmed | **6** |
| `BuyId` pending a child ASIN | **90** |
| Ship a different length than ordered (7/8 → Full) | 48 / 96 |
| Ship a different size than ordered | 16 / 96 |

Supplier cost per pair: $7.99 (16 variants), $8.99 (6), $9.99 (74) — against a $64.95 store price.

The 16 size substitutions are the four colours Walifrey does not stock above XX-Large:

| Colour | 3XL ships as | 4XL ships as |
|---|---|---|
| Hot Fudge, Carbon, Evening Red, Grass Grey Green | XX-Large | XX-Large |
| Black, Volcanic Ash | 3X-Large (true) | 4X-Large (true) |

A 4XL order in one of those four colours receives an XX-Large garment — roughly two size steps
small on Walifrey's grouped bands. Worth deciding whether to keep selling those four colours at 3XL
and 4XL at all, rather than substituting silently.

## Why the write is not done here

Three independent reasons, each sufficient on its own:

1. **A standing instruction says not to.** The project memory on Amazon sourcing records: *"Live
   monitoring of chosen SKUs belongs in AutoDS — but never let an agent import or sync products
   there."*
2. **90 of 96 `BuyId` values are unknown.** The October audit captured one ASIN per *size band*, not
   per colour, so only Black at Small-Medium is documented (`B0CBS1RSBD`, from `candidates.csv`).
   Connecting now would wire placeholders or a representative parent into live fulfilment, which
   `../pack-routing-20261110/README.md` forbids outright: never use a representative parent as the
   Buy ID. Resolve them first with
   `../b3g3-combination-space-20261116/extract_amazon_children.py`.
3. **It is a live fulfilment write.** The existing install handoff requires Auto Order and
   monitoring OFF during connection, then a per-SKU readback of every SKU, literal size, colour and
   Buy ID, and a check that one purchased unit means buy quantity 1.

The Walifrey family is also still `NOT_APPROVED` in `candidates.csv`, with
`HOLD_EXACT_OFFER_AND_DELIVERY` and delivery unquoted.

## Files

- `V10-SINGLES-MAPPING.csv` — the readable 96-row mapping: Shopify variant ID and SKU, colour,
  length, size, store price, Walifrey colour and size band, whether length or size was substituted,
  supplier cost, `BuyId` and its status.
- `AUTODS-CONNECT-PENDING-DO-NOT-UPLOAD.csv` — the same 96 rows in AutoDS Untracked Products
  columns (`ProductId,BuyId,Supplier,SupplierRegion,VariantSKU`). **Prepared, not imported.** The 90
  `NEEDS_CHILD_ASIN` rows must be filled before this file is usable.
- `build_autods_mapping.py` — generator. It derives the 96 variants in Shopify's own ordering and
  asserts them against eight spot checks taken from a live Admin read before writing anything.

## Open items

1. Resolve the 21 remaining Walifrey colour × size child ASINs (22 cells, 1 documented).
2. Confirm Carbon→Blue and Evening Red→Red against the live PDP swatches; both are approximations.
3. Decide the 3XL/4XL policy for Hot Fudge, Carbon, Evening Red and Grass Grey Green.
4. XS maps to Small-Medium by assumption — the Keepa sourcing note records that **no supplier in
   this band sells XS**, so XS orders have no true-size route at all. Confirm the substitution or
   stop selling XS.
