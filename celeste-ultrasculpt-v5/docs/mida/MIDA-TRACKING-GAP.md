# MIDA is under-counting cart and checkout events — evidence for support

Pulled 2026-10-28 from MIDA's own export API. Raw response:
[`mida-export-2026-10-28.json`](mida-export-2026-10-28.json). Shopify figures are from
ShopifyQL over the store day **2026-10-27** (store timezone `America/New_York`, so the day
runs 04:00Z Oct 27 → 03:59Z Oct 28).

No API key appears in this folder. Read it from a file; never paste it into a prompt.

## The headline: the pixel loads, the events do not

| | Shopify | MIDA | gap |
|---|---|---|---|
| Sessions | 110 | **111** | +1 — effectively identical |
| Visitors | — | 113 | — |
| **Added to cart** | **9** | **7** | **2 missing** |
| **Reached checkout** | **8** | **1** | **7 missing** |
| Orders | 0 | 0 | agree |

Sessions matching to within one proves MIDA's script is firing on the storefront. So this
is **not** an installation problem — it is specifically cart and checkout event capture.

MIDA's reading of checkout is `checkout_contact_info_submitted`, and across every traffic
source it recorded exactly **one**:

```json
"checkout_contact_info_submitted": { "Organic": 0, "Direct": 0, "Referred": 1, "Paid": 0 },
"checkout_address_info_submitted": { "Organic": 0, "Direct": 0, "Referred": 1, "Paid": 0 },
"checkout_shipping_info_submitted": { "Organic": 0, "Direct": 0, "Referred": 1, "Paid": 0 },
"payment_info_submitted":          { "Organic": 0, "Direct": 0, "Referred": 0, "Paid": 0 }
```

Shopify counted 8 sessions reaching checkout that day, and Shopify holds **3 abandoned
checkout records with customer emails attached** (17:07:32Z, 18:11:02Z and 00:30:31Z UTC)
— and a record only exists once contact info has been submitted. MIDA saw one of them.

Note also that **75 of 113 visitors were Paid traffic**, and MIDA logged **zero** checkout
events for Paid. That is the segment the ad spend is buying.

## Three inconsistencies inside MIDA's own payload

These are worth quoting to support, because they need no reference to Shopify at all.

1. **`total_abandoned_cart: 2` against `add_to_cart: 7`.** With `orders_placed: 0`, every
   one of the 7 carts was abandoned. 2 ≠ 7.

2. **`abandoned_products` lists the same product twice, with different types and counts:**

   ```json
   [{"product_id": "8021469331507", "url": "/products/...?variant=45111677681715", "abandoned_count": 12},
    {"product_id":  8021469331507,  "url": null,                                    "abandoned_count": 2}]
   ```

   Same product — once as a **string** id with a URL, once as an **integer** id with
   `url: null`. And 12 abandonments for a product whose funnel says 7 carts.

3. **`avg_checkout_time: 0`** despite a checkout event being recorded, and
   `avg_conversion_time: 0`.

## The likely cause, to ask them about directly

Shopify does not run third-party scripts on checkout pages. Checkout events have to come
through Shopify's **Web Pixels API** (`checkout_started`, `checkout_contact_info_submitted`
and so on). The storefront numbers matching while the checkout numbers collapse is the
signature of a web pixel that is installed but whose checkout event subscriptions are not
being delivered or not being processed.

Worth asking MIDA:

- Is MIDA subscribed to `checkout_started`? It is not in the export at all — the earliest
  checkout field is `checkout_contact_info_submitted`, which fires **later**, so anyone who
  opens checkout and leaves without typing an email is invisible to MIDA by design.
  Shopify counts those as "reached checkout". That alone could account for most of the gap.
- Why does `total_abandoned_cart` disagree with `add_to_cart` within the same payload?
- Why does `abandoned_products` emit the same product id as both string and integer?

## The API itself — two things their docs get wrong

1. **The documented host does not exist.** The docs give
   `mida-session-recording-replay.bsscommerce.com`, which **does not resolve in DNS**. The
   working host is `api.mida-app.io`:

   ```
   POST https://api.mida-app.io/apiv1/analytics/sync
   Content-Type: application/json
   x-mida-secret-key: <key>
   ```

   (`x-mida-secret-key` works; the docs' alternative `Mida-api-key` is not needed.)

2. **A default client is blocked by Cloudflare.** Without a `User-Agent` header the request
   is refused with **Cloudflare error 1010** before reaching MIDA. Any UA gets through. The
   docs' curl example sends no UA and would fail for some clients.

Minor: date parameters (`from`/`to`, `start_date`/`end_date`, `frequency`) are accepted but
**ignored** — all four shapes return byte-identical metrics. The window is whatever is set
in-app, and the response carries no field saying which window it covers, so a caller cannot
tell what period the numbers describe.

## What this API cannot do

It returns **aggregates only**. All 25 payload keys are totals or breakdowns:

```
abandoned_products, avg_checkout_time, avg_conversion_time, avg_session_duration,
browser, dead_clicks, device_type, error_clicks, logged_in_sessions,
operation_system, order_by_traffic_funnel, popular_pages, products_ordered,
products_viewed, rage_clicks, sessions_by_locations, successful_orders,
top_campaigns_to_convert, top_paid_traffic_sources, top_referring_domains,
top_utm_campaigns, total_abandoned_cart, total_sessions, total_visitors,
user_engagement_funnel
```

There are **no session ids, no timestamps and no per-session rows**, so a Shopify-session →
MIDA-session mapping cannot be built from it. Matching individual sessions has to be done
in the MIDA dashboard, by timestamp and location — the six Shopify sessions and their times
are in the session table that accompanies this note.
