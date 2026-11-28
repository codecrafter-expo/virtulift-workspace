# V10 landing page: the 4-pair tier is $99.95 and the 6-pair tier $129.95

Asked for: "change the price of the buy 2 get 2 free to $99 it's currently $114.95",
then "change buy 3 get 3 free to 129.99", then "this should be for v10 landing page",
then "make it $99.95 and $129.95". The last figures are the ones built.

| Offer on the page | pairs | was | now |
|---|---|---|---|
| Buy 1, Get 1 Free | 2 | $64.95 | **unchanged** |
| Buy 2, Get 2 Free | 4 | $114.95 | **$99.95** |
| Buy 3, Get 3 Free | 6 | $159.95 | **$129.95** |

The unit price is untouched at $64.95, so the struck "bundle value" beside the
button still reads $129.90 / $259.80 / $389.70.

## The ladder lives in four places and all four had to move together

This page is not Shopify Bundles. It adds 2/4/6 ordinary legging lines and a
discount Function prices them down to the tier total, so the money and the page
are two separate systems:

| What | Where | Role |
|---|---|---|
| Function | `celeste-checkout-functions/extensions/celeste-b2g1f-per-product/src/v10-bundles.mjs`, `TOTAL_USD` | what Shopify **charges** |
| Theme | `snippets/clx-v10-source-part-2.liquid`, `priceOnButton()` | the price **printed on Add To Cart** |
| Theme | `assets/clx-v10-offers.js`, `prices` | the announced price (screen readers) |
| Theme | `assets/clx-v10-cart.js`, `totals` | the **gate**: it refuses the bundle unless the real cart sums to this |

That last one is why this is not a one-line edit. `clx-v10-cart.js` adds the
lines, re-reads `/cart.js`, and if the sum is not its own expected total it
**removes the lines again and shows an error**. A theme that disagrees with the
Function by one cent cannot sell at all. So the Function version was staged
first, then released and the three theme files pushed in the same command - the
window in which the two could disagree was a few seconds, not a deploy cycle.

## What was changed

1. `TOTAL_USD = [64.95, 114.95, 159.95]` -> `[64.95, 99.95, 129.95]`.
2. App version `v10-tiers-9995-12995-b-20261127` (`gid://shopify/Version/1269875179521`)
   staged with `--no-release`, compared against the active version, then released.
3. Three files upserted to the LIVE theme `146022301747`. No theme was published.

The per-slot split follows the existing rule - remainder cents go to the earlier
paid slot, so tier 2 charges 4998 + 4997 and tier 3 charges 4332 + 4332 + 4331.
Free slots are genuinely $0.00, not discounted-to-a-cent.

## Proof

- `node --test tests/v10-bundles.test.mjs` - 26/26, including the three
  presentment-currency cases recomputed for the new totals (EUR/JPY/KWD).
- The **built wasm** was run against real input, not just the source:
  `shopify app function run` charges **12995** on the repo's six-pair fixture and
  **9995** on `fixture-four-pair.json` (in this folder), with the free slots at a
  genuine zero.
- `compare-app-versions.mjs --baseline-tag v10-cart-20261110` - nothing added,
  nothing removed, no app-configuration change, `celeste-b2g1f-per-product`
  changed as intended. Eleven checkout UI extensions differ only in their
  rebuilt asset filenames (`script_path`); their sources are unmodified in git.
  (`candidate-b-vs-active-20261127.json` in `celeste-checkout-functions/v10-validation/`.)
- The whole live theme was re-scanned afterwards: of 563 text files, **none**
  still mentions 11495 / 15995 / 114.95 / 159.95.
- The LIVE storefront as CelesteQAbot, theme 146022301747 role main, adding a
  real bot cart at each tier. No order was placed.

  | tier | button | the bundle's own lines | total | artifact |
  |---|---|---|---|---|
  | 1 | $64.95 | 0, 6495 | 6495 | `live-verification-20261128T013044Z.json` |
  | 2 | $99.95 | 0, 4997, 0, 4998 | **9995** | `run-logs/tier2-measured-20261128T0132Z.log` |
  | 3 | $129.95 | 0, 4331, 0, 4332, 0, 4332 | **12995** | `probe-tier3.json` |

  Badges read "BUY n, GET n FREE" on every free row, and at tier 2 the page
  printed its own "Your 4-pair bundle has been added to your bag." - that line
  only appears once `clx-v10-cart.js` has re-read the real cart and agreed with
  it, so it is the gate confirming rather than a label.

### Why tier 2 is a log and not a json

The three-tier loop never completed in one pass. Tier 2 was measured twice and
the run that produced the json was aborted by the harness's own arithmetic: it
had not cleared the previous tier's bundle (a bare `POST /cart/clear.js` from
this UA is answered with a challenge rather than a clear), so it added tier 1's
leftover 0 + 6495 to tier 2's four lines and reported 16490. Tier 2's own four
lines in that same record are 0, 4997, 0, 4998. The harness now groups lines by
the bundle id the page stamps on them and clears through the page.

Further re-runs could not be completed: `/cart.js` now answers this bot UA with
Cloudflare's challenge HTML on **both** `celestelamour.com` and the myshopify
origin (`run-logs/bot-gate-blocked-20261128T0136Z.log`). The bot label is not
negotiable - dropping it would log the run as a real shopper and pollute
sessions and conversion rate - so the gap is stated rather than papered over.
**What is not independently re-measured is a single clean three-tier pass after
the final harness fix.** Each tier has been measured on the live store since the
change, but across three runs rather than one.

## Rollback

```powershell
cd C:\Users\keita\OneDrive\Desktop\celeste-checkout-functions
npm exec -- shopify app release --config delivery-dates --version v10-cart-20261110 --allow-updates
```

then upsert the three files in `live-backup-20261128T011119Z/` back to theme
146022301747 (`manifest.json` holds their md5s). Do the release first, for the
same reason it was done first here.

## Two things found on the way, not changed

1. **The three fixed-pack products are live and 20 of their variants are
   underpriced.** `8063828328499` / `8063827378227` / `8063827443763` are ACTIVE
   and published (17-18 November), not DRAFT as the project note says. The
   4-Pair product prices 12 of its 32 variants at $64.95 instead of $114.95
   (sizes S, 3XL, 4XL across all four colourways) and the 6-Pair product 8 of 32
   (S and 4XL). Those are buyable by URL today at the price of a single pair.
   They are a separate route - the landing page does not use them - so they were
   left alone, but they are a live exposure. `pack-variants-before.json` in this
   folder is the census.
2. **An app adds "Package Protection" ($2.99) to the cart.** Every bot cart
   above came back with that extra line. It does not touch the bundle maths -
   the page measures only lines carrying its own bundle id - but it means the
   cart total is never just the tier price.

## Also

`extensions/celeste-cart-transform-probe` was moved to `disabled/` before
staging. It was in the working tree but **not** in the active app version, so
releasing from `extensions/` would have added a new Cart Transform function to
the app as a side effect of a price change. `disabled/` is this repo's existing
convention for that (`disabled/checkout-validation`). The probe is inert - it
only fires on a cart attribute no shopper sets - and its own description says to
delete it once its question is answered.
