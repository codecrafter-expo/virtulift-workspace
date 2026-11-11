# Execution status — V10 fixed-pack install, 2026-11-10

Phases 1, 3 and the local half of 5 are done. **Phase 2 is blocked on a decision, and
Phase 4 must not run until it clears.** Nothing on the live store was changed by this run.

## Phase 1 — live baseline verified, rollback captured  ✅

- Store `5k20rb-1r.myshopify.com`, MAIN theme `146022301747` confirmed. **The store is at
  20 themes, the hard cap**, so no duplicate-theme staging is possible.
- V10 `8057659490355`: ACTIVE, handle `…-v10-0`, template `square-hero-v10`, 96 variants,
  published. Untouched.
- The three pack products are present and correct: `8063828328499` (12), `8063827378227`
  (20), `8063827443763` (24) — all DRAFT, **zero** component-requiring variants, every
  variant tracked and DENY, no invented stock.
- All 56 CSV SKUs exist on the live pack products; 56 distinct BuyIDs, none blank.
- Rollback captured in `rollback-main-20261110-203844/` with per-file md5: the five
  existing MAIN files the patch touches. The other four scoped files confirmed absent
  from MAIN (they are new).

## Drift check — the handoff was current  ✅

All five pre-existing scoped files first appeared to have drifted from the package's
snapshots. They had not: four are **byte-identical to live once a trailing newline is
normalised**, and the fifth (`clx-v10-presets.js`) was compared against a minified CDN
capture rather than a theme snapshot. The handoff had been rebased on genuinely current
MAIN, including the `sb-cart.js` changes made earlier today.

## Phase 3 — rebuilt on fresh live MAIN  ✅

Rather than trust the snapshot, both builds were re-run against sources fetched from MAIN
at execution time (`fresh-main-source/`):

- `build_staged_ui.py` → `staged-ui/build-fresh/` — 8 files, `catalogEnabled: false`.
- `build_cart_adapter.py` → `staged-cart/build/assets/sb-cart.js`, source sha256
  `9262d54aade844da…`.

Every `count(old) == 1` patch-hook assertion held against today's live code, which is the
real check: the patch points still exist. Output is identical to the shipped build apart
from the same trailing newline. All five built JS assets pass `node --check`.

Tests re-run after the fresh rebuild: **47 pass, 0 fail** (21 resolver + 11 cart + 15
adapter). `validate_handoff.py` passes.

## Phase 2 — BLOCKED, and why  ⛔

The three pack products are **not in AutoDS at all**. Checked directly: Untracked Products
holds 453 items ordered by Shopify id, and the last page ends at `8021658697779`. The packs
are `8063…`, above every id AutoDS knows. The live V10 product `8057659490355` is missing
too, so AutoDS has not ingested anything created today — this is a stale catalogue, not a
filter artefact.

The CSV is ready and its columns match what AutoDS asks for (BuyId, ProductId, Supplier,
SupplierRegion required; VariantSKU optional — inspected in the import dialog, nothing
uploaded). But importing connections for product ids AutoDS has no record of is not a
connection.

The supported fix is **Settings → Store Settings → Resync Store**. Its own description:
resync "will automatically remove any products no longer listed in your store", mark
unlisted ones Untracked, and "sync the price and quantity from your store". That is an
account-wide operation across all 453+ products and every existing supplier mapping, not a
V10-scoped one. It was not run.

It also may not help on its own: the packs are DRAFT, so they are arguably not "listed".
Getting them into AutoDS most likely requires publishing them first.

## Phase 4 — NOT RUN, deliberately  ⛔

Installing the nine files live now would **break the live V10 page**. The pack picker adds
pack variants; those products are DRAFT and unpublished, and adding an unpublished variant
returns HTTP 422 "Cannot find variant" — the exact failure diagnosed and fixed on this
store earlier today. The brief's own gates say the same thing from the other direction:

- 4.3 "Mark routes enabled/mapped only after exact AutoDS readback" — no readback exists.
- 4.4 "Make only the **verified** new pack products available" — they are not verified.
- 4.5 install the route and adapter **together** — half of that is unsafe alone.

So the route stays staged and `enabled:false`, and nothing was published.

## Decision taken 2026-11-10: NOT YET

The owner was asked and said **not yet** to both steps below. So the packs stay
DRAFT, AutoDS is not resynced, no connection is saved, and the nine files stay
staged. Do not publish the pack products or run the resync in a later pass on the
assumption that it was merely unfinished - it was declined for now. Ask again
before acting on either.

## What needs a decision

Two steps, both outward-facing and both the owner's call:

1. **Publish the three pack products** to the Online Store channel. They would become
   publicly reachable by URL. Nothing links to them until the UI route is installed, so no
   shopper would find them, but it is still a live storefront change.
2. **Run the AutoDS "Resync Store"**, accepting that it touches the whole catalogue and
   re-syncs price and quantity for every product, not only V10's.

After both, the remaining work is mechanical and already prepared: upload the 56-row CSV,
read back every Buy ID / literal size / colour with monitoring and Auto Order OFF, enable
the routes, install the nine files, and run the Phase 5 storefront QA.

## Not done, and not claimed

No AutoDS connection saved. No resync. No product published. No theme file written. No
order placed. No supplier contacted. Storefront cart QA at 393/1440 against the baseline
screenshots is still outstanding because it can only run once the route is installed — and
cart writes from the QA bot are currently being refused with HTTP 429 regardless.
