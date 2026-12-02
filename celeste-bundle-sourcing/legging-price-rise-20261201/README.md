# Every remaining legging up $10, the $20.95s to $44.95

Asked for on 2026-12-01, straight after the catalogue prune: "keeping the price
of [the V10 page] and ultrasculpt sports bra the same please increase price of
remaining active leggings by $10 and increase the $20.95 to $44.95".

## What moved

| | |
|---|---|
| products repriced | **60** of the 61 still ACTIVE |
| variants repriced | **3,488** |
| of those carrying a compare-at | **3,119** |
| variants at $20.95 -> $44.95 | 6 |
| errors | 0 |

Compare-at was the one real decision, and it went back to the owner: 3,119
variants advertise a strikethrough, and raising price alone would have collapsed
those sales - the B1G1F legging would have gone to $59.95 against a $59.95
compare-at, a saving of nothing. The owner chose **move compare-at by the same
amount**, so every product keeps the exact saving it advertises. The six $20.95
variants moved +$24 on both sides.

Price endings survive the arithmetic: a $10 step keeps .95 at .95 and .99 at .99
(see the house rule - sale .95, non-sale .99).

## What did not move, and why it matters

| product | |
|---|---|
| `8057659490355` V10.0 landing page | **$64.95, untouched** |
| `8085767815219` UltraSculpt Sports Bra | $39.95, UNLISTED |
| `8065744306227` UltraSculpt Sports Bras | $39.95, UNLISTED |

The V10 exclusion is not just a preference. Its bundle Function asserts that
every line's unit price is exactly `BASE_USD = 64.95` and bails out otherwise,
and `assets/clx-v10-cart.js` then refuses the whole bundle with "The bundle price
or free pairs could not be confirmed." Repricing that product by a dollar would
have stopped that page selling, the same symptom fixed on 2026-11-30. Anyone
changing this price later has to change `TOTAL_USD` and the three theme files
with it - see `../v10-shopify/tier-price-20261127/`.

The two sports bras are UNLISTED, so they were never in the ACTIVE set this walks
in the first place; they are excluded by id as well, belt and braces.

## Verified

`verify_prices.py` re-reads every variant and recomputes the expected figure from
the snapshot: **3,488 checked, 3,488 correct, 0 wrong**, V10 still a flat $64.95,
both bras still $39.95. The V10 page was then re-checked on a real cart and still
sells tier 2 at $99.95.

## One pre-existing oddity, carried forward not introduced

Variant `44935919894579` was priced **$44.99 against a $44.95 compare-at** - the
compare-at already sat below the price, so it advertised a negative saving. The
$10 step moved both and it is now $54.99 against $54.95. It was flagged rather
than quietly "corrected", because picking a new compare-at would be inventing a
number nobody asked for.

## Rollback

```powershell
cd C:\Users\keita\OneDrive\Desktop\celeste-bundle-sourcing\legging-price-rise-20261201
python raise_prices.py --rollback price-rollback-20261202T043540Z.json --confirm
```

That file holds the price and compare-at of all 3,488 variants as they were
before the run.
