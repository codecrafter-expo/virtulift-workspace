# Policy edits — draft for review

Drafted 21 October 2026. **Nothing has been applied.** Both policies are edited in Shopify admin at
**Settings → Policies**, not in the theme.

Basis: your confirmation that **sale items are returnable**, plus the live rate card read from
`deliveryProfiles` (General profile, Domestic US zone, location group `92943351859` — the Indiana Ave
location this product ships from).

---

# 1. Refund policy

URL: `/policies/refund-policy`

## Edit 1A — delete the sale-items exclusion *(the one you confirmed)*

**Find this line:**

> We cannot accept returns on sale items or gift cards.

**Replace with:**

> We cannot accept returns on gift cards.

That is the whole change. Gift cards stay excluded because they are non-returnable by default in
Shopify and in most jurisdictions; only the sale-items half was wrong.

**Why it mattered:** nearly every product in the store carries a compare-at price, so as written the
policy refused returns on effectively the entire catalogue while the product pages promised a 30-day
money-back guarantee. This single sentence was the contradiction.

## Edit 1B — decide what "money back guarantee" means *(needs your call)*

Not a conflict I can resolve for you, but the two documents don't quite line up.

The refund policy requires returned items to be:

> in the same condition that you received it — unworn or unused, with tags, and in its original packaging

The product page promises a **"Free 30 Day Money Back Guarantee"** and a **"fit guarantee."** For
leggings, a money-back or fit guarantee normally implies *you can try them on and send them back*. An
unworn-only condition means you cannot — which makes the guarantee much narrower than it reads.

Three options:

**(a) Make the guarantee real** — add a try-on allowance:

> Items must be returned in the condition you received them, with tags attached and in the original
> packaging. You're welcome to try items on to check the fit — we only ask that they haven't been
> worn out, washed or altered.

**(b) Leave the policy and soften the page copy** — drop "fit guarantee" and change "Money Back
Guarantee" to "30-day returns," which is accurate under the current wording.

**(c) Leave both and accept the gap.** Not recommended — "fit guarantee" against an unworn-only
policy is the kind of mismatch that produces chargebacks rather than returns.

**My recommendation: (a).** You already pay for the return label, so the marginal cost of allowing
try-on is small, and it makes two prominent on-page promises true instead of one.

## Edit 1C — exchanges *(no change needed, flagging only)*

The policy currently reads:

> **Exchanges.** The fastest way to get what you want is to return the item you have. Once the return
> is accepted, make a separate purchase for the new item.

This is return-and-rebuy, and it is **accurate** — leave it. Flagging it only because the workspace
record says the **Klaviyo welcome series (emails E5 and E7) claims "free exchanges,"** which this
policy does not support. That's an email fix, not a policy fix, and I have not verified it today.

---

# 2. Shipping policy

URL: `/policies/shipping-policy`

## Edit 2A — replace the Domestic Shipping section

**Current text — four of five lines are wrong:**

> **Domestic Shipping (United States)**
> We offer the following shipping options at checkout:
> Economy Shipping (5–8 business days) — $4.99, on orders under $75
> Standard Shipping (3–5 business days) — $7.99, on orders under $75
> Express Shipping (2 business days) — $25
> Expedited Shipping (1 business day) — $35
> Orders of $75 or more ship free with Complimentary Standard Shipping (3–5 business days).

**Replace with:**

> **Domestic Shipping (United States)**
>
> We offer the following shipping options at checkout:
>
> Standard Shipping (3–5 business days) — **FREE on every order**
> Expedited Shipping (2 business days) — $9.99
> Priority Shipping (1 business day) — $35
>
> Standard shipping is free on all US orders, with no minimum. Shipping is calculated at checkout,
> and the option names above are the ones you'll see there.

### What it was measured against

| Policy currently says | Store actually has |
|---|---|
| Economy (5–8 days) $4.99 under $75 | No such rate at this location |
| Standard (3–5 days) $7.99 under $75 | **Standard $0.00, active, no conditions** |
| Express (2 days) $25 | **Expedited (2 Business Days) $9.99** |
| Expedited (1 day) $35 | **Priority (1 Business Day) $35** — right price, wrong name |
| Free on $75+ | Free at every order value |

The $4.99 under-$75 Standard rate still exists in Shopify but is **switched off**. If the intent was
to charge under $75, the fix is the opposite one — reactivate that rate and deactivate the
unconditional $0.00 one. As configured today, free shipping for everyone is what the store does, and
the policy should say so.

## Edit 2B — the names must match checkout

The rate names in the replacement text above (`Standard`, `Expedited`, `Priority`) are taken from the
**actual Shopify rate names**, so a customer reading the policy will see the same words at checkout.

Note the product page separately calls the $9.99 option **"Express shipping."** That one is theme
copy and outside this draft — but if you only change the policy, the PDP will still disagree with
checkout.

## Edit 2C — international *(no change needed)*

> We ship to select international destinations. International orders typically arrive within 7–21
> business days… International customers are responsible for any applicable duties, taxes, and
> customs fees due on delivery.

This **matches** the live carrier-calculated rates (USPS and DHL Express), whose own descriptions say
7–21 business days with duties payable on delivery. Accurate as written.

One omission: there's a **UK-specific Express rate at £11.00** that the policy doesn't mention.
Optional to add.

## Edit 2D — the tracking promise *(flagging, needs checking)*

> You'll receive a confirmation email with tracking information once your order has shipped.

The workspace record states that **only about 17% of fulfilments actually carry tracking**, and that
the carrier is Cainiao rather than USPS. If that's still true, this sentence promises something the
store delivers roughly one time in six — which is also a factor in the Shop rating.

I have **not re-verified this today**, so treat it as a check to run rather than a finding. If it
holds, soften to:

> Once your order ships, we'll email you a confirmation. Tracking is provided where the carrier makes
> it available.

---

## Summary of what to change

| # | Policy | Change | Status |
|---|---|---|---|
| 1A | Refund | `sale items or gift cards` → `gift cards` | **Ready — you confirmed** |
| 1B | Refund | Allow try-on, or soften the page's guarantee wording | **Needs your decision** |
| 1C | Refund | None — but check Klaviyo E5/E7 for "free exchanges" | Flag only |
| 2A | Shipping | Replace the domestic rate card | **Ready** |
| 2B | Shipping | Names aligned to checkout in 2A | Included in 2A |
| 2C | Shipping | None | — |
| 2D | Shipping | Soften the tracking promise if 17% still holds | **Needs checking** |

1A and 2A are ready to paste. 1B is a business decision. 2D needs a data check first.

---

## Still outstanding, and deliberately not touched

The `$75` threshold also appears in customer-facing copy **outside** the policies — I swept the live
pages and found it in the header strip (every page), the cart progress bar (*"Buy $75 more to enjoy
FREE STANDARD SHIPPING!"*), the collection-page FAQ, the footer drawer (*"Free standard shipping
$75+"*), and six settings on the product template. There's also a **"Free gift on orders $149+"**
claim in the footer drawer that I have not verified against any discount.

Per your instruction, none of that was changed. It is listed in
[06-PDP-COPY-CONFLICTS.md](06-PDP-COPY-CONFLICTS.md) for whenever you want it picked up.

Fixing the policies alone still leaves the storefront telling shoppers they need to spend $75.
