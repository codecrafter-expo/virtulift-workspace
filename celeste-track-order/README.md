# Celeste L'Amour — /pages/track-order build

Built 2026-09-30. Staged on theme **146001920051** ("MERGED Sep 28 — MAIN + Halara cart v2 + capture"), **not published**.

Preview: `https://celestelamour.com/pages/track-order?preview_theme_id=146001920051`

> A `?preview_theme_id=` visit pins your whole browser session to that theme.
> An empty param does not clear it — use "Exit preview" in the bar, and check
> `Shopify.theme.role` before trusting any later "is this live?" check.

---

## What was actually wrong

The page `track-order` carries `templateSuffix = tracking`, but **no `templates/page.tracking.*` file
has ever existed in the live theme**. The page body is also empty. So Shopify had nothing to render and
the URL returned a blank page with only stray cart markup. Customers could not track orders at all.

## Files added (8, all new — no existing theme file is modified)

| File | Purpose |
|---|---|
| `assets/cl-track.css` | Shared palette + primitives for all cl-track-* sections |
| `snippets/cl-track-icon.liquid` | Inline SVG icon set |
| `sections/cl-track-hero.liquid` | Block 1 — hero + tracking-number lookup + result card |
| `sections/cl-track-orders.liquid` | Block 2 — signed-in order list / passwordless sign-in |
| `sections/cl-track-journey.liquid` | Block 3 — order journey + "no tracking number" callout |
| `sections/cl-track-windows.liquid` | Block 4 — delivery windows table |
| `sections/cl-track-faq.liquid` | Block 5 — FAQ accordion + FAQPage JSON-LD + support |
| `templates/page.tracking.json` | Wires the blocks together |

`main-page` is included in the template and set to `show_title: false`. It self-hides when the page body
is blank, but it **must stay** — Shopify will not list a `page.<suffix>.json` template in the admin theme
dropdown at all unless that template contains the `main-page` section.

---

## Design system: matched to the live collection + product pages

Every value in `assets/cl-track.css` was read off the rendered MAIN theme (146022301747) with
`getComputedStyle`, not chosen by eye.

| Token | Value | Where it came from |
|---|---|---|
| page background | `#FFFFFF` | collection + PDP body |
| alt band | `#F6F6F6` | PDP surface (x14) |
| text | `#333333` | dominant text colour (x322) |
| strong text | `#121212` | x301 |
| muted | `#666666` | x32 |
| rules | `#DDDDDD` | dominant border (x176) |
| **action green** | **`#244317`** | PLP "Load More" **and** PDP "+ ADD TO BAG" (x47 as text) |
| alert | `#B40A0A` | PDP sale/urgency |
| radii | 4px / 12px / 999px | ATC / cards / pills |

Fonts are the theme's own, already loaded on page templates (verified with `document.fonts.check`):
headings `"DM Sans", Mukta`, UI `Mukta`, body `Karla`, and the primary button `Figtree 800 uppercase` —
a deliberate copy of the PDP Add To Bag control. **Verified: the primary button computes to an exact
match of `+ ADD TO BAG`** (`rgb(36,67,23)`, `#fff`, `4px`, Figtree 800, uppercase, 52px).

Cards are flat — 1px `#DDDDDD`, 12px radius, no shadow — because that is what the live theme does.

Monospace is kept for the tracking number itself. It is a code to read back and compare character by
character, so legibility wins there; every other control uses the theme's fonts.

### No purple

The theme's ten colour schemes are **all** purple (accent `#6a4c93`, button `#5b3e86`, lavender
`#f4f1f8`, violet ink `#1c1226`), and the same values are hardcoded as fallbacks in
`snippets/css-variables.liquid`. Nothing here emits a `color-scheme-N` class or reads `--color-*`.

**Two specificity traps found and fixed:**
1. `base.css` styles the bare selector `input[type='text']` (0,1,1), which beats a single class and had
   repainted the lookup field with `--color-background` (`#F4F1F8` lavender) and `--color-text`
   (`#1C1226` violet). Input rules are scoped `.cl-tk .cl-tk-field__input` (0,2,0).
