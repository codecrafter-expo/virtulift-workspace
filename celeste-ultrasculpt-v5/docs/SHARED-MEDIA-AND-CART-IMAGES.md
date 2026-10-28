# The shared photo library, and the two ways it broke the V3.0 page

Two separate faults, found 2026-10-28. One was mine; the other had been there all along.
Both are fixed on V3.0 and both have a script, because both will come back.

```bash
python restore_alts.py              # alt text -> original colour names   (--write)
python fix_variant_images.py        # variant -> a photo of its colour    (--write)
```

## The fact underneath both

`productDuplicate` does **not** copy media. V3.0, V2.0, the base UltraSculpt and both V5
products are attached to the **same 62 MediaImage records** — verified by comparing media
ids: 62 of 62 shared. `alt` lives on that record, so **one photo has one alt for every
product using it**. There is no per-product alt without uploading new files.

## Fault 1 — I broke the swatches by renaming alt text (mine)

The V5 build renamed three colourways to the supplier's names and moved the media alt
text with them, because the gallery picks a colourway's photos by matching the colour
name against the alt. `swap_colour.py` was restricted to the two V5 product ids, which
looked like enough and was not: the write went to shared files.

Result — three products still had option values `Volcanic Ash`, `Evening Red` and
`Grass Grey Green` while the photos said `Midnight Navy`, `Teal` and `Army Olive`. Those
swatches matched nothing, so clicking one emptied the gallery. It also hit the V5 4-pack,
which had *kept* `Evening Red`: the alt had been moved to `Teal` for the 2-pack page.

`restore_alts.py` put all 31 frames back. The V5 pages now map their new names onto the
original alts via `colour_alt_aliases` in `data/allowed-colour-sets.json`, read by both
the Liquid (`sq_calt`) and the gallery JS (`clxAltName`). When the recolour pass gives a
colour real frames, those upload as **new files on the V5 products only** and the alias
for that colour comes out.

**The lesson:** `fileUpdate` is a store-wide file operation. Restricting a script to a
product id does not restrict a write to that product's files.

## Fault 2 — the cart showed Black for every colour (not mine, pre-existing)

The cart line image does not come from the PDP gallery. Shopify takes it from the
**variant's own assigned media**, falling back to the product's featured image. On V3.0,
**80 of 96 variants were assigned `Black - The legging`** — only the 16 Black variants
were right — so adding Carbon to the bag put a black legging in the bag.

This was not caused by the alt text and not by anything here: `fileUpdate` only ever
writes alt text, and no script in this project assigns or reorders variant media. The
variants simply never had per-colour media assigned and all inherited the first image.

`fix_variant_images.py` points each variant at the hero frame of its own colour
(`"<Colour> - The legging"`). Verified on a real cart via the myshopify origin: Carbon,
Volcanic Ash and Evening Red each came back with their own photo and their own file.

It refuses to run when a colour has no matching photos, which is the signature of
fault 1 — so run `restore_alts.py` first if it ever stops.

## Still carrying fault 2

Both UNLISTED, both sharing this library, neither touched because the request was V3:

| product | id | wrong |
|---|---|---|
| base UltraSculpt (`square-hero`) | `8021324103731` | 24 of 96 |
| V2.0 (`square-hero-v2`) | `8021462777907` | 80 of 96 |

```bash
python fix_variant_images.py --product 8021324103731 --write
python fix_variant_images.py --product 8021462777907 --write
```

## Unrelated: the live theme's PDP section was replaced on 2026-10-26

Not from this project, and worth knowing because it changes the V3.0 page. At
**23:37:51Z** five files on MAIN `146022301747` were rewritten one second apart:
`sections/clx-square-pdp.liquid`, all three `product.square-hero*.json` templates, and
then `snippets/clx-square-pdp-styles.liquid` at 23:44:22Z.

The section went from **258,225 to 334,214 bytes** (3,042 → 4,561 lines). It no longer
renders `clx-pdp-pair-script`, `clx-pdp-variant-script` or `clx-pdp-shoplook-script` —
those are inlined back into it, so the refactor was reversed. The snippet files still sit
on the theme, unrendered.

**Correcting a first reading of this:** I initially took the inlined copies for *older*
versions and said fixes had stopped running. They have not. Comparing each snippet line
by line against the live section: of 349 substantial lines in `clx-pdp-pair-script`, 208
in `clx-pdp-shoplook-script` and 452 in `clx-pdp-variant-script`, **zero are missing from
the live section**. The inlined copies carry everything the snippets carry. Nothing is
duplicated either, so no script runs twice. The cost of the un-refactor is maintenance —
two places to edit — not behaviour.

**One real regression**, in the section body rather than the snippets: the delivery-date
calculation lost its store-clock pin.

```
// Match checkout's Shopify store clock, independent of the buyer's timezone.
var STORE_TIME_ZONE = 'America/New_York';
```

Three such lines were in the 23:23Z section; the live section now has none, so the
"Arrives <date>" promise is computed in the **buyer's** timezone and can disagree with
checkout for anyone outside Eastern.

**The template change was deliberate copy, not damage.** All three `square-hero*.json`
templates kept their 11 sections and every block. Only three settings moved, the same
edit across all three:

| setting | before | after |
|---|---|---|
| `sq_promo_offer` | `Buy 1, Get 1 Free` | `Early Black Friday Sale - Buy 1, Get 1 Free` |
| `sq_pair_offer` | *(empty)* | `Buy 1, Get 1 Free` |
| `sq_promo_tail` | `ENDS SOON!` | *(empty)* |

So someone was staging an Early Black Friday Sale banner. That also explains why three
templates were written one second apart.

`src/live/clx-square-pdp.liquid` in this repo is a verbatim copy of MAIN's section as of
**23:23:43Z**, fourteen minutes before the overwrite (md5 `d967ff75…`), so it is a usable
rollback for the section. There is no local copy of `product.square-hero.json` or
`product.square-hero-v2.json`, so a full restore needs Shopify's own theme version
history, not this repo. Nothing has been restored — it is a live theme and that is gated.
