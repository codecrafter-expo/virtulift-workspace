# Catalogue pruned to the leggings: 361 products drafted, 68 left live

Asked for on 2026-12-01: "draft all products except ultrasculpt sports bra and
all leggings products (draft all gymshark leggings), and keep all packs/pairs
UltraSculpt High-Waisted Tummy Control Leggings", with five titles named.

## The five titles did not mean what they looked like

The five named titles match five products exactly - but **the product the
storefront actually sells is not one of them.** It is titled
`UltraSculpt High-Waisted Tummy Control Leggings **V10.0**` (`8057659490355`),
and the exact-title match `8082323996723` is a supplier mirror
(`/products/ultrasculpt-v10-single-supplier-mirror`). Drafting on titles alone
would have taken down the V10 landing page and, with it, the bundle offers fixed
the day before.

Two live Buy 1 Get 1 Free leggings (`7990595289139`, `8020789329971`) were in the
same position: named by an ACTIVE discount, not named by the owner.

So the scope was put to the owner with three readings priced out, and they chose
**"the five + every Celeste legging"**.

## Rule applied

```
KEEP   status ACTIVE, vendor is not Gymshark, and "legging" appears in the
       title or the product type
DRAFT  every other ACTIVE product
NEVER TOUCHED  anything already DRAFT or UNLISTED
```

That last line is what kept the two UltraSculpt sports bras
(`8085767815219`, `8065744306227`) and both pack pages out of this entirely -
they are UNLISTED, not ACTIVE, so "draft everything except the sports bra" never
applied to them.

Eight products were pinned as must-keep and asserted **before** the run and again
after: the five named, the V10.0 page, and the two B1G1F leggings.

## Result

| | before | after |
|---|---|---|
| ACTIVE | 429 | **61** |
| DRAFT | 55 | 423 |
| UNLISTED | 17 | 17 |

361 products drafted in total: 359 by the rule (168 Gymshark + 191 Celeste tanks,
bras, dresses, pants, shorts, bikers) and 2 more on a follow-up instruction -
`7963841167411` Animal Print Legging and `7963839234099` Storm Seamless Legging,
which carry the Celeste vendor but have `gymshark-...` in their public handles.
The rule keys Gymshark off the vendor field, so it had kept them; they were
flagged rather than silently overridden, and the owner said to draft them too.

Then seven more on further instruction, taking ACTIVE to **61**:

- `draft_named_leggings.py` - the denim, leopard and cargo-pocket families:
  Back-Pocket Denim, Crossover Denim, Denim Capri, Luxe Denim, Sculpt Leopard,
  Cargo Pocket Legging.
- `Pleated Skirted Stirrup Legging` (`7847406239795`), given by URL.

Verified after the fact (`verify-*.json`): 8/8 must-keeps still ACTIVE, **0**
Gymshark-ish products still ACTIVE by vendor, handle or title, and **0** remaining
ACTIVE products that are not leggings. No errors in 368 mutations. The V10 page
was re-checked on a real cart afterwards and still sells tier 2 at $99.95
(4998 + 0 + 4997 + 0), so nothing in the prune disturbed the bundle.

## 49 of the 61 survivors have no stock

`Everyday Scrunch Legging` is at **-3** and `Luxe Sculpt Capri Legging` at **-1**,
i.e. oversold; another 47 sit at 0. They are live and advertisable but cannot be
bought. Nobody asked for them to be touched, so they were not - but a catalogue
trimmed for focus probably does not want 49 unbuyable pages in it.

## One judgement call worth revisiting

`7847408730163` **UltraSculpt Scrunch Capri** was drafted: neither its title nor
its product type contains "legging". `Luxe Sculpt Scrunch Capri Legging` and
`Plus Sculpt Scrunch Capri Legging` were kept, because theirs do. If capris should
count as leggings, that one product is a one-line rollback.

## Rollback

`rollback-<stamp>.json` holds the prior status of all 501 products, and
`keep-list-<stamp>.txt` lists what stayed live.

```powershell
cd C:\Users\keita\OneDrive\Desktop\celeste-bundle-sourcing\catalog-prune-20261201
python prune_catalog.py --rollback rollback-20261202T041357Z.json --confirm
python draft_gymshark_handles.py --rollback --confirm
python draft_named_leggings.py --rollback --confirm
```

The first restores every product to the status it had before the run; the other
two put back the Gymshark-handled pair and the six denim/leopard/cargo leggings.
The Pleated Skirted Stirrup Legging (`7847406239795`, 0 stock) is a single
`productUpdate` back to ACTIVE if it is wanted again.
