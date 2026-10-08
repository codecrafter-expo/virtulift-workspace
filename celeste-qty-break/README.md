# Celeste PDP quantity break — Buy 2 Get 1 Free / Buy 1

**Status: LIVE on theme `146022301747` since 2026-10-05.**
Rebuilt from the Silixwear PDP (Rapi Bundle "prestige bars"), restyled onto Celeste tokens.

## Where it lives

| File | What |
|---|---|
| `theme/snippets/clx-qty-break.liquid` | The whole widget — markup, CSS, JS. Self-contained. |
| `theme/templates/product.buy-2-get-1-free.json` | One `custom_liquid` block, `clx_qty_break`, between `clx_fit_cue` and `add_to_bag_p4Lym4`. |
| `backup/LIVE-146022301747__*.ORIGINAL.json` | Byte-exact live template before the change. **The rollback.** |
| `tools/push_live.py` | Writes to the published theme, with backup + diff assertion + read-back. |
| `tools/patch_template.py` | Same patch against an unpublished theme (refuses live). |

**The section file was not touched.** `custom_liquid` is a `"type":"liquid"` setting, so it
evaluates `{% render %}` and resolves `section.id`. Zero diff to the 276 KB PDP section.

## Scope — read this before widening

245 active products share `templates/product.buy-2-get-1-free.json`. The snippet is gated
to an explicit handle allowlist so only the two commissioned PDPs render it:

- `ultrasculpt-everyday-legging-b2g1f-49-95` — UltraSculpt™ High-Rise Pocket Legging, $49.90
- `lamour-ultrasculpt-high-waisted-scrunch-...-leggings` — Sculpt Scrunch Pocket Legging, $39.95

To roll out to **all 100 products in the `buy-2-get-1-free` collection**, change the block's
setting to `{% render 'clx-qty-break', qb_section_id: section.id, qb_product: selected_product, qb_all_eligible: true %}`.
Or extend the list with `qb_handles: 'handle-a,handle-b'`.

Second gate: the widget renders **nothing** unless the product is in the manual collection
`buy-2-get-1-free` (300378325043), because that collection is the *only* thing that grants
the discount. A product that leaves the collection silently loses the widget rather than
advertising an offer the cart will not honour.

## How the offer is actually granted

Automatic BXGY `1466095829043` "Buy 2, Get 1 Free" — ACTIVE, no end date, `usesPerOrderLimit: 4`,
gated solely on membership of the manual collection. **This snippet grants nothing**; it only
puts 3 units in the cart so the discount can fire.

Neither target is in `offer-volume-break`, so the stacking trap (free item *and* 20% off) does
not apply here. Re-check that if you add products.

## How the add works

`snippets/hl-bag-router.liquid` already intercepts the PDP form and posts `new FormData(form)`
to `/cart/add.js`. So the widget never adds to cart itself — it just **shapes that form**:

- **Buy 1** → untouched. Native `name="id"` input, native path.
- **Buy 2 Get 1 Free** → native `id` input is `disabled` (FormData skips it) and six hidden
  inputs `items[0..2][id]` / `[quantity]` are written, carrying `form="pdp-product-form-<sid>"`
  (the same out-of-form trick the theme's own `quantity_selector` block uses).

One request, one add, the router's error handling / bag bar / badge refresh all intact.
Re-synced on tier change, dropdown change, main-swatch click, and on `pointerdown`/`keydown`
of the Add to Bag button — so the form is correct at the instant the router reads it.

If no size is chosen the widget leaves the form alone, so the section's own
"Please Select Size" gate is what the shopper meets.

## What this actually is now (2026-10-05, 3rd revision)

The **volume-tiers component**, as asked for. It turned out the live theme ALREADY
carries it:

| Piece | Where it already lives |
|---|---|
| Markup + CSS | `snippets/product-volume-tiers.liquid` (10.5 KB — a *later* revision than the one on theme 145484972083: savings measured against compare-at, and a tier can carry a fixed bundle price) |
| Compiled CSS | `compiled_assets/styles.css`, built from that snippet's `{% stylesheet %}` |
| Behaviour | `assets/theme.js` — `class VolumeTiers`, `customElements.define('volume-tiers', …)`, loaded on every page |

So `clx-qty-break.liquid` reimplements **none** of it. It emits that snippet's markup
and the theme's own stylesheet and VolumeTiers class take over: radios, price maths,
the quantity write, the tier/quantity sync are all theme code running untouched.
We cannot `{% render 'product-volume-tiers' %}` directly only because it reads tier
settings off a `block` object, and a `custom_liquid` block has no `tier_*` settings.

Three things the file adds, each marked `PORT:` in the source:

1. **Colours.** The theme's own `--color-*` tokens are the **purple layer** —
   `--color-accent #6a4c93`, `--color-border #e1daea`, `--color-sale #a8305b`,
   `--color-background #f4f1f8`, `--radius-card 2px`. Rendered against those the
   component comes out purple. The same token names are repointed at the landing
   page's `--hlp-*` palette (`--hlp-green #244317`, `--hlp-line #dddddd`,
   `--hlp-red #b40a0a`, `--hlp-text #333333`, `--hlp-muted #747474`), with the
   measured live values as fallbacks. **No component rule is rewritten** — only what
   the rules resolve to. Two exceptions, both forced: the section's
   `.m-product-info--wrapper span { color: … }` and `.pdp-info-panel span
   { font-size: 11.5px !important }` outrank the component's single-class rules, so
   the badge/savings text colour and the tier type scale are restated.
