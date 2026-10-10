# UltraSculpt mix-and-match review build

Review theme: **146288148531**, “UltraSculpt Mix and Match - Review Oct 10”, UNPUBLISHED.

[Open preview](https://celestelamour.com/products/ultrasculpt%E2%84%A2-high-rise-pocket-legging-packs-working-copy?preview_theme_id=146288148531&view=tc-pack-mixmatch)

## Scope

Cloned the current published theme 146022301747 and used its exact working-copy template as the baseline. New template `tc-pack-mixmatch`, widget, gallery, option styling, and scripts are isolated in the clone. The working-copy template has an alias in this clone only; no product template assignment changed. The original product, published files, review counts, and section order are unchanged.

Curated products: working-copy UltraSculpt leggings, Ruched Cool-Touch Tank, and Cool Touch Tall Short 5-inch. All 569 variants are covered, including the final 20 leggings omitted by Shopify's Ajax product endpoint. Those options come from the verified variant matrix and are checked against Shopify before selection; every item is freshly checked again before adding. Each slot has independent options. Main size changes update only untouched legging slots. Closing an edit discards it; Back retains its draft. The mobile dialog supports Escape and keyboard focus containment.

Three-item bundle: lowest-priced item free. Five-item bundle: two lowest-priced items free. Prices use actual variant prices, with an average per item for mixed bundles. Five leggings total $149.85; the leggings/tank/shorts three-item outfit totals $79.90 at the checked prices. No six-pack total or unverified FALLSALE price is reused.

The existing page geometry, typography, gallery container, main selectors, and lower sections are retained. Preset tiles use the actual products. Gallery images follow the selected items. Product selection stays on this page. Cart completion returns to the same picker and only adds missing items.

## Activation boundary

**The scoped checkout offer is active with the user's explicit approval.** App version `mixmatch-review-20261010` was released and the unpublished preview now uses real Add To Cart (`enabled: true`). The theme is still unpublished. No order was placed during QA.

The successor to the per-product B2G1 Shopify Function applies the new rule only to lines carrying `_clx_mixmatch` and belonging to the three explicit product IDs. Unmarked and unrelated lines go through the original function unchanged. Bundle groups cannot borrow items from each other. For edited quantities, complete five-item offers apply first, then complete three-item offers from the remainder. Two items earn nothing; four earn one free; eight earn three; ten earn four. Singles remain unmarked.

The release comparison confirmed the approved discount Function was the only changed module: all 11 UI extensions, payment and delivery Functions, and app settings matched the active version. No modules were removed. Prior version `celeste-checkout-functions-40` is the rollback version. Existing discount combination settings, inventory policies and the published theme are unchanged. FALLSALE remains compatible; the new UI does not advertise its extra reduction.

The copied cart fetch observer respects the bundle controller's navigation ownership, preventing two simultaneous cart redirects. The cart retains its existing design and optional package protection. In preview only, the mobile checkout footer clears Shopify's preview toolbar. Publishing the theme remains a separate decision.

## Validation

- Twelve discount unit/integration tests pass, including preservation of unmarked carts and prevention of old/new discount stacking on the same bundle lines.
- Shopify CLI compiled the staged Function to WebAssembly. Shopify's function runner accepted its query/input/output and freed exactly two $29.95 tops in a five-item fixture (`qa/function-run.json`).
- Browser checks cover main-size defaults, independent top/short sizes, Back, cancellation, Escape, mixed pricing, tier changes, preview review, and no horizontal overflow at 375/390/430/1440px (`qa/initial.json`).
- Cart transport tests intercept all cart endpoints; they exercise batch submission, failure recovery, and completion without live cart writes (`qa/cart-transport.json`). These are not a substitute for live discount/checkout verification.
- Existing `tools/price_guard.py --quick`: all nine original pricing cases passed, including original six-pack $159.95 and $127.96 with FALLSALE.
- Those nine original pricing checks also passed again after discount activation (`qa/original-pricing-after.json`).
- Real checkout loaded with mixed leggings/tank/shorts at $79.90 and five leggings at $149.85 using the existing checkout-without-protection option. Totals are before any address-dependent shipping/tax; payment was not submitted (`qa/live-checkout.json`).
- Seven live cart rule cases passed: mixed five, two below threshold, four with one free, two independent bundles, prevention of pooling separate groups, unrelated original-product offers, and FALLSALE. Removing three leggings from a five-item cart left two tops at the undiscounted $59.90 (`qa/live-rules.json`).
- The real cart-completion journey preserved two existing items, added only one item to the same group, and restored the $79.90 mixed offer (`qa/live-completion.json`).
- Upload reads back every staged file and checks published files remain unchanged (`deploy-report.json`).
- Automated storefront traffic is labelled CelesteQAbot.

The browser reported an analytics-consent script error (`analyticsProcessingAllowed`) from the inherited analytics integration. The same error was reproduced on the unchanged original product in this preview theme (`qa/consent-diagnostic.json`). It did not prevent the tested builder/cart/checkout interactions and is not claimed fixed by this build.

## Reproduce

From the Desktop workspace:

```powershell
python celeste-qty-break/mixmatch/build.py
node --test celeste-qty-break/mixmatch/checkout/mixmatch.test.mjs
python celeste-qty-break/mixmatch/deploy.py
python celeste-qty-break/mixmatch/qa.py
python celeste-qty-break/mixmatch/qa_cart.py
python celeste-qty-break/mixmatch/qa_checkout.py
python celeste-qty-break/mixmatch/qa_live_rules.py
python celeste-qty-break/mixmatch/qa_completion.py
```

`deploy.py` refuses a published target. The local `.build` compilation workspace and raw catalog/discount audits are ignored. `baseline/` contains the source snapshots used for this isolated build. No paid assets were generated.