2. `.cl-tk` and `.cl-tk-hero` sit on the same element at equal specificity, so the shared asset won on
   source order and every section band rendered white. Section backgrounds are now `.cl-tk.cl-tk-hero`.

Verified on the rendered page: **zero banned purple values** in computed styles.

## The facts the copy is built on

Measured live from the Admin API across all 169 orders / 204 fulfilment records:

- **Only 35 of 204 fulfilments (17%) carry a tracking number.** 169 have an entirely empty
  `trackingInfo` array — there is no malformed data to salvage, it simply does not exist.
- **141 successfully-fulfilled shipments on orders displaying as FULFILLED have no tracking number.**
  A customer whose order says "Fulfilled" has roughly a 19% chance there is a number to look up.
- **33 of 35 tracking links point at `global.cainiao.com`**, not a carrier-branded page. Prefixes are
  `ALS0`, `GFUS`, `SPXE`, `36YPE`.
- `tracking_company` is the placeholder string **`"Standard"`** for 83% of them, not a carrier name.
- **No USPS, UPS or DHL shipment has ever existed on this store.** Exactly one FedEx.
- 22 orders came through TikTok Shop and are fulfilled off-platform; only 1 has a tracking number.
  Those customers cannot be served by an on-site lookup at all, which is why the FAQ says so.

This is why the page's centre of gravity is the *explanation*, not the lookup box. The most common
real question is "it says shipped and there is no tracking number", and the page answers it before
the customer emails support.

### Verified by hand
- Cainiao deep link (`newDetail.htm?mailNoList=`) **works** — loaded real number `ALS01977588816` and
  returned *"No tracking updates yet."* That confirms both the URL format and the copy warning that a
  blank result is not a lost parcel.
- 17TRACK's `t.17track.net/en#nums=` hash link **did not load the requested number** in testing; it
  rendered 17TRACK's own demo record. That is also the exact format the carrier writes into this
  store's `tracking_url` field. The universal-tracker button therefore copies the number to the
  clipboard on click so the customer can paste it, and the card says so.

## Claims deliberately NOT made

Each of these was proposed by research and rejected against live data:

- ❌ "Orders placed before 12pm ET ship the same business day" — no such cutoff exists; measured
  order→fulfilment mean is 9.51 days.
- ❌ "Tracking goes live 24–48h after shipping" — true only for the 17% that get a number at all.
- ❌ An "Arriving Tue 7 – Wed 8 Oct" estimate — Liquid has no `estimated_delivery_at`, and
  `deliveredAt` is populated on 2 of 204 fulfilments.
- ❌ An "Out for delivery" / "Delivered" live stepper — Liquid exposes **no** delivery signal.
  `fulfillment_status == 'fulfilled'` means *shipped*, not delivered.
- ❌ "Text me updates" — the only SMS channel is a Klaviyo **marketing** opt-in (JOIN to
  +1 877 611 0234, list R7g5UR). Presenting it as order updates would be untrue and TCPA-adjacent.
- ❌ "Updated 14 minutes ago" — Liquid renders server-side at page load; there is no carrier sync.

---

## Liquid facts this build depends on (all doc-verified)

- **`order.fulfillments` DOES NOT EXIST.** The only route to tracking data is
  `order.line_items` → `line_item.fulfillment`. An unknown property resolves to nil and a for-loop over
  it iterates zero times **silently** — this is the single most likely cause of a blank tracking page.
- Every line item in one shipment returns the *same* fulfillment object, so a naive loop prints the same
  tracking number once per item. `contains` does not work on objects in arrays, so shipments are deduped
  on a captured string key.
- `fulfillment` has exactly **7** properties: `created_at`, `fulfillment_line_items`, `item_count`,
  `tracking_company`, `tracking_number`, `tracking_numbers`, `tracking_url`. There is no
  `estimated_delivery_at` and no `tracking_urls` (plural).
