# Three lines from the start: Cart Transform, no rewrite, no second order

Owner's question (2026-11-18): can the order that reaches Shopify hold **3 lines** instead of 4 —
the 2-pair Carbon as one line — so nothing ever has to be revised, **without changing how the cart
or PDP look**?

**Yes. Shopify has a native mechanism for exactly this: a Cart Transform Function using
`linesMerge`.** It is a real build, and two questions below decide whether it pays off.

## How it would work

The PDP does not change at all. It still adds 4 V10 lines carrying `_clx_v10_bundle`.

A Cart Transform Function then runs server-side on every cart update and at checkout. It groups the
V10 lines by bundle and size, looks the basket up, and emits one `linesMerge` per **pack** in that
basket:

```
cart as added            cart transform                 order that lands
  Black 3XL          ->  (left alone)                ->  Black 3XL
  Volcanic Ash 3XL   ->  (left alone)                ->  Volcanic Ash 3XL
  Carbon 3XL   x2    ->  linesMerge -> 2-pack variant->  CLX-V10-P2-TWO7-2XL
```

Three lines, the 2-pair as one, created that way from the outset. Nothing to revise, no edit, no
second order, nothing double counted.

## The part worth noticing: the mirror product becomes unnecessary

In this design the **unmerged singles stay as V10 variants**, and `8057659490355` is already mapped
in AutoDS to the right Walifrey singles. So:

- Black single -> V10 variant -> AutoDS buys `B0FVSMZC4W`
- Volcanic Ash single -> V10 variant -> AutoDS buys `B0CBS4LKXJ`
- Carbon 2-pack -> merged pack variant -> AutoDS buys `B0GYX635G9`

Which means **no unmapping of `8057659490355`, no singles mirror product, no double-buy risk, and
no loss of the Auto Order fallback.** Every objection that made the other two routes awkward
disappears. The mirror built on 2026-11-18 would simply be unused.

## Appearance is preserved, and this is documented

A merged line exposes its parts as **`lineComponents`**, and Shopify states nested/merged lines are
represented across the **Cart Ajax API, Liquid, Storefront API, Order API and webhooks**.

The storefront bag is already a custom drawer (`hl-bag`) reading `/cart.js`. It would render the
four component entries instead of four top-level lines — the same four cards, the same badges, the
same totals. **Implementation changes; appearance does not.** The PDP is untouched either way.

## Correction: "appearance is preserved" is NOT true of the order

The section above is right about the bag and wrong about the order, and the difference matters.

The merged parent is a real Shopify variant, and the one the probe uses reads:

```
CLX-V10-P2-TWO7-2XL   ->   "Navy Blue / XX-Large"
```

That is the pack product's own option text. Its SKU is the 2x **Carbon** pack (ASIN
`B0GYX635G9`), and the shopper who triggers this merge picked **Carbon** in **3XL**. The pack
product's options say Navy Blue and XX-Large because the pack variants were named off the pack
listings, and because the supplier only stocks XX-Large for that colour — a substitution the book
already records and accepts:

```
SizeSubstituted : 1x Volcanic Ash shipped XX-Large; 2x Carbon shipped XX-Large
```

In the **order-rewrite** design that variant only ever appeared on the fulfilment side, on an
order the customer never looks at again. In the **Cart Transform** design the merge happens
*before* checkout, so the parent line lands on the customer's own order, their confirmation
email, and their order-status page. A shopper who bought Carbon 3XL would see a line reading
"Navy Blue / XX-Large".

`linesMerge` takes a `title`, which fixes the line *title*, and the probe sets one. It does not
rename the variant's options, and the order and the email render those.

So this is a **third** thing to solve before the design could ship, not a detail:

- give the pack variants neutral option names that carry no colour or size claim, or
- build per-colour, per-size pack variants so the parent's own options are already correct, or
- accept that the customer-visible line misstates what they bought, which is not acceptable.

It does not change what the probe is for. The probe answers whether AutoDS reads the parent at
all, and if it does not, none of this matters because the design is dead anyway. But "appearance
does not change" should be read as "the bag does not change" — the order does.

## Two questions that decide it

**1. Does AutoDS read the merged parent line or the components?**

This is the same class of unknown as the re-read question that killed the in-place rewrite, and it
is decisive:

- Reads the **parent** -> it buys the 2-pack. The design works and is the best of the three.
- Reads the **components** -> it buys two Carbon singles and the merge achieves nothing.

Testable exactly as #1250 was: build the function, merge one test cart, look at AutoDS. Do not
build the rest until this is answered.

**2. The pricing has to be re-thought, and this is the real work.**

The merged parent is a pack variant, which is **not in the offer collection**, so the B2G2F
automatic will not apply to it — confirmed earlier when `draftOrderCalculate` returned
`platformDiscounts: []` for every pack product. The merged line would fall out of the offer maths.

`linesMerge` accepts a `price` override (fixed or percentage), so the number can be forced to land
on $114.95. But the cart has to keep *showing* two lines at $57.48/$57.47 and two at $0.00 with
`BUY 2, GET 2 FREE` badges, and that presentation currently comes from the discount Function. Making
the merged line reproduce it is the bulk of the build.

**This is also what my own test order got wrong.** Order #1250 showed all four lines at $64.95 with
only `QAZERO-RW1118` applied, because a 100%-off code and the B2G2F automatic are both
product-class and the store's combination settings do not let them coexist — so Shopify kept the
code and dropped the automatic. The total was right at $0.00; the line economics were not. Any
future test of this design needs a code that **combines with product discounts**, or no code at all
and a real payment, or the pricing path is not actually being exercised.

