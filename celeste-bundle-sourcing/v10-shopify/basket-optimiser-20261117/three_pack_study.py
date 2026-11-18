"""Would adding the GYMGUN 3-pack make the basket book cheaper?

    python -I three_pack_study.py --prices <gymgun_prices.tsv>
    python -I three_pack_study.py --prices <file> --sweep

Re-runs the basket book with a GYMGUN THREE_PACKS block added and reports the
difference in cost and in garments shipped a band small.

Nothing here writes to catalog.py. The 3-pack is an overlay, so the study can be
run, read and thrown away without touching the live catalogue.

Two facts decide most of the answer:

  * GYMGUN's listing has a `team_name` axis: "Capri with Pockets" vs "Full Length
    with Pockets". Only Full Length is usable - catalog.py's own docstring says
    Capri is never substituted. 30 of the 103 child ASINs are Capri.
  * Of 25 colour triples, most contain a colour Celeste does not sell (pink,
    purple, leopard, camo, teal, orange, khaki...). Only the seven in MIXES map
    onto the Celeste six, and a pack is useless unless EVERY colour in it maps.

Only candidate rows are re-solved. A row whose chosen colours cannot contain any
usable mix can never select one - the DP rejects a block the moment its counter
exceeds the target - so its cost is unchanged by construction. This is exact,
not an approximation, and cuts the work by about two thirds.
"""
import argparse, collections, csv, itertools, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import catalog as C
import resolve_basket as R

BK, HF, VA, CB, ER, GG = ("Black", "Hot Fudge", "Volcanic Ash",
                          "Carbon", "Evening Red", "Grass Grey Green")

# GYMGUN colour triple -> Celeste colours. Full Length rows only.
# "Dark Gray"/"Gray"/"Grey" -> Volcanic Ash, "Navy" -> Carbon,
# "Burgundy" -> Evening Red, "Army Green"/"a Green" -> Grass Grey Green,
# "Brown" -> Hot Fudge. Mix 18's "a Green" confirmed by the owner 2026-11-18.
MIXES = {
    "01 Black/Black/Black":      [BK, BK, BK],
    "02 Black/Dark Gray/Navy":   [BK, VA, CB],
    "04 Black/Black/Dark Gray":  [BK, BK, VA],
    "05 Black/Gray/Burgundy":    [BK, VA, ER],
    "07 Black/Gray/Army Green":  [BK, VA, GG],
    "12 Black/Dark Gray/Brown":  [BK, VA, HF],
    "18 Black/Burgundy/a Green": [BK, ER, GG],
}


def load_three_packs(path):
    """[(name, [colours], {band: (asin, price)})] from the fetched price table."""
    bysize = collections.defaultdict(dict)
    missing = []
    with open(path, encoding="utf-8") as fh:
        for row in csv.DictReader(fh, delimiter="\t"):
            mix, size, asin, price = (row.get("Mix"), row.get("Size"),
                                      row.get("ASIN"), row.get("PriceUSD"))
            if mix not in MIXES:
                continue
            if not price:
                missing.append("%s %s (%s): %s" % (mix, size, asin, row.get("Note")))
                continue
            bysize[mix][size] = (asin, float(price))
    packs = [(m, MIXES[m], dict(bysize[m])) for m in MIXES if bysize.get(m)]
    return packs, missing


# Captured once, at import, so repeated patching cannot stack overlays on top of
# each other. Taking R.available_blocks inside make_patched would, on the second
# call, wrap an already-patched function and offer every 3-pack twice - once at
# each price - which silently flatters the sweep.
_ORIGINAL_BLOCKS = R.available_blocks


def make_patched(three_packs):
    """available_blocks + GYMGUN three-packs, same shape and same cascade rules."""
    original = _ORIGINAL_BLOCKS

    def available_blocks(size, pairs):
        out = original(size, pairs)
        if pairs >= 3:
            want = C.NOMINAL_TIER[size]
            for name, mix, bands in three_packs:
                usable = {b for b, (asin, _) in bands.items() if asin not in C.UNAVAILABLE}
                s = C.cascade(usable, size)
                if s:
                    asin, price = bands[s]
                    subs = len(mix) if C.TIER[s] < want else 0
                    out.append((name, collections.Counter(mix), price, asin,
                                "GYMGUN", len(mix), s, subs))
        return out
    return available_blocks


def candidates(packs):
    """Book rows where some usable mix fits inside the chosen colours."""
    mix_counters = [collections.Counter(m) for _, m, _ in packs]
    out, total = [], 0
    for tier, pairs in R.PAIRS.items():
        for combo in itertools.combinations_with_replacement(C.COLOURS, pairs):
            ctr = collections.Counter(combo)
            fits = pairs >= 3 and any(all(ctr[c] >= m[c] for c in m) for m in mix_counters)
            for size in C.SIZES:
                total += 1
                if fits:
                    out.append((tier, size, combo))
    return out, total


