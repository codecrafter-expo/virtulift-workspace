# Volume tier, generalised to every product with an offer — verification

Staged on theme **146024824883** (`Sep 29 - speed fixes (WORKING COPY, from live)`,
role UNPUBLISHED). **Nothing was written to the live theme.** `tools/push_stage.py`
re-queries `themes(roles:[MAIN])` at run time and aborts if the target is that id —
tested: it refused `146022301747` even with `--write`.

Snippet: `snippets/clx-qty-break.liquid`, 58,112 B, md5 `4d6014afdce89d9b5a06e2efc48e371c`,
read back from the theme and checksum-matched.

Backup of what staging held before: `backup/STAGE-146024824883__snippets__clx-qty-break.liquid.PRE-GENERALISE.liquid`

---

## Scope: 2 products → 208

Every active product with a verified offer, up from the two handles the component
was built against. All 208 sit on **one** template, `product.buy-2-get-1-free.json`,
which already carries the block — so scope widened by deleting the snippet's
hard-coded 2-handle allowlist. No template was edited.

| offer | collection | products | rule |
|---|---|---|---|
| Buy 2 Get 1 Free | `buy-2-get-1-free` | 104 | 3 charged as 2 (Function 1468850700339) |
| Buy 2 −10% / Buy 3 −20% | `offer-volume-break` | 98 | −10% @2, −20% @3 |
| 2 for $59 | `offer-2for59-3495` / `-3995` | 4 | −$5.45 / −$10.45 **each** @2 |
| 2 for $69 | `offer-2for69-3995` / `-4495` | 2 | −$5.45 / −$10.45 each @2 |

No product is in two families, so no ladder competes with another.

## Never renders on

`ultrasculpt-high-rise-pocket-legging-packs` — and this guard is load-bearing, not
decorative: that PDP **is** a member of `buy-2-get-1-free`, so the generalised
snippet would otherwise have matched it and stacked a second quantity component on
top of the pack selector it already ships.

Two independent guards, both inside the snippet:
1. an explicit handle denylist, and
2. a template test — any product whose `template_suffix` contains `pack` is
   excluded, so a future pack page is covered the day it is created.

Verified in the browser: `quantity break present: False`.

---

## Card text, read out of the live DOM on staging

The deepest tier is pre-selected and badged in every case; a `1` tier opens no
colour slots; free shipping is computed against $75, never asserted.

| product | noun | tiers rendered |
|---|---|---|
| Asymmetric Hem Mock-Neck Top | item | One item $24.95 · **Buy 2, Get 1 Free $49.90** was $149.97, $16.63 each, Save 65% |
| Atelier High-Rise Flare Pant | pair | One pair $39.95 · **Buy 2, Get 1 Free $79.90** was $149.97, $26.63 each, Save 45%, Free shipping |
| A-Line Denim Short | pair | One pair $34.95 · Buy 2, Save 10% $62.91 · **Buy 3, Save 20% $83.88** was $149.97, $27.96 each, Save 40%, Free shipping |
| Airy Cut-Out Longline Dress | item | One item $44.95 · Buy 2, Save 10% $80.91 · **Buy 3, Save 20% $107.88** was $149.97, $35.96 each, Save 25% |
| Sculpt High-Rise Pocket Legging | pair | One pair $34.95 · **2 for $59** was $79.98, $29.50 each, Save 25% |
| Sculpt Stripe Baggy Pant | pair | One pair $39.95 · **2 for $69** was $99.98, $34.50 each, Save 30% |
| Washed Baggy Wide-Leg Jean | pair | One pair $44.95 · **2 for $69** was $99.98, $34.50 each, Save 30% |

Colour slots match the tier quantity: a 2-pack opens 2, a 3-pack opens 3.

`tools/render_offer_preview.py` renders the same for all 208 → `OFFER-PREVIEW.md`.
Zero arithmetic warnings: every tier prices above zero, and every percent shown has
a strike behind it.

---

## The claim that matters: card price == cart price

Added to cart with **distinct colours in every slot**, so each unit is a different
real variant, then read `/cart.js` and compared against Shopify's own discount.

| product | tier | card said | cart charged | Shopify's own discount line |
|---|---|---|---|---|
| Atelier High-Rise Flare Pant | Buy 2, Get 1 Free | $79.90 | **$79.90** | `Buy 2, Get 1 Free −$39.95` (3rd pair at $0.00) |
| Sculpt High-Rise Pocket Legging | 2 for $59 | $59.00 | **$59.00** | `Buy 2 For $59, 4 For $118 ($34.95 styles) −$5.45` ×2 |
| A-Line Denim Short | Buy 3, Save 20% | $83.88 | **$83.88** | `Buy 3, Save 20% −$20.97` (line $104.85 → $83.88) |

All three matched to the cent. Mixed variants of one product all count toward the
offer, and Shopify splits the BXGY line 2 paid + 1 free, as the component assumes.

**Harness note:** after ~24 scripted cart reads in one session, `/cart.js` starts
answering with an HTML page instead of JSON. That is soft rate-limiting on repeated
automated reads, not a storefront fault — the same product read cleanly earlier in
the same session and again from a fresh browser. The A-Line Denim Short figure above
comes from a clean read that captured Shopify's discount record directly
(`original_line_price 10485, final_line_price 8388`).

---

## Found while testing — NOT fixed, outside this work

**An unrequested $12.95 Belt Bag is being added to carts.**

On add-to-cart, a second, separate `POST /cart/add.js` goes out that this component
does not make — the snippet never calls the cart API at all, it only writes hidden
inputs into the theme's own form:

```
POST /cart/add.js   (ours, multipart)     items[0..2][id] = the 3 chosen variants
POST /cart/add.js   (not ours, JSON)      {"items":[{"id":44925205282867,"quantity":1}]}
```

That variant is **Belt Bag Fanny Pack Crossbody Bags for Women (Black)**, product
`7986153193523`, **UNLISTED**, $12.95, and it is in `free-item-code-eligible` — i.e.
a gift product that is being added and then **charged for** rather than discounted
to $0.00. It appeared on the Atelier Flare Pant and A-Line Denim Short carts, not on
a plain single add and not on an empty cart. A cross-sell script is the likely source
(`cdn.adscale.com/static/ecom_js/5k20rb-1r/add_item_to_cart.js` is on the page).

Effect: a cart the shopper was told would be $79.90 bills $92.85. That is a worse
version of exactly the surprise this component was rebuilt to remove, so it is worth
chasing — but it is a separate app, so it is reported here and left alone.

---

## Still true, and still worth knowing

Free shipping is computed from the **tier total**, while Shopify tests the
**post-discount cart total**. The two agree today. They stop agreeing the moment a
discount code is stacked on top: the Scrunch 3-pack clears $75 by only $4.90, so a
code of ≥6% silently invalidates a "Free shipping" line the card has already shown.
Reading the live cart total instead of the tier total would close this; it is not in
this change.

## Reproduce

```bash
python tools/validate_snippet.py                      # Liquid balance + node --check + invariants
python tools/render_offer_preview.py                  # all 208 products -> OFFER-PREVIEW.md
```
