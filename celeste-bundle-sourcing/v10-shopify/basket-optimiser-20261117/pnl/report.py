# -*- coding: utf-8 -*-
"""The P&L itself. Reads pnl/shaped.json, prices it off BASKET-BOOK.csv.

    python -I pnl/report.py
"""
import collections, csv, json, os, sys

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PNL = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, PNL)
from cost_window import load_book, colour_set_key   # noqa: E402

# Cost-per-item read live off the rewritten order's own supplier variant.
SUPPLIER_LINE_COST = {"CLX-V10-P2-BKCB-L": 14.99}


def basket_for(book, size, colours):
    key = colour_set_key(collections.Counter(colours))
    return book.get((size, key))


def singles_only(book, size, colours):
    """Same garments, no pack allowed: the cost of buying each one on its own."""
    tot = 0.0
    for c in colours:
        hit = book.get((size, "1x %s" % c))
        if not hit:
            return None
        tot += hit[0]
    return round(tot, 2)


def main():
    d = json.load(open(os.path.join(PNL, "shaped.json"), encoding="utf-8"))
    book = load_book()
    rows = []
    for r in d["orders"]:
        cost = 0.0
        naive = 0.0
        baskets, missing = [], []
        for size, cols in sorted(r["garments"].items()):
            flat = []
            for c, n in cols.items():
                flat += [c] * n
            hit = basket_for(book, size, flat)
            so = singles_only(book, size, flat)
            if hit is None:
                missing.append("%s %s" % (size, flat))
                continue
            cost += hit[0]
            naive += so if so is not None else hit[0]
            baskets.append("%s: %s" % (size, hit[1]))
        actual = sum(SUPPLIER_LINE_COST.get(sku, 0.0) * q
                     for sku, q in r["actual_supplier"])
        fees = 0.0
        fees_known = True
        for t in r["transactions"]:
            if t["kind"] in ("SALE", "CAPTURE") and t["status"] == "SUCCESS":
                if not t["fees"]:
                    fees_known = False
                for f in t["fees"]:
                    fees += float(f["amount"]["amount"])
        rows.append({
            "name": r["name"], "date": r["date"], "units": r["units"],
            "net": r["net"], "tax": r["tax"], "ship": r["ship"],
            "revenue": round(r["net"] - r["tax"], 2),
            "cost": round(actual if r["actual_supplier"] else cost, 2),
            "cost_src": "actual supplier line" if r["actual_supplier"] else "book",
            "naive": round(naive, 2),
            "baskets": baskets, "missing": missing,
            "fees": round(fees, 2), "fees_known": fees_known,
            "notes": r["notes"], "rewritten": "v10-rewritten" in r["tags"],
        })

    w = 128
    print("CELESTE L'AMOUR - ORDERS 11 Dec -> 22 Dec 2026")
    print("=" * w)
    print("%-7s %-11s %3s  %9s %7s %9s %9s %9s %7s" %
          ("order", "date", "u", "paid", "tax", "revenue", "cost", "profit", "margin"))
    print("-" * w)
    tr = tc = tf = tn = ttax = 0.0
    tu = 0
    for r in rows:
        prof = round(r["revenue"] - r["cost"], 2)
        marg = (prof / r["revenue"] * 100) if r["revenue"] else 0
        print("%-7s %-11s %3d  %9.2f %7.2f %9.2f %9.2f %9.2f %6.1f%%%s"
              % (r["name"], r["date"], r["units"], r["net"], r["tax"],
                 r["revenue"], r["cost"], prof, marg,
                 "  [rewritten]" if r["rewritten"] else ""))
        for b in r["baskets"]:
            print("            %s" % b)
        for n in r["notes"]:
            print("            ! %s" % n)
        for m in r["missing"]:
            print("            !! NO BOOK ROW: %s" % m)
        tr += r["revenue"]; tc += r["cost"]; tf += r["fees"]
        tn += r["naive"]; ttax += r["tax"]; tu += r["units"]
    print("-" * w)
    print("%-7s %-11s %3d  %9s %7.2f %9.2f %9.2f %9.2f %6.1f%%"
          % ("TOTAL", "%d orders" % len(rows), tu, "", ttax, tr, tc, tr - tc,
             (tr - tc) / tr * 100))
    print("")

    # Margin, ranked. The blended margin and the average of the per-order margins
    # are different numbers and answer different questions: blended is the one the
    # bank sees, the average tells you what a typical order looks like regardless
    # of its size.
    marg = [((r["revenue"] - r["cost"]) / r["revenue"] * 100, r) for r in rows
            if r["revenue"]]
    marg.sort(key=lambda t: (-t[0], t[1]["name"]))
    print("MARGIN PER ORDER, best to worst")
    print("-" * w)
    for m, r in marg:
        prof = round(r["revenue"] - r["cost"], 2)
        bar = "#" * int(round(m / 2.5))
        print("%-7s %3d u   rev %8.2f   cost %7.2f   profit %8.2f   %5.1f%%  %s"
              % (r["name"], r["units"], r["revenue"], r["cost"], prof, m, bar))
    avg = sum(m for m, _ in marg) / len(marg)
    med = sorted(m for m, _ in marg)[len(marg) // 2]
    print("-" * w)
    print("blended margin        %5.1f%%   (total profit / total revenue - the real one)"
          % ((tr - tc) / tr * 100))
    print("average order margin  %5.1f%%   (mean of the %d per-order margins)"
          % (avg, len(marg)))
    print("median order margin   %5.1f%%" % med)
    print("best / worst          %5.1f%% (%s)  /  %5.1f%% (%s)"
          % (marg[0][0], marg[0][1]["name"], marg[-1][0], marg[-1][1]["name"]))
    print("")
    print("revenue        $%9.2f   net paid by customers, sales tax removed" % tr)
    print("fulfilment     $%9.2f   supplier baskets, variant combination applied" % tc)
    print("gross profit   $%9.2f   %.1f%% margin, %.2f per order, %.2f per unit"
          % (tr - tc, (tr - tc) / tr * 100, (tr - tc) / len(rows), (tr - tc) / tu))
    print("")
    print("without packs  $%9.2f   same garments bought one at a time" % tn)
    print("pack saving    $%9.2f   what variant combination is worth here" % (tn - tc))
    print("")
    print("payment fees   $%9.2f   %s"
          % (tf, "from transactions.fees[]" if all(r["fees_known"] for r in rows)
             else "PARTIAL - some transactions report no fee record"))
    print("after fees     $%9.2f" % (tr - tc - tf))
    print("")
    print("sales tax      $%9.2f   pass-through, excluded from revenue above" % ttax)
    json.dump(rows, open(os.path.join(PNL, "pnl.json"), "w", encoding="utf-8"), indent=1)
    return 0


if __name__ == "__main__":
    sys.exit(main())
