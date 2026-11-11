# What Phase 4 still needs — checked 2026-11-10, after the AutoDS sync

The AutoDS sync worked. That cleared the blocker reported earlier, and all four products
are now in Untracked Products with the right variant counts:

    8057659490355  UltraSculpt ... V10.0            96 variations
    8063828328499  UltraSculpt V10 - 2 Pair Pack    12 variations
    8063827378227  UltraSculpt V10 - 4 Pair Pack    20 variations
    8063827443763  UltraSculpt V10 - 6 Pair Pack    24 variations

Untracked went 453 -> 462. Four gates remain. Two are the owner's, one is a cost question,
and one is now CLEAR.

---

## GATE 1 — the packs cannot be bought: zero inventory  ⛔ owner

Read from the Admin API just now:

| pack | variants | availableForSale | totalInventory | policy |
|---|---:|---:|---:|---|
| 2-pair $64.95 | 12 | **0** | 0 | DENY |
| 4-pair $114.95 | 20 | **0** | 0 | DENY |
| 6-pair $159.95 | 24 | **0** | 0 | DENY |

Every one of the 56 variants is tracked, DENY, quantity 0. **Publishing alone would not
make a single pack purchasable** — DENY plus zero stock means Shopify refuses the add.

This is deliberate: the handoff says no stock was invented. Clearing it needs real
verified supplier availability per size, which is a fulfillment decision, not a number I
can put in. The brief is explicit — do not fabricate stock and do not switch to CONTINUE.

## GATE 2 — the packs are DRAFT and on no sales channel  ⛔ owner

    status=DRAFT   publishedAt=None   publications=0   (all three)

Installing the nine files while this holds would break the live V10 page: the picker adds
pack variants, and an unpublished variant returns 422 "Cannot find variant" — the same
defect fixed on this store earlier today. Publishing is a live storefront change and is
the owner's call; it was declined once already, so it is not being assumed now.

## GATE 3 — AutoDS connection: ready, but the plan is over its limit  ⚠ cost

The 56-row CSV is verified correct: 12/20/24 rows matching the three products exactly, all
`amazon`/`us`, 56 distinct 10-character ASINs, 56 distinct SKUs, no blanks, and its columns
match what the import dialog requires (BuyId, ProductId, Supplier, SupplierRegion required;
VariantSKU optional).

It was NOT uploaded, because the account shows:

    Plan: Shopify Starter 500 - $39.90/mo
    Variations: 1982 / 500

The account is already close to four times its variation allowance. Connecting 56 more
variations on an over-limit plan may be refused or may prompt a paid upgrade, and nothing
here authorizes spending. Worth confirming before the upload rather than discovering it
half-way through 56 rows.

Also noted: AutoDS has no API here. It is browser-only through the owner's signed-in
session, and the built-in pane cannot attach a file to an upload dialog the way the Chrome
extension can — Chrome was not connected this session.

## GATE 3b — AUTO ORDER IS ALREADY ON  ⚠ the brief's assumption is false

Checked Supplier Settings → Amazon US before uploading anything. Read from the antd
wrapper classes, not from `aria-checked`, because the two disagree on this page and the
wrapper is the one that is right:

| setting | tab | state |
|---|---|---|
| Stock Monitoring | Lister | **OFF** (`ant-switch`, aria false) |
| Price Monitoring | Lister | **OFF** (`ant-switch`, aria false) |
| Process orders using "Fulfilled by AutoDS" | Orders | **ON** (`ant-checkbox-checked`) |
| **Automatic orders** | Orders | **ON** (`ant-checkbox-checked`) |
| Hipshipper | Orders | OFF |
| Mark order as Delivered automatically | Orders | OFF |
| Override customer's phone number | Orders | ON |

The brief says to connect with "Price Monitoring, Stock Monitoring and Auto Order OFF".
Two of those three hold. **Automatic orders does not** — it is already enabled for Amazon
US on this store, and the page states "Changes will be applied only for the new products",
so anything connected now inherits it.

That is almost certainly deliberate for the existing live dropshipping products. It was
not switched off, because that setting is global to the supplier and would change
fulfillment for every product on the store, not just the packs — far more disruptive than
this task.

Why it is not urgent today: the packs are DRAFT with zero stock, so no order can reach
them and automatic purchasing cannot fire. It becomes real the moment Gates 1 and 2 are
cleared. Before publishing, decide whether a pack order should automatically buy its
Amazon ASIN — a 6-pack is one ASIN at buy quantity 1 and $159.95 of real money per
mistake.

## GATE 4 — discount exposure  ✅ CLEAR

The packs auto-joined `Free Item Code - Eligible (internal)` 305504780339, which the brief
flagged as a launch risk. Checked all 729 discount nodes, 450 of them ACTIVE:

- **0** active discounts target collection 305504780339. Membership is currently inert.
- 168 active discounts target all items: 160 at 15% off, and single codes at 5%, 10%, 20%,
  $5, $8, $12, $15 and $20 off.
- **0** could make a whole pack free.

So a free-item code cannot currently zero a $159.95 pack. Re-check if a new free-item
promotion is ever pointed at that collection.

---

## Order of operations once the owner decides

1. Confirm the AutoDS plan can take 56 more variations (or accept the upgrade).
2. Upload the 56-row CSV, monitoring and Auto Order OFF, then read back every Buy ID,
   literal supplier size and colour.
3. Set real verified inventory on the 56 variants.
4. Publish the three packs to Online Store.
5. Enable the routes, install the nine scoped files together, run the Phase 5 storefront QA
   at 393px and 1440px against the baseline screenshots.

Steps 1-4 are prerequisites for 5. The nine files are already built against current live
MAIN and pass 47/47 tests; nothing else is waiting on the code.
