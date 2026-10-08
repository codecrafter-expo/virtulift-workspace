# CAPTURE SUITE + ANALYTICS RECON

Theme root: `C:/Users/keita/OneDrive/Desktop/Claude Code/halara-pipeline/theme_merged_sep28`
All paths below are relative to that root.

---

## 0. HEADLINE FINDINGS (read these first)

1. **There is no gtag, no fbq, no dataLayer, no ttq, no pintrk, no Shopify.analytics call anywhere in the theme.** Greps over `*.js`, `*.liquid`, `*.json` (excluding `assets/gs-plp-demo.json`) return **zero** hits for `gtag`, `fbq`, `dataLayer`, `ttq`, `pintrk`, `snaptr`, `trekkie`, `ga(`. The only in-theme analytics surfaces are **Klaviyo** (2 files), **Justuno cartSync** (1 file), and **`document.dispatchEvent` custom events**. Everything else is Shopify **app embeds / Web Pixels**, which the theme cannot see or double-fire (see §4.C).
2. **`celeste-capture.js` is already fully suppressed on `/cart*`** — `excludePaths: ["/checkouts","/account","/cart"]` (`snippets/celeste-capture.liquid:603`). So the whole new cart/drawer/confirmation journey is outside the capture suite's popup blast radius **by path**, but the drawer is *not*, because the drawer lives on collection/product pages where capture **is** active (`includePaths` includes `/collections`, `/products`).
3. **There is no A/B / variant-assignment framework in the theme at all.** The new journey has nothing to collide with — but also nothing to reuse. See §5.
4. **The single riskiest duplication point is `Started Checkout`**, which `assets/hl-address.js` fires **twice per address-page visit** and de-dupes only on a `$event_id` derived from `cart.token + '-' + cart.item_count` (`hl-address.js:112`). **Any BOGO add-to-cart between the two fires changes `item_count`, changes `$event_id`, and produces a second, non-deduped `Started Checkout`.** See §3.
5. **`snippets/gs-ping.liquid` is a one-line dead file** — a `{% comment %}` block, nothing else, rendered from nowhere (`grep -rn "gs-ping"` returns only the file itself). It is a pipeline write/read test. Ignore it; it fires nothing.

---

## 1. WHAT `celeste-capture.js` CAPTURES, WHERE IT RUNS, WHAT KEYS IT OWNS

### 1.1 What it captures
`assets/celeste-capture.js` (2253 lines) is an **email + SMS subscription capture engine**, not a behavioural tracker. It captures **only what a visitor types into one of its own forms**:

| Surface | Captured | Sent to |
|---|---|---|
| Spin-wheel / direct-offer modal | email | `POST https://a.klaviyo.com/client/subscriptions/` (`:401-414`) |
| SMS modal, manual tab | E.164 phone (+ the email from step 1) | same endpoint (`:1888-1893`) |
| SMS modal, MO tab | nothing — opens `sms:` deep link; Klaviyo records on inbound text (`:1817-1828`) |
| Inline footer/section form | email, optional phone | same endpoint (`:1993-1998`) |

It does **not** capture page views to any server, scroll depth, product views, cart contents, or clicks. `Store.bump(K.pv)` (`:2195`) is a **local-only** counter used purely as a popup gate.

Transport detail worth knowing: `klaviyoSubscribe()` (`:365-415`) posts to the **client subscriptions API** with `revision: '2025-01-15'` (default set at `:52`, config at `snippets/celeste-capture.liquid:538`). The comment at `:49-52` states that `2024-10-15` **400s** on the `subscriptions` field — relevant because `hl-address.js:135` still uses `2024-10-15` (it does not send `subscriptions`, so it is fine, but the two files are on **different Klaviyo revisions**).

Live config (`snippets/celeste-capture.liquid`): `clc_dry_run = false` (`:52`), `clc_company_id = 'RwqmDP'` (`:59`), `clc_list_id = 'R7g5UR'` (`:64`). **`RwqmDP` is the same Klaviyo public key as `templates/cart.address.json:22`** — one Klaviyo account, two independent code paths.

### 1.2 Where it is active
Rendered **unconditionally on every page** from `layout/theme.liquid:228` (`{%- render 'celeste-capture' -%}`). The JS then gates itself:

- **Inline forms bind on EVERY page, before any gate** — `celeste-capture.js:2188`, deliberately (comment `:2183-2187`). A footer inline form works on `/cart` and inside the theme editor.
- **Popups + teaser pills** run only if `suppressed()` (`:202-240`) returns null. Gates, in order:
  - `Shopify.designMode` → off in theme editor (`:203`)
  - **width**: `maxWidth = 767` → **mobile only**, unless `?clc_test=1` (`:212-216`). `clc_max_width = 767` at `snippets/celeste-capture.liquid:160`.
  - `?no_popup=1` (`:217`)
  - bot UA regex incl. `lighthouse|headless|pagespeed|preview` (`:218-220`)
  - **excludePaths** prefix match: `/checkouts`, `/account`, **`/cart`** (`:221-226`; config `snippets/celeste-capture.liquid:603`)
  - **includePaths** allowlist: `/` (exact), `/collections`, `/products`, `/search` (`:229-237`; config `:604`)
