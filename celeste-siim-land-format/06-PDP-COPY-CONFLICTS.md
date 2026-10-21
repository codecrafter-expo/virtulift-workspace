# PDP copy conflicts — findings and exact changes

Investigated 21 October 2026 against the live store. Nothing has been changed; this is the change
list only.

**Live theme:** `146022301747` — *"Sep 29 - wallet button in place of PLACE ORDER …"* (role MAIN,
updated 2026-10-20).
**Template:** `templates/product.square-hero-v3.json`
**Section file:** `sections/clx-square-pdp.liquid`
**Product:** `8021469331507`, $49.95, compare-at **$59.95** per unit, stocked at *2605 S Indiana Ave
unit 201*.

> The `$119.90` struck through on the PDP is 2 × $59.95 — the BOGO pair price, not a per-unit
> compare-at. Per-unit compare-at is $59.95.

---

## Headline: I had it backwards

I flagged this as the page over-promising free shipping. It is the opposite. **The store gives free
standard shipping on every US order, and six separate strings on the PDP tell the shopper they need
to spend $75 to get it.**

The page is *underselling a benefit the customer already has*, on a $49.95 product — i.e. it
manufactures a reason not to buy, and it does it six times.

### What the store actually charges

From `deliveryProfiles` — General profile, Domestic (US) zone, location group `92943351859`
(2605 S Indiana Ave, where this product is stocked):

| Rate | Price | Active? | Conditions |
|---|---|---|---|
| **Standard (3-5 Business Days)** | **$0.00** | **ACTIVE** | **none** |
| Standard (3-5 Business Days) | $4.99 | **inactive** | $0 – $74.99 |
| Expedited (2 Business Days) | $9.99 | ACTIVE | none |
| Priority (1 Business Day) | $35.00 | ACTIVE | none |

The $4.99 under-$75 rate is **switched off**. The unconditional $0.00 Standard rate is on. So free
shipping applies at any cart value.

The General profile has a second location group (`93201760307`) carrying Standard $6.50 / Economy
$3.25 / Express $35 — **it has no locations attached**, so those rates never fire. I checked this
specifically because it would have reversed the conclusion.

The product is *not* in the "UltraSculpt B2G1 - Free Shipping" profile — that one holds the
pre-10-19 version. This product falls to the default General profile.

### What is already correct — leave alone

| Element | Shows | Verdict |
|---|---|---|
| Delivery widget, free option | `Free shipping · FREE` | ✅ matches the active $0.00 rate |
| Delivery widget, express option | `Express shipping · $9.99` | ✅ matches Expedited (2 Business Days) |
| `sq_ship_express_note` | "Express shipping ($9.99) is added at checkout." | ✅ accurate |
| Announcement bar | `BUY 1, GET 1 FREE + FREE SHIPPING` | ✅ unconditional free shipping is real |

---

## Change 1 — remove the $75 threshold (6 settings, 7 occurrences)

All in `templates/product.square-hero-v3.json`. Each is a theme-editor setting, so these are content
edits, not code edits.

| # | Setting path | Current | Change to |
|---|---|---|---|
| 1 | `sections.clx_square_pdp_main.blocks.offering_card_pYwh9m.settings.card_subtitle` | `on Orders Over $75` | `on every order` |
| 2 | `sections.clx_square_pdp_main.blocks.offerings_Qc7Ft9.settings.offering_2_text` | `on Orders Over $75` | `on every order` |
| 3 | `sections.clx_square_pdp_main.blocks.shipping_returns_mALVCn.settings.shipping_text` | `Free standard shipping on orders over $75` | `Free standard shipping on every order` |
| 4 | `sections.main.blocks.shipping_VBJFtx.settings.shipping_text` | `<p><strong>Free Standard Shipping:</strong> On orders over $75 \| <strong>Easy Returns:</strong> Within 30 days</p>` | `<p><strong>Free Standard Shipping:</strong> On every order \| <strong>Easy Returns:</strong> Within 30 days</p>` |
| 5 | `sections.product-details-tabs.blocks.tab.settings.content` | `Shipping to United States/New York: Free standard shipping on orders over $75` | `Shipping to United States: Free standard shipping on every order` |
| 6 | `sections.clx_square_pdp_main.blocks.clx_trust_bar.settings.custom_liquid` | two strings inside the liquid: `free standard shipping over $75` and `Free standard shipping on orders over $75` | `free standard shipping` / `Free standard shipping on every order` |

Setting 5 also hardcodes `United States/New York` as the destination for every visitor. Worth
dropping the city regardless — it reads as a bug to anyone outside New York.

**Scope note:** this is the *product* template only. The same stale threshold is very likely on the
cart, the collection pages, the FAQ and the footer — the local theme mirrors show `$125` and `$75`
variants across `announcement-bar.liquid`, `announcement-marquee.liquid`, `bundle-builder.liquid`,
`page.faq.json` and `collection.bundle.json`. **Sweep the whole theme for `$75`, `$125` and
`{threshold}` before calling this done.**

---

## Change 2 — the published Shipping Policy is wrong in four of five lines

This is the more serious half, because the policy page is the governing document and it currently
describes a rate card the store does not have.

