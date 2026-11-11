# V10 preset swatch clarity

Draft-only update on theme `147176914995` (V10 Cart $0.00 Preview - Nov 10).

Preview: https://celestelamour.com/products/ultrasculpt-high-waisted-tummy-control-leggings-v10-0?preview_theme_id=147176914995

The only change is `border:1px solid #0002` to `border:0` on `.clx-v10 .v10-preset-swatches i` in `assets/clx-v10-presets.css`. A 7px dot previously had only about 5px of unobscured fill; removing the rim exposes approximately twice the fill area. The outer dot diameter, spacing, card dimensions, layout and original product color hex values remain unchanged. No brightness filter or artificial color changes.

The visual improvement is intentionally subtle: navy and brown remain dark product colors. Tiny dots cannot communicate every shade reliably; existing accessible bundle descriptions still name their contents.

`before/` is the fresh draft backup; `after/` is the exact installed CSS. `deployment.json` records the verified readback. Preset JS, product template, gallery, cart and fulfillment logic were not changed.

QA: `qa_swatches.py` compares before/after geometry, computed fill colors, font sizes and all four preset interactions for each tier at 393px, 430px and 1440px. `validation.json` records nine passing combinations. `python qa_swatches.py --deployed` verifies the saved theme without injected overrides; screenshots are stored locally under `qa/`. All storefront traffic identifies as CelesteQAbot. No cart or checkout requests are made.

For any later approved live deployment, refresh the current MAIN CSS and take a fresh backup. Apply only this one declaration to the matching preset-dot rule; preserve concurrent edits. Do not publish the draft theme or overwrite the full live theme. Verify dimensions and all tier choices after deployment. This update has not been pushed to the live theme.