- **`Store.bump(K.pv)` runs AFTER the gate** (`:2190-2195`). So `clc_pv` only increments on allowlisted paths at ≤767px. **A visit that starts on the new `best-seller-clone` collection WILL increment `clc_pv` and WILL be eligible for the wheel popup** (`/collections` is allowlisted). That is your first collision to decide about.
- Extra stand-down at fire time: `klaviyoFormOnScreen()` (`:2073-2084`) aborts the open if a Klaviyo overlay ≥120×120px is visible, **without** burning the impression (`:2088`).

`assets/celeste-capture.css` (1153 lines) is presentation only — no storage, no network. Its load-bearing part is the **z-index contract** documented at `:19-31`: modal **92**, backdrop **91**, teaser rail **90**, above theme drawers (60) and sticky header (51), below `skip-to-content` (100). `.clc-teasers { z-index: 90 }` at `:878-888`. **The new full drawer cart must be given a z-index that is deliberate against these three numbers**, and `positionRail()` (`celeste-capture.js:1005-1027`) auto-measures any `position:fixed/sticky` element sitting in the bottom 40% of the viewport and lifts the pill above it — so a bottom-anchored free-shipping bar or drawer footer **will** push the capture pills up, silently.

### 1.3 Storage keys it owns
**localStorage** — all via the guarded `Store` wrapper with in-memory mirror (`:96-132`). Key table at `:134-152`:

| Constant | Key | Meaning |
|---|---|---|
| `emailDone` | `clc_email_subscribed` | `:135` |
| `smsDone` | `clc_sms_subscribed` | `:136` |
| `emailClosed` | `clc_email_closed` | ms timestamp, `:137` |
| `emailCloseCount` | `clc_email_close_n` | re-pop budget counter, `:138` |
| `smsClosed` | `clc_sms_closed` | `:139` |
| `teaserEmailOff` | `clc_teaser_email_off` | `:140` |
| `teaserSmsOff` | `clc_teaser_sms_off` | `:141` |
| `pv` | `clc_pv` | page-view counter, `:142` |
| `prize` | `clc_prize` | JSON `{code,label,variantId}`, `:143` |
| `email` | `clc_email` | captured email, `:144` |
| `firstPop` | `clc_first_pop` | `:145` |
| `killed` | `clc_killed` | **reserved, nothing writes it**, `:146` |
| `smsKilled` | `clc_sms_killed` | **reserved, nothing writes it**, `:147` |
| `deadline` | `clc_prize_deadline` | `:148` |
| `inBag` | `clc_prize_in_bag` | `:149` |
| `firstSeen` | `clc_first_seen` | ms timestamp, `:150` |
| `moFailed` | `clc_sms_mo_failed` | `:151` |

**sessionStorage** — exactly one key: `clc_channel` (`:164`).

In-memory global: `window.__clcCapturedEmail` (`:1568`), `window.CelesteCapture` QA handle (`:2233-2251`) exposing `openEmail/openSms/close/reset/state/config`.

**Full theme localStorage namespace** (for collision avoidance when you add a journey flag): `clc_*` (capture), `hl-review-address`, `hl-review-email`, `hl-review-optin`, `hl-review-coupon-off` (sessionStorage), `hl-coupon-claimed-at`, `hl-coupon-optout` (sessionStorage), `gs-wishlist`, `gs-review-votes`, `gridColumnViews`, `pdp-size-unit`, `celeste-rotation-<sectionId>`, `celesteProtectionDeclined` (sessionStorage), `celeste:recently-viewed`, `__sf-prod-countdown-evergreen`. **Nothing owns an `hl-journey-*`, `hl-entry-*` or similar namespace — it is free.**

---

## 2. DOES IT ALREADY RECORD WHERE THE SESSION STARTED?

**Partially — and not in a form the new journey can reuse.** There is exactly one "where did you come from" mechanism, and it records **marketing channel, not landing page or collection**.

`assets/celeste-capture.js:164-182`:

