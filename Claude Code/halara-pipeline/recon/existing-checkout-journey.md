All paths below are relative to `C:/Users/keita/OneDrive/Desktop/Claude Code/halara-pipeline/theme_merged_sep28/`.

# 1. EXACT step order and hand-offs

**Live order (with the current template settings):**

```
/cart?view=halara  (templates/cart.halara.json → sections/hl-bag.liquid)
        │  CHECKOUT is an <a href>, not a form submit
        ▼
/cart?view=address (templates/cart.address.json → sections/hl-address.liquid)
        │  SAVE ADDRESS → localStorage write + /cart/update.js mirror → location.assign(CFG.next)
        ▼
/cart?view=review  (templates/cart.review.json → sections/hl-review.liquid)
        │  PLACE ORDER → location.replace('/checkout?checkout[...]=...')
        ▼
Shopify /checkout
```

**Hand-off 1 — bag → address.** `sections/hl-bag.liquid:2002-2013`:

```liquid
{%- if s.checkout_route == 'review' -%}
  <a class="hl-foot__checkout" href="{{ routes.cart_url }}?view={{ s.checkout_step | default: 'address' }}" data-hl-checkout-review>{{ s.checkout_label }} ({{ visible_count }})</a>
{%- else -%}
  <button type="submit" form="hl-bag-form-{{ section.id }}" name="checkout" value="1" class="hl-foot__checkout">{{ s.checkout_label }} ({{ visible_count }})</button>
{%- endif -%}
```

`data-hl-checkout-review` is a **dead hook** — `grep` across the whole theme finds it only at that one line; no JS reads it. The hand-off is a plain link, no JS involved.

The `direct` branch is a native Shopify cart-form submit to `POST /cart` with `name="checkout"`; the form is `sections/hl-bag.liquid:1353` (`<form action="{{ routes.cart_url }}" method="post" id="hl-bag-form-{{ section.id }}">`).

**`checkout_route` — every value.** Declared `sections/hl-bag.liquid:2823-2833`, `type: select`, `default: "review"`, exactly two options:
- `"direct"` — "Straight to Shopify checkout"
- `"review"` — "Order Confirmation step first"

Read in **exactly one place**: `sections/hl-bag.liquid:2002`. It is set to `"review"` in **both** `templates/cart.halara.json:68` and `templates/cart.json:68`. No JS reads it (`grep -rn "checkout_route\|checkoutRoute"` → only hl-bag.liquid:1999/2002/2825 and the two template JSONs).

**`checkout_step` — the second switch**, `sections/hl-bag.liquid:2812-2822`, `default: "address"`, options `"address"` / `"review"`. Read only at `sections/hl-bag.liquid:2010`. Neither `cart.halara.json` nor `cart.json` sets it, so the schema default applies → **CHECKOUT currently goes to `/cart?view=address`**, skipping nothing.

**Hand-off 2 — address → review.** `assets/hl-address.js:256-298`. On submit: collect all `input[name]` (`:260`), validate required set `['first_name','last_name','address1','zip','province','city']` (`:261-268`), write localStorage (`:278`), fire a `/cart/update.js` attribute mirror (`:279-287`), then:
- storage worked → `window.location.assign(CFG.next || '/cart?view=review')` (`:297`)
- storage denied → waits for the mirror then navigates (`:290`)

`CFG.next` comes from `sections/hl-address.liquid:31` (`{{ s.next_url | default: "/cart?view=review" }}`), set to `/cart?view=review` in `templates/cart.address.json:7`.

**Hand-off 3 — review → Shopify.** `assets/hl-review.js:742-769` (see §4).

**`sections/hl-checkout.liquid` / `templates/cart.hl-checkout.json` are ORPHANED from this journey.** Nothing links to `/cart?view=hl-checkout`. Its own config points *back* at the bag (`sections/hl-checkout.liquid:518` → `bag_url: "/cart?view=halara"`, used at `assets/hl-checkout.js:374` for the Back button only). It is a complete parallel two-step flow (address + confirm on one page, `history.pushState`, Storefront API `cartBuyerIdentityUpdate` + `cartDeliveryAddressesAdd`) that the current `checkout_step` values never reach.

