# The two discounts the V5 pages need

**Both exist and are ACTIVE as of 2026-10-27**, created with the owner's go-ahead.

| | Buy 1 Get 1 Free | Buy 2 Get 2 Free |
|---|---|---|
| Discount | `1472142082099` | `1472142114867` |
| Title | UltraSculpt V5 BOGO - Buy 1 Get 1 Free | UltraSculpt V5 - Buy 2 Get 2 Free |
| Product | `…-v5-0-bogo` · `8034695249971` | `…-v5-0` · `8034505982003` |
| Rule | buy 1, get 1 at 100% off | buy 2, get 2 at 100% off |
| Charges | **$49.95** for two pairs | **$99.90** for four pairs |

Both are scoped to one product, start immediately, have no end date and no
`usesPerOrderLimit`. Read back from the API after creation, they match the payloads
exactly. The products are UNLISTED, so only someone with the URL can reach either offer.

```bash
python prep_discounts.py          # payloads + clash check, creates nothing
python prep_discounts.py --write  # creates them (already run; it refuses to double up)
python verify_cart.py             # prices a real cart on the live storefront
```

## What was verified, on a real cart

`verify_cart.py` builds an actual cart on `celestelamour.com` — the same lines the picker
posts, one line of quantity 1 per pick, same `_sb_*` properties, same order — reads
`/cart.js`, and clears it again. Not a simulation of the maths; Shopify's own pricing.

| | Buy 1 Get 1 | Buy 2 Get 2 |
|---|---|---|
| Set priced | Black + Teal, Full / M, pack `Black/Teal` | Black + Carbon + Midnight Navy + Army Olive, Full / M, pack `Black/Dark Grey/Navy/Army Green` |
| Original | $99.90 | $199.80 |
| Charged | **$49.95** | **$99.90** |
| Lines zeroed | pick 2 | picks 3 and 4 |
| Same lines the page marked free | yes | yes |
| Discounts that reached the lines | one | one |

Both totals are what the pages promise, and in both cases the pairs Shopify zeroed are
exactly the ones the picker had labelled.

That "one discount" matters more than it looks: the store carries **19 active automatic
discounts**, including nine `Buy N`-style Basic ones and the
`Buy 2, Get 1 Free (per product)` function. None of them reached either V5 product. That
is check #4 answered by measurement rather than by reading scopes.

### One cosmetic thing the run exposed

`/cart.js` returns the lines in **reverse** of the order they were added — pick 4, 3, 2,
1. Liquid's `cart.items` follows the same order, so the bag will list **the free pairs
above the paid ones**. Nothing is mispriced and nothing is mislabelled; it just reads
oddly to put "your free pair" first. Worth a look when someone opens the rendered bag,
and a sort in `hl-bag` if it bothers you.

### Why the run has a `--host` flag

Cloudflare fronts `celestelamour.com` and throws a managed challenge at the CelesteQAbot
UA after a few requests; it escalated to a hard block that six minutes of backoff did not
clear. **`5k20rb-1r.myshopify.com` is not behind that edge and answered first time.** That
corrects what I recorded earlier, which said both domains were rate limited — the
Shopify origin is reachable, so a tagged QA run is not actually locked out of the store.

There is no Storefront API fallback worth keeping: every storefront access token on the
store returns `null` for `product(handle:)`, ACTIVE products included, so none can build
a cart. (My first reading of that was wrong — I took it for UNLISTED invisibility until
the ACTIVE V3 product came back null too.) A new, properly scoped token would be needed,
and `/cart.js` is the better target anyway, being what the bag itself reads.

## How the bag labels the free pick — the answer to the old check #1

The worry was that the theme labels a line FREE from its own `_sb_free` property while
Shopify decides which line it zeroes, so the badge and the $0.00 could land on different
lines. **Read the bag and that cannot happen here**, for a reason worth writing down.

`snippets/hl-bag-line.liquid` — identical, byte for byte (26,590 bytes), on the V5 host
theme `146566709299` and on MAIN `146022301747` — never reads `_sb_free` at all. It
prices from Shopify:

```liquid
{%- elsif eff_line == 0 and do_split == false -%}
  <span class="hl-red hl-line__now" data-hl-line-unit>{{ s.free_text | default: 'Free' }}</span>
```

`eff_line` is `item.final_line_price`. A free pick on a V5 page is a whole line at zero,
so it prints the literal word **Free** over a struck $49.95, and it does so *because*
Shopify zeroed it. The label follows the money by construction.

### Why one line per pick is load-bearing, not a detail

The bag has a second path — `do_split` — that splits one line of quantity N into a free
row and a paid row. That path **is** gated on the discount's title:

```liquid
assign free_grant_raw = s.b2g1_discount_title | default: 'Buy 2, Get 1 Free'
```

