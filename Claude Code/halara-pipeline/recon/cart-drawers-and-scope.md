ROOT = `C:/Users/keita/OneDrive/Desktop/Claude Code/halara-pipeline/theme_merged_sep28`
All `path:line` below are relative to ROOT unless written out in full.

---

# 1. Every cart-drawer implementation, and where each is active

## 1a. The five real implementations

| # | Implementation | Element / id | Where rendered | CSS / JS |
|---|---|---|---|---|
| 1 | **GS mini-bag** — `sections/gs-cart-drawer.liquid` | `<gs-cart-drawer id="GsCartDrawer" class="gs-cd">` (`sections/gs-cart-drawer.liquid:106-135`), section wrapper class `gs-cd-section` (`:502`) | `sections/footer-group.json` entry `"gs-cart-drawer"` → every page that renders `{% sections 'footer-group' %}` (`layout/theme.liquid:191`). Markup gated by `{%- if gs_cd_scope -%}` at `:32`, `{%- endif -%}` at `:496` | `assets/gs-cart-drawer.css`, `assets/gs-cart-drawer.js` (`:33-34`) |
| 2 | **Theme default drawer** — `sections/cart-drawer.liquid` | `<cart-drawer id="CartDrawer" class="drawer cart-drawer">` (`:63`), section class `cart-drawer-section` (`:874`) | `footer-group.json` entry `"cart-drawer"`. Markup gated by `{%- unless gs_cd_scope -%}` at `:36` | theme.js `Drawers` + the section's own `{% javascript %}` block (`:715-868`) |
| 3 | **Halara drawer (hl-drawer)** — `sections/hl-drawer.liquid` | `<hl-drawer data-hl-drawer>` + `<dialog class="hl-dw" data-hl-dw-dialog>` (`:35-63`) | **`layout/theme.liquid:308-310`**: `{%- unless request.page_type == 'cart' -%}{%- section 'hl-drawer' -%}{%- endunless -%}` — i.e. **every template except `page_type == cart`**, unconditionally, with no scope test at all | `assets/hl-drawer.css`, `assets/hl-drawer.js` (`hl-drawer.liquid:24,66`); also loads `hl-bag.css`, `hl-bag.js`, `hl-quick.css`, `hl-quick.js` (`:23-26,65`) |
| 4 | **True Classic bag** — `sections/tc-cart-drawer.liquid` | `<tc-cart-drawer>` + `<dialog data-tc-cart-dialog>` (`:20-43`) | `templates/product.true-classic.json` only, section key `"bag"`. `enabled_on: {templates:["product"]}` (`:50`) | `assets/tc-cart.css`, `assets/tc-cart.js` (`:17-18`) |
| 5 | **Halara full-page bag** — `sections/hl-bag.liquid` | `<hl-bag … data-hl-bag-root>` (`:1202`) | `templates/cart.halara.json` (`main` → `hl-bag`). Not a drawer, but it is the body that hl-drawer injects | `assets/hl-bag.css`, `assets/hl-bag.js`, `assets/hl-quick.*` (`:23-26`) |

## 1b. Two inert / non-cart drawers (do not count, but exist)

- **`snippets/pp-cart-drawer-v1-0-0.liquid`** (Pagepilot) — reached only from `snippets/pp-blocks-v1-0-0.liquid:24`, itself only from `snippets/main-product-blocks.liquid:42`, and only for a block of type `pp_cart_drawer`. A second inline copy lives at `sections/shopdev-halara-legging-product-page-new.liquid:2085-2103` behind `{%- if block.type == 'pp_cart_drawer' -%}`. **No template in the theme declares a `pp_cart_drawer` block** (checked every `templates/*.json`), so this markup never renders. Dead path.
- **`sections/quick-view-drawer.liquid`** — in `footer-group.json`, but it is a product quick-view, not a cart.

## 1c. `snippets/gs-cd-scope.liquid` — exact branch table

The key is `template.name + '.' + template.suffix` (`snippets/gs-cd-scope.liquid:14`). `case` at `:15-22`:

**→ `theme`** (renders `sections/cart-drawer.liquid`, suppresses `gs-cart-drawer`) — exactly 5 keys (`:16`):
- `cart.halara` → `templates/cart.halara.json`
- `collection.canvas-sidebar` → `templates/collection.canvas-sidebar.json`
- `collection.hl-bestsellers` → `templates/collection.hl-bestsellers.json`
- `collection.offer` → `templates/collection.offer.json`
- `product.buy-2-get-1-free` → `templates/product.buy-2-get-1-free.json`

