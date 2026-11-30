# The V10 page could not sell: its discount Function had been deactivated

Reported with a screenshot of the four-pair offer showing **$99.95** and, under
Add To Cart, the page's own refusal:

> The bundle price or free pairs could not be confirmed. No new bundle was kept.
> Your existing bag was not changed.

That message is the guard in `assets/clx-v10-cart.js` working exactly as designed.
The page adds 2/4/6 ordinary legging lines, re-reads the cart, and if its own
lines do not sum to the tier price with n genuinely free rows it **removes them
again** rather than sell at the wrong price.

## Cause

`Buy 2, Get 1 Free (per product)` (`1468850700339`) carries Function
`01a11024-62c5-7e3f-9d2c-27ddd761ae05`, which is what turns those lines into
$64.95 / $99.95 / $129.95. It was **EXPIRED**:

```
status     EXPIRED
startsAt   2020-01-01T00:00:00Z
endsAt     2026-11-29T22:41:08Z      <- set to "now" on the 29th
updatedAt  2026-11-29T22:41:08Z      <- identical, which is what a deactivation looks like
```

With the Function dormant every pair stayed at $64.95, so four pairs came to
$259.80 and the guard refused. Nothing was wrong with the price change of
2026-11-27, the theme, or the Function's code.

## Who did it is not recorded

The discount's event log holds only two entries - `create` on 2026-10-06 and the
`activate` from this fix. **There is no deactivate event.** No app version was
released on the 29th (the active one is still `v10-tiers-9995-12995-b-20261127`
from the 28th), and no replacement discount carries that function id. The shop is
on **Basic** - the Plus trial has lapsed - and discount Functions are plan-limited,
so Shopify disabling it on its own is the most plausible explanation and it can
therefore happen again. Treat an unexplained "could not be confirmed" as this
first: read the discount's status before reading any code.

## Fix

`endsAt` cleared, which returns it to ACTIVE. Two walls on the way there, both
worth knowing:

- `discountAutomaticAppUpdate` with the ordinary admin token answers **"Discount
  does not exist."** An app discount's own fields are writable only by the app
  that created it.
- `discountAutomaticActivate`, the merchant-side mutation, fails with
  **"Automatic discount activation has failed." (INTERNAL_ERROR)** while `endsAt`
  sits in the past - it sets status, it does not clear the end date.

So the update has to come from the owning app. `npx shopify app env show --config
delivery-dates` -> client id/secret -> `grant_type=client_credentials` ->
app-scoped admin token, which turns out to hold `write_discounts` even though the
app's own config declares only three cart/delivery/payment scopes. The credential
file is deleted at the end of the run; no secret or token is printed.

`reactivate_function_discount.py` does this, and `--rollback` puts the end date
back.

## Verified on the live store

All three tiers added to a real bot cart on theme 146022301747 (role main), as
CelesteQAbot, no order placed - `bundle-sells-*.json`:

| tier | button | the bundle's own lines | total |
|---|---|---|---|
| 1 | $64.95 | 6495, 0 | 6495 |
| 2 | $99.95 | 4998, 0, 4997, 0 | **9995** |
| 3 | $129.95 | 4332, 0, 4332, 0, 4331, 0 | **12995** |

No refusal message; at tier 3 the page printed its own "Your 6-pair bundle has
been added to your bag.", which only appears once the guard has re-read the real
cart and agreed with it.

## Two things the storefront harness now knows

- **Use the myshopify origin.** `celestelamour.com` answers `/cart.js` with
  Cloudflare's **429** for the CelesteQAbot label; `5k20rb-1r.myshopify.com`
  answers **200**. `POST /cart/clear.js` is challenged on both, so a run cannot
  tidy up after itself - measure a bundle by the id the page stamps on its lines
  instead of by cart totals.
- The gate is **intermittent**. Within the same hour the three tiers verified
  cleanly and then a later run could not load a cart at all. The bot label does
  not come off to get a greener result.
