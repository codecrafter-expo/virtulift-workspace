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
    """Every purchasable item usable for this size, after the owner's size cascade.

    Each block carries how many of its garments ship a band BELOW the size ordered,
    so the optimiser can rank fit ahead of price.
    """
    out = []
    want = C.NOMINAL_TIER[size]

    def add(name, mix, price, asin, brand, supplier_size):
        subs = len(mix) if C.TIER[supplier_size] < want else 0
        out.append((name, collections.Counter(mix), price, asin, brand,
                    len(mix), supplier_size, subs))

    for name, mix, bysize in C.TWO_PACKS:
        if pairs < 2:
            break
        usable = {b for b, (asin, _) in bysize.items() if asin not in C.UNAVAILABLE}
        s = C.cascade(usable, size)
        if s:
            asin, price = bysize[s]
            add(name, mix, price, asin, "Leafigure", s)
    if pairs >= 3:
        for name, mix, bysize in C.THREE_PACKS:
            usable = {b for b, (asin, _) in bysize.items() if asin not in C.UNAVAILABLE}
            s = C.cascade(usable, size)
            if s:
                asin, price = bysize[s]
                add(name, mix, price, asin, "GYMGUN", s)
    if pairs >= 4:
        for name, mix, price, bysize in C.FOUR_PACKS:
            usable = {b for b, asin in bysize.items() if asin not in C.UNAVAILABLE}
            s = C.cascade(usable, size)
            if s:
                add(name, mix, price, bysize[s], "CHRLEISURE", s)
    if pairs >= 6:
        for name, mix, price, bysize in C.SIX_PACKS:
            usable = {b for b, asin in bysize.items() if asin not in C.UNAVAILABLE}
            s = C.cascade(usable, size)
            if s:
                add(name, mix, price, bysize[s], "LZYVOO", s)
    for colour in C.COLOURS:                      # the floor - always present
        s = C.single_band(colour, size)
        asin, price = C.SINGLES[colour][s]
        add("1x " + colour, [colour], price, asin, "Walifrey", s)
    return out


def _rank(subs, cost, route, blocks):
    """Fit first, then price, then fewer line items, then fewer brands."""
    return (subs, cost, len(route), len(set(blocks[i][4] for i in route)))


def cheapest(colours, size):
    """Exact cover, ranked fit-first then cheapest.

    Substituting a garment down a size band is a fallback for unavailability, never
    a saving, so any basket that ships fewer garments at the wrong size wins outright.
    """
    target = collections.Counter(colours)
    n = sum(target.values())
    blocks = available_blocks(size, n)
    states = {(0, ()): (0, 0.0, ())}
    for _ in range(n):
        nxt = dict(states)
        for (used, ctup), (subs, cost, route) in states.items():
            if used >= n:
                continue
            cur = collections.Counter(dict(ctup))
            for idx, blk in enumerate(blocks):
                mix, price, sz, bsubs = blk[1], blk[2], blk[5], blk[7]
                if used + sz > n:
                    continue
                merged = cur + mix
                if any(merged[k] > target[k] for k in merged):
                    continue
                if route and idx < route[-1]:      # canonical order kills permutations
                    continue
                key = (used + sz, tuple(sorted(merged.items())))
                cand = (subs + bsubs, round(cost + price, 2), route + (idx,))
                if key not in nxt or _rank(cand[0], cand[1], cand[2], blocks) < \
                        _rank(nxt[key][0], nxt[key][1], nxt[key][2], blocks):
                    nxt[key] = cand
        states = nxt
    hit = states.get((n, tuple(sorted(target.items()))))
    if not hit:
        return None
    subs, cost, route = hit
    items = [blocks[i] for i in route]
    return {"cost": round(cost, 2), "items": items, "substituted": subs,
            "brands": sorted(set(b[4] for b in items)), "lines": len(items)}


def singles_only(colours, size):
    return round(sum(C.SINGLES[c][C.single_band(c, size)][1] for c in colours), 2)


