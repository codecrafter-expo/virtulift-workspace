# Celeste checkout functions

Delivery customization Function that renames the raw carrier codes (`usps`,
`dhl_express`) at checkout, and can hide delivery options.

## Status

| | |
|---|---|
| Linked to `celeste-checkout-functions` | yes (`client_id` in shopify.app.toml) |
| Builds | yes - `dist/function.wasm`, 2821 bytes |
| Tests | 6/6 passing |
| **Deployed** | **no** |
| **Activated on the store** | **no** - `shopifyFunctions` returns `[]` |

Not live. Two commands left, both need your browser login.

## Finish it

```
cd "C:\Users\keita\OneDrive\Desktop\celeste-shipping-function"
npm run deploy
```

Then: **Settings -> Shipping and delivery -> Delivery customizations -> Add** ->
pick "delivery-renamer".

That last step is the one people miss. Deploying does NOT switch it on.

Confirm it worked by checking that `shopifyFunctions` returns a node instead of `[]`.

## What it does

| now | after |
|---|---|
| `usps` | USPS International Standard |
| `dhl_express` | DHL Express International Priority |

The carrier name is prepended by Shopify and CANNOT be removed:

> "The carrier name is automatically prepended to the delivery option title at
> checkout ... and can't be altered or omitted through the API."

A bare "International Standard" is not achievable. Titles are written to read
correctly with the prefix in front.

**Verify the match.** I inferred `usps` / `dhl_express` from the delivery profile and
have never seen your real checkout. Rename matches on title substring - if the real
titles differ, the function runs and changes nothing. Run `npm run dev`, start a real
international checkout, check the titles, and edit `RENAME_RULES` in
`extensions/delivery-renamer/src/cart_delivery_options_transform_run.js`.

## Hiding an option

`HIDE_RULES` is empty on purpose. Add a lowercase substring:

```js
const HIDE_RULES = ["economy"];
```

Guard included: if every option in a group would be hidden, none are. Hiding the last
rate blocks checkout.

## Reordering

`deliveryOptionMove` exists but carries a policy rule:

> "The cheapest shipping delivery option must always be the first option selected."

You cannot float a pricier option to the top.

## "Put Shop Pay first" - not possible

Payment Customization API reference, unchanged 2025-04 through unstable:

> "You can remove wallets from the Express or payment method section of checkout,
> but you can't reorder them."

> "In Shop Pay, payment customization functions only apply operations on the native
> gift card field and not on other payment methods."

Shop Pay is a wallet. It cannot be reordered, renamed, or promoted - by this function,
by any App Store app, or by anything else. Same API underneath. The only supported
operation against a wallet is removing it entirely.

Payment customizations CAN, on your non-Plus plan: hide a payment method
conditionally; rename/reorder NON-wallet methods. Note `HideOperation` ignores
`placements` on non-Plus and hides the method from checkout entirely.

## Layout

```
shopify.app.toml                  linked, real client_id
extensions/delivery-renamer/      CLI-generated scaffold
  shopify.extension.toml          target cart.delivery-options.transform.run
  src/
    index.js                      entry point - re-exports the run function
    cart_delivery_options_transform_run.js      the logic - edit rules here
    cart_delivery_options_transform_run.graphql input query
  tests/rename.test.js            5 logic tests
  dist/function.wasm              build output
```

## Scripts

| command | does |
|---|---|
| `npm run deploy` | push a new app version |
| `npm run dev` | live preview against a dev store |

Inside `extensions/delivery-renamer`:

| command | does |
|---|---|
| `npx shopify app function build` | compile to wasm |
| `npx vitest run --testTimeout=120000` | tests (the integration test needs the longer timeout - it takes ~30s to collect) |

## Note on the scaffold

I first hand-wrote an extension because `shopify app init` is interactive and this
session has no stdin. It would not build - a JS function also needs `src/index.js`,
`vite.config.js`, `schema.graphql` and a kebab-case `export` in the TOML, which I
did not know. `shopify app generate extension` accepts `-t/-n/--flavor/--client-id`
and runs fine non-interactively; that produced a correct scaffold and the logic was
ported into it. The hand-written one was deleted.
