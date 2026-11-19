# Deploying the Cart Transform probe: what it touches, and what it cannot

The probe is built, locally verified and committed (`5bc8ee5f`). It is **not deployed**.

Deploying it is gated, because `shopify app deploy` does not ship one extension — it cuts a new
version of the **whole app** and releases it, and this app holds the live B2G1F discount function
and ten live checkout UI extensions. That is a publish to a live surface, so it waits for the
owner's say-so.

This document is the honest blast-radius analysis, so the decision is informed rather than
hopeful.

## What a deploy re-releases

All 15 extensions in `celeste-checkout-functions`:

| extension | live? | what it does |
|---|---|---|
| `celeste-b2g1f-per-product` | **LIVE** | the per-product B2G1F discount Function |
| `celeste-delivery-customization` | live | renames / reorders US shipping rates |
| `celeste-payment-customization` | live | reorders / hides payment methods |
| `celeste-checkout-banner` … `-usp` (8) | live | checkout UI extensions |
| `celeste-thankyou-delivery`, `-upsell` | live | thank-you page extensions |
| `celeste-cart-transform-probe` | new | the probe |

## Four things that bound the risk

**1. Scopes do not change, so there is no merchant re-grant.**
`write_cart_transforms` is *already* in the live config's scope string — it has been there since
before the B2G1F work added `write_discounts` alongside it:

```
scopes = "write_cart_transforms,write_delivery_customizations,write_payment_customizations,write_discounts"
```

A deploy that changes scopes forces a reinstall prompt. This one does not change them.

**2. Nothing has drifted, so the 14 existing extensions rebuild to what is already live.**
- Active version is `v10-cart-20261110` (2026-11-10), and it is also the **newest** of the 20
  versions — nothing has been released since.
- The last commit touching this app matches that release; the only uncommitted things are the new
  probe folder and `package-lock.json`.
- The lockfile diff is **117 insertions, 0 deletions** — purely workspace entries that were never
  recorded. **No resolved dependency version changed**, so a rebuild resolves the same packages.
  (This was the one that mattered: `preact: ^10.10.x` is a caret range and could have floated.
  It did not.)

**3. Deploying is not activating. There are two further gates after it.**
A Cart Transform does nothing until it is registered against the shop:

```graphql
mutation {
  cartTransformCreate(functionHandle: "celeste-cart-transform-probe", blockOnFailure: false) {
    cartTransform { id functionId }
    userErrors { field message }
  }
}
```

and even once registered the function returns `{operations: []}` for every cart that does not
carry `_clx_ct_probe=1`, which only `qa_probe.py` sets. So a shopper's cart cannot be merged by
it — including a shopper who genuinely buys two Carbon 3XL. `blockOnFailure: false` is
deliberate: a run failure must degrade gracefully, never block checkout.

**4. Rollback is one command and restores the exact live version.**

```
npx shopify app release --version v10-cart-20261110 -c celeste-checkout-functions
```

## The trap in the deploy command

The CLI defaults to `shopify.app.toml`, which in this repo is the **unlinked template**:
`client_id = "REPLACE_WITH_CLIENT_ID"` and a scope string missing `write_discounts`. The config
to use is named explicitly:

```
npx shopify app deploy -c celeste-checkout-functions
```

(`.shopify/project.json` also records `dev_store_url = virtucommerce.myshopify.com`, which is not
the Celeste store. That only affects `shopify app dev`, not a release.)

## Residual risk, stated plainly

Low but not nil. The 14 existing extensions are rebuilt from byte-identical source with
identical dependencies, so they should be functionally identical — but "should be" is not
"verified", because the only way to verify a wasm rebuild is to ship it. If anything looks wrong
on checkout afterwards, the rollback above returns the store to `v10-cart-20261110` in one step.

## What the probe then answers

Run `python qa_probe.py` (phase 1, orders nothing). It configures
**B2G2F / 3XL / 1x Black + 1x Volcanic Ash + 2x Carbon**, arms the gate, and reads `/cart.js`:

- 3 top-level lines with `CLX-V10-P2-TWO7-2XL` → the merge fired
- still 4 lines → it did not, and the order is not worth placing

Then `python qa_probe.py --order` places it, and AutoDS gives the verdict:

- **`B0GYX635G9`** on one line → AutoDS read the **parent**. The Cart Transform design works, and
  the singles mirror and the unmapping of `8057659490355` are both unnecessary.
- **two `B0CBT9R4FM`** singles → AutoDS read the **components**. The merge achieves nothing, and
  the internal order is the only remaining route with no known blocker.

Either answer closes the question that killed the in-place rewrite. The probe gets deleted after.