```js
var CHANNEL_KEY = 'clc_channel';
function entryChannel() {
  var cached = null;
  try { cached = window.sessionStorage.getItem(CHANNEL_KEY); } catch (e) { /* no-op */ }
  if (cached) return cached;

  var qs = location.search.toLowerCase();
  var src = (qs.match(/[?&]utm_source=([^&]*)/) || [])[1] || '';
  var med = (qs.match(/[?&]utm_medium=([^&]*)/) || [])[1] || '';
  var ch = 'other';
  if (med === 'sms' || /sms|attentive|postscript/.test(src)) ch = 'sms';
  else if (/email|edm/.test(med) || /klaviyo|email|edm|newsletter/.test(src)) ch = 'email';
  else if (/tiktok/.test(src)) ch = 'tiktok';

  // only persist a real signal; 'other' must not pin the tab on a deep link
  if (ch !== 'other') {
    try { window.sessionStorage.setItem(CHANNEL_KEY, ch); } catch (e) { /* no-op */ }
  }
  return ch;
}
```

**Exact storage key: `clc_channel`, in `sessionStorage`.**

### Why you cannot reuse it
- It stores one of **four enum values** (`sms`, `email`, `tiktok`, `other`) — **no URL, no path, no collection handle, no referrer**.
- It is derived from `utm_source`/`utm_medium` **only**. A shopper who lands on `/collections/best-seller-clone` with no UTMs computes `'other'` and, critically, **`'other' is deliberately not persisted`** (`:179-181`), so it is recomputed from `location.search` on every page — which on page 2 of the journey is empty. It has no memory of page 1.
- It is read by exactly one consumer, `channelBlocks(surface)` (`:184-191`), for popup suppression.
- The read is `sessionStorage` (per-tab), which is the right lifetime for a journey flag, but `window.CelesteCapture.reset()` deletes it (`:2241`).

### What else exists, and why none of it works either
- **`clc_first_seen` (`:150`, written `:2194`)** — `Store.stamp()` writes a bare `Date.now()` ms integer. **No URL.**
- **`document.referrer` appears exactly once in the entire theme**: `snippets/hl-header.liquid:420`, and it is a same-origin back-button check, not attribution:
  ```js
  const ref = document.referrer;
  if (ref && new URL(ref).origin === location.origin && history.length > 1) history.back(); else location.href = {{ hl_home_url | json }};
  ```
  It is read and discarded inside the click handler; nothing is stored.
- No cookie is written by any theme file for attribution (`smsRegionBlocked()` at `:229-247` *reads* `document.cookie` as a geo haystack, writes nothing).

### Verdict for the new journey
**You must invent the flag.** There is no existing landing-page/first-collection record to piggyback on. Recommendations grounded in this code:
- Use **`sessionStorage`**, matching `clc_channel`'s per-tab lifetime — that is the semantics you want ("sessions that STARTED there"), and `hl-review.js:307-311` already documents choosing sessionStorage over localStorage for exactly this reason ("declining a … the page overruled them one navigation later").
- Namespace it **outside `clc_*`** so `CelesteCapture.reset()` (`:2236-2242`, which iterates `Object.keys(K)` and also nukes `clc_channel`) cannot clear your journey mid-session. `hl-*` is the natural namespace and is uncontended.
- Wrap every read/write in try/catch: `Store` (`:96-132`) exists precisely because Safari Private throws on write, and `hl-address.js:270-278` documents a measured **unbreakable checkout loop** caused by trusting storage. Mirror the flag into a **cart attribute** the way `hl-address.js:279-287` and `hl-review.js:479-486` mirror the address into `_hl_addr`, if the journey must survive storage denial.

---

## 3. `cart.address.json` → WHAT `hl-address.js` ACTUALLY DOES WITH THE KLAVIYO SETTINGS

### 3.1 The wiring
`templates/cart.address.json:21-24` sets `klaviyo_list_id: "none"`, `klaviyo_public_key: "RwqmDP"`, `klaviyo_metric: "Started Checkout"`, `capture_on: true`. These land in the section's JSON config block at `sections/hl-address.liquid:33-40`:

```liquid
"capture": {
  "on": {{ s.capture_on | default: true | json }},
  "publicKey": {{ s.klaviyo_public_key | default: "" | json }},
  "listId": {{ s.klaviyo_list_id | default: "" | json }},
  "metric": {{ s.klaviyo_metric | default: "Started Checkout" | json }},
  "cartUrl": {{ shop.url | append: routes.cart_url | append: "?view=review" | json }}
}
```

`hl-address.js:23-26` parses it; `captureEmail()` (`:74-155`) is the only consumer, gated at `:76`:
```js
var cap = CFG.capture || {};
if (!cap.on || !cap.publicKey) return;
```

### 3.2 Exactly which Klaviyo APIs are called, and when

**Four outbound effects, in this order, all fire-and-forget:**

