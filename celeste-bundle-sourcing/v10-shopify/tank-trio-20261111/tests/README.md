# Tank trio frontend behavior checks

Run from this package folder:

```powershell
node .\tests\frontend-behavior.cjs
```

The script reads `after/assets/sb-cart.js`, executes its actual helper and transaction functions in a Node VM, and writes `frontend-behavior-results.json`. The results include the asset SHA-256 so they can be tied to the exact tested file.

DOM elements, cart responses, stock quantities, and transaction failure modes are fixtures. **These checks do not connect to Shopify, activate pricing, publish anything, or prove checkout pricing.** Browser layout QA and actual Shopify pricing verification remain separate.

Covered cases:

- Two-pair repeat-first color rule and first-three colors for four/six pairs.
- Explicit color matching, actual tank labels, available shared sizes, and repeat-color stock limits.
- Draft add guard, atomic three-item add, authoritative paid/free prices, and one bundle compare value.
- Partial/error/unpriced additions are removed as a group, with removal confirmation.
- Failed rollback or uncertain network state blocks checkout until a fresh cart proves recovery.
- Existing groups survive rollback; removing a tank removes all three group members together.
- Disabled trio configuration preserves the original upsell and duplicated total/checkout price presentation.