---

# 2. How hl-review gets the shipping address

Two sources, localStorage first then a cart-attribute mirror. `assets/hl-review.js:472-486`:

```js
var mirroredAddress = null;
function storedAddress() {
  try {
    var raw = localStorage.getItem(ADDR_KEY);
    if (raw) return JSON.parse(raw);
  } catch (e) { /* storage denied; fall through to the mirror */ }
  return mirroredAddress;
}
function loadMirror() {
  return cartJson().then(function (cart) {
    var a = cart && cart.attributes && cart.attributes._hl_addr;
    ...
```

**Exact keys:**

| Key | Where written | Where read |
|---|---|---|
| `hl-review-address` (localStorage, JSON of the whole form) | `assets/hl-address.js:18` (`ADDR_KEY`), written `:278` | `assets/hl-review.js:18` (`ADDR_KEY`), read `:474` |
| `hl-review-email` (localStorage, plain string) | `assets/hl-address.js:20` (`EMAIL_KEY`), written `:184` | `assets/hl-review.js:490` (**string literal, not a shared const**) |
| `hl-review-optin` (localStorage, `'1'`/`'0'`) | `assets/hl-address.js:20-21` (`OPTIN_KEY`), written `:185` | only re-read by hl-address itself, `:311` |
| `hl-coupon-claimed-at` (localStorage, ms timestamp) | `assets/hl-bag.js:660` | `assets/hl-review.js:93` (`CLAIM_KEY`), read `:96` |
| `hl-review-coupon-off` (**sessionStorage**, `'1'`) | `assets/hl-review.js:309` (`OPTOUT_KEY`), written `:392` | `:311` |
| `hl-coupon-optout` (sessionStorage) | `assets/hl-bag.js:857` | `assets/hl-bag.js:850` |

**Cart attributes** (the storage-denied fallback), written `assets/hl-address.js:279-287`:

```js
body: JSON.stringify({ attributes: {
  'Shipping name': ((a.first_name || '') + ' ' + (a.last_name || '')).trim(),
  'Shipping address': [a.address1, a.address2, a.city, a.province, a.zip, a.country]
    .filter(Boolean).join(', '),
  '_hl_addr': JSON.stringify(a)
} })
```

and `assets/hl-address.js:151-154` writes `Email` + `Marketing opt-in`:

```js
body: JSON.stringify({ attributes: { Email: email, 'Marketing opt-in': optedIn ? 'yes' : 'no' } })
```

`_hl_addr` → read `assets/hl-review.js:481`. `Email` → read `assets/hl-review.js:776` (`mirroredEmail = (c && c.attributes && c.attributes.Email) || ''`). Also `_hl_coupon_claimed` (`assets/hl-bag.js:661`, read `assets/hl-review.js:99`).

**Note the two-step handling for logged-in shoppers**: `assets/hl-review.js:401-408` `currentAddress()` returns the *rendered* hidden inputs instead when `LOGGED_IN` — `sections/hl-review.liquid:185-187` (`data-hl-addr-zip` / `-country` / `-province` from `customer.default_address`). No localStorage at all on that path.

---

# 3. Does hl-review have email/address inputs? — **No. Display-only.**

Guest branch, `sections/hl-review.liquid:188-204` — verbatim:

```liquid
{%- else -%}
  {%- comment -%}
    The address is COLLECTED on its own step now (templates/cart.address.json), which is how the
    reference does it. This page only reads it back and offers a way to change it. The inline
    form that used to live here is gone: two places to edit one address is two places for them
    to disagree, and the gated email capture only exists on the dedicated step.
  {%- endcomment -%}
  <div class="hl-rv__addr-view" data-hl-addr-view hidden>
    <p class="hl-rv__addr-name" data-hl-addr-summary-name></p>
    <p class="hl-rv__addr-lines" data-hl-addr-summary-lines></p>
    <p class="hl-rv__addr-email" data-hl-addr-summary-email></p>
    <a class="hl-rv__chev" href="{{ routes.cart_url }}?view=address" aria-label="Edit address">&#8250;</a>
  </div>
  <a class="hl-rv__btn hl-rv__btn--ghost" data-hl-addr-add href="{{ routes.cart_url }}?view=address">
    {{ s.address_add | default: '+ Add a shipping address' }}
  </a>
{%- endif -%}
```

All three are empty `<p>` elements filled by `assets/hl-review.js:496-515` `renderAddressSummary()`; the email is `textContent`-only at `:512` (`if (e) e.textContent = storedEmail();`).

**The only `<input>` elements in the whole section are:**
- `sections/hl-review.liquid:185-187` — three `type="hidden"` (logged-in zip/country/province)
- `sections/hl-review.liquid:219` — `<input type="radio" name="hl-pay" value="card" checked data-hl-pay>`
- `sections/hl-review.liquid:249` — the coupon code text field (`data-hl-cp-field`)
- shipping radios `name="hl-ship"`, injected by JS at `assets/hl-review.js:437`

There is **no email field, no name field, no address field** on this page. `address_note` exists in the schema (`sections/hl-review.liquid:378`, default "Your email is collected at the next step…") but is **never rendered** — dead setting.

Also note `s.trust_1`..`trust_3` (`sections/hl-review.liquid:148-169`) are *not* in `templates/cart.review.json`, so schema defaults (`:381-386`) apply and the trust rows **do** render.

---

# 4. Final hand-off to Shopify checkout

`assets/hl-review.js:742-769`, quoted in full:

```js
function placeOrder() {
    /* Measured 2026-09-26, fresh checkout session, back to back:
         POST body to /cart with checkout[shipping_address][...]  -> fields arrive EMPTY
         GET /checkout?checkout[shipping_address][...]            -> fields prefill
       Only the query string works. So: location.replace(), which keeps it out of browser history,
       and only for a guest — a signed-in shopper's address is already on their Shopify account and
       prefills with nothing passed from here. */
    if (LOGGED_IN) { window.location.assign('/checkout'); return; }
    var a = currentAddress();
    if (!a || !a.zip) {
      // Nothing to hand over. Send them to the step that collects it rather than failing quietly.
      window.location.assign('/cart?view=address');
      return;
    }
    var p = new URLSearchParams();
    var map = {
      first_name: a.first_name, last_name: a.last_name, address1: a.address1,
      address2: a.address2, city: a.city, province: a.province, zip: a.zip,
      country: a.country || 'United States', phone: a.phone
    };
    Object.keys(map).forEach(function (k) {
      if (map[k]) p.append('checkout[shipping_address][' + k + ']', map[k]);
    });
    // The email the shopper gave on the address step, so Shopify has somewhere to send the receipt.
    var em = storedEmail();
    if (em) p.append('checkout[email]', em);
    window.location.replace('/checkout?' + p.toString());
  }
```

Bound at `assets/hl-review.js:807-808` to `[data-hl-rv-place]` (the PLACE ORDER button, `sections/hl-review.liquid:356`).

So: **GET query-string params on `/checkout`, via `location.replace()`**. Not `/cart/update.js`, not a POST, not cart attributes (the attributes written by hl-address are only a *read-back* mirror for this page, plus admin visibility — they are not the prefill mechanism). `/cart/update.js` is used on this page only for the coupon (`assets/hl-review.js:277, 300, 361, 372, 393`), the claim mirror (`:107`) and the gift reconcile (`:708, 720, 725`).

The shipping-method radio is **not** written back to the cart at all — `bindShipping()` (`assets/hl-review.js:453-460`) only sets `state.shipping` and repaints the total. Contrast `sections/hl-review.liquid:18-19`, which claims it "is a preference recorded on the cart" — that write does not exist in the file.