def solve(rows):
    res = []
    for tier, size, combo in rows:
        r = R.cheapest(list(combo), size)
        res.append((r["cost"], r["substituted"],
                    any(b[4] == "GYMGUN" for b in r["items"])) if r else (None, None, False))
    return res


def book_total():
    """Current total cost straight from the committed book."""
    here = os.path.dirname(os.path.abspath(__file__))
    with open(os.path.join(here, "BASKET-BOOK.csv"), encoding="utf-8") as fh:
        rows = list(csv.DictReader(fh))
    return sum(float(r["CostUSD"]) for r in rows), len(rows)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--prices", required=True)
    ap.add_argument("--sweep", action="store_true")
    a = ap.parse_args()

    packs, missing = load_three_packs(a.prices)
    print("GYMGUN three-packs usable in the Celeste palette: %d" % len(packs))
    for name, mix, bands in packs:
        ctr = collections.Counter(mix)
        print("  %-24s %-40s %s" % (
            name.split(" ", 1)[1],
            " + ".join("%dx %s" % (ctr[c], c) for c in C.COLOURS if ctr[c]),
            " ".join("%s $%.2f" % (b.split("-")[0], p) for b, (_, p) in sorted(bands.items()))))
    if missing:
        print("  (no price for: %d rows)" % len(missing))
    print("")

    cand, total_rows = candidates(packs)
    base_total, n_book = book_total()
    print("book rows: %d   candidate rows (a mix can fit): %d (%.1f%%)"
          % (total_rows, len(cand), 100.0 * len(cand) / total_rows))
    print("current book cost: $%.2f" % base_total)
    print("")

    base = solve(cand)
    R.available_blocks = make_patched(packs)
    with3 = solve(cand)

    delta = sum(b[0] - w[0] for b, w in zip(base, with3))
    subs_delta = sum(b[1] - w[1] for b, w in zip(base, with3))
    used = sum(1 for w in with3 if w[2])
    cheaper = [(c, b, w) for c, b, w in zip(cand, base, with3) if w[0] < b[0] - 0.001]
    fitonly = [(c, b, w) for c, b, w in zip(cand, base, with3) if w[1] < b[1]]

    print("RESULT ACROSS ALL %d BOOK ROWS" % n_book)
    print("  extra saving from 3-packs : $%.2f" % delta)
    print("  as %% of current spend     : %.3f%%" % (100.0 * delta / base_total))
    print("  per order                 : $%.4f" % (delta / n_book))
    print("  orders that pick a 3-pack : %d (%.1f%% of the book)" % (used, 100.0 * used / n_book))
    print("  orders that get cheaper   : %d (%.1f%%)" % (len(cheaper), 100.0 * len(cheaper) / n_book))
    print("")
    print("  garments shipped a band small, fewer by: %d" % subs_delta)
    print("  orders with a better fit               : %d" % len(fitonly))

    if cheaper:
        by_tier = collections.Counter(R.TIER_NAME[c[0]] for c, _, _ in cheaper)
        by_size = collections.Counter(c[1] for c, _, _ in cheaper)
        print("")
        print("  cheaper by tier: %s" % dict(by_tier))
        print("  cheaper by size: %s" % dict(sorted(by_size.items())))
        best = sorted(cheaper, key=lambda t: t[1][0] - t[2][0], reverse=True)[:10]
        print("")
        print("  biggest per-order wins:")
        for c, b, w in best:
            ctr = collections.Counter(c[2])
            print("    %-6s %-4s %-46s $%6.2f -> $%6.2f  (-$%.2f)" % (
                R.TIER_NAME[c[0]], c[1],
                " + ".join("%dx %s" % (ctr[x], x) for x in C.COLOURS if ctr[x]),
                b[0], w[0], b[0] - w[0]))
    if fitonly:
        print("")
        print("  fit improvements (true size instead of a band down):")
        for c, b, w in fitonly[:10]:
            ctr = collections.Counter(c[2])
            print("    %-6s %-4s %-46s %d -> %d garments small" % (
                R.TIER_NAME[c[0]], c[1],
                " + ".join("%dx %s" % (ctr[x], x) for x in C.COLOURS if ctr[x]),
                b[1], w[1]))

    if a.sweep:
        print("")
        print("PRICE SENSITIVITY (flat price per 3-pack)")
        print("  price    added saving   per order   orders cheaper")
        for flat in [15.99, 16.99, 17.99, 18.99, 19.99, 20.99, 21.99, 23.99]:
            fp = [(n, m, {b: (asin, flat) for b, (asin, _) in bands.items()})
                  for n, m, bands in packs]
            R.available_blocks = make_patched(fp)
            rows = solve(cand)
            d = sum(b[0] - w[0] for b, w in zip(base, rows))
            nc = sum(1 for b, w in zip(base, rows) if w[0] < b[0] - 0.001)
            print("  $%.2f   $%9.2f   $%7.4f   %d" % (flat, d, d / n_book, nc))
    return 0


if __name__ == "__main__":
    sys.exit(main())
