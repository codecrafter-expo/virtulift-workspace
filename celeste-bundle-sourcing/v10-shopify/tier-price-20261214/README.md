# V10 tier reprice, 2026-12-14

| offer | pairs | was | now |
|---|---|---|---|
| unit price (every variant) | 1 | $64.95 | **$34.95** |
| compare-at (every variant) | 1 | $59.95 | **$64.95** |
| Buy 1, Get 1 Free | 2 | $64.95 | **$34.95** |
| Buy 2, Get 2 Free | 4 | $99.95 | **$64.95** |
| Buy 3, Get 3 Free | 6 | $129.95 | **$99.95** |

The compare-at was **below** the price ($59.95 against $64.95), so Shopify rendered no
strike-through at all and the PDP showed a bare $64.95. It now reads `$34.95 $64.95 -46%`.

## What had to move together

Five places, not four - the variant price is the fifth, and it is the one the Function
validates against:

1. `v10-bundles.mjs` `BASE_USD` - the Function **rejects any bundle** whose line unit price
   is not exactly this. Repricing the variants without it kills every tier.
2. `v10-bundles.mjs` `TOTAL_USD` - what checkout charges.
3. `snippets/clx-v10-source-part-2.liquid` `priceOnButton()` - the Add To Cart label.
4. `assets/clx-v10-offers.js` `prices` - the aria-live announcement.
5. `assets/clx-v10-cart.js` `totals` - **a gate.** One cent of disagreement and the tier
   cannot be sold.

`6495` stays hardcoded in two places on purpose: the struck bundle value
(`money(6495*v10Count*2)`) and the bag's `_sb_cmp`. Both mean "compare-at per pair", and
$64.95 is now genuinely that - the figure stopped being invented and became the real one.

## The release

Staged with `--no-release`, proven, then released:

```
npx --no-install shopify app deploy --config delivery-dates --no-release --version v10-tiers-3495-6495-9995-20261214
npx --no-install shopify app release --config delivery-dates --version v10-tiers-3495-6495-9995-20261214 --allow-updates
```

**`--force` does not exist** on this CLI (5.1.x); the non-interactive flag is
`--allow-updates`. Deliberately **not** `--allow-deletes`: with only `--allow-updates`, a
release that would remove an extension fails instead of silently deleting it. That is the
guard, so do not reach for `--allow-deletes` when a release complains.

`compare-app-versions.mjs` **defaults to a stale baseline** (`delivery-dates-live-20261024`)
and reports a dozen false changes. Always pass `--baseline-tag <the active tag>`. Its
`--output` is resolved relative to `v10-validation/`, so pass a bare filename.

Result against the real active version `v10-tiers-9995-12995-b-20261127`: nothing added,
nothing removed, and once build hashes are normalised **every module is identical** except
the discount Function. The other two Functions rebuilt to byte-identical hashes, which is
what proves the build is deterministic and the b2g1f change is a genuine source change
rather than build noise. The 11 checkout UI extensions differ only in
`script_path` / `compressed_script_path` / `extension_points`, all of which embed the
rebuilt asset hash.

## The switchover

`v10_switch.py` prepares every byte offline - reads the theme files, applies the anchors,
runs `node --check` on the JS, collects the 96 variant ids - and only then opens the window:
release, reprice, push theme. If the release fails it exits before touching anything else,
which is exactly what happened on the first `--force` attempt.

**Window: 53.4s**, of which 49.2s was the release itself; the reprice and the theme push
took 4.2s together.

## Rollback

- `rollback-v10-prices-20261214.json` - all 96 variants at 64.95 / compare 59.95.
- `theme-backup/` - the three theme files byte-for-byte before the change.
- Release the previous version first, then restore prices and theme:
  `shopify app release --config delivery-dates --version v10-tiers-9995-12995-b-20261127 --allow-updates`

## Verifying

Two scripts, both tagged `CelesteQAbot`, both green on 2026-12-14:

- `verify_charges.py` - reads back the three served theme files, then builds a real bundle
  cart per tier straight through `/cart/add.js` with the bundle line properties and checks
  what Shopify charges. Independent of the page UI, so it isolates the Function.
- `verify_page_ui.py` - drives the actual PDP: picks length, size and a colour per pair,
  clicks Add To Cart, and reads the resulting cart.

Measured:

| tier | lines | charged | free lines | per-line | discount title |
|---|---|---|---|---|---|
| Buy 1, Get 1 Free | 2 | **$34.95** | 1 | 0 + 3495 | `Buy 1, Get 1 Free` |
| Buy 2, Get 2 Free | 4 | **$64.95** | 2 | 0+3247+0+3248 | `Buy 2, Get 2 Free` |
| Buy 3, Get 3 Free | 6 | **$99.95** | 3 | 0+3331+0+3332+0+3332 | `Buy 3, Get 3 Free` |

Through the page: "Your 2-pair bundle has been added to your bag", cart charges $34.95 with
one genuinely free pair.

### Three traps that each look exactly like a broken bundle

1. **The myshopify origin has its own cart cookie.** `POST
   5k20rb-1r.myshopify.com/cart/add.js` returns **200 with the items echoed back**, and then
   `/cart.js` reads **0 items** - because the session cookie belongs to the primary domain.
   Always use `celestelamour.com` for cart calls. This is the "200 with lines dropped"
   signature, and it is NOT the unpublished-variant cause it resembles.
2. **A 429 is silent.** Under repeated runs the store refuses the add, so the cart is empty
   with no guard warning and no console error. That reads as "the bundle was rejected". It
   is not a defect; back off and retry.
3. **`.pdp-option-selector` IS the choice, not a container.** Each length/size tile is its
   own `.pdp-option-selector[data-option-position="2"|"3"]` element. Looking for inputs or
   buttons *inside* one finds nothing, the bundle never gets a length or size, and Add To
   Cart does nothing at all - the page's own validation message is only created once `add()`
   runs, so there is no visible clue either.