| # | API / call | File:line | Uses which setting |
|---|---|---|---|
| 1 | **`window.klaviyo.identify(who)`** — onsite JS SDK, not HTTP | `hl-address.js:80-96` (call at `:95`) | needs `publicKey` non-blank only as a gate; the SDK's own key comes from the Klaviyo **app embed** (`config/settings_data.json:108`) |
| 2 | **`window.klaviyo.track(cap.metric, payload)`** → falls back to **`window._learnq.push(['track', …])`** | `hl-address.js:120-126` (`:122` and `:124`) | **`klaviyo_metric` = `"Started Checkout"`** |
| 3 | **`POST https://a.klaviyo.com/client/subscriptions/?company_id=<publicKey>`**, header `revision: 2024-10-15` | `hl-address.js:133-145` | **`klaviyo_public_key` = `RwqmDP`**, **`klaviyo_list_id`** |
| 4 | `POST /cart/update.js` with `attributes: {Email, 'Marketing opt-in'}` | `hl-address.js:151-154` | none (Shopify) |

**Call #3 never runs on the live config.** `hl-address.js:130-131`:
```js
var list = (cap.listId || '').trim();
if (optedIn && list && list.toLowerCase() !== 'none') {
```
`cart.address.json:21` is `"none"` → the subscription POST is dead. The marketing tick is recorded only as the profile property `'Accepts Marketing'` at `hl-address.js:93`, exactly as documented in `sections/hl-address.liquid:165`.

**So on today's live settings, precisely TWO Klaviyo calls happen from the address page: an `identify` and a `track('Started Checkout')`.** Both via the onsite SDK, both requiring the Klaviyo app embed to be loaded.

### 3.3 WHEN — and the fire-twice mechanic

`captureEmail()` is invoked from **two call sites**:

1. **`hl-address.js:187`**, inside `tryContinue()` — on the **CONTINUE** button / Enter in the email field (`:192-195`). This is stage 1, before the address fields unlock. Deliberate: comment at `:55-57` — "the whole point of capturing here is the shopper who never reaches checkout."
2. **`hl-address.js:296`**, inside the form `submit` handler — on **SAVE ADDRESS**, re-reading the email from `localStorage` via `storedEmailValue()` (`:39-41`, `:295`).

The second pass is intentional enrichment (comment `:293-294`): the profile now has `$first_name/$last_name/$city/$region/$zip/$phone_number` from `hl-review-address` (`:83-91`), and the event carries the final cart.

**The de-dupe is `$event_id`, and it is fragile.** `hl-address.js:111-112`:
```js
var payload = {
  $event_id: String(cart.token || '') + '-' + String(cart.item_count || 0),
```
Klaviyo suppresses a repeat of the same metric with the same `$event_id`. So:
- **Same cart, same item count between CONTINUE and SAVE → one `Started Checkout`.** Correct today.
- **Item count changes → new `$event_id` → a SECOND `Started Checkout` for the same session.** This already happens if a shopper goes address → back to bag → adds something → returns to address.

**⚠️ This is the exact failure mode the BOGO quick-look creates.** A journey where the shopper adds a second product from inside the cart to complete Buy-1-Get-1-Free **changes `cart.item_count`**, which **changes `$event_id`**, which **defeats the de-dupe**. The cart `token` is stable across adds, so the token half of the id does not save you.

### 3.4 If email capture MOVES from the address page to the order-confirmation page

Everything below has to move with it, or the Klaviyo event stops firing exactly once.

**Must move (or the event breaks entirely):**
1. **The config block itself.** `capture.on/publicKey/listId/metric/cartUrl` exist only in `sections/hl-address.liquid:33-40`, fed from `templates/cart.address.json`. `sections/hl-review.liquid` has **no Klaviyo config and `assets/hl-review.js` contains zero Klaviyo code** (verified: `grep -rn -i klaviyo` matches `assets/hl-review.css` for form-hiding CSS only, never `hl-review.js`). A new `templates/cart.review.json` settings block + schema entries in `sections/hl-review.liquid` are required, mirroring `sections/hl-address.liquid:163-165`.
2. **`captureEmail()` itself** (`hl-address.js:74-155`) — all four steps. `hl-review.js` has no equivalent.
3. **The `cartSnapshot()` helper** (`hl-address.js:68-72`). `hl-review.js` has its own `cartJson()` (`:153-155`) which returns the same `/cart.js` shape — reuse that rather than adding a second fetch, because `hl-review.js:147-151` documents a measured reason to always read `/cart.js` and never a mutation response.
4. **The email source.** On the address page the email is in `emailEl.value` then `localStorage['hl-review-email']` (`hl-address.js:184`). `hl-review.js` already reads it back via `storedEmail()` (`:488-494`) with a cart-attribute fallback `mirroredEmail` from `cart.attributes.Email` (`:487`, `:777-779`). **Use `storedEmail()` — it already handles storage denial.**
5. **The consent split.** `identify` always, `subscribe` only on an explicit tick (`hl-address.js:59-66`, `:129-131`). The confirmation page has **no marketing checkbox today**; `marketingEl` (`hl-address.js:34`) and the `hl-review-optin` key (`:20`, `:185`, `:311`) must move too, or `optedIn` silently becomes `false` and `'Accepts Marketing'` is wrongly recorded as false for everyone.
6. **`'Last Checkout Step': 'Add New Address'`** (`hl-address.js:94`) — a hard-coded string. Leave it as-is and your Klaviyo segments will claim shoppers are on a page they never saw. Change it to the confirmation step's name.
7. **`CheckoutURL: cap.cartUrl`** (`hl-address.js:117`), currently `shop.url + /cart + ?view=review` (`sections/hl-address.liquid:39`). If capture moves *onto* `?view=review`, the abandonment email's deep link now points at the page the shopper was already on — correct, but verify it is what the flow's template expects.

