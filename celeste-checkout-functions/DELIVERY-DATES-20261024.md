# Checkout arrival-date alignment — prepared, not released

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
No live shipping settings or app release changed.

## Activation dependencies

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
