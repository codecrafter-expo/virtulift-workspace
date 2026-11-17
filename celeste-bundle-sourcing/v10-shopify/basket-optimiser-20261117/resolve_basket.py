"""Celeste V10 order-side basket optimiser.

Given what a customer actually selected - offer tier, the colours they picked, and
their size - return the cheapest set of supplier items that fills it exactly.

Packs are used when they fit; Walifrey singles are the guaranteed floor, so every
selectable combination always resolves. Nothing is ever substituted by colour: the
basket contains exactly the colours ordered.

  python -I resolve_basket.py --tier 3 --size 2XL --colours "Black,Black,Hot Fudge,Hot Fudge,Volcanic Ash,Carbon"
  python -I resolve_basket.py --build
"""
import argparse, collections, csv, io, itertools, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import catalog as C

PAIRS = {1: 2, 2: 4, 3: 6}
TIER_NAME = {1: "B1G1F", 2: "B2G2F", 3: "B3G3F"}
REVENUE = {1: 64.95, 2: 114.95, 3: 159.95}


def available_blocks(size, pairs):
    """Every purchasable item usable for this size."""
    out, band, disc = [], C.BAND[size], C.DISCRETE[size]
    for name, mix, bysize in C.TWO_PACKS:
        if pairs >= 2 and band in bysize:
            asin, price = bysize[band]
            out.append((name, collections.Counter(mix), price, asin, "Leafigure", 2))
    if pairs >= 4 and disc:
        for name, mix, price, bysize in C.FOUR_PACKS:
            if disc in bysize:
                out.append((name, collections.Counter(mix), price, bysize[disc], "CHRLEISURE", 4))
    if pairs >= 6 and disc:
        for name, mix, price, bysize in C.SIX_PACKS:
            if disc in bysize:
                out.append((name, collections.Counter(mix), price, bysize[disc], "LZYVOO", 6))
    for colour in C.COLOURS:                      # the floor - always present
        b = C.single_band(colour, size)
        asin, price = C.SINGLES[colour][b]
        out.append(("1x " + colour, collections.Counter([colour]), price, asin, "Walifrey", 1))
    return out


def _better(a, b, blocks):
    if a[0] != b[0]:
        return a[0] < b[0]
    if len(a[1]) != len(b[1]):
        return len(a[1]) < len(b[1])
    return len(set(blocks[i][4] for i in a[1])) < len(set(blocks[i][4] for i in b[1]))


def cheapest(colours, size):
    """Min-cost exact cover. Ties break toward fewer line items, then fewer brands."""
    target = collections.Counter(colours)
    n = sum(target.values())
    blocks = available_blocks(size, n)
    states = {(0, ()): (0.0, ())}
    for _ in range(n):
        nxt = dict(states)
        for (used, ctup), (cost, route) in states.items():
            if used >= n:
                continue
            cur = collections.Counter(dict(ctup))
            for idx, (name, mix, price, asin, brand, sz) in enumerate(blocks):
                if used + sz > n:
                    continue
                merged = cur + mix
                if any(merged[k] > target[k] for k in merged):
                    continue
                if route and idx < route[-1]:      # canonical order kills permutations
                    continue
                key = (used + sz, tuple(sorted(merged.items())))
                cand = (round(cost + price, 2), route + (idx,))
                if key not in nxt or _better(cand, nxt[key], blocks):
                    nxt[key] = cand
        states = nxt
    hit = states.get((n, tuple(sorted(target.items()))))
    if not hit:
        return None
    cost, route = hit
    items = [blocks[i] for i in route]
    return {"cost": round(cost, 2), "items": items,
            "brands": sorted(set(b[4] for b in items)), "lines": len(items)}


def singles_only(colours, size):
    return round(sum(C.SINGLES[c][C.single_band(c, size)][1] for c in colours), 2)


