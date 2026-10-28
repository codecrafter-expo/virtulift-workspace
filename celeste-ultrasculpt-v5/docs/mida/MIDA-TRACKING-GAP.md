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

## Session-by-session proof (added via MIDA's MCP server)

MIDA's **MCP server** does expose per-session records, which the REST API does not. Every
one of the six Shopify sessions was located in MIDA by hour, device and city. **Five of
the six are missing at least one event MIDA should have recorded.**

| # | Shopify session | MIDA session (UTC) | MIDA id | What MIDA recorded | Verdict |
|---|---|---|---|---|---|
| 1 | Fontana CA, 14:00Z, mobile, cart only | 14:37:39Z Mobile/direct US | `6ae0b733775f8a92a75c872a` | add-to-cart, view-cart | **agrees** |
| 2 | Vallejo CA, 16:00Z, mobile, cart + checkout | 16:54:15Z Mobile/Facebook/iOS **US/Vallejo** | `6ae0d739775f8a92a7700543` | view-product, dead-click. `cart_value: 0 USD (0_items)` | **both events missed** |
| 3 | El Paso TX, 17:00Z, mobile, cart + checkout | 17:55:50Z Mobile/paid US | `6ae0e5aa775f8a92a77a2d0c` | add-to-cart, view-cart | **checkout missed** |
| 4 | Hayward CA, 20:00Z, mobile, cart + checkout | 20:57:29Z Mobile/paid US | `6ae1103c775f8a92a7957331` | view-product, view-cart, checkout-begin | **add-to-cart missed** |
| 5 | Fresno CA, 00:00Z, mobile, cart + checkout | 00:07:42Z Mobile/paid US | `6ae13cd0775f8a92a7ad0cc4` | add-to-cart, view-cart, address_info, shipping_info | **checkout-begin and contact_info missed** |
| 6 | Hanoi VN, 02:00Z, desktop, cart + checkout | 02:25:00Z Desktop/referred **VN** | `6ae15cfd775f8a92a7bc695d` | view-product, view-cart, checkout-begin | **add-to-cart missed** |

Replay links follow the pattern
`https://admin.shopify.com/store/5k20rb-1r/apps/mida-session-recording-replay/replays/<id>`.

### The clearest single case — session 2

`6ae0d739775f8a92a7700543`, 2026-10-27 16:54:15Z, Vallejo CA, iOS, from a Facebook Mobile
Reels ad (`Creative Testing` / "Proven · UGC - Latina Testimonial via Halara"):

- MIDA recorded **97.8s duration, 72.7s active, 22 clicks** across 2 pageviews of the V3.0
  product page — so the recording exists and the person was plainly interacting.
- MIDA's funnel state for it is `order:view-product`, `cart_value: 0 USD (0_items)`.
- Shopify counted this session as **adding to cart and reaching checkout**, and holds an
  abandoned checkout created at **17:07:32Z** with a Fairfield CA shipping address
  (Fairfield is ~15 miles from Vallejo).

A session with a recording, 22 clicks and a confirmed Shopify checkout, which MIDA
scores as never having added anything to a cart. The replay can be watched to confirm.

### Session 5 also shows a classification bug

`6ae13cd0775f8a92a7ad0cc4` carries `checkout_address_info_submitted` **and**
`checkout_shipping_info_submitted`, yet MIDA groups it under *"added to cart but never
reached checkout"*, and `checkout-begin` is absent while **later** steps are present. A
visitor cannot submit a shipping address without beginning checkout.

### Three MIDA surfaces, three different totals

For the identical window (2026-10-27 04:00Z → 2026-10-28 04:00Z):

| | Shopify | MIDA export API | MIDA MCP |
|---|---|---|---|
| Sessions | 110 | **111** | **99** |
| Added to cart | 9 | **7** | **5** |
| Reached checkout | 8 | **1** (contact_info) | **2** (`checkout_begin_sessions`) |
| Orders | 0 | 0 | 0 |

MIDA's own `store_status` reports **Store Health 100/100, "sessions are being recorded
normally"**, and `checkout_funnel_detail` for 2026-10-27 shows `checkout_begin: 3 events /
2 sessions`. Against Shopify's 8.

### One more pattern worth raising

The two sessions MIDA tracked **completely** — full `checkout-begin → contact → address →
shipping → payment_info` chains, at 21:43:13Z and 03:45:58Z, both with a $199.80 cart —
are the store owner's own Bronx sessions. The customer sessions are the ones losing
events. Whatever drops the events is not affecting the owner's device.

## What the REST API cannot do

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

There are **no session ids, no timestamps and no per-session rows**, so the mapping above
cannot be built from the REST API. It was built from MIDA's **MCP server**
(`ai.mida-app.io`), whose `session_list`, `session_get`, `notable_sessions` and
`checkout_funnel_detail` tools do return per-session records with ids, timestamps, city,
device, traffic source, event lists and replay links. If support asks how these session
ids were obtained, that is the answer.

Note that MIDA's MCP server reports timestamps in **UTC**, while Shopify reports in the
store timezone (America/New_York). Every time in this document is UTC.