## Constraints to design around

- **`linesMerge` is not Plus-gated**, but `lineUpdate` is. The store currently reads **"Plus Trial"**
  with `shopifyPlus: false`, so a design that leans on `lineUpdate` would break when the trial
  lapses. Build on merge only.
- Cart Transform functions are deployed by an **app** — this needs a real Shopify app, not a theme
  edit or an Admin API call.
- `linesMerge` is **skipped on already-nested lines**, and only one level of nesting is allowed.
- One cart transform function per app; if several apps have one, they all run and collide by
  documented precedence.
- The function must look the basket up. It cannot read `BASKET-BOOK.csv` at runtime, so the book
  has to be compiled into the function or into a metafield it reads.

## The owner's display requirement settles this (2026-11-18)

The owner's requirement, stated against a screenshot of the live bag:

> customer still sees four line items, the backend can really have it as 3 lines

**Cart Transform cannot do that, and the internal order can.** This is not a tuning problem; it
is what a merge *is*.

### Where the four cards survive and where they do not

| surface | who renders it | after a merge |
|---|---|---|
| bag drawer | **our theme** (`cart-drawer.liquid`, `for line in cart.items`) | 3 cards. Could be flattened — see below |
| cart page | **our theme** (`main-cart.liquid`, same loop) | 3 cards. Same |
| **checkout order summary** | **Shopify** | parent + nested components. Not changeable |
| **confirmation email** | **Shopify** | parent line |
| **order status / account** | **Shopify** | parent line |

Checkout UI extensions render *around* the line list — `purchase.checkout.cart-line-item` and
`purchase.checkout.cart-line-list.render-after` add content beside and after lines. They do not
replace the line list. Shopify renders the lines, and for a merged bundle it renders the parent
with its components nested beneath. So three of the five customer-facing surfaces change, and
three of them are not ours to change.

### Even the two we own should not be faked

The bag could loop `item_components` instead of `cart.items` and draw four cards. But the four
numbers on that screenshot — `$57.48 / $0.00 / $57.47 / $0.00` — are real discount allocations
across four separate lines. After a merge there are three lines, and the pack variant is not in
the offer collection, so those per-pair numbers would no longer exist. The theme would have to
*invent* them.

We have already been bitten by exactly this: `_sb_free` in `sb-cart` was a label, not a price,
and the bag lied to the shopper until it was made to read Shopify's `final_price`. Drawing
`$0.00` on a card whose real allocation is something else is the same defect with a new name.

### So the probe no longer decides anything

The probe was built to answer "does AutoDS read the parent or the components?" Under this
requirement both answers end the same way:

- reads the **components** -> the merge achieves nothing. Cart Transform is dead.
- reads the **parent** -> the merge works, and still changes the customer's checkout, email and
  order status. Cart Transform is dead *on the requirement*.

**Recommendation: do not deploy the probe.** It would re-release the live B2G1F function and ten
live checkout extensions to answer a question that no longer changes the decision. It stays
committed and unshipped; if the display requirement is ever relaxed, it is ready.

## Honest comparison

| | Cart Transform | In-place rewrite | Internal order |
|---|---|---|---|
| **Customer still sees 4 lines** | **NO** — 3 surfaces change | yes | **YES** |
| Orders per sale | 1 | 1 | 2 |
| Lines correct from the start | yes | no, revised after | **yes, on the internal order** |
| Customer record touched | never | **rewritten** | **never** |
| Needs `8057659490355` unmapped | no | yes | **yes** |
| Needs the singles mirror | no | yes | **yes — already built** |
| Keeps the Auto Order fallback | yes | no | **no** |
| Offer pricing rework | **yes, large** | no | **no** |
| Parent option naming problem | **yes** | no | no |
| Proven to reach AutoDS | unknown | yes, but SLOWLY (corrected 11-19) | **proven 2026-11-19** |

**Correction (2026-11-19).** "The in-place rewrite is proven not to reach AutoDS" was wrong. The
three lines it added to `#1250` did appear in AutoDS, at `Pending`, just not inside the window
checked on the day. See `INTERNAL-ORDER-TEST-1251.md`.

The rewrite is still out, but for the reason that actually holds: it edits the customer's own
order, so their order-status page stops matching the confirmation email they were sent. That is
the same display objection that rules out Cart Transform, and unlike the timing claim it does not
depend on when anyone looked.

Cart Transform is out on the display requirement, and carried two unsolved problems anyway.
**The internal order is the only route left that satisfies what the owner actually asked for, and
as of 2026-11-19 it is the only one demonstrated end to end.**

## Recommended order of work

1. **Do not deploy the probe.** Its answer no longer changes the decision.
2. Build the internal order route. The planner (`internal_order.py`) and the singles mirror
   (`SINGLES-ASIN-TO-VARIANT.json`, 21 ASINs) are already built; what is missing is the automation
   that creates the internal order per sale, and the reporting exclusion.
3. Before any of it, settle the two things that make this route risky, because both are silent:
   - **Unmapping `8057659490355` removes the Auto Order fallback.** If the internal-order
     automation ever stops, nothing is bought and nothing complains. This needs a monitor that
     alerts when a paid order ages without a matching internal order — not an afterthought.
   - **The second order must be excluded from revenue, AOV and conversion.** The mechanism
     already exists (order tags, as Trybe and test orders are excluded today); it has to be
     applied from the first internal order, not retrofitted.
