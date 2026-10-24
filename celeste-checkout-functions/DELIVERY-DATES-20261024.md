# Checkout arrival-date alignment — live and verified

## Activation receipt (2026-10-24)

User explicitly approved making the change live, the store-wide setting change,
and product-page timezone alignment. Released `delivery-dates-live-20261024`:
https://dev.shopify.com/dashboard/190245340/apps/416899530753/versions/1180194701313

The initial draft below remains unreleased: it carried unrelated local app
configuration differences. `shopify.app.delivery-dates.toml` preserves the
previously active app URL, handle, embedded setting, scopes, redirect URL, and
webhook version. No extension was removed and no permission scope was added.

Shopify native Delivery estimates is now Off, verified in admin. Custom rolling
arrival labels are active. Live V3 product clock now uses America/New_York.
Its oversized section required extracting three unchanged scripts into snippets;
the saved section is 255183 bytes. Script reconstruction tests prove extraction
preserves their contents. Product source backup and size-safe rollback are in
`../celeste-shopify-theme/delivery-dates-20261024/`.

Live checkout QA at 2026-10-24 12:36 EDT verified:
- Free shipping — Arrives Thu, October 29; $0.
- Express shipping — Arrives Tue, October 27; $9.99.
- Priority shipping — Arrives Mon, October 26; $35.
- Free and express independently selectable, each matches the live product page.
- Browser timezone America/Los_Angeles; desktop and 390px mobile; no horizontal overflow.
- Separate CelesteQAbot cart cleared to zero items; no payment submitted or order placed.

Screenshot and structured evidence: `../celeste-shopify-theme/delivery-dates-20261024/qa/`.
Four checkout unit tests plus 28 browser-timezone/cutoff/DST/year-boundary parity
comparisons pass. Compiled WASM test passed before release.

## Original preparation record

Requested product: https://celestelamour.com/products/ultrasculpt-high-waisted-tummy-control-leggings-v3-0

Live source read on 2026-10-24 with CelesteQAbot: main theme 146022301747,
4 business days free, 2 express, 14:00 buyer-local cutoff. Shopify admin uses
Automated delivery estimates with Next business day fallback fulfillment.
General profile 91975221299 has Standard (3-5 Business Days), Expedited
(2 Business Days) at $9.99, and Priority (1 Business Day) at $35.

## Prepared change

Exact domestic rate titles receive rolling arrival labels. Existing duplicate
suppression, free-first ordering, prices, and unrelated rate names are preserved.
Dates use Shopify's trusted store-local date and 14:00 cutoff. Four unit tests
pass and the compiled WASM run succeeds (686069 instructions) for:

- Free shipping — Arrives Thu, October 29
- Express shipping — Arrives Tue, October 27
- Priority shipping — Arrives Mon, October 26

Input: 2026-10-24 before cutoff. Dates roll forward after cutoff.

Unreleased Shopify version: delivery-dates-20261024
https://dev.shopify.com/dashboard/190245340/apps/416899530753/versions/1180162818049

Current released version / rollback: mm-handover-20261012.
At preparation time, no live shipping settings or app release had changed.

## Activation dependencies (resolved above)

1. User decision on disabling Shopify automated delivery dates, a store-wide
   setting. Otherwise native predictions conflict with custom arrival labels.
   Unmatched services keep their names/transit descriptions but lose native
   calendar-date predictions when the global setting is Off.
2. Align product-page clock to the same store timezone before claiming exact
   parity for customers in every timezone. The live product currently uses the
   customer's browser clock; the prepared function uses the store clock.
   A buyer near cutoff in another timezone can still see a one-day difference.
3. Verify a real checkout with bot-labelled traffic, including cutoff/weekend
   behavior, before reporting end-to-end success. The current evidence is a
   live-source read and compiled-function test, not rendered checkout QA.

To roll back an activation, restore app version mm-handover-20261012 and restore
Delivery estimates = Automated, Fulfillment time = Next business day.

Existing default integration fixtures describe older city-based renaming rules;
the new focused tests do not claim that legacy suite passes.
