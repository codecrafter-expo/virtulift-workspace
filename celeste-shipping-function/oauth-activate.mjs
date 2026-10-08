#!/usr/bin/env node
/**
 * Creates the delivery + payment customizations as celeste-checkout-functions,
 * using the CLIENT CREDENTIALS grant.
 *
 * Why this works: the app (client_id 6ff6724...) and the store (5k20rb-1r) are both
 * in Shopify organization 190245340. Docs: "The client credentials grant only works
 * when the app and the store belong to the same Shopify organization." They do.
 *
 * Why the CLI could not do it: Shopify CLI 4.7.0 filters org stores by
 * STORE_TYPE EQUALS one of [APP_DEVELOPMENT, DEVELOPMENT, DEVELOPMENT_SUPERSET,
 * PRODUCTION], and `shopify store list` returns this store with no type field at all,
 * so it matches none of them. Nothing to do with permissions.
 *
 * NO redirect URL needed. NO browser. NO new app version.
 *
 * Run:
 *   $env:SHOPIFY_CLIENT_SECRET = (Read-Host "client secret"); node oauth-activate.mjs
 */

const SHOP = "5k20rb-1r.myshopify.com";
const CLIENT_ID = "6ff672402b91d1cfb9bfdb6f16814104";
const CLIENT_SECRET = process.env.SHOPIFY_CLIENT_SECRET;
const API_VERSION = "2026-07";

if (!CLIENT_SECRET) {
  console.error("SHOPIFY_CLIENT_SECRET is not set.");
  console.error('Run:  $env:SHOPIFY_CLIENT_SECRET = (Read-Host "client secret"); node oauth-activate.mjs');
  process.exit(1);
}

console.log("Requesting a token via client credentials...");

const tokenRes = await fetch(`https://${SHOP}/admin/oauth/access_token`, {
  method: "POST",
  headers: { "Content-Type": "application/json" },
  body: JSON.stringify({
    client_id: CLIENT_ID,
    client_secret: CLIENT_SECRET,
    grant_type: "client_credentials",
  }),
});

const tokenJson = await tokenRes.json();

if (!tokenJson.access_token) {
  console.error("\nToken request failed:", JSON.stringify(tokenJson, null, 2));
  if (JSON.stringify(tokenJson).includes("shop_not_permitted")) {
    console.error(
      "\nshop_not_permitted means the app and store are NOT in the same org after all.\n" +
      "In that case the fallback is the authorization code grant, which needs a\n" +
      "redirect URL added to the app and a browser round-trip."
    );
  }
  process.exit(1);
}

const TOKEN = tokenJson.access_token;
console.log(`Token acquired (not printed). Expires in ${tokenJson.expires_in}s.`);

async function gql(query, variables) {
  const res = await fetch(`https://${SHOP}/admin/api/${API_VERSION}/graphql.json`, {
    method: "POST",
    headers: { "Content-Type": "application/json", "X-Shopify-Access-Token": TOKEN },
    body: JSON.stringify({ query, variables }),
  });
  const json = await res.json();
  if (json.errors) throw new Error(JSON.stringify(json.errors, null, 2));
  return json.data;
}

const fns = await gql(`{ shopifyFunctions(first: 25) { nodes { id title apiType } } }`);
console.log("\nFunctions this app can see:");
if (fns.shopifyFunctions.nodes.length === 0) {
  console.error("  (none) - the app version may not be released. Run `npm run deploy`.");
  process.exit(1);
}
for (const f of fns.shopifyFunctions.nodes) console.log(`  ${f.apiType.padEnd(24)} ${f.title}`);

const d = await gql(`
  mutation($input: DeliveryCustomizationInput!) {
    deliveryCustomizationCreate(deliveryCustomization: $input) {
      deliveryCustomization { id title enabled }
      userErrors { field message }
    }
  }`,
  { input: { functionHandle: "delivery-renamer", title: "Hide expensive intl options", enabled: true } }
);
console.log("\ndelivery:", JSON.stringify(d.deliveryCustomizationCreate, null, 2));

const p = await gql(`
  mutation($input: PaymentCustomizationInput!) {
    paymentCustomizationCreate(paymentCustomization: $input) {
      paymentCustomization { id title enabled }
      userErrors { field message }
    }
  }`,
  { input: { functionHandle: "payment-rules", title: "Payment rules", enabled: true } }
);
console.log("payment:", JSON.stringify(p.paymentCustomizationCreate, null, 2));

console.log("\nDone. Check Settings > Shipping and delivery > Delivery customizations.");