**→ `none`** (neither renders) — exactly 1 key (`:18`):
- `product.true-classic` → `templates/product.true-classic.json` (its own `tc-cart-drawer`)

**→ `gs`** (else, `:20-21`) — **every other template in the theme**:
`404.` · `article.` · `blog.` · `cart.` (`cart.json`) · `cart.address` · `cart.hl-checkout` · `cart.purple-legacy` · `cart.review` · `collection.` · `collection.apparel` · `collection.bundle` · `collection.editorial` · `collection.gs-plp` · `collection.gs-plp-shop` · `customers/account.` `customers/activate_account.` `customers/addresses.` `customers/login.` `customers/order.` `customers/register.` `customers/reset_password.` · `index.` · `index.ecomposer` · `index.slideshow` · `list-collections.` · `page.` + `page.{about,advertorial,bundle,compare,contact,design-led,editorial,faq,lookbook,quiz,retention,reviews,size-guide,subscription-landing,wholesale}` · `password.` · `product.` · `product.{amazon-bra,amazon-bundles,amazon-socks,amazon-true-classic,apparel,buy-2-get-3-free,gift,gs-pdp,lulu-dupe,quick-view,single-product,subscription,vuori-with-true-classic}` · `search.`

Two exceptions that bypass the whole question:
- `templates/gift_card.liquid:1` = `{% layout none %}` → no footer-group, no hl-drawer, no router.
- `templates/product.quick-view.json` has `"layout": false` → fragment only, no drawers.

Consumer logic (they agree by construction):
- `sections/gs-cart-drawer.liquid:21-31` — `gs_cd_scope = true` only when word == `gs`.
- `sections/cart-drawer.liquid:29-36` — `gs_cd_scope = true`; set `false` when word == `theme`; then `{%- unless gs_cd_scope -%}`. So `none` renders **neither**.

## 1d. THE CRITICAL OVERRIDE: `gs-cd-scope` is not the effective answer any more

Two things added after gs-cd-scope was written invalidate it as "which drawer opens":

**(i) `assets/hl-chrome.css:25-29` removes the other two entirely** on any page carrying `.hl-hdr`:
```
body:has(.hl-hdr) cart-drawer,
body:has(.hl-hdr) #CartDrawer,
body:has(.hl-hdr) .drawer__panel,
body:has(.hl-hdr) .gs-cd-section,
body:has(.hl-hdr) .gs-cart-drawer { display: none !important; }
```
`hl-chrome.css` is loaded by `snippets/hl-header.liquid:204`. `hl-header` is rendered from: `layout/theme.liquid:180` (for `hl_bare_pages`), `sections/halara-style-collection-grid.liquid:23`, `sections/hl-bag.liquid:1200`, `snippets/hl-pdp-parity.liquid:10` (from `sections/shopdev-halara-legging-product-page-new.liquid:3045`).

`hl_bare_pages` = `layout/theme.liquid:52` → `index, search, page, policy, blog, article, 404, list-collections, password, customers/*` (matched on `request.page_type`, `:58-61`). **`collection` and `product` are NOT in that list.**

**(ii) hl-drawer is rendered on every non-cart page** (`layout/theme.liquid:308-310`), with no scope test.

**Net effective state per page type:**

