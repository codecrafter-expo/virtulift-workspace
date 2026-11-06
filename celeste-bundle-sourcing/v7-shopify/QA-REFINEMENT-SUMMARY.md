# V7 opening and offer QA

Completed 102 passing checks; 0 findings.

Read-only Playwright QA used CelesteQAbot and blocked all cart/checkout writes. No checkout or order was submitted.

Viewports:393×852 mobile,1440×1000 desktop,320×852 edge. V8 received only an isolation/default-off check.

Prices:$64.95 / $114.95 / $159.95.

First-fold sale header bounds:{'top': 754.9375, 'bottom': 848.9375, 'height': 94}.

Verified: original62 desktop portrait references; working main-gallery and individual-pair swatches; shared size selection; draft-only CTA review without cart writes; V8 remains isolated with membership opted out.

Measured393px offer typography: title14px/700, per-pair14px/400, current price16px/700, compare price16px/400. Gift art44px. Mobile header fits fully after scoped spacing fix.

Responsive DOM contains separate desktop/mobile swatch rows; assertions use the six visible swatches. Mobile uses existing mobile image assets, so gallery baseline comparison is performed at the desktop breakpoint.

Screenshots and detailed measurements are in `qa/refinement/`. Reproduce with `python -u celeste-bundle-sourcing/v7-shopify/qa_refinement.py`.

## Findings

None in tested scope.