By comparison, the orphaned `hl-checkout` route uses a completely different mechanism — `assets/hl-checkout.js:1036-1038`:

```js
setHandover('', '');   // round 7/10: hand-over and removal list are both done with; never an attribute on the order
const url = state.checkoutUrl || cfg.checkoutUrl || '/checkout';
location.assign(url);
```

i.e. Storefront `cart.checkoutUrl` after `cartBuyerIdentityUpdate` + `cartDeliveryAddressesAdd`.

---

# 5. Payment options rendered on hl-review

`sections/hl-review.liquid:215-240`, verbatim:

```liquid
{%- comment -%} ---------- 3. PAYMENT METHOD ---------- {%- endcomment -%}
<section class="hl-rv__card" aria-labelledby="hl-rv-pay">
  <h2 class="hl-rv__h2" id="hl-rv-pay">{{ s.payment_title | default: 'Payment Method' }}</h2>
  <label class="hl-rv__opt">
    <input type="radio" name="hl-pay" value="card" checked data-hl-pay>
    <span class="hl-rv__opt-main">
      <span class="hl-rv__opt-name">{{ s.payment_card | default: 'Credit/Debit Card' }}</span>
      <span class="hl-rv__cards">
        {%- for t in shop.enabled_payment_types limit: 8 -%}
          {{ t | payment_type_svg_tag: class: 'hl-rv__card-ico' }}
        {%- endfor -%}
      </span>
    </span>
  </label>
  {%- comment -%}
    The only payment controls on this page that genuinely transact. {{ form | payment_button }} is
    Shopify's own dynamic checkout button, so Apple Pay / PayPal / Shop Pay open their real sheets.
    Card details are never collected here and never could be — that page is Shopify's.
  {%- endcomment -%}
  <div class="hl-rv__express" data-hl-express>
    {%- form 'cart', cart -%}
      {{ form | payment_button }}
    {%- endform -%}
  </div>
  <p class="hl-rv__note">{{ s.payment_note | default: 'Card details are entered securely on the next step.' }}</p>
</section>
```

**What is real and what is not:**

- **`Credit/Debit Card` radio — NOT real.** `data-hl-pay` has **no listener anywhere** (`grep "data-hl-pay"` in `assets/hl-review.js` → zero hits). It is a styled radio with no effect; the card logos beside it are decorative `payment_type_svg_tag` output.
- **Shop Pay — REAL, but not a distinct option.** There is no Shop Pay button *per se*. `{{ form | payment_button }}` inside `{%- form 'cart', cart -%}` (`:235-237`) is Shopify's **accelerated/dynamic checkout button block**, which renders whatever the merchant enabled and ordered in Settings → Payments (Shop Pay, PayPal, Apple Pay, Google Pay, Amazon Pay…). Those are genuine Shopify buttons and do open the real payment sheets. But it is one opaque container (`.hl-rv__express`, styled `assets/hl-review.css:81` as `display: grid; gap: 8px`) — the theme cannot address "Shop Pay" individually, cannot label it, and cannot reorder it. **There is no `shopify-payment-button` selector anywhere in `assets/hl-review.css`.**
- **Nothing else.** No PayPal link, no Klarna/Afterpay row, no gift-card entry (the Gift Card card at `:317-321` is a sentence only: `<p class="hl-rv__note">{{ s.giftcard_note | default: 'Gift card codes are redeemed on the next step.' }}</p>`).
- **`PLACE ORDER` (`:356`) does not place an order** — it is `placeOrder()` from §4, a navigation to `/checkout`.

`sections/hl-checkout.liquid:455-459` renders payment as **logos only** (`{{ pay_items }}`, built `:144-151`) with no accelerated button at all.

---

# 6. Free-shipping threshold and progress bars

**Four independent configurations of "75", none of them shared:**

