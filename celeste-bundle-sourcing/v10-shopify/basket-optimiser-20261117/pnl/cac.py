# -*- coding: utf-8 -*-
"""Customer acquisition cost per month, and the ad spend a 17% net margin needs.

    python -I pnl/cac.py

Part one is measured: Meta spend over NEW customers acquired that month.
Part two solves a target the owner specified. Its three inputs do not reconcile
($12,400 / 182 orders / $62.79 AOV), so every reading is solved rather than one
being picked silently.
"""
import os, sys
PNL = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, PNL)
import margins_aug_to_dec as M  # noqa: E402

m = lambda x: "{:,.2f}".format(x)
MONTHS = M.MONTHS

# ---------------------------------------------------------------- the target
TGT_REVENUE = 12400.00
TGT_ORDERS = 182
TGT_AOV = 62.79
TGT_COGS_EACH = 20.00
TGT_NET_MARGIN = 0.17
# Fees are real and measured, so they belong in the cost stack. December is the
# cleanest month on record - 1 of 48 orders missing a fee record - so its rate is
# the honest one to carry forward. The five-month blended 3.20% is a FLOOR,
# depressed by the 60 orders that carry no fee record at all.
FEE_RATE = M.FEES["2026-12"] / M.REVENUE["2026-12"]
FEE_RATE_FLOOR = sum(M.FEES[k] for k in MONTHS) / sum(M.REVENUE[k] for k in MONTHS)


def solve(rev, orders, fee_rate, cogs_each=TGT_COGS_EACH,
          net_margin=TGT_NET_MARGIN):
    """Ad spend that leaves exactly net_margin of revenue as profit."""
    cogs = orders * cogs_each
    fees = rev * fee_rate
    net = rev * net_margin
    ads = rev - cogs - fees - net
    return {"rev": rev, "orders": orders, "aov": rev / orders, "cogs": cogs,
            "fees": fees, "net": net, "ads": ads, "cac": ads / orders,
            "roas": rev / ads if ads > 0 else float("inf"),
            "contribution": (rev - cogs - fees) / orders}


