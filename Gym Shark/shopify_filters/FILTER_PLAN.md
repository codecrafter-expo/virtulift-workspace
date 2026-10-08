# Celeste L'Amour: Gymshark-Mirror Leggings Filters (Demo)

**Status:** draft. Nothing has been changed on celestelamour.com. Every live step below is yours to approve.
**Mode:** demo. Filters use Gymshark's exact groups, order and value labels on Celeste's own products. Existing listing content (titles, descriptions, testimonials, stats, compare-at prices) is left exactly as it is.

## Goal

The Celeste leggings collection filters just like Gymshark's women's leggings page, with the same groups in the same order and the same option labels.

**Done when:** the Search & Discovery panel shows the groups below in order, each option returns the products listed in `Mirror_Values`, and five test combinations match in real Chrome.

## The mirror panel

| # | Group (Gymshark label) | Options (Gymshark labels) | Celeste source |
|---|---|---|---|
| 1 | Sort By | Price: Low to High · Price: High to Low · Relevancy · Newest · Discount: High to Low | Theme sort. There is no native discount sort; use the `Discount_Sort_Order` sheet as the manual order |
| 2 | Product Type | High-Waisted Leggings · Flare Leggings · Scrunch Butt Leggings · Seamless Leggings · Squat Proof Leggings · Leggings With Pockets · Tall Leggings · Short Leggings | `custom.filter_product_type` (list) |
| 3 | Size | your size values | Variant option **Size** |
| 4 | Features | seamless · sweat wicking · breathable · lightweight · Bum Scrunch · pockets · Reflective Branding · Adjustable Waistbands | `custom.filter_features` (list) |
| 5 | Fit | regular · short · tall | `custom.filter_fit` |
| 6 | Rise | High · Mid · Mid-High | `custom.filter_rise` |
| 7 | Activity | lifting · hybrid · studio · running | `custom.filter_activity` (list) |
| 8 | Collection | Celeste lines in lowercase (ultrasculpt, breeze, motion…) | `custom.filter_collection` |
| 9 | Color | Black · Pink · Blue · Purple · Brown · Grey · Red · Green · Yellow (+ White, Multi, Orange, Cream if used) | `shopify.color-pattern` (swatches), labels match Gymshark ("Grey", not "Gray") |
| 10 | Discount | e.g. 30% · 50%, calculated from each product's compare-at price | `custom.filter_discount` |
| 11 | Price | $10–$20 style buckets, built with Gymshark's own bucket algorithm on Celeste prices | `custom.filter_price` (list) |

Gymshark behaviours worth copying in Search & Discovery:
- Values inside one group are OR'd, and different groups are AND'd. This is the default.
- Size only shows in-stock sizes.
- Gymshark shows at most 16 options per group and orders them by product count.

## Files

| File | Purpose |
|---|---|
| `Celeste_Leggings_Filters_DRAFT.xlsx` | **Review here.** `Gymshark_Mirror_Panel` (exact panel, with Celeste vs Gymshark counts), `Mirror_Values` (per product), `Discount_Sort_Order`, `Products` (**Approve** column, which drives both profiles), `Colour_Families` (Approve), `Cleanup_Before_Filters`, plus optional Shopify-standard sheets |
| `planned_changes_mirror.json` | The demo plan (default for `apply_filters.py`) |
| `planned_changes_standard.json` | Optional: Shopify standard category fields, for after the demo |
| `apply_filters.py` | Dry-run by default |
| `build_filter_drafts.py` → `build_mirror_plan.py` | Rebuild the workbook and plans |

## Rollout

1. **Housekeeping.** This affects how filters display, not your content.
   - Archive duplicate "copy-copy" drafts so they don't double up in the grid.
   - Fix categories (4 set to Jeans, 7 blank), because Color swatches need the leggings category.
2. **Approve:** set Approve = Yes on `Products` and `Colour_Families`.
3. **Dry run:** `python apply_filters.py`, then open `runs/preview_*.json`.
4. **Read-only live check:** `python apply_filters.py --check-live`.
5. **One product:** `python apply_filters.py --apply --confirm celestelamour.com --limit 1`. It backs up first, writes, then reads back. Check that product in the admin.
6. **All approved products:** re-run without `--limit`.
7. **Search & Discovery** (Shopify admin → Apps → Search & Discovery → Filters):
   - Add the groups in the order above, with the labels exactly as written.
   - Size: turn on "hide out-of-stock values".
   - Price: use the Price metafield group (buckets) instead of the slider to match Gymshark.
8. **Sort:** set the leggings collection's sort options in the theme. For "Discount: High to Low", apply the `Discount_Sort_Order` as the manual order (or add a sort app).
9. **Verify in real Chrome** with five combinations, for example:
   - Black + S
   - High-Waisted Leggings + Rise High
   - Scrunch Butt Leggings + lifting
   - Collection ultrasculpt + $30–$50
   - Discount 30%

**Rollback:** `python apply_filters.py --rollback backups/backup_<timestamp>.json --confirm celestelamour.com`.

## Guardrails

- There is no spend, and no theme or publishing change.
- Writes need `--apply`, `--confirm celestelamour.com` and typed `APPLY`. The script checks the store domain first.
- Credentials come from env vars or `halara-pipeline/.env`, and are never printed or saved.
- All GraphQL operations validate against Admin API 2026-07. The apply path has not been run.