| # | Setting | Location | Value | Consumed by |
|---|---|---|---|---|
| 1 | `free_shipping_threshold` (hl-bag section setting) | `templates/cart.halara.json:54`, `templates/cart.json:54`; schema `sections/hl-bag.liquid:2252-2258` | 75 | `sections/hl-bag.liquid:30` → `threshold`; the tip row at `:1292-1304`; the gold banner's `[amt]` at `:1261,1287` |
| 2 | `free_shipping_threshold` (hl-review section setting) | `templates/cart.review.json:12`; schema `sections/hl-review.liquid:394` | 75 | `sections/hl-review.liquid:36` → `free_ship` → config `"freeShip"` at `:102` → `assets/hl-review.js:123` `FREE_SHIP` — **assigned and never used again**. Dead. |
| 3 | `settings.shipping_bar_threshold` (global) | `config/settings_data.json:61-64` (`shipping_bar_enabled: true`, `threshold: 75`) | 75 | `sections/cart-drawer.liquid:90-113`, `sections/main-cart.liquid:89-112`, `sections/announcement-bar.liquid:88-100`, `layout/theme.liquid:207-212` (`MasterThemeConfig.shipping`) |
| 4 | `settings.cart_progress_shipping_threshold` (global) | schema `config/settings_schema.json:960-966`, default 75 | 75 but **`cart_progress_shipping_enabled` is absent from `config/settings_data.json`** → schema default `false` (`settings_schema.json:954-959`) → **renders nothing** |

Plus hardcoded copies: `templates/cart.hl-checkout.json:23` ("Free standard shipping over $75") and `layout/theme.liquid:241` (`var GIFT_MIN = 14900;`).

**Is there a progress bar in the bag/cart today?** No — not on any Halara surface.

- `sections/hl-bag.liquid:1292-1304` renders a **text row only**, no bar:

```liquid
{%- comment -%} Free-shipping row {%- endcomment -%}
<a class="hl-tip-row" href="{{ s.tip_row_url | default: routes.all_products_collection_url }}">
  <svg class="hl-tip-row__icon" …/>
  <span class="hl-tip-row__text">
    {%- if visible_count > 0 and remaining <= 0 -%}
      {{ s.shipping_met_text }}
    {%- else -%}
      {%- assign remaining_money = remaining | money_without_trailing_zeros -%}
      {%- assign remaining_html = '<b class="hl-ship-amt">' | append: remaining_money | append: '</b>' -%}
      {{ s.shipping_away_text | replace: '[amount]', remaining_html }}
    {%- endif -%}
  </span>
  {{ chevron }}
</a>
```

`remaining = threshold | minus: threshold_base` where `threshold_base = cart.items_subtotal_price` (`sections/hl-bag.liquid:678-679`). Defaults: "Buy [amount] more to enjoy FREE STANDARD SHIPPING!" / "Yay! You've earned free shipping!" (`:2263, :2269`). A sibling gift-countdown row of the same class sits at `:1322-1336`.
- `sections/hl-review.liquid` has no bar and no text row.
- `sections/hl-checkout.liquid` has none either.

**`snippets/cart-progress-meter.liquid` — what it does, exactly.**

Takes no params; reads `settings` (global theme settings) and `cart` (`:24-25`, documented `:13-16`). Three things:

1. **Line 56, unconditional** — a cart-wide screen-reader announcer, the only part that always renders:
   `<div class="visually-hidden" data-cart-live-region role="status" aria-live="polite" data-live-template="{{ live_template | escape }}"></div>` (template from `'sections.cart.live_update' | t` at `:41`).
