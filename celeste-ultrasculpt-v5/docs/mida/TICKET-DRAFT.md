# Draft message to MIDA support

Not sent. Review and send yourself. **Do not paste the API key into the ticket** — they
can identify the store from the domain.

---

**Subject:** Add-to-cart and checkout events missing from recorded sessions — store 5k20rb-1r

Hi,

MIDA is recording sessions on our store but losing cart and checkout events within those
recordings. I've matched our Shopify analytics against your data session by session for
**2026-10-27** and five of our six cart sessions are missing at least one event. All times
below are **UTC**.

Store: `celestelamour.com` / `5k20rb-1r.myshopify.com` · Enterprise · installed 2026-08-24
· app embed enabled · `store_status` reports Store Health 100/100, "sessions are being
recorded normally".

## 1. The clearest case

Session **`6ae0d739775f8a92a7700543`**, 2026-10-27 16:54:15 UTC, Vallejo CA, Mobile/iOS,
arriving from a Facebook Reels ad.

Your own record of it:

- duration 97.8s, active 72.7s, **22 clicks** across 2 pageviews of the same product page
- `cart_value: 0 USD (0_items)`
- `last_funnel: order:view-product`

Shopify counted that same session as **adding to cart and reaching checkout**, and holds
an abandoned checkout created at **17:07:32 UTC** with a Fairfield CA shipping address
(~15 miles from Vallejo, same visitor).

So there is a replay, with 22 clicks, for a visitor who demonstrably reached Shopify's
checkout — and MIDA scores it as never having added anything to a cart. The replay is
viewable on our admin and should settle it immediately.

## 2. A separate bug: steps recorded out of order, then misclassified

Session **`6ae13cd0775f8a92a7ad0cc4`**, 2026-10-28 00:07:42 UTC.

It carries `checkout_address_info_submitted` **and** `checkout_shipping_info_submitted`,
but **not** `checkout-begin` — and `notable_sessions` files it under *"added to cart but
never reached checkout"*. A visitor cannot submit a shipping address without starting
checkout. Shopify has an abandoned checkout for this visitor at 00:30:31 UTC.

## 3. Your own APIs disagree with each other

For the identical window (2026-10-27 04:00 UTC → 2026-10-28 04:00 UTC):

| | Shopify | MIDA REST (`/apiv1/analytics/sync`) | MIDA MCP |
|---|---|---|---|
| Sessions | 110 | **111** | **99** |
| Added to cart | 9 | **7** | **5** |
| Reached checkout | 8 | **1** | **2** |
| Orders | 0 | 0 | 0 |

Session totals matching Shopify to within one tells me the script is loading correctly —
this is not an install problem. But your REST export and your MCP server report different
session counts for the same period, which is a problem independent of Shopify.

Within a single REST response I also see `total_abandoned_cart: 2` against
`add_to_cart: 7` with `orders_placed: 0` (all 7 were abandoned), and `abandoned_products`
listing the same product twice — once with a **string** `product_id` and
`abandoned_count: 12`, once with an **integer** `product_id`, `url: null` and
`abandoned_count: 2`.

## 4. A pattern that may point at the cause

The only two sessions on that day tracked through a complete
`checkout-begin → contact → address → shipping → payment_info` chain are **mine**, from my
own device. Every customer session lost at least one event. Whatever is dropping them is
not affecting my browser.

## Full session mapping

| MIDA session id | MIDA time (UTC) | Device / source | MIDA recorded | Shopify says |
|---|---|---|---|---|
| `6ae0b733775f8a92a75c872a` | 14:37:39 | Mobile / direct | add-to-cart, view-cart | cart, no checkout — **agrees** |
| `6ae0d739775f8a92a7700543` | 16:54:15 | Mobile / paid | view-product, dead-click | **cart + checkout** |
| `6ae0e5aa775f8a92a77a2d0c` | 17:55:50 | Mobile / paid | add-to-cart, view-cart | **cart + checkout** |
| `6ae1103c775f8a92a7957331` | 20:57:29 | Mobile / paid | view-product, view-cart, checkout-begin | **cart + checkout** |
| `6ae13cd0775f8a92a7ad0cc4` | 00:07:42 | Mobile / paid | add-to-cart, view-cart, address_info, shipping_info | **cart + checkout** |
| `6ae15cfd775f8a92a7bc695d` | 02:25:00 | Desktop / referred | view-product, view-cart, checkout-begin | **cart + checkout** |

## What I'd like from you

1. For session `6ae0d739775f8a92a7700543`, can you confirm from the replay whether the
   add-to-cart happened, and explain why no `add-to-cart` event was stored?
2. Which Shopify Web Pixel events do you subscribe to? I see no `checkout_started` in your
   export at all — the earliest checkout field is `checkout_contact_info_submitted`, which
   fires only once an email is entered. If that is the design, every visitor who opens
   checkout and leaves before typing an email is invisible to MIDA while Shopify still
   counts them. That alone would explain much of the gap, and it makes your checkout
   funnel unusable for abandonment analysis.
3. Why do the REST export and the MCP server report different session counts for the same
   window?
4. Why does `total_abandoned_cart` disagree with `add_to_cart` inside one response, and
   why does `abandoned_products` emit the same product id as both a string and an integer?

## Two documentation defects, while I'm here

- The API docs give the host `mida-session-recording-replay.bsscommerce.com`, which **does
  not resolve in DNS**. The working host is `api.mida-app.io`.
- A request with no `User-Agent` header is rejected by Cloudflare **error 1010** before it
  reaches you. Your curl example sends no User-Agent, so it fails as written.
- Minor: `from`/`to`, `start_date`/`end_date` and `frequency` are accepted but ignored, and
  the response carries no field stating which window it covers, so a caller cannot tell
  what period the numbers describe.

Happy to supply more days of the same comparison if that helps.

Thanks,
Mory
