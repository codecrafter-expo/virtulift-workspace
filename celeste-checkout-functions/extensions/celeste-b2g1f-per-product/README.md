# Buy 2, Get 1 Free — per product

Replaces the native collection-wide Buy X Get Y so the offer **cannot be mixed and matched
between different products**.

## Why

Shopify's native Buy X Get Y is scoped to a collection and **pools every eligible unit**.
Measured on the live store with 3 leggings + 3 jeans:

| Line | Qty | Paid | Shopify's allocation |
|---|---|---|---|
| Washed Wide-Leg Jean | 3 | $179.85 | Buy 2, Get 1 Free −$0.00 |
| Sculpt Scrunch Legging | 1 | $39.95 | Buy 2, Get 1 Free −$0.00 |
| Sculpt Scrunch Legging | 2 | **$0.00** | Buy 2, Get 1 Free **−$79.90** |

Six units earned two free ones and both went to the cheapest product — so a shopper could earn
a free legging by buying jeans.

Native discounts cannot express "per product": it needs one Buy X Get Y per product, **102 of
them**, against a cap of **25** active automatic discounts (12 already in use). Hence a Function.

## The rule

For each **product** in the cart that is in collection `300378325043` ("Buy 2, Get 1 FREE"):

```
free units = floor(total quantity of that product / 3)
```

Each free unit is discounted by its own full price. Nothing is pooled across products.

| Cart | Native (before) | This function |
|---|---|---|
| 3 leggings + 3 jeans | 2 free leggings | **1 free legging + 1 free jean** |
| 2 leggings + 1 jean | 1 free legging | **nothing free** |
| 7 leggings | 2 free | 2 free |

Within one product the **cheapest** units are the free ones, as Shopify's own Buy X Get Y does.

## State

- Input query **validated against the real 2026-10 Discount schema**.
- **12 unit tests pass** (`npx vitest run`), including the exact cart above.
- **Not deployed.** Deploy needs an interactive Shopify login, which is yours to run.

## Deploy sequence

Run from the app root (`celeste-checkout-functions/`). Steps 1–2 need your login.

```bash
npm exec -- shopify app function schema --path extensions/celeste-b2g1f-per-product
```

That writes `schema.graphql` into the extension (the other extensions each have one; it is
per-API and cannot be fetched without auth). Then:

```bash
npm run deploy
```

**Do not stop there — the function does nothing until a discount points at it.**

3. In Admin → Discounts → Create → *Celeste Buy 2 Get 1 Free (per product)*. Set it to combine
   with the discounts you want (today the volume ladders and FALLSALE allow product discounts).
4. **Deactivate the native "Buy 2, Get 1 Free" BXGY in the same sitting.** Leaving both active
   means both fire. There is no safe window with the two overlapping.

I can do 3 and 4 over the Admin API once the function is deployed and has a `functionId` —
say the word and I will, rather than you clicking through it.

## Interacts with: the UltraSculpt "6-Pack Bundle" (read before changing combinesWith)

Live since 2026-10-06 08:42Z this function's discount **combines with product discounts**, and the
UltraSculpt 6-Pack price depends on that. The `6-Pack Bundle` automatic discount
(`DiscountAutomaticNode/1468772778035`, -$39.61 once per order, min 6 UltraSculpt) is a *top-up* that
STACKS with this function: $299.40 - $99.80 (2 free) - $39.61 = **$159.99**, the price the PDP pack
widget advertises (`custom.pack_six_price`).

- Before the resize it was -$139.41 (sized to outbid the old non-combining BXGY) and stacked to **$60.19**
  for ~4 hours (0 orders). See `Desktop/celeste-qty-break/PACK-README.md` section 2c.
- If you set this discount to NOT combine with product discounts, Shopify keeps the larger of the two and
  the 6-Pack becomes $199.60 (overcharge vs the PDP). If you deactivate it, the 3-Pack and 6-Pack both
  stop matching the PDP. Either way, re-size with `Desktop/celeste-qty-break/tools/set_pack_price.py`.
- After ANY change to this function or its discount, run the real-cart check:
  `python Desktop/celeste-qty-break/tools/price_guard.py` (12 cases; exit 1 on any mismatch).

## Verifying it worked

Build the 3 leggings + 3 jeans cart again and check the allocations:

```bash
curl -s 'https://celestelamour.com/cart.js' | python -m json.tool
```

Expect **one** free legging unit and **one** free jean unit, instead of two free leggings.

## Changing the offer

- Group size lives in `GROUP_SIZE` in `src/cart_lines_discounts_generate_run.js`. It must stay
  in step with the cart and PDP copy ("Buy 2, Get 1 Free") — see the theme's
  `offer_available_map` setting.
- The collection id is an **inline literal** in `src/cart_lines_discounts_generate_run.graphql`.
  Changing the collection means editing that file and redeploying.

  It is deliberately not a GraphQL variable. The first version declared
  `$offerCollectionIds` with a default; it built fine and the version was then **rejected**:

  ```
  input.variables: Variable definitions are missing. Ensure you have defined them
  in your extension configuration.
  ```

  A Function input query has no runtime variables of its own — every variable must be declared
  in `shopify.extension.toml` and fed from a single JSON metafield on the discount
  ([docs](https://shopify.dev/api/functions/input-query-variables)). A GraphQL default is not
  enough. For one fixed collection a literal is simpler than carrying a metafield; if the
  collection ever needs to be merchant-editable, that metafield wiring is the way to do it.

## Scope

This touches nothing else. The volume ladders, the 2-for-$59/$69 offers and FALLSALE are
separate discounts; whether they stack is governed by each discount's own `combinesWith`
settings, not by this function.