2. **Shipping mode** (`:60-99`), gated on `settings.cart_progress_shipping_enabled` (`:28`). Computes `shipping_remaining = threshold*100 − cart.total_price`, clamped at 0; `shipping_percent = cart.total_price*100.0 / threshold_cents`, capped at 100; threshold 0 ⇒ percent 100 / remaining 0 (`:64-83`). Renders a message (`cart_progress_shipping_success_text` or `…progress_text` with `[amount]` substituted) plus `<div class="progress"><div class="progress__fill" style="--progress: {{ shipping_percent }}%;"></div></div>` (`:95-97`). **Note: it measures `cart.total_price` (post-discount), whereas hl-bag measures `cart.items_subtotal_price`.**
3. **Bundle-quantity mode** (`:101-198`), gated on `settings.cart_progress_bundle_enabled`. Milestone "hats", a `cart-bundle-progress-bar-fill` sized by `item_count / (milestone_count × qty_per_milestone)`, per-milestone dots with `.active`, and up to 5 merchant notes (`cart_progress_bundle_note_1..5`, `'none'` is the blank sentinel).

Plus a `{% stylesheet %}` block (`:202+`) and a `{% javascript %}` block ending `:484-485` that does optimistic per-line price/subtotal recomputation on `quantity:change` and `[data-cart-remove]` clicks — note this JS is **global once rendered**, not scoped to the meter.

**Which sections render it — exactly two:**
- `sections/cart-drawer.liquid:127` — `{% render 'cart-progress-meter' %}` (and that whole section is wrapped in `{%- unless gs_cd_scope -%}` at `:36`, i.e. it only exists where gs-cd-scope says `theme`)
- `sections/main-cart.liquid:87` — used only by `templates/cart.purple-legacy.json` (`main` section type `main-cart`)

**Neither of those renders on any Halara cart surface.** With both progress modes disabled in `settings_data.json`, the snippet emits only the aria-live div today.

---

# 7. Every scope switch (template suffix / URL decides behaviour)

### 7a. `snippets/gs-cd-scope.liquid` — which drawer owns the bag (23 lines, whole logic)

```liquid
{%- liquid
  assign gs_cd_key = template.name | append: '.' | append: template.suffix
  case gs_cd_key
    when 'cart.halara', 'collection.canvas-sidebar', 'collection.hl-bestsellers', 'collection.offer', 'product.buy-2-get-1-free'
      echo 'theme'
    when 'product.true-classic'
      echo 'none'
    else
      echo 'gs'
  endcase
-%}
```

Three outputs: `gs` → `sections/gs-cart-drawer.liquid` renders; `theme` → `sections/cart-drawer.liquid` renders; `none` → neither (the template ships its own, `sections/tc-cart-drawer.liquid`).

Consumers — exactly two, and they read it inverted so they can never both fire:
- `sections/gs-cart-drawer.liquid:21-32` — `assign gs_cd_scope = false; if gs_cd_scope_word == 'gs' … {%- if gs_cd_scope -%}`
- `sections/cart-drawer.liquid:29-36` — `assign gs_cd_scope = true; if gs_cd_scope_word == 'theme' → false; {%- unless gs_cd_scope -%}`

**Critical for the new journey:** the `when` list is hardcoded and matches on `template.name + '.' + template.suffix`. A new collection template (e.g. `collection.best-seller-clone`) falls to `else → 'gs'`, so **`gs-cart-drawer` renders on it and `cart-drawer` does not**. Also note `cart.address` and `cart.review` and `cart.hl-checkout` all fall to `'gs'` — the gs drawer is in the document on the address and confirmation pages, and is only *visually* suppressed (see 7d).

### 7b. `layout/theme.liquid` — the Halara shell, by suffix and page type

