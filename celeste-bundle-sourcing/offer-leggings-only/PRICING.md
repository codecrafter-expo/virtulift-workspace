# Leggings-only BOGO preview

Local URL: http://127.0.0.1:8773/
Existing 8770 and 8771 previews remain unchanged. Simulation only; no Shopify integration.

Supplier reference: https://www.amazon.com/dp/B0CKZ4ZWYG
The costs below are the user's assumptions, not a verified current Amazon checkout quote. Supplier sizes/colors/lengths and product features must be reconciled before a live implementation; existing preview imagery and selectors are retained as design references.

Assumptions: $25 per two leggings including fulfillment; $50 CAC/order; estimated payment fee 3% + $0.30; 5% revenue reserve for returns; conservative additional handling allowance $0/$3/$5. No sales tax revenue, overhead or income tax included. Standard delivery modeled; express increment excluded.

| Offer | Pairs | Revenue | COG | CAC | Fee | Returns reserve | Handling | Contribution | Break-even CAC | Break-even ROAS |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Buy 1 Get 1 | 2 | $109.99 | $25 | $50 | $3.60 | $5.50 | $0 | $25.89 | $75.89 | 1.45 |
| Buy 2 Get 2 | 4 | $159 | $50 | $50 | $5.07 | $7.95 | $3 | $42.98 | $92.98 | 1.71 |
| Buy 3 Get 3 | 6 | $189 | $75 | $50 | $5.97 | $9.45 | $5 | $43.58 | $93.58 | 2.02 |

Contribution = revenue * 0.92 - 0.30 - COG - CAC - handling. Break-even CAC = contribution + current CAC. Break-even ROAS = revenue / break-even CAC. Expected contribution is not guaranteed profit per realized order.

Minimum prices for $25/$40/$40 contribution: $109.03/$155.77/$185.11 (rounded up to cents). Recommended prices retain the existing $109.99/$159/$189 ladder. $99 yields only $15.78 contribution under this model.

Run: python -m http.server 8773 --bind 127.0.0.1 --directory celeste-bundle-sourcing/offer-leggings-only