**To keep it firing EXACTLY ONCE:**
8. **Fix `$event_id` so it does not move with the cart.** `cart.token + '-' + cart.item_count` (`hl-address.js:112`) is the whole de-dupe. Drop the `item_count` component, or replace the id with something stable for the journey (e.g. cart token + the session journey id from §2). Otherwise the BOGO add **guarantees** a duplicate `Started Checkout` per session — the cart *must* change on that page, that is the page's job.
9. **Decide the number of call sites.** Today: two (`:187` and `:296`), de-duped. A confirmation page that captures email **and** captures the shipping address **and** offers Shop Pay vs credit card has at least three plausible "capture now" moments. Each one calls `klaviyo.track` again; each one after a cart mutation is a fresh `$event_id`. **Collapse to a single `captureEmail()` call site**, or add an explicit in-page `var sent = false` guard — the current code has no such guard, it relies entirely on Klaviyo's server-side de-dupe.
10. **Do NOT leave the address page firing too.** `templates/cart.address.json:24` must flip `capture_on` to `false`, or `hl-address.js:76` still returns early only on a falsy `cap.on` — leave it `true` and you get the address-page event *plus* the confirmation-page event, two different `Last Checkout Step` values on one profile.
11. **`POST /cart/update.js {attributes:{Email,…}}`** (`hl-address.js:151-154`) must move with it — it is what puts the email on the order and on **Shopify's own abandoned checkout**. If it stays on a page the new journey skips, Shopify-side abandonment silently loses the email.
12. **The revision pin.** `hl-address.js:135` sends `revision: '2024-10-15'`. Only step #3 uses it, which is dead while `listId === 'none'`. If you enable a list on the confirmation page, note `celeste-capture.js:49-52` documents that `2024-10-15` **400s the whole request** when a `subscriptions` block is present. Match `celeste-capture.js`'s `2025-01-15` if you ever add consent to that POST.
13. **The final prefill handoff must not become a third capture.** `hl-review.js:722-770` `placeOrder()` already appends `checkout[email]` from `storedEmail()` (`:766-767`) and `location.replace('/checkout?' + p)` (`:768`). That is a **navigation, not an event** — it fires nothing. Keep it that way; do not add a `track` there, because Shopify's own Web Pixels fire `checkout_started` at that boundary (see §4.C).

---

## 4. BASELINE: EVERY ANALYTICS / PIXEL EVENT IN cart → address → review → checkout

### 4.A The route
`sections/hl-bag.liquid:2010` — bag footer CTA, `href="{{ routes.cart_url }}?view={{ s.checkout_step | default: 'address' }}"`. `checkout_step` is **not set** in `templates/cart.halara.json` or `templates/cart.json`, so it defaults to `address`. `checkout_route: "review"` (`templates/cart.halara.json:68`, `templates/cart.json:68`) selects that branch at `sections/hl-bag.liquid:2002`.

```
/cart (or /cart?view=halara)   templates/cart.json / cart.halara.json → hl-bag
   ↓  hl-bag.liquid:2010
/cart?view=address             templates/cart.address.json → hl-address
   ↓  hl-address.js:290 / :297  (CFG.next = "/cart?view=review")
/cart?view=review              templates/cart.review.json → hl-review
   ↓  hl-review.js:749 or :768
/checkout
```
(`/cart?view=hl-checkout` + `templates/cart.hl-checkout.json` is a **parallel, alternative** 2-step flow, not in this chain. It is explicitly analytics-free: `assets/hl-checkout.js:8` — "never sent to analytics or pixels".)

### 4.B In-theme events, in firing order