- `:26` — `{%- assign hl_templates = 'buy-2-get-1-free,canvas-sidebar,hl-bestsellers,offer,halara,hl-checkout,review,address' | split: ',' -%}` — the suffix allow-list.
- `:52` — `hl_bare_pages` = `index,search,page,policy,blog,article,404,list-collections,password,customers/*` (by `request.page_type`).
- `:55-64` — `hl_shell = true` if suffix ∈ `hl_templates`, **or** page_type ∈ `hl_bare_pages` (also sets `hl_layout_header`), **or** `request.page_type == 'cart'` (unconditional, `:62-64`).
- `:65-87` — when `hl_shell`: `<meta name="theme-color" content="#ffffff">`, `<style id="hl-first-paint">html:not(.hl-no-hdr) .shopify-section-group-header-group{display:none!important}html:not(.hl-no-hdr) body{background:#fff}</style>`, `<style id="hl-no-klaviyo">` (mobile-only Klaviyo suppression), and a `DOMContentLoaded` guard that adds `.hl-no-hdr` unless `.hl-hdr, .hl-rv` is present.
- `:180` — `{%- if hl_layout_header -%}{%- render 'hl-header' -%}{%- endif -%}` — and `hl-header` is what loads `hl-chrome.css`, which is what hides the other two drawers (`:38-40` comment).
- `:155` — unrelated: `{%- if template.suffix contains 'vuori' -%}` loads the whole Vuori PDP bundle.
- `:236-281` — the **free-gift sweeper**, guarded by DOM not URL: `if (document.querySelector('[data-hl-bag-root], [data-hl-co]')) return;` (`:247`). Hardcoded `GIFT_MIN = 14900` (`:241`). Reloads only when `location.pathname.indexOf('/cart') === 0 && !location.search` (`:272`) — i.e. it deliberately never reloads a `?view=` surface.
- `:289` — `{%- render 'hl-bag-router' -%}`, unconditional on every page.
- `:308-310` — `{%- unless request.page_type == 'cart' -%}{%- section 'hl-drawer' -%}{%- endunless -%}` — the drawer exists everywhere except `/cart` (any `?view=`).

### 7c. `snippets/hl-bag-router.liquid` — URL rewriting + Ajax add scope

- `:54-55` — `const BAG_URL = {{ routes.cart_url | append: '?view=halara' | json }}; window.HL_BAG_URL = BAG_URL;`
- `:60-67` `isCartLink()` — matches `[data-cart-toggle]`, or any same-origin `href` whose pathname matches `/\/cart\/?$/` **and** has no `view` search param. Capture-phase click listener at `:68-75` does `e.preventDefault(); e.stopImmediatePropagation(); location.href = BAG_URL;`
- `:126-128` `inScope(form)` — the Ajax add-to-cart hijack fires only for forms matching `form.closest('.shopify-section.shopdev, [data-hl-bag-scope]')` with an action matching `/\/cart\/add/`. Capture-phase `click` (`:149-155`) and `submit` (`:156-161`) both `stopImmediatePropagation()`.
- Self-guard `:52-53` — `if (window.__hlBagRouter) return;`
- Emits `cart:updated` (`:115`), `product:added` (`:138`), `hl:pdp:added` (`:120`); listens for `hl:bag:added` (`:124`).

### 7d. CSS-level scope switches (attribute/class, not URL)

- `assets/hl-chrome.css:25-29` — `body:has(.hl-hdr) cart-drawer, body:has(.hl-hdr) #CartDrawer, body:has(.hl-hdr) .gs-cd-section, body:has(.hl-hdr) .gs-cart-drawer { display: none !important; }`
- `assets/hl-review.css:207-218` — `body:has(.hl-rv)` sets `background:#F2F2F2`, hides `.shopify-section-group-header-group`, the footer group, `.gs-cd-section`, `cart-drawer`, `#CartDrawer`, and Klaviyo forms. **`hl-address.liquid:49` deliberately carries `class="hl-rv hl-ad"`** so it inherits that shell (documented `sections/hl-address.liquid:12-15`); renaming `hl-rv` puts the lavender shell back.
- `sections/hl-bag.liquid:2220-2226` — `body:has(hl-bag)` hides the footer group *except* the one containing `gs-cart-drawer`, and sets `background:#F7F8FA`.
- `sections/hl-checkout.liquid:23-24` — `.hl-co__step[data-hl-gated="1"]` greys the address form while the email gate is up.

### 7e. Runtime URL switches inside JS