def main():
    w = 92
    print("=" * w)
    print("PART 1 - WHAT A CUSTOMER ACTUALLY COST, Aug -> Dec 2026")
    print("=" * w)
    print("%-11s %10s %7s %6s %10s %11s %11s %11s"
          % ("month", "ad spend", "orders", "new", "CAC", "per order",
             "gross/order", "CAC - gross"))
    print("-" * w)
    ts = to = tn = tg = 0.0
    for k in MONTHS:
        spend, o, nw = M.META[k], M.ORDERS[k], M.NEW[k]
        gross = M.REVENUE[k] - M.SUPPLIER[k] - M.FEES[k]
        ts += spend; to += o; tn += nw; tg += gross
        print("%-11s %10.2f %7d %6d %10.2f %11.2f %11.2f %11.2f"
              % (M.NAME[k], spend, o, nw, spend / nw, spend / o,
                 gross / o, spend / nw - gross / o))
    print("-" * w)
    print("%-11s %10.2f %7d %6d %10.2f %11.2f %11.2f %11.2f"
          % ("TOTAL", ts, to, tn, ts / tn, ts / to, tg / to, ts / tn - tg / to))
    print("")
    print("   CAC is spend per NEW customer. Only 12 of 273 orders came from a")
    print("   repeat buyer, so CAC and cost-per-order barely differ - there is no")
    print("   second purchase subsidising the first.")
    print("")
    print("   'gross/order' is revenue less supplier cost and fees, per order: what")
    print("   one order actually contributes before any ad money. A customer is only")
    print("   worth buying while CAC stays under it. The last column is the gap.")
    print("   August is the ONLY month it was negative - every other month paid more")
    print("   to get a customer than the customer produced.")
    print("")

    print("=" * w)
    print("PART 2 - THE AD SPEND AND CAC A 17% NET MARGIN NEEDS")
    print("=" * w)
    print("   Your three inputs do not reconcile, so all three readings are solved:")
    print("     $%s revenue / %d orders      implies an AOV of $%.2f, not $%.2f"
          % (m(TGT_REVENUE), TGT_ORDERS, TGT_REVENUE / TGT_ORDERS, TGT_AOV))
    print("     %d orders  x $%.2f AOV       implies $%s of revenue, not $%s"
          % (TGT_ORDERS, TGT_AOV, m(TGT_ORDERS * TGT_AOV), m(TGT_REVENUE)))
    print("     $%s / $%.2f AOV          implies %.1f orders, not %d"
          % (m(TGT_REVENUE), TGT_AOV, TGT_REVENUE / TGT_AOV, TGT_ORDERS))
    print("")
    reads = [
        ("A  revenue + orders as given", solve(TGT_REVENUE, TGT_ORDERS, FEE_RATE)),
        ("B  orders x AOV", solve(TGT_ORDERS * TGT_AOV, TGT_ORDERS, FEE_RATE)),
        ("C  revenue / AOV", solve(TGT_REVENUE, int(round(TGT_REVENUE / TGT_AOV)),
                                   FEE_RATE)),
    ]
    print("%-30s %10s %7s %8s %10s %10s %9s %8s"
          % ("reading", "revenue", "orders", "AOV", "COGS", "ad spend", "CAC", "ROAS"))
    print("-" * w)
    for label, r in reads:
        print("%-30s %10.2f %7d %8.2f %10.2f %10.2f %9.2f %7.2fx"
              % (label, r["rev"], r["orders"], r["aov"], r["cogs"], r["ads"],
                 r["cac"], r["roas"]))
    print("-" * w)
    print("")
    a = reads[0][1]
    print("   Taking reading A, the one your numbers state outright:")
    print("     revenue                        %10.2f" % a["rev"])
    print("     cost of goods  %3d x $%.2f     %10.2f" % (a["orders"], TGT_COGS_EACH, a["cogs"]))
    print("     processing fees @ %.2f%%        %10.2f" % (FEE_RATE * 100, a["fees"]))
    print("     ------------------------------ %10s" % "")
    print("     contribution                   %10.2f   $%.2f per order"
          % (a["rev"] - a["cogs"] - a["fees"], a["contribution"]))
    print("     MAX AD SPEND                   %10.2f   <- the answer" % a["ads"])
    print("     net profit                     %10.2f   %.0f%% of revenue"
          % (a["net"], TGT_NET_MARGIN * 100))
    print("")
    print("     CAC ceiling  $%.2f / %d orders = $%.2f per customer"
          % (a["ads"], a["orders"], a["cac"]))
    print("     required ROAS  $%s / $%s = %.2fx"
          % (m(a["rev"]), m(a["ads"]), a["roas"]))
    print("")
    print("   If you exclude processing fees and count only the $20 of goods, the")
    print("   ad budget rises to $%.2f and CAC to $%.2f. Fees are real and measured,"
          % (solve(TGT_REVENUE, TGT_ORDERS, 0.0)["ads"],
             solve(TGT_REVENUE, TGT_ORDERS, 0.0)["cac"]))
    print("   so the figures above keep them in.")
    print("")
    print("   At the five-month blended fee FLOOR of %.2f%% instead, ad spend would be"
          % (FEE_RATE_FLOOR * 100))
    print("   $%.2f and CAC $%.2f - a $%.2f spread on the fee assumption alone."
          % (solve(TGT_REVENUE, TGT_ORDERS, FEE_RATE_FLOOR)["ads"],
             solve(TGT_REVENUE, TGT_ORDERS, FEE_RATE_FLOOR)["cac"],
             solve(TGT_REVENUE, TGT_ORDERS, FEE_RATE_FLOOR)["cac"] - a["cac"]))
    print("")
    print("=" * w)
    print("PART 3 - HOW FAR THAT IS FROM WHAT THE ACCOUNT HAS DONE")
    print("=" * w)
    print("%-28s %12s %12s" % ("", "the target", "Aug-Dec actual"))
    print("-" * 56)
    print("%-28s %12.2f %12.2f" % ("CAC", a["cac"], ts / tn))
    print("%-28s %12.2f %12.2f" % ("AOV", a["aov"], sum(M.REVENUE[k] for k in MONTHS) / to))
    print("%-28s %11.2fx %11.2fx"
          % ("ROAS", a["roas"], sum(M.REVENUE[k] for k in MONTHS) / ts))
    print("%-28s %11.0f%% %11.1f%%"
          % ("net margin", TGT_NET_MARGIN * 100,
             (tg - ts) / sum(M.REVENUE[k] for k in MONTHS) * 100))
    print("-" * 56)
    print("")
    print("   The CAC ceiling of $%.2f has been met in exactly one month: August, at" % a["cac"])
    print("   $%.2f. September ($%.2f), October ($%.2f) and November ($%.2f) were all"
          % (M.META["2026-08"] / M.NEW["2026-08"],
             M.META["2026-09"] / M.NEW["2026-09"],
             M.META["2026-10"] / M.NEW["2026-10"],
             M.META["2026-11"] / M.NEW["2026-11"]))
    print("   over it, November by %.1fx."
          % ((M.META["2026-11"] / M.NEW["2026-11"]) / a["cac"]))
    print("")
    print("   But CAC is the easier half. The target also assumes an AOV of $%.2f" % a["aov"])
    print("   against the $%.2f actually achieved over five months - %.0f%% higher. That"
          % (sum(M.REVENUE[k] for k in MONTHS) / to,
             (a["aov"] / (sum(M.REVENUE[k] for k in MONTHS) / to) - 1) * 100))
    print("   single assumption is doing most of the work: it is what lets $20 of goods")
    print("   leave room for both a 17%% margin and $%.2f of advertising." % a["cac"])
    print("")
    per_order = M.SUPPLIER["2026-12"] / M.ORDERS["2026-12"]
    real = solve(TGT_REVENUE, TGT_ORDERS, FEE_RATE, cogs_each=per_order)
    print("   One input is conservative in your favour: $20 an order is ABOVE what the")
    print("   book actually charges. December's 48 orders cost $%.2f for %d garments -"
          % (M.SUPPLIER["2026-12"], 93))
    print("   $%.2f a garment, $%.2f an order. Costing the target at that instead frees"
          % (M.SUPPLIER["2026-12"] / 93, per_order))
    print("   $%.2f more for ads: budget $%.2f, CAC $%.2f."
          % (real["ads"] - a["ads"], real["ads"], real["cac"]))
    print("")
    print("   So the honest range on the answer is a CAC ceiling of about $33 to $38,")
    print("   on an ad budget of roughly $6,100 to $6,850. The spread is the cost")
    print("   assumption, not the arithmetic. Either way the account has cleared it")
    print("   once, in its cheapest month, and never since.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