| Page | gs-cd-scope says | hl-header present? | Drawers actually live |
|---|---|---|---|
| `index`, `search`, `page`, `blog`, `article`, `404`, `list-collections`, `customers/*`, `password` | `gs` | yes (layout:180) | **hl-drawer only** (gs-cd + theme drawer display:none'd) |
| `collection.json` / `collection.apparel` / `collection.bundle` / `collection.editorial` / `collection.gs-plp*` | `gs` | **no** | **gs-cd AND hl-drawer both live and both open on add** |
| `product.json` and all `gs`-branch product suffixes except the shopdev ones | `gs` | **no** | **gs-cd AND hl-drawer both live** |
| `collection.canvas-sidebar` / `collection.hl-bestsellers` / `collection.offer` | `theme` | yes (grid:23) | theme `<cart-drawer>` rendered but `display:none` → **hl-drawer only** |
| `product.buy-2-get-1-free` | `theme` | yes (hl-pdp-parity) | theme drawer hidden → **hl-drawer only**, plus the router's "Check Your Cart" bar |
| `product.true-classic` | `none` | no | **tc-cart-drawer AND hl-drawer** both live |
| `cart.*` (`page_type == cart`) | varies | yes | **no hl-drawer** (excluded at `:308`); on `cart.halara` the theme drawer renders but is hidden by hl-chrome |

That "two drawers on a plain collection/product page" case is real: `settings.cart_type` is `"drawer"` (`config/settings_data.json:58`), so `assets/theme.js:329-331` and `:2685-2691` dispatch `cart-drawer:open`, which `assets/gs-cart-drawer.js:71` and `assets/hl-drawer.js:135` **both** listen to. Both are `<dialog>.showModal()` — you get two stacked modals.

---

# 2. Does `hl-drawer` already render the FULL Halara cart v2 by fetching `/cart?view=halara`? — **YES**

Confirmed from code:

- The drawer ships **empty**: `sections/hl-drawer.liquid:59` is just `<div class="hl-dw__scroll" data-hl-dw-scroll></div>`.
- URL built at `assets/hl-drawer.js:47`:
  `function cartUrl() { return (cfg.cartUrl || '/cart') + '?view=' + (cfg.view || 'halara'); }`
  `cfg` comes from `[data-hl-drawer-config]` (`hl-drawer.liquid:36-46`): `cartUrl = routes.cart_url`, `view = section.settings.cart_view | default: 'halara'`.
- `fill()` at `assets/hl-drawer.js:70-99`: `fetch(cartUrl())` → full HTML → `DOMParser` → `doc.querySelector('[data-hl-bag-root]')` (`:83`) → `scroll.appendChild(document.importNode(bag, true))` (`:88`). `[data-hl-bag-root]` is the `<hl-bag>` element itself (`sections/hl-bag.liquid:1202`), so the adopted node **upgrades as a real `<hl-bag>` custom element** and `assets/hl-bag.js` binds it — offers, gift ladder, coupon strip, steppers, footer, and the `[data-hl-quick]` "+" buttons (`sections/hl-bag.liquid:2120`) all come with it.
- Section-Rendering-API shortcut is explicitly unavailable — measured and documented at `assets/hl-drawer.js:9-14` (`?sections=main` returns `{"main":null}`; full page ≈374 KB).
- CSS/JS for the injected bag are loaded by the drawer section itself (`hl-drawer.liquid:23-26,65`) precisely because `hl-bag.liquid` only runs on `/cart` (comment `:14-22`).

**Where it is rendered:** `layout/theme.liquid:309`, via `{%- section 'hl-drawer' -%}` — **layout-level, not per-section, not per-template**. Guard: `{%- unless request.page_type == 'cart' -%}` (`:308`). There is a second runtime guard in `assets/hl-drawer.js:49-53` (`isCartPage()`: `[data-hl-bag-root]` present, or `/\/cart(\/|$|\?)/` on `pathname + search`) and `open()` returns immediately if true (`:105`).

**Settings actually in force:** `config/settings_data.json` has no `current.sections` entries (empty), so the static section uses schema defaults → `height_pct = 85` (`hl-drawer.liquid:76`), i.e. `--hl-sheet-h: 85dvh`, even though every comment says 75%. Geometry: full-width bottom sheet, `inset: auto 0 0 0` (`assets/hl-drawer.css:20-34`), panel slides on `translateY` (`:40-49`).

**Two bugs in the drawer, worth knowing before you build on it:**
1. `assets/hl-drawer.js:89` reads `doc.querySelector('[data-hl-cart-count]')`. **That attribute exists nowhere in the theme** (only reference in the whole tree is that line). So `setCount(null)` always runs → the drawer's title count `[data-hl-dw-count]` (`hl-drawer.liquid:54`) is permanently blank. The real count attribute in the fetched document is `data-hl-count` (`snippets/hl-header.liquid:109,111,126,128`).
2. `assets/hl-quick.js:31` needs `[data-hl-quick-config]`. **That element is never rendered anywhere.** `cfg()` always returns `{}` → `root()` = `/`, money format default `${{amount}}`, default strings. The quick-view sheet still works (adds at `hl-quick.js:334`), it just runs unconfigured.

---

# 3. `snippets/hl-bag-router.liquid` — who renders it, with what mode, and the minimum change

## Who renders it

| Caller | Mode |
|---|---|
| `layout/theme.liquid:289` — `{%- render 'hl-bag-router' -%}` | **no mode param** (global, every page that uses theme.liquid) |
| `sections/halara-style-collection-grid.liquid:3626` | `mode: 'collection'` |
| `sections/shopdev-halara-legging-product-page-new.liquid:3044` | `mode: 'pdp'` |

`mode` is **read by nobody** — stated in the snippet's own header comment at `snippets/hl-bag-router.liquid:12-14`; there is no `{{ mode }}` / `{% if mode %}` anywhere in the file. It is purely documentation today.

Double render is safe for JS (`window.__hlBagRouter` guard, `:52-53`) but **the markup renders twice** on `product.buy-2-get-1-free` and the three Halara collection templates (`:16-30` + `:31-49` style block). `document.querySelector('[data-hl-check-cart]')` at `:56` binds the first one in DOM order — the section's copy, since `content_for_layout` (`layout/theme.liquid:183`) precedes `:289`.

## What it actually does

- **Cart-link hijack**, `window` capture phase, `:68-75`: any `a[href]` whose pathname matches `/\/cart\/?$/` with no `?view=`, or any `[data-cart-toggle]` → `e.preventDefault(); e.stopImmediatePropagation(); location.href = '/cart?view=halara'`. `window` capture fires before `document` capture, which is why it beats `assets/gs-cart-drawer.js:76` (`onDocumentClick`, document capture, `:143-149`) and `assets/theme.js:2685`.
- **Add-to-cart hijack**, scope test at `:126-128`:
  ```js
  const inScope = (form) => form instanceof HTMLFormElement
    && !!form.closest('.shopify-section.shopdev, [data-hl-bag-scope]')
    && /\/cart\/add/.test(form.getAttribute('action') || '');
  ```
  Bound on `window` capture for both `click` (`:149-155`) and `submit` (`:156-161`), each calling `stopImmediatePropagation()`.
  - `.shopify-section.shopdev` → only `sections/shopdev-halara-legging-product-page-new.liquid` (its schema `"class":"shopdev shopdev-halara-legging-product-page-new"`, `:3047`) → only `templates/product.buy-2-get-1-free.json`.
  - **`[data-hl-bag-scope]` is rendered by no file in the theme** (grep hits only the two comments: `layout/theme.liquid:287`, `snippets/hl-bag-router.liquid:6`, and the test itself at `:127`). It is a **ready-made, unused hook.**
- `addForm` (`:130-147`) → `fetch('/cart/add.js')` → dispatch `product:added` (`:138`) → `afterAdd(false)` (`:139`).
- `afterAdd` (`:110-121`) → `GET /cart.js` → `bumpBadges()` (`:87-91`, animation only, **no number written** — see §5) → dispatch `cart:updated {cart, source:'hl-bag-router'}` (`:115`) → `showBar(autoHide)` (`:102-109`) → dispatch `hl:pdp:added` (`:120`).
- `hl:bag:added` listener (`:124`) → `afterAdd(true)` (6 s auto-hide, `:108`).
- `showBar` un-hides `[data-hl-check-cart]` (`:16-30`), a fixed bar at `z-index:55` sitting above `.pp-sticky-atc.visible` (`positionBar`, `:77-81`) and reserving `body.paddingBottom` (`reserve`, `:94-97`).

## "INSTEAD of opening a drawer" is **no longer true** — the drawer already opens too

This is the single most important finding for your build. `assets/hl-drawer.js:145-157` monkey-patches `window.fetch`:
```js
var ADD = /\/cart\/add(\.js)?(\?|$)/;            // :141
window.fetch = function (input, init) { … if (ADD.test(target)) p.then(res => res && res.ok && setTimeout(()=>open({}),0)) … }
```
plus an `XMLHttpRequest.prototype.open` wrapper (`:158-166`).

The router calls the bare global `fetch('/cart/add.js', …)` at `:135`. That identifier resolves at **call time**, and `assets/hl-drawer.js` (deferred, loaded from `sections/hl-drawer.liquid:66`) has already replaced `window.fetch` by then. Same for the collection grid's own `fetch('/cart/add.js')` at `sections/halara-style-collection-grid.liquid:3349`.

⇒ On `product.buy-2-get-1-free` today, an add produces **both** the "Check Your Cart" bar **and** the hl-drawer sliding up. The router's `stopImmediatePropagation()` does nothing to stop it, because hl-drawer registers no click/submit handler at all — only the fetch/XHR wrapper. (`layout/theme.liquid:291-301` documents the additive merge but not this interaction.)

## Exact minimum change for a scoped session to get the drawer instead of the bar

Everything you need already exists; **no new scope selector is required on the PDP**, only a session flag and two guards.

1. **Set the flag once, on entry.** Nothing in the theme does this yet (§4). Detect the `best-seller-clone` collection server-side (e.g. in the collection section, or a tiny snippet rendered from `layout/theme.liquid` near `:289`) and write one new `sessionStorage` key. Read it into a class/flag at the top of `<body>` so the rest is synchronous.

2. **Suppress the bar for scoped sessions — one guard, inside `showBar`.** `snippets/hl-bag-router.liquid:102-109` is the only place the bar becomes visible (`:141` is the error path — keep that one, it is the only surface for an add failure). An early `return` in `showBar` when the flag is set leaves the whole rest of the router intact: the cart-link hijack (`:68-75`), the badge bump (`:87-91`), the `cart:updated` dispatch (`:115`), and `hl:pdp:added` (`:120`, consumed by `snippets/hl-pdp-parity.liquid:173`) all keep working byte-for-byte for unscoped traffic. Also null out `reserve()`'s `body.paddingBottom` side-effect (`:94-97`) by keeping `bar.hidden === true`, which it does automatically.

3. **The drawer needs no change to open** — the `window.fetch` wrapper at `assets/hl-drawer.js:150-153` already fires on the router's own add. If you prefer an explicit signal instead of relying on the monkey-patch, dispatch `hl:cart-added` from `afterAdd` (already listened at `assets/hl-drawer.js:134`, and it accepts `detail.message` for the snack).

4. **Gate the drawer OFF for unscoped traffic.** This is the part that protects "all other traffic keeps existing behaviour byte-for-byte", and today it is **broken in the opposite direction**: hl-drawer opens on every non-cart page for everybody (`layout/theme.liquid:308-310`). Two options:
   - Liquid: wrap `{%- section 'hl-drawer' -%}` in the scope condition, so unscoped pages don't even load `hl-drawer.js` / `hl-bag.js` / `hl-quick.js` (the `hl-drawer.liquid:23-26,65-66` asset tags). This also removes the current double-modal on plain `collection.json` / `product.json` pages, and removes the `window.fetch` / `XMLHttpRequest.prototype.open` patches from unscoped pages — a strict behaviour restoration, but it *is* a change to unscoped traffic, so it must be a deliberate decision.
   - JS-only: early-return in `assets/hl-drawer.js:104-116` `open()` when the flag is absent. Cheaper, but leaves the fetch/XHR patches and ~4 extra asset requests on every page.

5. **Do not touch** `assets/hl-chrome.css:25-29` or `snippets/gs-cd-scope.liquid` — they already keep gs-cd and the theme drawer out of the way on every page where `hl-header` renders. On the new collection you will get `hl-header` automatically only if the template uses `sections/halara-style-collection-grid.liquid` (`:23`); if it uses any other collection section, gs-cd will be live alongside hl-drawer (see §1d).

---

# 4. Existing session-persistent scoping mechanisms

**There is NO journey/entry-point scoping mechanism for the cart anywhere in this theme.** Nothing remembers "where this session started" for cart purposes. The single existing entry-classifier is Klaviyo-popup suppression, not cart:

- `assets/celeste-capture.js:164-183` — `CHANNEL_KEY = 'clc_channel'`, `sessionStorage`, classified from `utm_source` / `utm_medium` (`:170-176`), only persisted when the signal is real (`:179-181`), "sticky per tab, not per visit" (`:162-163`). Cleared on Reset at `:2239-2241`. This is the closest existing prior art and the pattern to copy.
- `snippets/hl-header.liquid:419-422` uses `document.referrer` for the back button only — not persisted.
- No `document.cookie` writes anywhere. The only read is `assets/celeste-capture.js:252`, inside `smsRegionBlocked()`, where the cookie jar is used as a geo haystack.

## Key-name registry — do not collide

### `sessionStorage`
| Key | Owner |
|---|---|
| `clc_channel` | `assets/celeste-capture.js:164` |
| `hl-coupon-optout` | `assets/hl-bag.js:850,857,861,763` |
| `hl-review-coupon-off` | `assets/hl-review.js:309` (`OPTOUT_KEY`) |
| `celesteProtectionDeclined` | `sections/cart-drawer.liquid:721` |
| `celeste-rotation-<sectionId>` | `assets/bundle-builder.js:145,433,445` |
| *(unnamed timer key)* | `assets/bundle-builder.js:724-731` |

### `localStorage`
| Key | Owner |
|---|---|
| `clc_email_subscribed`, `clc_sms_subscribed`, `clc_email_closed`, `clc_email_close_n`, `clc_sms_closed`, `clc_teaser_email_off`, `clc_teaser_sms_off`, `clc_pv`, `clc_prize`, `clc_email`, `clc_first_pop`, `clc_killed`, `clc_sms_killed`, `clc_prize_deadline`, `clc_prize_in_bag`, `clc_first_seen`, `clc_sms_mo_failed` | `assets/celeste-capture.js:134-152` (`K` map) |
| `gs-wishlist` | `assets/gs-cart-drawer.js:16`, `assets/gs-ui.js:34`, `assets/gs-purchase.js:1322` |
| `gs-review-votes` | `assets/gs-reviews.js:11` |
| `hl-review-address` | `assets/hl-address.js:18`, `assets/hl-review.js:18` |
| `hl-review-email` | `assets/hl-address.js:19`, `assets/hl-review.js:490` |
| `hl-review-optin` | `assets/hl-address.js:20` |
| `hl-coupon-claimed-at` | `assets/hl-bag.js:648,660`; `assets/hl-review.js:93` |
| `gridColumnViews` | `assets/collection.js:35` |
| `__sf-prod-countdown-evergreen` | `assets/foxkit-flashsale-countdown.js:9` |
| `pdp-size-unit` | `assets/pdp-size-guide.js:23` |
| `minimog-recently-viewed` | `assets/recently-viewed-products.js:142` |
| `celeste:recently-viewed` | `sections/recently-viewed.liquid:179` |
| `celeste-bundle:<shop>:<sectionId>` | `sections/bundle-builder.liquid:1551` |
| `celesteReviewsState:<path>:<sectionId>` | `sections/celeste-product-reviews.liquid:3263` |
| `newLuckyWheel_isFirstPop` | third-party, referenced `assets/celeste-capture.js:2220` |

### Cart attributes (`/cart/update.js` → `attributes`)
| Attribute | Written | Read |
|---|---|---|
| `_gs_protection_declined` | `assets/gs-cart-drawer.js:448`, `assets/hl-bag.js:877` | `sections/gs-cart-drawer.liquid:132,158`, `sections/hl-bag.liquid:994` |
| `_hl_coupon_claimed` | `assets/hl-bag.js:661`, `assets/hl-review.js:107` | `assets/hl-review.js:99` |
| `_hl_addr` | (address step) | `assets/hl-review.js:481` |
| `_hl_code` | legacy, writer deleted (`assets/hl-bag.js:45-49`) | `sections/cart-drawer.liquid:271`, `sections/gs-cart-drawer.liquid:446`, `sections/hl-checkout.liquid:526`, `sections/main-cart.liquid:183`, `snippets/tc-cart-body.liquid:154` |
| `_hl_code_off` | — | `sections/hl-checkout.liquid:528` |
| `_hl_coupon_expires`, `_hl_gift_declined` | referenced in comments/settings only | — |

### Line-item properties
`_celeste_bundle` — grouping key, `snippets/cart-bundle-group.liquid`, `snippets/tc-cart-pack.liquid`, `sections/tc-cart-drawer.liquid:6`.

**Safe new namespace:** nothing uses `hl-journey*`, `hl-scope*`, `hl-bsc*`, or the cart attribute `_hl_journey` / `_hl_scope`. Note that `hl-*` in sessionStorage is already a live prefix (`hl-coupon-optout`), so pick a distinct suffix rather than a bare `hl-scope`.

---

# 5. The header bag icon and count — "ONE badge writer"

## Markup
`snippets/hl-header.liquid` renders four variants of the bag control (mobile inert / mobile link / desktop inert / desktop link):
- `:109` inert `<span class="hl-hdr__btn hl-hdr__bag" role="img">` + `<span class="hl-hdr__count" data-hl-count>` — used when `page == 'bag'`
- `:111` `<a class="hl-hdr__btn hl-hdr__bag" href="{{ routes.cart_url }}" data-cart-toggle aria-label="Bag, N items">` + `[data-hl-count]`
- `:126`, `:128` — the desktop pair

Server-side count at `:32-37`: sum of `item.quantity` for every line **except** `requires_shipping == false`. So the free gift counts, shipping protection does not (comment `:27-31`).

CSS: `.hl-hdr__count` `:237-241` + `:328`; `.is-empty { display: none }` at `:241`.

## The "ONE badge writer" rule
Declared at `snippets/hl-bag-router.liquid:82-86`:
> *"Round 13 (C42) - ONE badge writer. … The number is now hl-header's alone; this keeps only the bump animation."*

**Owner: `snippets/hl-header.liquid:489-495`**, a `document`-level `cart:updated` listener:
```js
const n = cart.items.filter(i => i.requires_shipping !== false).reduce((s,i)=>s+i.quantity, 0);   // :492
document.querySelectorAll('.hl-hdr__count').forEach(el => { el.textContent = n; el.classList.toggle('is-empty', n===0); });  // :493
document.querySelectorAll('.hl-hdr__bag[aria-label]').forEach(el => el.setAttribute('aria-label', `Bag, ${n} items`));       // :494
```
It selects by **class `.hl-hdr__count`**, so it only ever writes Halara badges.

`snippets/hl-bag-router.liquid:87-91` (`bumpBadges`) now writes **no number** — it only toggles the `hl-bag-bump` class on `[data-hl-count], [data-cart-count], .cart-count-bubble, .cl-bag__count` (keyframes at `:47-48`).

## The other badge writers (non-Halara markup, still live)
They all target `[data-cart-count]`, which the Halara header never renders — so the "one writer" invariant holds per-surface, not globally:
- `assets/theme.js:2658-2668` — `CartBadge`, writes `cart.item_count` (raw, includes protection).
- `assets/gs-cart-drawer.js:180-192` — `syncBadge()`, writes `state().itemCount` from `[data-gs-cd-state]` (`sections/gs-cart-drawer.liquid:158`, protection-excluded) and rewrites `[data-cart-toggle]` aria-labels.
- `assets/gs-purchase.js:257`
- `sections/halara-style-collection-grid.liquid:3310-3313` — writes `[data-cart-count], .cart-count, .m-cart-count-bubble, .sf-cart-count` and toggles `.hidden` (a different class from `.is-empty`).
- `assets/pill-header.js:256-258` — *reads* `.header__cart-count,[data-cart-count],.cart-count-bubble` and mirrors it.
- Celeste header markup: `sections/header-celeste.liquid:163` `.cl-bag__count[data-cart-count]`; theme header: `sections/header.liquid:320`.

**Click behaviour:** `[data-cart-toggle]` is caught first by `snippets/hl-bag-router.liquid:63,68-75` (window capture) → hard navigation to `/cart?view=halara`. It never reaches `assets/theme.js:2685-2691` or `assets/gs-cart-drawer.js:143-149`. **The header bag icon does not open the hl-drawer today** — it navigates. If the new journey wants the bag icon to open the drawer for scoped sessions, that is a third change in `hl-bag-router.liquid:68-75`.

---

# 6. Every cart-mutation event: dispatchers and listeners

## `cart-drawer:open` (the universal "open the bag" signal)
**Dispatched by:** `assets/theme.js:330` (`CartStore.add`, when `cartType==='drawer'`) · `assets/theme.js:2689` (`[data-cart-toggle]` click) · `assets/gs-purchase.js:265` · `assets/gs-ui.js:396` · `assets/gs-cart-drawer.js:814` (`window.GsCartDrawer.open()`) · `assets/pill-header.js:227` · `assets/tc-pdp.js:848`
**Listened by:** `assets/gs-cart-drawer.js:71` · **`assets/hl-drawer.js:135`** · `assets/tc-cart.js:40` · `assets/theme.js:393` (Drawers; removed `:479`)

## `cart:updated` (the broadcast; detail `{cart, action?, source?, added?}`)
**Dispatched by:** `assets/theme.js:215` (`CartStore.emit`, incl. `action:'init'` at `:2683`) · `assets/gs-cart-drawer.js:304` (`source:'gs-cart-drawer'`) · `assets/gs-purchase.js:261` · `assets/gs-ui.js:425` · `assets/hl-bag.js:487` (`source:'hl-bag'`) · **`snippets/hl-bag-router.liquid:115` (`source:'hl-bag-router'`)** · `assets/tc-cart.js:186` (`source:'tc-cart'`) · `assets/tc-pdp.js:838,845` · `assets/celeste-capture.js:1526` (on `documentElement`, bubbles) · `sections/halara-style-collection-grid.liquid:3314` · `sections/amz-quick-view.liquid:502` · `sections/pdp-cross-sell-tabs.liquid:1371` · `sections/shopdev-halara-legging-product-page-new.liquid:2973`
**Listened by:** `assets/theme.js:549` (shipping-bar), `:2526` (Toast/PriceSync), `:2660` (CartBadge) · `assets/gs-cart-drawer.js:73` (`onCartUpdated`, `:238-245`) and `:806` (lone-protection cleanup) · **`snippets/hl-header.liquid:489` (the badge writer)** · `assets/celeste-header.js:205` · `assets/justuno-cart-sync.js:82` · `assets/pill-header.js:296` · `assets/pdp-quickview.js:270` · `assets/tc-cart.js:41` · `sections/cart-drawer.liquid:794` · `sections/quick-view-drawer.liquid:287` · `snippets/cart-progress-meter.liquid:392`

## `hl:cart-added`
**Dispatched by:** `assets/hl-quick.js:344` (quick-shop sheet add), `detail:{variant:id}` — **only dispatcher**
**Listened by:** `assets/hl-drawer.js:134` → `open(detail)`; `detail.message` becomes the snack (`:112-115`)

## `hl:cart-changed`
**Dispatched by:** `assets/hl-quick.js:345` — only dispatcher
**Listened by:** `assets/hl-drawer.js:136` → `if (dlg.open) fill()` (re-fetches, does not open)

## `hl:bag:added`
**Dispatched by:** `sections/halara-style-collection-grid.liquid:3360`, `detail:{variantId, quantity}` — only dispatcher
**Listened by:** `snippets/hl-bag-router.liquid:124` → `afterAdd(true)` (bar with 6 s auto-hide)

## `hl:pdp:added`
**Dispatched by:** `snippets/hl-bag-router.liquid:120` — only dispatcher
**Listened by:** `snippets/hl-pdp-parity.liquid:173` → `setTimeout(switchToOfferTab, 120)`

## `product:added`
**Dispatched by:** `snippets/hl-bag-router.liquid:138` (`detail:{item}`) · `sections/pdp-cross-sell-tabs.liquid:1372`
**Listened by:** *nothing in the theme.* Free name for new wiring.

## `sections:rendered`
**Dispatched by:** `assets/theme.js:257` (after `applySections`) · `assets/gs-purchase.js:249` · `assets/gs-ui.js:389`
**Listened by:** `assets/gs-cart-drawer.js:72` (sets `lastSwap`, `afterRender()`) · `assets/theme.js:413` (focus-trap rebuild)

## `cart:error`
**Dispatched by:** `assets/theme.js:221`
**Listened by:** `assets/theme.js:2525` (Toast)

## `cart:refresh` / `cart:open` / `cart:build` — dispatch-only, no listeners
- `cart:refresh`: `assets/celeste-capture.js:1524`, `sections/pdp-cross-sell-tabs.liquid:1370,1373`, `sections/shopdev-halara-legging-product-page-new.liquid:2973`
- `cart:open`: `sections/shopdev-halara-legging-product-page-new.liquid:2973` (behind `data-open-cart`, `:1754`)
- `cart:build`: `assets/celeste-capture.js:1525`
The `assets/celeste-capture.js:1515` comment says outright that `cart:refresh` is only ever dispatched, never listened for.

## Non-event add detection (matters more than any event here)
- **`window.fetch` wrapper** — `assets/hl-drawer.js:141,145-157`, regex `/\/cart\/add(\.js)?(\?|$)/`, opens the drawer on any `res.ok`.
- **`XMLHttpRequest.prototype.open` wrapper** — `assets/hl-drawer.js:158-166`, same regex.
- `assets/justuno-cart-sync.js:10` also wraps `fetch`/`XHR` (dispatches `justuno:cartsync` at `:66`, no listener).

## Other cart-adjacent events (complete, for collision avoidance)
`tc:colour` · `tc:quick-done` (`assets/tc-pdp.js:850` → `assets/tc-cart.js:50`) · `gs:wishlist:change` (`assets/gs-ui.js` → `assets/gs-cart-drawer.js:74`) · `gs:toast` · `gs:sheet:open` / `gs:sheet:close` · `gs:gallery:index` · `justuno:cartsync` · `bundle:change` / `bundle:checkout` / `bundle:checkout-open` · `pdp-sheet:open` / `pdp-sheet:close` · `pdp-reviews:render` · `collection:rerendered` · `card-swatch:select` · `variant:change` / `variant:changed` · `selling-plan:change` · `quantity:change` · `product-form:state` · `reel:open`

---

# Files read in full
- `C:/Users/keita/OneDrive/Desktop/Claude Code/halara-pipeline/theme_merged_sep28/snippets/gs-cd-scope.liquid`
- `.../sections/hl-drawer.liquid`
- `.../assets/hl-drawer.js`
- `.../assets/hl-drawer.css`
- `.../snippets/hl-bag-router.liquid`
- `.../snippets/hl-bag-icon.liquid` (unrelated to the bag icon — it is the trust-row line-icon set: headset/shield/package/lock/truck; the header bag glyph is `hl_icon_bag` inside `snippets/hl-header.liquid`)
- `.../sections/tc-cart-drawer.liquid`
- `.../assets/hl-chrome.css`
- `.../layout/theme.liquid`
- `.../sections/footer-group.json`

Read in the parts that matter: `.../sections/gs-cart-drawer.liquid`, `.../sections/cart-drawer.liquid`, `.../assets/gs-cart-drawer.js`, `.../snippets/hl-header.liquid`, `.../assets/hl-bag.js`, `.../assets/hl-quick.js`, `.../assets/theme.js`, `.../sections/hl-bag.liquid`, `.../sections/halara-style-collection-grid.liquid`, `.../assets/celeste-capture.js`.

No file was modified.