| # | Event | Fired by | file:line | Trigger |
|---|---|---|---|---|
| **1** | `justuno:cartsync` DOM event + **`ju4app('cartSync', payload)`** | `assets/justuno-cart-sync.js` | **`:64`** (`queue()('cartSync', payload)`), **`:66`** (`document.dispatchEvent(new CustomEvent('justuno:cartsync', {detail: payload}))`) | Initial load of **every page** (`:111`), on `pageshow` if `persisted` (`:112-114`), on `cart:updated` (`:82-86`), and on **any** `fetch`/XHR matching `/cart/(add|change|update|clear)` (`:89-108`, regex `:20`). Debounced 350 ms (`:71-78`), de-duped on payload signature (`:61-63`). |
| **2** | `cart:updated` (CustomEvent, `detail:{cart, source:'hl-bag'}`) | `assets/hl-bag.js` | **`:487`** | Every hl-bag cart mutation. This is what feeds event #1's path `:82`. |
| **3** | `hl:cart-added` (`detail:{variant}`) and `hl:cart-changed` | `assets/hl-quick.js` | **`:344`**, **`:345`** | Quick-view sheet add succeeds. Listened for at `assets/hl-drawer.js:134` / `:136`. **No pixel — internal UI plumbing only.** |
| **4** | `klaviyo.identify(who)` | `assets/hl-address.js` | **`:95`** | **CONTINUE** on the address page (via `tryContinue()` `:187`), **and again** on **SAVE ADDRESS** (`:296`). |
| **5** | **`klaviyo.track('Started Checkout', payload)`** — or `_learnq.push(['track', …])` | `assets/hl-address.js` | **`:122`** (fallback **`:124`**) | Same two triggers as #4, after `/cart.js` resolves (`:100`). De-duped on `$event_id` (`:112`). **Metric name from `templates/cart.address.json:23`.** |
| **6** | `POST /cart/update.js {attributes:{Email, 'Marketing opt-in'}}` | `assets/hl-address.js` | **`:151-154`** | Same two triggers. **Not a pixel, but it is the input to Shopify's abandoned-checkout email** — and it re-triggers event #1 via the mutation regex. |
| **7** | `POST /cart/update.js {attributes:{'Shipping name','Shipping address','_hl_addr'}}` | `assets/hl-address.js` | **`:279-287`** | SAVE ADDRESS. Re-triggers #1. |
| **8** | *(nothing)* on the **review / Order Confirmation** page | `assets/hl-review.js` | — | **Verified: `assets/hl-review.js` fires no Klaviyo, no pixel, no analytics event of any kind.** Its only outbound calls are `/cart/update.js` (`:136` via `post()`), `/cart.js` (`:154`), `/cart/shipping_rates.json` (`:417`), `/cart/add.js` (`:720`, `:725`). Every one of those **re-triggers event #1** through the justuno fetch wrapper. |
| **9** | `location.replace('/checkout?' + params)` / `location.assign('/checkout')` | `assets/hl-review.js` | **`:768`** (guest, with `checkout[shipping_address][*]` + `checkout[email]` at **`:766-767`**), **`:749`** (logged-in) | PLACE ORDER. **A navigation. Fires no theme event.** Hands control to Shopify. |

**Capture-suite events are NOT in this flow.** `celeste-capture.js`'s `klaviyoTrack` calls — `'Celeste Capture Signup'` (`:1293`, `:1901`, `:2002`), `'Celeste Capture Prize Added'` (`:1492`), `'Celeste Capture SMS Intent'` (`:1822`) — cannot fire on `/cart*` because `excludePaths` (`:603` of the snippet) suppresses the suite there. **Except:** inline forms bind unconditionally at `:2188`, so a `[data-clc-inline-form]` rendered on a cart template **would** fire `'Celeste Capture Signup'` from inside the flow. None of the `cart.*.json` templates render one today — **do not add one to the new cart.**

One capture-suite event **does** touch the cart from outside it: `grantProduct()` → `POST /cart/add.js` (`:1444-1448`) then `notifyCart()` (`:1512-1522`) which publishes **`Shopify.PubSub 'cartUpdate'`**, **`cart:refresh`**, **`cart:build`**, **`cart:updated`** and fires `klaviyoTrack('Celeste Capture Prize Added')` (`:1492`). That `cart:updated` is picked up by `justuno-cart-sync.js:82`, and the `/cart/add.js` is picked up by **both** `justuno-cart-sync.js:94` **and** `hl-drawer.js:150-153` — which **opens the drawer**. A wheel prize granted on a collection page therefore already pops the drawer.

### 4.C Out-of-theme pixels (the theme cannot double-fire these, but the new journey can confuse them)
`config/settings_data.json:91-146`, app embed blocks:

