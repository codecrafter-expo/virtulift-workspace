# Live V3 product / checkout delivery-date synchronization

Approved and deployed 2026-10-24 to main theme 146022301747.

The product-page calculation now uses America/New_York, matching Shopify's
trusted store clock used by the checkout delivery function. Standard uses four
business days, express two, and both advance by one day at 14:00 store time.
The displayed dates refresh within one second of a store-hour boundary and on
return to a visible tab. The browser's timezone no longer changes the estimate.

The original 334214-byte section exceeds Shopify's current 256 KB save limit.
`build.py` extracts three existing scripts into snippets, passing all referenced
local Liquid variables, and asserts exact reconstruction before writing the
255183-byte updated section. No script behavior, pricing, product media, or
picker markup was otherwise changed.

Files deployed, in dependency order:
1. `after/snippets/clx-pdp-pair-script.liquid`
2. `after/snippets/clx-pdp-variant-script.liquid`
3. `after/snippets/clx-pdp-shoplook-script.liquid`
4. `after/sections/clx-square-pdp.liquid`

The first oversized upload was rejected, not saved. The smaller section upload
succeeded after the snippets were uploaded. All pushes used exact file names and
`--nodelete`; the existing live theme was not replaced or republished.

## Verification

`test-parity.mjs`: 14 comparisons in each of Los Angeles and Tokyo browser
timezones, including New York midnight, 14:00 cutoff, weekends, DST and year rollover.

Live bot-labelled checkout QA used an available Black / 7/8 Length / M variant,
quantity two; the existing BOGO discount still applied. Product and checkout
both showed Thu October 29 free and Tue October 27 express at $9.99. Selecting
each shipping option succeeded. Desktop and mobile screenshots are in `qa/`;
`qa/summary.json` records the verified state. No payment or order submission.
The dedicated QA cart was cleared. Private checkout URL, cookies and address
screenshots stayed in the OS temporary directory and are not versioned.

## Rollback

Keep the three snippets and push only `rollback/sections/clx-square-pdp.liquid`
to theme 146022301747 with `--nodelete --allow-live`. That restores the original
buyer-local date logic while staying within Shopify's size limit. The verbatim
original is in `before/`, but it exceeds the current save limit and should not
be pushed directly.

For checkout, restore app version `mm-handover-20261012` and set Delivery
estimates to Automated with Next business day fallback fulfillment.
