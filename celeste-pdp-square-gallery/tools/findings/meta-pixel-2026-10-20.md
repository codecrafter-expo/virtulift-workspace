# Does Meta receive browser-side events from the V3 PDP? No.

**Finding, 2026-10-20.** Measured on the live storefront, mobile viewport, tagged
`CelesteQAbot`. Script: [`tools/verify_meta_pixel_deep.py`](../verify_meta_pixel_deep.py).
Raw capture: [`meta-pixel-raw-2026-10-20.json`](meta-pixel-raw-2026-10-20.json).

## The answer

**No browser-side Meta event leaves the V3 PDP.** Across every funnel step — page view,
colour select, add to bag — and on both the V3 URL and the old ad URL that redirects to
it, there were **zero `/tr` requests to any host**: not to `www.facebook.com`, not to a
Meta first-party endpoint, not to any relay. Nothing was queued and flushed later
either: the page was hidden, sent `pagehide`, navigated away from and closed with the
listener still attached, and still nothing.

This is **(b) — the pixel is installed and, as far as the browser is concerned, dead** —
but with one correction to how that option was worded. It is *not* true that `fbq` is
never called. `fbq` is called, correctly, with real payloads. The events die one level
lower down: `fbevents.js` **accepts** them and never transmits them.

**(c) cannot be excluded from the browser alone, and that matters.** See
*What I could not check* — one look at Events Manager settles it, and the answer changes
what you should do.

## What the earlier "zero facebook.com requests" run got wrong

Both halves of the original measurement were broken, in opposite directions:

- The **14 facebook.com requests** were a false positive, as suspected: the filter
  matched the substring `facebook.com` anywhere in the URL, and Google's `dr=` referrer
  parameter contains it. They were Google's requests.
- The **"zero facebook.com requests"** was a false negative about the library. The pixel
  library lives on `connect.facebook.**net**`. A substring filter on `facebook.com`
  could never see it. The browser *does* talk to Meta on every page load — twice.

The replacement script classifies by hostname, and checks `/tr` on **every** host rather
than only Meta's, because Meta's first-party-domain feature and Shopify's own relay both
deliver to somewhere that is not `facebook.com`.

## Evidence

| Check | Result |
|---|---|
| `connect.facebook.net/en_US/fbevents.js` | **HTTP 200**, loads, `fbq.loaded = true`, v2.9.425 |
| Meta's server config for the pixel | **HTTP 200**, 592 KB, ends `instance.configLoaded("1422010409258940")` and opts the pixel into its plugins — Meta recognises this pixel; it is not deleted or disabled |
| `fbq` calls recorded (hook installed before any page script) | **12**, incl. `init 1422010409258940 {agent:"shopify_web_pixel"}`, `trackShopify … PageView`, `trackShopify … ViewContent` with full `content_ids` / price / currency and `eventID: sh-…` |
| fbevents `eventCount` | climbs **2 → 3** as events are accepted |
| `fbq.queue` (unsent backlog) | **0** — nothing is stuck waiting |
| `/tr` requests, any host, any step | **0** |
| Requests to a Meta host that **failed** | **0** — nothing blocked or refused |
| `_fbp` cookie | set normally |
| Shopify consent | `marketing`/`analytics`/`saleOfData` all allowed, `shouldShowBanner: false`, no banner on the page |
| Explicit `fbq('consent','grant')` then a standard `fbq('track','ViewContent')` | still **0** `/tr` — consent is not the gate |
| Hidden tab, `pagehide`, real navigation, page close | still **0** `/tr` — not a deferred batch |
| **Control:** image beacon to `www.facebook.com/tr?id=0` from this machine | **loads, HTTP 200** — this machine is not filtering Meta |
| Document CSP | `block-all-mixed-content; frame-ancestors 'none'; upgrade-insecure-requests` — no `img-src`/`connect-src` restriction |
| Old ad URL (redirect) vs direct V3 URL | **identical** on every count — the redirect is not involved |
| Other app pixels in the same page loads | TikTok, Klaviyo, TrueProfit, TxtCart, Contentsquare and adscale **all transmit from the browser** — the page is not suppressing third-party tracking generally |