def describe(colours, size):
    r = cheapest(colours, size)
    if not r:
        return None
    so = singles_only(colours, size)
    counts = collections.Counter((n, a, p, b) for n, _, p, a, b, _ in r["items"])
    r["basket"] = [{"qty": q, "item": n, "asin": a, "unit": p, "brand": b}
                   for (n, a, p, b), q in sorted(counts.items())]
    r["singlesOnly"] = so
    r["saving"] = round(so - r["cost"], 2)
    r["onHold"] = sorted(set(a for _, _, _, a, _, _ in r["items"] if a in C.ON_HOLD))
    r["sizeSubstituted"] = sorted(set(
        "%s %s to %s" % (c, C.BAND[size], C.single_band(c, size))
        for c in set(colours) if C.single_band(c, size) != C.BAND[size]))
    return r


def build_book(path):
    rows = []
    for tier, pairs in PAIRS.items():
        for combo in itertools.combinations_with_replacement(C.COLOURS, pairs):
            for size in C.SIZES:
                r = describe(list(combo), size)
                ctr = collections.Counter(combo)
                rows.append(dict(
                    Tier=TIER_NAME[tier], Pairs=pairs, Size=size,
                    ColourSet=" + ".join("%dx %s" % (ctr[c], c) for c in C.COLOURS if ctr[c]),
                    Basket=" | ".join("%dx %s [%s]" % (b["qty"], b["item"], b["asin"])
                                      for b in r["basket"]) if r else "UNFILLABLE",
                    LineItems=r["lines"] if r else 0,
                    Brands=",".join(r["brands"]) if r else "",
                    UsesPack=("YES" if any(b["item"][:3] != "1x " for b in r["basket"]) else "no") if r else "",
                    CostUSD="%.2f" % r["cost"] if r else "",
                    SinglesOnlyUSD="%.2f" % r["singlesOnly"] if r else "",
                    SavingUSD="%.2f" % r["saving"] if r else "",
                    SizeSubstituted="; ".join(r["sizeSubstituted"]) if r else "",
                    OnHoldASINs=",".join(r["onHold"]) if r else "",
                    Revenue="%.2f" % REVENUE[tier]))
    with io.open(path, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)
    return rows


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--tier", type=int, choices=[1, 2, 3])
    ap.add_argument("--colours")
    ap.add_argument("--size", choices=C.SIZES)
    ap.add_argument("--build", action="store_true")
    a = ap.parse_args()
    if a.build:
        here = os.path.dirname(os.path.abspath(__file__))
        rows = build_book(os.path.join(here, "BASKET-BOOK.csv"))
        print("BASKET-BOOK.csv: %d rows" % len(rows))
        return 0
    if not (a.tier and a.colours and a.size):
        ap.error("need --tier, --colours and --size (or --build)")
    cols = [c.strip() for c in a.colours.split(",")]
    if len(cols) != PAIRS[a.tier]:
        ap.error("tier %d needs %d colours, got %d" % (a.tier, PAIRS[a.tier], len(cols)))
    bad = [c for c in cols if c not in C.COLOURS]
    if bad:
        ap.error("unknown colour(s): %s" % ", ".join(bad))
    r = describe(cols, a.size)
    print("%s / size %s / %s" % (TIER_NAME[a.tier], a.size, ", ".join(cols)))
    print("")
    for b in r["basket"]:
        print("  %dx  %-26s %-12s $%5.2f  %s" % (b["qty"], b["item"], b["asin"], b["unit"], b["brand"]))
    print("")
    print("  total $%.2f   (all singles $%.2f, saving $%.2f)" % (r["cost"], r["singlesOnly"], r["saving"]))
    print("  %d line item(s), brand(s): %s" % (r["lines"], ", ".join(r["brands"])))
    if r["sizeSubstituted"]:
        print("  SIZE SUBSTITUTED: " + "; ".join(r["sizeSubstituted"]))
    if r["onHold"]:
        print("  ON HOLD in AutoDS: " + ", ".join(r["onHold"]))
    return 0


if __name__ == "__main__":
    sys.exit(main())