- `assets/hl-checkout.js:21` — `const TEST = new URLSearchParams(location.search).get('hl_test') === '1';` — relaxes only the email-required and phone-required checks (`:186, :192`).
- `assets/hl-checkout.js:339-344` `stepUrl()` — `?step=confirm` toggles step B; `:1088-1094` strips it on boot so a reload always lands on step A.
- `assets/hl-drawer.js` + `sections/hl-drawer.liquid:39` — `"view": {{ section.settings.cart_view | default: 'halara' }}`; the drawer fetches `/cart?view=<view>&sections=main` and lifts `[data-hl-bag-root]` out of it.

---

# Implications for the "best-seller-clone" build (recon notes, no changes made)

1. **Nothing in the theme keys off entry point or session origin today.** Every switch above is per-request (`template.suffix`, `request.page_type`, URL params) or per-element (`[data-hl-bag-scope]`, `body:has(.hl-rv)`). There is **no** session/origin flag anywhere — no cookie, no sessionStorage key, no cart attribute that records "this session started at collection X". That flag does not exist and must be created; nothing currently reads one, so adding it cannot change existing behaviour by itself.
2. **`snippets/gs-cd-scope.liquid:16` is a hardcoded `when` list.** A new `collection.best-seller-clone` suffix falls through to `'gs'`, so the reference gs drawer renders and `sections/cart-drawer.liquid` does not. Note `templates/collection.hl-bestsellers.json` already exists and *is* in that list.
3. **`layout/theme.liquid:26` `hl_templates`** is a second hardcoded suffix list; a new suffix not added there gets the lavender store shell and no pre-paint suppression.
4. **The drawer already exists and already contains hl-bag** — `sections/hl-drawer.liquid` (rendered `layout/theme.liquid:308-310` on every non-cart page) fetches `/cart?view=halara` and lifts `[data-hl-bag-root]`. It is already sitewide, so "drawer on add-to-cart only for clone sessions" means *suppressing* it elsewhere, not adding it.
5. **No progress bar exists on any Halara surface.** `snippets/cart-progress-meter.liquid` is wired only to `sections/cart-drawer.liquid:127` and `sections/main-cart.liquid:87`, and both its modes are off in `config/settings_data.json`. The bag has a text row (`sections/hl-bag.liquid:1292-1304`) built on `cart.items_subtotal_price`; the meter uses `cart.total_price`. Reusing the meter inside hl-bag would silently change the basis.
6. **The quick-look machinery already exists**: `assets/hl-quick.js` + `sections/hl-quick-data.liquid` (fetched as `/products/<handle>?section_id=hl-quick-data`), loaded by both `sections/hl-bag.liquid:24-25` and `sections/hl-drawer.liquid:25,65`, with full colour/size pickers. It is currently triggered by the `recs_quick_add` "+" on More-To-Love cards (`sections/hl-bag.liquid:2101`).
7. **The confirmation page is the natural home for email + address capture**, but has zero input fields today (§3) and hands off by query string (§4). Adding email/address fields there duplicates `sections/hl-address.liquid` — the existing code comment at `sections/hl-review.liquid:189-193` explicitly warns that two editors for one address is the defect they removed. The `checkout_step` select (`sections/hl-bag.liquid:2812-2822`) already has a `"review"` option that skips the address page, so a clone-only route could flip it without touching the default path.
8. **Shop Pay cannot be rendered as a distinct labelled choice from Liquid** — `{{ form | payment_button }}` (`sections/hl-review.liquid:236`) is one opaque block, and `assets/hl-review.css` has no `shopify-payment-button` rule to target its children.
9. **Cross-surface coupling to watch when adding a clone-only path:** `assets/hl-bag.js:725-740` `bootCoupon()` *strips* CELESTE codes off the cart on every bag load (because `coupon_apply_in_bag` defaults false, `sections/hl-bag.liquid:2200`), and `assets/hl-review.js:314-327` `autoApply()` re-attaches them. Six localStorage/sessionStorage keys (§2) and five cart attributes (`Email`, `Marketing opt-in`, `Shipping name`, `Shipping address`, `_hl_addr`, `_hl_coupon_claimed`) are shared across the three pages and are all global — none is namespaced per journey.