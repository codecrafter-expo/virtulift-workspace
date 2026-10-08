# Activating the customizations

The blank "Find this app in the pages where you work" page appears because Shopify
sends you to the owning app's UI to create a customization, and this app has no UI
(App URL is https://example.com). Removing `[extensions.ui.paths]` did not stop it.

You cannot work around it with another app's API token either. The schema is explicit:

    DeliveryCustomizationInput.functionHandle
    "Function handle scoped to your current app ID. Only finds functions within your app."

There is no `functionId` field. Only celeste-checkout-functions can create a
customization for its own functions. So we make celeste-checkout-functions do it,
using the app-scoped GraphiQL that Shopify CLI serves while `dev` is running.

---

## Steps

### 1. Start dev

    cd "C:\Users\keita\OneDrive\Desktop\celeste-shipping-function"
    npm run dev

Pick your store when prompted. Leave this running - the GraphiQL endpoint only
exists while it is up.

The output includes a line like:

    GraphiQL: http://localhost:3457/graphiql

Open that URL in your browser. It is authenticated AS your app, which is the whole
point - queries there can see and use your app's functions.

### 2. Confirm the functions are visible

Paste into GraphiQL and run:

    {
      shopifyFunctions(first: 10) {
        nodes { id title apiType }
      }
    }

You should see two entries: delivery_customization and payment_customization.
If this returns an empty list, the release did not take - re-run `npm run deploy`
and choose "Yes, release this new version".

### 3. Create the delivery customization

    mutation {
      deliveryCustomizationCreate(deliveryCustomization: {
        functionHandle: "delivery-renamer"
        title: "Rename carrier codes"
        enabled: true
      }) {
        deliveryCustomization { id title enabled }
        userErrors { field message }
      }
    }

Expect an id back and `userErrors: []`.

### 4. Create the payment customization

    mutation {
      paymentCustomizationCreate(paymentCustomization: {
        functionHandle: "payment-rules"
        title: "Payment rules"
        enabled: true
      }) {
        paymentCustomization { id title enabled }
        userErrors { field message }
      }
    }

### 5. Verify in admin

Settings -> Shipping and delivery -> Delivery customizations
Settings -> Payments -> Payment customizations

Both should now be listed and enabled. You never open the app itself.

### 6. Test at a real checkout

The delivery function only touches International options. A US checkout will show
NO change - that is by design and there is a test asserting it.

Use a cart shipping to the UK, Canada, Japan, or any of your 27 international
countries:

    usps         ->  USPS International Standard
    dhl_express  ->  DHL Express International Priority

The carrier prefix stays. Shopify prepends it and will not let it be removed.

The payment function will do nothing anywhere until you add a rule to HIDE_RULES
or RENAME_RULES in
extensions/payment-rules/src/cart_payment_methods_transform_run.js
That is deliberate - it ships as a verified no-op.

---

## If step 3 errors with "Could not find Function"

Per Shopify's docs, confirm:
  - `npm run dev` is still running
  - the function handle is exactly `delivery-renamer` / `payment-rules`
    (these are the `handle` values in each extensions/*/shopify.extension.toml)
