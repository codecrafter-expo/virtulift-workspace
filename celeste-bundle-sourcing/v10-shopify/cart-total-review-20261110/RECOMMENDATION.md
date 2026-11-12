# Cart total presentation review — November 10, 2026

> CANCELLED — November 11, 2026: The user rejected this checkout-footer change. Keep the existing Total row, repeated checkout-button amount, savings row, and footer styling. This folder is historical research only; do not deploy its preview CSS or text changes. The concept was browser-only and never uploaded to a theme.

## Verified live observations

Inspected the current main theme (146022301747) and V10 four-pair offer in an isolated CelesteQAbot browser context. Add to cart returned HTTP 200. No checkout or order was submitted. The isolated QA cart was cleared successfully. No theme or product changes were made.

At both 393 × 852 and 430 × 932 CSS-pixel viewports:

- The summary displays **$114.95** at 26px, font-weight 800.
- The button repeats **CHECKOUT · $114.95** at 15px.
- Savings appear in both the top banner and the footer.
- Shipping is explicitly shown as FREE.
- The amount is the largest number in the cart; it has stronger typographic emphasis than the 20px cart heading.

See `live-inspection.json`, `live-cart-393.png`, and `live-cart-430.png` for evidence. Viewport checks are responsive browser emulations, not physical-device tests.

## Recommendation

Show the order amount once, immediately above the checkout button. Keep the amount readable and prominent enough to find; remove its duplication from the button.

| Element | Proposed treatment |
| --- | --- |
| Summary label and amount | 18–20px, weight 600–700, dark high-contrast text; label left and amount right |
| Checkout button | Full-width brand green, 48–52px minimum height; 16px semibold “Continue to checkout →” |
| Shipping | Keep “Shipping — FREE” clearly visible |
| Savings | Retain one savings message rather than both banner and footer repetition; use only substantiated comparisons |
| Taxes | If not included until checkout, use “Subtotal” or “Estimated total” and a concise tax note |
| Returns | Preserve the existing short reassurance only while it accurately reflects the applicable policy |

Suggested footer (use the subtotal wording if taxes are added later):

```text
Shipping                           FREE
Subtotal                        $114.95
Taxes calculated at checkout

[       Continue to checkout →       ]
```

Apply the same hierarchy to all three offers: $64.95, $114.95, and $159.95. Preserve actual prices, discounts, cart behavior, and fulfillment mapping.

## Evidence and limits

1. [Nielsen Norman Group: Visual Hierarchy in UX](https://www.nngroup.com/articles/visual-hierarchy-ux-definition/) explains that size and visual weight direct attention and signal importance. This supports reducing the oversized price emphasis while preserving visibility.
2. [Baymard: Audit Your Checkout Flow for Hidden Friction](https://baymard.com/blog/audit-checkout-flow-hidden-friction) supports presenting full costs or a clear estimate and shipping information in the cart. It does not support hiding the total.
3. [Nielsen Norman Group: Button States](https://www.nngroup.com/articles/button-states-communicate-interaction/) supports a prominent primary action with a concise label that describes the next action.

These sources do not establish that a repeated cart total causes abandonment. This recommendation is a design inference, not a measured conversion result for Celeste. A controlled test should compare completed purchase rate among cart visitors, with checkout starts and revenue per cart visitor as secondary metrics. Keep prices, promotions, and other cart elements fixed during that test.

## Scope

Research and recommendation only. Nothing has been deployed to the store.

## Requested visual preview

`render_preview.py` applies `preview.css` and temporary text replacements inside an isolated browser only. It does not upload theme files. The requested four-pair preview was captured at 393 × 852 and 430 × 932; the amount appears once in the footer at 20px/600, and the CTA says “Continue to checkout →”. Both captures passed visibility and horizontal-overflow checks. See `preview-validation.json`.

Local visual outputs: `proposed-cart-393.png` and `proposed-cart-430.png`. Generated screenshots are excluded from Git by the repository's existing image policy. This preview uses “Subtotal” and “Taxes calculated at checkout”; confirm the tax-inclusive/exclusive configuration before applying that wording live.