Policy URL: `/policies/38018252851` (Shopify-hosted, edited in Settings → Policies — **not** in the
theme).

| Shipping Policy says | Store actually has |
|---|---|
| Economy (5–8 business days) — $4.99, orders under $75 | **No such rate at this location** |
| Standard (3–5 business days) — $7.99, orders under $75 | Standard is **$0.00, no threshold** |
| Express (2 business days) — $25 | Closest active rate is **Expedited (2 Business Days), $9.99** |
| Expedited (1 business day) — $35 | Matches **Priority (1 Business Day), $35** — *different name* |
| Orders $75+ ship free with Complimentary Standard | Free at **every** order value |

**Replacement text for the Domestic Shipping section:**

```
Domestic Shipping (United States)

Standard Shipping (3–5 business days) — FREE on every order
Expedited Shipping (2 business days) — $9.99
Priority Shipping (1 business day) — $35

Shipping is calculated at checkout. The rate names above are the names you'll see there.
```

**Also fix the name mismatch.** The PDP calls the $9.99 option *"Express shipping"*; checkout calls it
*"Expedited (2 Business Days)"*. A shopper who selects "Express" on the PDP and then looks for
"Express" at checkout will not find it. Pick one name and use it in all three places — the PDP
setting `sq_ship_express_name`, the Shopify rate name, and the policy page. **Recommend "Expedited"**,
since changing the Shopify rate name is the riskier of the two edits.

---

## Change 3 — the returns claims, and a correction to what I told you

**I was wrong that the PDP carries a "free exchanges" line.** It does not. I searched the live HTML
and the live template; the exact string is `Free Complimentary Shipping & Returns`, which says
nothing about exchanges. The free-exchanges problem is real but it is recorded against the **Klaviyo
welcome series (E5/E7)**, not this page — worth a separate check, and I have not verified it today.

What the PDP *does* have is a worse problem.

### 3a. The refund policy voids the guarantee for this product

Refund policy, verbatim: **"We cannot accept returns on sale items or gift cards."**

This product sells at **$49.95 against a $59.95 compare-at**. It is a sale item. So on paper the
published policy refuses returns on it — while the PDP promises `Free 30 Day Money Back Guarantee`
and `30-day easy returns` in three places. Essentially the whole catalogue carries a compare-at
price, so this is not specific to this product.

**This is the one to fix first.** It is a direct contradiction between a prominent on-page promise
and the governing policy, on every discounted product in the store.

Two ways to resolve, and the choice is a business decision, not a copy one:

- **If sale items *are* returnable** (which the PDP, the guarantee and the delivery block all imply):
  delete the sentence `We cannot accept returns on sale items or gift cards.` from the refund policy,
  or narrow it to `We cannot accept returns on gift cards or final-sale items, which are marked as
  such on the product page.`
- **If sale items are genuinely not returnable:** then the `Free 30 Day Money Back Guarantee` badge
  has to come off every discounted PDP, which is all of them.

### 3b. "fit guarantee" is not a thing that exists

`sections.clx_square_pdp_main.blocks.clx_trust_bar.settings.custom_liquid` renders:

> **30-day easy returns** + fit guarantee

There is no fit guarantee in the refund policy, and no exchange process to deliver one — the policy
routes you to return and rebuy. **Cut `+ fit guarantee`.** Keep `30-day easy returns`.

### 3c. "Free Complimentary Shipping & Returns" is a tautology

`sq_ship_trust_1`. "Free Complimentary" says the same thing twice. Free *returns* is defensible —
the policy does provide a return label — so the claim is fine, the wording isn't.

**Change to:** `Free shipping & free returns`

---

## Change 4 — minor

**`ENDS SOON!`** in the announcement bar, alongside `BUY 1, GET 1 FREE`. There is no end date behind
it that I could find. Either set one or drop the phrase — a permanent "ends soon" is the kind of
claim that is both untrue and ignored.

---

## Priority order

1. **3a — the sale-items exclusion.** A promise on the page that the policy contradicts, store-wide.
2. **Change 2 — the Shipping Policy page.** The governing document describes rates that do not exist.
3. **Change 1 — the six $75 strings.** Pure upside: they are suppressing a real benefit on a $49.95 product.
4. **3b / 3c / 4 — fit guarantee, tautology, ENDS SOON.** Quick copy fixes.

Changes 1, 3b and 3c are theme-editor settings on the live theme. **Per the standing order, nothing
here gets published without your say-so** — the safe route is to duplicate MAIN, apply, preview, then
publish on approval. Change 2 and 3a are Shopify Settings → Policies, which is not a theme publish
but is still live-facing.

---

## How this was verified

- `deliveryProfiles` → rates, active flags, conditions, and location-group membership
- `product(8021469331507)` → price, compare-at, stocking location, template suffix
- `shop.shopPolicies` → refund and shipping policy bodies
- `theme(146022301747).files` → live `product.square-hero-v3.json` and `clx-square-pdp.liquid`
- Live PDP HTML fetched with the `CelesteQAbot` token appended, so the visit is filed as a bot and
  stays out of Shopify Analytics
- **Store context:** Plan is **Plus Trial** — *"you'll need to upgrade before you can start selling
  and unlock full features."*