def describe(colours, size):
    r = cheapest(colours, size)
    if not r:
        return None
    so = singles_only(colours, size)
    counts = collections.Counter((b[0], b[3], b[2], b[4], b[6], b[7] > 0) for b in r["items"])
    r["basket"] = [{"qty": q, "item": n, "asin": a, "unit": p, "brand": br,
                    "supplierSize": ssz, "substituted": sub}
                   for (n, a, p, br, ssz, sub), q in sorted(counts.items())]
    r["singlesOnly"] = so
    r["saving"] = round(so - r["cost"], 2)
    r["onHold"] = sorted(set(b[3] for b in r["items"] if b[3] in C.ON_HOLD))
    r["fabrics"] = sorted(set(C.FABRIC[b] for b in r["brands"]))
    r["fabricMix"] = len(r["fabrics"]) > 1
    r["sizeSubstituted"] = sorted(set(
        "%s shipped %s" % (b["item"], b["supplierSize"])
        for b in r["basket"] if b["substituted"]))
    return r


def build_book(path):
    """Every basket the planner can be asked for, including PARTIAL bundles.

    A tier does not guarantee its garment count. #1256 was a B1G1F whose order
    carried ONE legging - the paid pair, no free one, alongside a sports-bra
    pack and two other products - and the book had no row for a single garment,
    so a paid order sat refused for nine days buying nothing. A bundle can also
    come up short after a partial refund.

    So each tier now emits every garment count from 1 up to its own, not just
    its nominal one. The optimiser already handled short bundles (describe()
    takes any colour list and available_blocks() skips packs larger than the
    count); it was only the book that could not describe them, and the book is
    the authority the planner cross-checks against.

    Revenue is left blank for a partial: the tier's list price is what a FULL
    bundle sells for, and quoting it for a short one would be a made-up number.
    """
    rows = []
    for tier, pairs in PAIRS.items():
        for count in range(1, pairs + 1):
          for combo in itertools.combinations_with_replacement(C.COLOURS, count):
            for size in C.SIZES:
                r = describe(list(combo), size)
                ctr = collections.Counter(combo)
                rows.append(dict(
                    Tier=TIER_NAME[tier], Pairs=count, Size=size,
                    ColourSet=" + ".join("%dx %s" % (ctr[c], c) for c in C.COLOURS if ctr[c]),
                    Basket=" | ".join("%dx %s [%s]" % (b["qty"], b["item"], b["asin"])
                                      for b in r["basket"]) if r else "UNFILLABLE",
                    LineItems=r["lines"] if r else 0,
                    Brands=",".join(r["brands"]) if r else "",
                    Fabrics=",".join(r["fabrics"]) if r else "",
                    FabricMix=("YES" if r["fabricMix"] else "no") if r else "",
                    UsesPack=("YES" if any(b["item"][:3] != "1x " for b in r["basket"]) else "no") if r else "",
                    CostUSD="%.2f" % r["cost"] if r else "",
                    SinglesOnlyUSD="%.2f" % r["singlesOnly"] if r else "",
                    SavingUSD="%.2f" % r["saving"] if r else "",
                    GarmentsSubstituted=r["substituted"] if r else "",
                    SizeSubstituted="; ".join(r["sizeSubstituted"]) if r else "",
                    OnHoldASINs=",".join(r["onHold"]) if r else "",
                    Revenue=("%.2f" % REVENUE[tier]) if count == pairs else ""))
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
        print("  %dx  %-26s %-12s $%5.2f  %-11s %-14s%s"
              % (b["qty"], b["item"], b["asin"], b["unit"], b["brand"],
                 b["supplierSize"], "  <- size substituted" if b["substituted"] else ""))
    print("")
    print("  total $%.2f   (all singles $%.2f, saving $%.2f)" % (r["cost"], r["singlesOnly"], r["saving"]))
    print("  garments shipped a band below the size ordered: %d of %d" % (r["substituted"], len(cols)))
    print("  %d line item(s), brand(s): %s" % (r["lines"], ", ".join(r["brands"])))
    if r["fabricMix"]:
        print("  FABRIC MIX in one parcel: " + " + ".join(r["fabrics"]))
    if r["sizeSubstituted"]:
        print("  SIZE SUBSTITUTED: " + "; ".join(r["sizeSubstituted"]))
    if r["onHold"]:
        print("  ON HOLD in AutoDS: " + ", ".join(r["onHold"]))
    return 0


if __name__ == "__main__":
    sys.exit(main())