2. **A quantity hook.** `VolumeTiers.quantityInput` looks for
   `[data-product-quantity] input`, then `#ProductForm-<section>`. This PDP has
   neither, so without it every shopper choosing the 3-pack would add **one** unit at
   full price. One hidden input, bound to the real form by the `form` attribute.
3. **A variant bridge.** `VolumeTiers` re-renders on a `variant:change` event this
   theme never fires. The bridge reads the hidden id input after a colour/size click
   and dispatches the event the component already listens for, restating `data-total`
   so the bundle price follows the variant.

**The 3-pack is three of the same colour/length/size.** This component is
quantity-driven, as built — there are no per-unit pickers. The earlier per-unit
dropdown build is kept at `theme/snippets/clx-qty-break.DROPDOWN-VERSION.liquid.bak`.

**Why `data-total` and not a percent.** Buy 2 Get 1 Free is one unit off three =
33.333%, and at the schema's integer percent that renders $49.40, not $49.90. The
component's own `tier_N_total` path states the charged total exactly.

**What "Save" is measured against.** The live component measures savings from the
**compare-at** price, so the one-pair tier shows a saving too. On UltraSculpt that is
3 × $54.95 = $164.85 struck against $99.80 → "Save $65.05". The arithmetic on screen
is self-consistent and uses the store's own compare-at, the same basis as the headline
$49.90 / $54.95. The *cart* discount is $49.90 (the BXGY). To show the pure BXGY basis
instead ($149.70 struck, Save $49.90), set `data-compare-price` to the price rather
than the compare-at.

## Verified live (2026-10-05)

| Check | Result |
|---|---|
| UltraSculpt 3 mixed variants | $149.70 → **$99.80**, discount $49.90, all 3 lines tagged "Buy 2, Get 1 Free" |
| Sculpt Scrunch 3 mixed variants | $119.85 → **$79.90**, discount $39.95 |
| Buy 1 tier | 1 item, native `id` path, `items[]` absent, discount $0.00 |
| Mixed colour + length + size | Qualifies (Black/Full/XL + Tibetan Red/7-8/M + Black/7-8/L) |
| Non-allowlisted product, same template | Widget absent |
| Responsive 360 / 768 / 1440 | Component fills the column (328/328, 303/303, 444/444); no horizontal overflow at any width |
| Colours | accent `#244317`, border `#dddddd`, savings pill white on `#b40a0a`, badge white on `#244317`, card radius 12px — none of the purple layer |
| Tier switching | Buy 2 Get 1 Free → `quantity=3`; One pair → `quantity=1`; back → `3` |
| Live cart, clean session (no preview cookie) | `id` + `quantity=3` → 3 units, $99.80, discount $49.90, both lines tagged "Buy 2, Get 1 Free" |

A free "Belt Bag" line appears in the cart on the storefront — that is a pre-existing
store app, not this widget. A pure `/cart/add.js` call adds exactly the 3 leggings.

## Two pre-existing bugs found on the way — both FIXED 2026-10-05

1. **`hl-pdp-parity.css` hid PDP blocks by class SUBSTRING.** `[class*="eta"]` matches *any*
   class containing "eta" — `__meta`, `__beta`, `__details`. It silently hid this entire
   widget. Audited all 63 JSON templates and every `custom_liquid` block in the theme:
   **nothing** matched `[class*="delivery"]`, `[class*="eta"]` or `.celeste-delivery`, so the
   two substring matchers were pure landmine (the blocks they were written for are gone;
   `snippets/hl-pdp-parity.liquid` now hides them by text content). Narrowed to the explicit,
   intended target:

   ```
   - [data-hl-block="custom_liquid"]:has(.celeste-delivery, [class*="delivery"], [class*="eta"])
   + [data-hl-block="custom_liquid"]:has(.celeste-delivery)
   ```
   `tools/fix_parity_css.py` (backup: `backup/LIVE-146022301747__hl-pdp-parity.ORIGINAL.css`).

2. **`custom.pdp_variant_matrix` on the UltraSculpt product was cross-wired.** Product
   `7990595289139` carried a 270-row matrix whose variant ids **all** belonged to
   `7988997029939` "Sculpt High-Rise Pocket Legging" ($34.95) — zero overlap with its own.
   The section merges that metafield to get past Liquid's 250-variant cap, so for the 20 real
   variants beyond the cap the main picker could bind a *different product's* variant to Add
   to Bag. Cause: the product was duplicated out of the `hl-*` family and inherited the
   metafield, and `bsc_matrix.py` scopes itself to `handle:hl-*`, so no run ever corrected it.
   Rebuilt with the same encoder — now 270/270 overlap.
   `tools/fix_variant_matrix.py 7990595289139 --write`.

   Audited all 8 products carrying the metafield: the other 7 were already 100% correct, so
   this was the only one. **Side effect:** the quantity break now offers all 29 colours
   instead of 27 — the two colours living past Liquid's 250-variant cut are reachable again.

## Rollback

```bash
python tools/push_live.py 146022301747   # dry run, shows the diff
```
To revert: re-upsert `backup/LIVE-146022301747__product.buy-2-get-1-free.ORIGINAL.json` as
`templates/product.buy-2-get-1-free.json`. The snippet can stay — nothing renders it once the
block is gone.

## Deliberately omitted

Silixwear runs a "SAVINGS EXPIRE IN 28:42" countdown. The Celeste BXGY has `endsAt: null` —
there is no deadline, so a countdown would be a false scarcity claim. Give the discount a real
end date and it can be switched on.