| App | Block | State | Line |
|---|---|---|---|
| Microsoft Clarity | `clarity_js` | **`"disabled": true`** | `:93-95` |
| Mida Replay & Heatmaps | `mida_recorder` | **enabled** | `:98-100` |
| Contentsquare Analytics | `csq_tag_snippet_script` | **enabled** | `:103-105` |
| **Klaviyo onsite embed** | `klaviyo-onsite-embed` | **enabled** | `:108-110` |
| Justuno | `star_rating` | enabled | `:113-115` |
| Mida Fraud/IP Blocker | `blocker-script` | enabled | `:118-120` |
| Subscriptions | app-embed | disabled | `:123-133` |
| **Triple Whale** | `triple_pixel_snippet` | **enabled** | `:136-138` |
| **TrueProfit** | `truepixel` | **enabled** | `:141-143` |

Notes that matter:
- **The Klaviyo app embed is what provides `window.klaviyo`.** Both `hl-address.js:80/:121` and `celeste-capture.js:425/:434` depend on it and silently no-op if it is absent (`celeste-capture.js:423-430` catches everything; comment `:417-420` confirms the embed is relied on). Turning it off kills the entire theme-side Klaviyo baseline with no error.
- **Triple Whale + Contentsquare + Mida are Web Pixels / app embeds.** They observe `/cart/*.js` and URL changes autonomously. The theme has no handle on them. **The new journey's risk is not double-firing them — it is that `/cart?view=…` query-string routing means Triple Whale and Contentsquare see four "pages" at the same path `/cart`.** That is already true today; the new confirmation route adds a fifth surface to the same path.
- **The theme actively suppresses Klaviyo's own overlay forms on Halara shells at ≤767px**: `layout/theme.liquid:86` (`<style id="hl-no-klaviyo">`, scoped by `hl_shell` at `:65`), plus `sections/hl-checkout.liquid:594-595`, `assets/hl-review.css:216-218`, `assets/hl-checkout.js:1046-1053`. `hl_templates` at `layout/theme.liquid:26` includes `review` and `address`. **The new `best-seller-clone` collection template will need a decision about whether it joins `hl_templates` — that flips Klaviyo form suppression on or off for it.**
- **Justuno cartSync is ON by default and not overridden.** `settings_data.json` contains **no** `justuno_*` keys, so `config/settings_schema.json` defaults apply: `justuno_enabled: true` (`:1236-1238`), `justuno_account_id: "52c3f9b0b6b24cfe817795a93ac9d946"` (`:1242-1244`), `justuno_standard_embed: false` (`:1248-1251`), `justuno_cart_sync: true` (`:1255-1257`). Rendered from `layout/theme.liquid:229` → `snippets/justuno-embed.liquid:23-25`. **`justuno-cart-sync.js` is live on every page.**

### 4.D The three things most likely to break or duplicate
1. **`justuno-cart-sync.js` monkey-patches `window.fetch` (`:89-97`) AND `XMLHttpRequest.prototype.open` (`:100-108`). `hl-drawer.js` monkey-patches the same two (`:145-157`, `:158-166`).** Both are load-order-dependent, both re-assign `window.fetch`, and `hl-drawer.js` has no `window.__` idempotence guard (`justuno-cart-sync.js:15-16` does: `window.__celesteJustunoCartSync`). A third wrapper for the new journey would be the **third** layer on `window.fetch`. **Add a named guard and wrap once.**
2. **Each cart mutation in the new BOGO quick-look fires `cartSync` (debounced 350 ms, signature-de-duped at `:61-63`).** The signature de-dupe protects you from identical repeats only; a genuine add produces a genuine second `cartSync`. That is correct behaviour — do **not** suppress it.
3. **`Started Checkout` `$event_id` (§3.3 item 8).** The single concrete duplication bug the new journey will introduce if nothing changes.

---

## 5. A/B TEST / VARIANT-ASSIGNMENT CODE

**There is none.** A grep across `*.js`, `*.liquid`, `*.json` for `ab_test|abtest|a/b|experiment|variant_assign|bucket|cohort|split.?test|holdout|treatment` returns **no implementation** — every hit is prose or an unrelated word:

- `assets/celeste-capture.js:156` — comment only: "lifted from Halara's `h_c_sub_ab` experiment". The *rule table* was ported; **the experiment was not.** What shipped is `entryChannel()`/`channelBlocks()` (`:164-191`), deterministic channel suppression, no randomisation.
- `assets/celeste-capture.js:2221` and `snippets/celeste-capture.liquid:92` — comments describing Halara's `h_l2_ab` cookie ("variant 1 is a 5s timer, variant 2 is a scroll-intent counter"). Both variants are **implemented as selectable modes**, not assigned: `armTimer()` (`:2036-2038`) and `armScroll()` (`:2054-2107`), chosen by `CFG.triggers.mode` — a **static config string**, `clc_trigger_mode = 'timer'` (`snippets/celeste-capture.liquid:95`, config `:541`). `celeste-capture.js:2224-2229`:
  ```js
  var mode = CFG.triggers.mode || 'timer';
  if (Store.get(K.firstPop)) { fire('returning-visitor'); }
  else {
    if (mode === 'timer' || mode === 'both') armTimer();
    if (mode === 'scroll' || mode === 'both') armScroll();
    if (CFG.triggers.exitIntent) armExit();
  }
  ```
  **No randomisation, no persisted bucket, no cookie.**