- `tracking_url` and `tracking_number` are **nil** when there is no tracking — both are guarded.
- `order.fulfillment_status` is **blank** for an unfulfilled order, not the string `'unfulfilled'`.
  Branch on the raw value; `fulfillment_status_label` is localized and capitalized, so it must never be
  used as a comparison operand.
- `customer.orders` is capped at **20** by the object itself, and a bare `{% for %}` caps at 50
  iterations — hence `{% paginate %}` at 5 per page.
- `routes.storefront_login_url` returns the customer **to this page** after sign-in.
  `routes.account_login_url` would dump them on the account order index instead, so the order list here
  would never render. This build uses the former with the latter as a `default:` fallback.
- `order.order_status_url` embeds a bearer token granting pre-authenticated access to the full order for
  up to 3 weeks. It is emitted only inside the signed-in branch and never into a query string or log.
- `customer` is **nil inside the theme editor**, so the order list cannot render there. A
  `request.design_mode` note explains this so it is not mistaken for a bug.

`<shopify-account>` was tried and removed: on this storefront it renders as a bare unlabelled avatar
glyph, not an inline sign-in form.

---

## Verification run

- Shopify Theme Check: **8/8 pass**.
- Shopify server-side schema validation: pass (it caught what Theme Check did not — `url`-type settings
  cannot carry a `default`).
- Rendered page: 5 sections present, **zero banned purple values** in computed styles.
- Lookup: messy input `als0 1977-588816` normalises to `ALS01977588816`, matches Cainiao, deep-links
  correctly, writes a recent chip, sets `?number=` for shareable links.
- FAQPage JSON-LD: valid, 9 questions, HTML stripped, exactly one FAQPage block on the page.
- A11y: one `h1`, labelled input, `aria-live="polite"` result region, `aria-expanded`/`aria-controls`/
  `role="region"` accordion, status conveyed by icon + word not colour alone, `prefers-reduced-motion`
  honoured.
- Mobile 375px: no horizontal scroll, no overflowing nodes, 16px input (no iOS zoom), 52px targets.

## Still to verify (needs a real signed-in customer — cannot be done from here)

**Does `customer.orders` populate on a page template under NEW customer accounts?** The docs prove
`customer` is a global object; they do not prove `orders` hydrates outside `customers/*` templates, and
this store signs in on `account.celestelamour.com`, a different origin.

Test: sign in via the real passwordless flow in a clean incognito window with an account that has an
order, then load the preview URL. If the order list appears, Block 2 is fully live. **If it does not,
the page still works** — it falls back to the designed sign-in card. The build degrades gracefully
either way.

Also unverified: whether guest-checkout orders appear in `customer.orders` after signing in with the
same email. Most buyers here check out as guests.

---

## Bugs found in passing (NOT fixed — they are outside this page)

1. **`/policies/contact-information` publishes a misspelled support address:**
   `adminstrator@celestelamour.com` — missing the second "i". **Mail to it bounces.** It is live now.
2. **Three different support addresses are in circulation:** `administrator@celestelamour.com`
   (`shop.contactEmail`, the correct one, used on this page), `celestelamourvirtue@gmail.com` (printed
   5× across the shipping and refund policies), and the misspelled one above.
3. `shop.email` is `mory.keita@virtulift.net` — the owner's internal address. It must never reach a
   customer-facing page.
4. The store's own `tracking_url` values for qtrack shipments use the 17TRACK hash format that did not
   resolve in testing.

## Going live

This is staged, not published. Publishing theme 146001920051 is **not** the right route — it sits 20
files behind MAIN on cart and PDP code, so publishing it would roll those back.

The clean options are:
- **A.** Push these same 8 files into whichever theme is MAIN. They are purely additive and nothing else
  in the theme references them, so no other page can be affected.
- **B.** Duplicate current MAIN, add the 8 files, publish the duplicate. The store is at the 20-theme
  cap, so a theme must be deleted first.

Re-push with:
```
python tools/push.py <theme_id> --update
```
The script refuses to write to a theme whose role is MAIN, and refuses to overwrite any pre-existing
file unless `--update` is passed.
