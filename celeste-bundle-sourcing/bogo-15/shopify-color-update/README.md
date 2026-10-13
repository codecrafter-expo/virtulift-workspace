# Shopify BOGO palette update — October 13, 2026

Applied in Shopify to the supplied BOGO preview for product `7990595289139`, theme `146337497139` (UNPUBLISHED).

- Aura Orange replaced by existing Evening Red. User explicitly selected the existing burgundy shade after reviewing its photo.
- Mood Indigo replaced by existing Grass Grey Green, the olive-toned catalog variant.
- Black, Carbon, Hot Fudge, and Volcanic Ash retained.

Changed only `sections.sb_main.settings.colours_allowed` in `templates/product.simple-bogo.json`. Existing variant IDs, names, photos, prices, inventory, reviews, and fulfillment mappings were preserved. The theme was not published. This latest direction supersedes the earlier research plan to replace Carbon; Carbon stays on the page.

Shopify returned no mutation errors, and a fresh Admin read matched the saved file exactly. Bot-tagged storefront verification confirmed both color selectors, 60 allowed variants, all 20 replacement size/length combinations, and four gallery images per replacement color. Both lengths and XS/S/M/L/XL are available in Shopify at the existing $49.95 variant price. No checkout or order was submitted.

These are existing Shopify catalog shades. They are not an approved exact match to the previously researched Amazon reds or greens, and this edit does not establish a supplier-cost ceiling.

## Files

- `product.simple-bogo.before.json`: exact theme template backup for rollback.
- `product.simple-bogo.after.json`: saved template.
- `variant-evidence.json`: pre-edit variant evidence and palette scope.
- `verification.json`: rendered preview verification, bot identification, relevant images and variants.

Preview: https://celestelamour.com/products/ultrasculpt-everyday-legging-b2g1f-49-95?preview_theme_id=146337497139&view=simple-bogo

To roll back only this change, restore the previous `colours_allowed` value shown in the before file after reading the current template to preserve concurrent edits.