- `assets/hl-review.js:545` and `sections/hl-review.liquid:261` — "Measured: control $169.80, treatment $219.80, same basket." That is **prose recording a past manual measurement** of coupon-ladder pricing. No test code.
- `assets/hl-bag.js:385`, `:395`, `:1571`, `:1741` — "bucket" used for **coupon/offer grouping**, not assignment.
- `layout/theme.liquid:33`, `assets/hl-review.js:90`, `assets/hl-bag.js:656` etc. — "treatment" as in visual treatment.

**The only randomisation anywhere in the capture suite is prize selection**, and it is per-spin, not per-session: `pickPrize()` (`celeste-capture.js:1214-1227`) uses `Math.random() * total` over `weightOf()` (`:1208-1210`), plus `spinTo()`'s landing jitter `(Math.random() - 0.5) * step * 0.8` (`:607`). Nothing is persisted as an assignment; the *outcome* is persisted as `clc_prize` (`:1288`). Live weights make it deterministic anyway — `snippets/celeste-capture.liquid:568-573`: five prizes at `weight: 0`, one (`$55 coupon bundle`, code `FRE100`) at `weight: 100`.

### Implications for the new journey
- **Nothing to collide with.** No cookie namespace, no `_ab` / `_exp` key, no bucketing function to reuse or respect.
- **Nothing to reuse either.** You will build assignment from scratch. The `clc_channel` pattern (`celeste-capture.js:164-182`) is the closest working model in the codebase: sessionStorage, read-through cache, only persist a positive signal, wrap in try/catch.
- **`celeste-capture.js` must be told about the journey, or it will behave as a rival variant.** Concretely: a session that starts on `/collections/best-seller-clone` at ≤767px increments `clc_pv` (`:2195`) and, with `clc_trigger_mode = 'timer'` / `clc_delay_ms = 5000` (`snippets/celeste-capture.liquid:95-96`) and `clc_min_pv = 1` (`:98`), **the spin-wheel modal opens 5 seconds into the landing page of the new journey** — at z-index 92 (`celeste-capture.css:138`), scroll-locked (`celeste-capture.js:699-708`), with every sibling of `#clc-capture` set `inert` (`:721-735`). If the journey's drawer or quick-look is a sibling of `#clc-capture` in `<body>`, **`setInert(true)` will make it unclickable while the wheel is open.** The clean levers, in order of bluntness: add `/collections/best-seller-clone` to `excludePaths` (`snippets/celeste-capture.liquid:603`); or extend `suppressed()` (`:202-240`) with a journey check; or extend `eligible()` (`:2010-2033`).
- **`window.CelesteCapture.reset()` (`:2236-2242`) iterates `Object.keys(K)` and also removes `clc_channel`.** Keep the journey flag out of `K` and out of the `clc_*` prefix so QA resetting the popup does not eject a shopper from the journey mid-checkout.

---

## FILES READ IN FULL
- `C:/Users/keita/OneDrive/Desktop/Claude Code/halara-pipeline/theme_merged_sep28/assets/celeste-capture.js` (2253 lines)
- `.../assets/hl-address.js` (325 lines)
- `.../assets/justuno-cart-sync.js` (115 lines)
- `.../assets/hl-drawer.js` (167 lines)
- `.../snippets/gs-ping.liquid` (1 line — dead comment file)
- `.../layout/theme.liquid` (313 lines)
- `.../snippets/justuno-embed.liquid`, `.../templates/cart.address.json`
- `.../assets/celeste-capture.css` — header/z-index contract (`:1-31`), skin tokens (`:33-62`), teaser rail (`:878-888`), media queries (`:346`, `:1008`, `:1113`, `:1119`, `:1126`, `:1132`); no JS, no storage, no network in this file

## PARTIALLY READ (targeted)
`.../snippets/celeste-capture.liquid` (config + JSON block), `.../sections/hl-address.liquid` (config + schema), `.../assets/hl-review.js` (head, storage keys, `placeOrder`, fetch sites), `.../assets/hl-checkout.js` (head + transport), `.../assets/hl-quick.js` (add handler), `.../sections/hl-bag.liquid` (checkout footer), `.../config/settings_data.json` (app embeds), `.../config/settings_schema.json` (Justuno defaults), `.../snippets/hl-header.liquid` (`document.referrer` use).

**No file was edited.**