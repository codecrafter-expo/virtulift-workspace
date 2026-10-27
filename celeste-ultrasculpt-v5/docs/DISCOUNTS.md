# The two discounts the V5 pages need

**Neither has been created.** `prep_discounts.py` prints the exact payloads and writes
nothing without `--write`. Read this first.

Without them both pages lie. `_sb_free` is a property the theme writes on a cart line, not
a price — Shopify charges full price for every line until a discount says otherwise.

| | Buy 1 Get 1 Free | Buy 2 Get 2 Free |
|---|---|---|
| Product | `…-v5-0-bogo` · `8034695249971` | `…-v5-0` · `8034505982003` |
| Rule | buy 1, get 1 at 100% off | buy 2, get 2 at 100% off |
| Should charge | $49.95 for two pairs | $99.90 for four pairs |
| Charges **today** | **$99.90** | **$199.80** |

```bash
python prep_discounts.py            # payloads + clash check, creates nothing
python prep_discounts.py --write    # creates both. Changes live pricing immediately.
```

## A correction worth reading

I previously said no Buy-1-Get-1 discount existed on the store. **That was wrong** — I had
only read the first page of the discount list. There is a live one:

> `1470042931251` — "UltraSculpt Pocket Legging - Buy 1, Get 1 Free", ACTIVE since
> 2026-10-13, no end date, buy 1 get 1 at 100%, `combinesWith` order=true product=false
> shipping=true, no per-order limit.

It names its five products **one by one**: the two `…-b2g1f-49-95` leggings, the base
UltraSculpt, V2.0 and **V3.0**. Neither V5 product is in it, which is exactly the trap:
a duplicated product inherits the page's promise and none of its pricing. So the V5 pages
really are unpriced — but the *store* does have a working BOGO, and the settings below are
copied from it rather than invented.

## Settings, and why each one

Both discounts use `combinesWith: {order: true, product: false, shipping: true}` and **no**
`usesPerOrderLimit`.

- **`productDiscounts: false`** — nothing else automatic stacks on a half-price offer.
  Shopify then applies whichever single product discount is best for the shopper, so this
  cannot make a cart *more* expensive.
- **`orderDiscounts: true`** — an order-level code such as `WELCOME15` still comes off.
  This is the house setting and it matters: automatics here are PRODUCT discounts and
  codes are ORDER discounts, and with this false a customer's coupon silently does nothing
  on a multi-buy cart. The cost is that 50% off and 15% off can stack to about 57%. If you
  would rather they never stack, set it false and expect coupon complaints.
- **No `usesPerOrderLimit`** — a cart of eight should get four free, not two. Leaving it
  unset lets the discount apply as many times as the cart supports, which is what the page
  promises. The live BOGO is set the same way.
- **Scoped to one product each**, not to a collection. That is the main reason the two
  offers got a product apiece: a discount that cannot see the other offer's product cannot
  misfire on it, and neither can collide with the active `Buy 2, Get 1 Free (per product)`
  function or with Kaching.

## The exact call

`discountAutomaticBxgyCreate`, once per offer. 100% off has to be expressed as
`percentage: 1.0`.

```json
{
  "title": "UltraSculpt V5 - Buy 2 Get 2 Free",
  "startsAt": "<now>",
  "customerBuys": {
    "value": { "quantity": "2" },
    "items": { "products": { "productsToAdd": ["gid://shopify/Product/8034505982003"] } }
  },
  "customerGets": {
    "value": { "discountOnQuantity": { "quantity": "2", "effect": { "percentage": 1.0 } } },
    "items": { "products": { "productsToAdd": ["gid://shopify/Product/8034505982003"] } }
  },
  "combinesWith": { "orderDiscounts": true, "productDiscounts": false, "shippingDiscounts": true }
}
```

Buy 1 Get 1 is the same shape with `quantity: "1"` on both sides and the BOGO product id.

### The lower-sprawl alternative for Buy 1 Get 1

Instead of a second BOGO discount, add `8034695249971` to `1470042931251` — identical
behaviour, one fewer discount, and it is how the other five products are handled.

I did **not** recommend it, because that discount prices five live products and editing it
to stage a sixth puts live pricing on the line for a test. The isolated discount can be
paused or deleted without touching anything a customer is buying today. Once V5 replaces
V3, folding it into the live discount and deleting the isolated one is the tidy end state.

## Check these after creating them

1. **Which line shows FREE.** The theme labels a line from its own `_sb_free` property
   while Shopify decides which line it zeroes, and the two need not agree. If `sb-cart`
   renders the label rather than Shopify's `final_price`, the FREE badge and the $0.00 can
   land on different lines — the bag then contradicts itself in front of the shopper. Put
   one of each offer through the bag and compare.
2. **The totals.** Buy 1 Get 1 → $49.95. Buy 2 Get 2 → $99.90. If either comes out at
   full price the discount is not matching the lines; check the product scope first.
3. **Which item got zeroed.** BXGY discounts items of its own choosing within the "gets"
   set. Every variant is $49.95 today so it makes no difference — but if a sale or
   compare-at price is ever applied unevenly across colours, the shopper could be given
   the cheapest pair free rather than the one the page marked.
4. **Nothing else fired.** Confirm the `Buy 2, Get 1 Free (per product)` function and
   Kaching did not also apply.

## Two loose ends on the products themselves

- **Both V5 products are still in the `buy-2-get-1-free` collection**, inherited from the
  V3 duplicate. The collection-scoped `Buy 2, Get 1 Free` BXGY is EXPIRED, so there is no
  pricing effect today — but reactivate it and it would compete with both V5 offers. The
  collection turned out to be selection-based rather than rule-based (`conditions: []`
  with explicit selections), so the products can be removed; it now needs
  `collectionUpdate` with `sourcesToUpdate` → `inclusion.selectionsToRemove` rather than
  the retired `collectionRemoveProducts`. Left alone deliberately: it is a live,
  119-product collection and a malformed write there is worse than the problem.
- The stale `offer_collection` and `pdp_promo_collection` metafields, which both pointed at
  `buy-2-get-1-free`, **have been deleted** from both products. They drive offer labels,
  and a stale value gets trusted indefinitely. The promo pill needs an offer collection
  *and* a compare-at price, so it stays hidden until both exist — which is correct for now,
  since the offer is not priced.