The control row is the one that makes the rest safe to act on. This machine has filtered
Meta before (NordVPN Threat Protection, AdBlock360), which would have made any pixel look
dead. It is not filtering now.

## Where the pixel is installed

Not in theme code. The live page contains **zero** `fbq(` calls and **no** `noscript`
`/tr` image — so there is no hand-rolled snippet to fix, and no theme edit is involved.

It is Shopify's own Meta app pixel:

- web pixel **1238925363**, `apiClientId` **2329312**
- configuration `{"pixel_id":"1422010409258940","pixel_type":"facebook_pixel"}`
- `runtimeContext: OPEN`, `dataSharingState: optimized`
- sales channel **Facebook & Instagram** (`facebook-ads`, publication 144078569523) is
  installed on the shop

Only **one** Meta sender is present client-side. The historic "two Meta senders" problem
is not visible on this page.

One early theory of mine is worth recording as **dead**, so nobody re-runs it:
`dataSharingState: optimized` does **not** mean "Shopify delivers this server-side". The
TikTok, Klaviyo, TrueProfit and TxtCart pixels are all `optimized` too and all transmit
from the browser. The state is about customer-data adjustments, not transport.

## What this means for running ads to V3

Treat the browser pixel as contributing **nothing** right now.

- **Do not scale spend on the assumption that Meta is learning from on-site behaviour.**
  If delivery is browser-only, Meta is receiving no PageView, no ViewContent, no
  AddToCart and no Purchase from this page, so conversion optimisation has nothing to
  optimise on, audiences will not build, and reported results will understate or miss
  conversions entirely.
- **The redirect is cleared.** It behaves identically to the direct URL on every measure
  here, so whatever is wrong was already wrong and is not a reason to hold the V3 launch
  or to edit the ads.
- **The one thing that changes this verdict** is Shopify's server-side relay. The
  `eventID: sh-…` on each call is exactly the dedup key used when the same event is also
  delivered server-side. If that relay is working, Meta is getting the events with
  weaker match quality and the browser's silence is cosmetic. If it is not, the pixel is
  delivering nothing at all.

## Exact next action

**Check Events Manager before spending.** Open Events Manager for pixel
**1422010409258940**, last 7 days, and read the event breakdown by source:

- **Server events arriving, browser events at zero** → this is **(c)**. The setup is
  working as an intentionally server-side integration. Nothing to fix; optionally improve
  match quality later. Scale as planned.
- **Nothing arriving from either source** → this is **(b)**, confirmed. The fix is in the
  integration, not the theme: in the Facebook & Instagram channel, disconnect and
  reconnect the Meta account and re-select pixel 1422010409258940, confirm "Maximum"
  customer data-sharing, then re-run `tools/verify_meta_pixel_deep.py` and confirm `/tr`
  events appear. Hold spend until they do.

Do not change anything on the basis of this document alone. This session measured and
reported only; it made no theme, app or Meta change, and storefront changes are yours to
approve.

## What I could not check

- **Meta's own records.** The Meta MCP connectors on this machine need authorization via
  `/mcp`, and the Windsor `facebook` connector — the pipe that has worked before — is
  likewise unauthorized in this session. So I could not read Events Manager, could not
  see whether server-side events are arriving, and could not confirm the pixel's
  server-side configuration. That is the single open question, and it is the one that
  decides between (b) and (c).
- **Why fbevents accepts and then drops the event.** Ruled out: consent, CSP, network
  reachability, deferred batching, a disabled pixel, a theme conflict, a missing library,
  and the redirect. What remains — Meta's returned config suppressing browser transport
  for this pixel, or a defect in the Shopify↔Meta integration for this shop — cannot be
  told apart from outside, because the deciding logic is inside the minified library and
  inside Meta's config for this pixel and domain. Notably a plain
  `fbq('track','ViewContent')` typed in by hand is dropped too, so this is not specific
  to Shopify's `trackShopify` method; the whole pixel instance is not transmitting.

No session, conversion-rate or add-to-cart figures are quoted anywhere in this document.
The runs behind it were tagged `CelesteQAbot`, so they are excluded from Shopify
Analytics; had any figure been quoted it would also have needed Bronx traffic excluded.