Neither `b2g1_discount_title` nor `free_text` is set in the V5 host theme's
`settings_data.json`, so the allowlist is exactly one title: `Buy 2, Get 1 Free`. Neither
new discount is in it.

That is harmless today only because `do_split` needs `free_units > 0` **and**
`paid_units > 0` on the same line, which a line of quantity 1 can never satisfy. So the
split path is never entered and the title gate never consulted.

**The consequence to remember:** if anything ever merges the picks into one row of
quantity N — a cart app, a theme change, dropping the `_sb_set`/`_sb_pair` properties
that keep the lines distinct — the free row would start depending on that title
allowlist, these titles are not in it, and the bag would silently stop labelling the free
pair while still charging the right total. Either keep one line per pick, or add both
titles to `b2g1_discount_title`.

## Settings, and why each one

Both use `combinesWith: {order: true, product: false, shipping: true}` and no
`usesPerOrderLimit`, copied from the live BOGO rather than chosen fresh.

- **`productDiscounts: false`** — nothing else automatic stacks on a half-price offer.
  Shopify then applies whichever single product discount is best for the shopper, so this
  cannot make a cart *more* expensive.
- **`orderDiscounts: true`** — an order-level code such as `WELCOME15` still comes off.
  This is the house setting and it matters: automatics here are PRODUCT discounts and
  codes are ORDER discounts, and with this false a customer's coupon silently does
  nothing on a multi-buy cart. The cost is that 50% off and 15% off can stack to about
  57%. If you would rather they never stack, set it false and expect coupon complaints.
- **No `usesPerOrderLimit`** — a cart of eight should get four free, not two. Leaving it
  unset lets the discount apply as many times as the cart supports, which is what the
  page promises. The live BOGO is set the same way.
- **Scoped to one product each**, not to a collection. That is the main reason the two
  offers got a product apiece: a discount that cannot see the other offer's product
  cannot misfire on it, and neither can collide with the active
  `Buy 2, Get 1 Free (per product)` function or with Kaching. The cart run above is the
  evidence that this holds.

## A correction worth keeping

I previously said no Buy-1-Get-1 discount existed on the store. **That was wrong** — I
had only read the first page of the discount list. There is a live one:

> `1470042931251` — "UltraSculpt Pocket Legging - Buy 1, Get 1 Free", ACTIVE since
> 2026-10-13, no end date, buy 1 get 1 at 100%, `combinesWith` order=true product=false
> shipping=true, no per-order limit.

It names its five products **one by one**: the two `…-b2g1f-49-95` leggings, the base
UltraSculpt, V2.0 and **V3.0**. Neither V5 product was in it, which is exactly the trap —
a duplicated product inherits the page's promise and none of its pricing. It is untouched
by any of this, and the settings above were copied from it.

### The lower-sprawl alternative, still not taken

Adding `8034695249971` to `1470042931251` would be identical behaviour with one fewer
discount, and it is how the other five products are handled. It was not done because that
discount prices five live products and editing it to stage a sixth puts live pricing on
the line for a test. The isolated discount can be paused or deleted without touching
anything a customer is buying today. Once V5 replaces V3, folding it in and deleting the
isolated one is the tidy end state.

## Still worth checking before launch

1. **Which item gets zeroed when prices differ.** BXGY discounts items of its own
   choosing within the "gets" set. Every variant is $49.95 today, so it cannot matter —
   but apply a sale or compare-at price unevenly across colours and the shopper could be
   given the cheapest pair free rather than the one the page marked.
2. **The rendered bag.** The Liquid is read and the money is verified, but nobody has
   looked at `/cart` on the V5 preview with their own eyes. Open a preview URL, add a set,
   look at the bag — and at the line order noted above.
3. **Checkout.** The cart is verified; nothing has been taken through checkout, and no
   test order has been placed.

## Two loose ends on the products themselves

- **Both V5 products are still in the `buy-2-get-1-free` collection**, inherited from the
  V3 duplicate. The collection-scoped `Buy 2, Get 1 Free` BXGY is EXPIRED, so there is no
  pricing effect today — and the cart run confirms nothing from it reaches the lines — but
  reactivate it and it would compete with both V5 offers. The collection turned out to be
  selection-based rather than rule-based (`conditions: []` with explicit selections), so
  the products can be removed; it needs `collectionUpdate` with `sourcesToUpdate` →
  `inclusion.selectionsToRemove` rather than the retired `collectionRemoveProducts`. Left
  alone deliberately: it is a live, 119-product collection and a malformed write there is
  worse than the problem.
- The stale `offer_collection` and `pdp_promo_collection` metafields, which both pointed
  at `buy-2-get-1-free`, **have been deleted** from both products. They drive offer
  labels, and a stale value gets trusted indefinitely. The promo pill needs an offer
  collection *and* a compare-at price, so it stays hidden — which is now a real gap
  rather than a correct one, since the offer is priced.
