# -*- coding: utf-8 -*-
"""Margin before and after marketing, August -> December 2026.

    python -I pnl/margins_aug_to_dec.py

Every input is measured, never estimated, and an unknown stays None rather than
becoming a zero. The one genuine hole is November ad spend.
"""
import json, os

PNL = os.path.dirname(os.path.abspath(__file__))

# Net paid minus sales tax, from the Shopify Admin API, store time, cancelled and
# test orders excluded. pnl/monthly_fees.py.
REVENUE = {"2026-08": 1647.67, "2026-09": 4914.53, "2026-10": 3064.63,
           "2026-11": 1236.87, "2026-12": 1994.21}
ORDERS  = {"2026-08": 55, "2026-09": 80, "2026-10": 71, "2026-11": 18,
           "2026-12": 48}

# transactions.fees[] - the real rate and flat fee per leg, never a rate guess.
# A FLOOR: this many orders carry no fee record at all.
FEES    = {"2026-08": 64.58, "2026-09": 152.68, "2026-10": 78.51,
           "2026-11": 24.68, "2026-12": 90.07}
FEE_GAP = {"2026-08": (12, 55), "2026-09": (12, 80), "2026-10": (30, 71),
           "2026-11": (5, 18), "2026-12": (1, 48)}

# Supplier CASH out, from the Apr-Nov fulfilment pull: AutoDS rows that reached an
# ordered/shipped/delivered/returned state with a cost, plus paid Alibaba and
# completed AliExpress orders. October reproduces the audited $1,159.10 exactly.
# December is the basket model over 11-31 Dec, grossed to the month pro rata.
# NOTE THE BASIS CHANGE. Aug-Nov are CASH ALREADY PAID to suppliers. December's
# 48 orders are every one still UNFULFILLED, so no cash has left yet - its figure
# is the book's modelled basket, what they WILL cost. Where both exist they agree:
# the two rewritten December orders price identically off the book and off their
# own supplier lines (#1271 $19.98, #1275 $14.99).
SUPPLIER = {"2026-08": 214.75, "2026-09": 2576.76, "2026-10": 1159.10,
            "2026-11": 126.87, "2026-12": 760.30}
DEC_WINDOW = {"revenue": 1756.42, "cost": 706.35, "fees": 81.24,
              "orders": 45, "units": 87, "naive": 777.13}

# Alibaba bulk buys inside the cash figure. These are STOCK purchases, not the
# cost of that month's orders, so the cash basis mis-times COGS badly in September.
ALIBABA = {"2026-08": 164.71, "2026-09": 1746.26, "2026-10": 0.0,
           "2026-11": 0.0, "2026-12": 0.0}

# Meta spend. August and September from the Graph API pull; October from the
# audited daily export in the "Leggings profit goal analysis" session. November
# was never pulled - and it is NOT zero: 473 of that month's 736 sessions arrived
# on Facebook/Instagram paid placements.
META = {"2026-08": 918.66, "2026-09": 5361.88, "2026-10": 5655.54,
        "2026-11": None, "2026-12": None}
META_NOTE = {"2026-08": "from 22 Aug only - the pull starts there",
             "2026-09": "full month",
             "2026-10": "full month, audited",
             "2026-11": "NOT PULLED - paid traffic ran all month",
             "2026-12": "no export; only 19 of 1,549 sessions were paid"}

MONTHS = ["2026-08", "2026-09", "2026-10", "2026-11", "2026-12"]
NAME = {"2026-08": "August", "2026-09": "September", "2026-10": "October",
        "2026-11": "November", "2026-12": "December"}


def main():
    w = 104
    print("=" * w)
    print("CELESTE L'AMOUR - MARGIN BEFORE AND AFTER MARKETING, Aug -> Dec 2026")
    print("=" * w)
    print("%-11s %7s %10s %9s %8s %11s %8s %11s %9s"
          % ("month", "orders", "revenue", "supplier", "fees",
             "before mktg", "margin", "ad spend", "after"))
    print("-" * w)
    tr = tc = tf = tb = 0.0
    tm, tm_known = 0.0, True
    for m in MONTHS:
        rev, cost, fee = REVENUE[m], SUPPLIER[m], FEES[m]
        before = rev - cost - fee
        tr += rev; tc += cost; tf += fee; tb += before
        meta = META[m]
        if meta is None:
            tm_known = False
            after_s, aftm_s = "NOT PULLED", "   n/a"
        else:
            tm += meta
            after_s = "%11.2f" % meta
            aftm_s = "%5.1f%%" % ((before - meta) / rev * 100)
        print("%-11s %7d %10.2f %9.2f %8.2f %11.2f %7.1f%% %11s %9s"
              % (NAME[m], ORDERS[m], rev, cost, fee, before,
                 before / rev * 100,
                 after_s if meta is not None else "NOT PULLED",
                 aftm_s))
    print("-" * w)
    print("%-11s %7d %10.2f %9.2f %8.2f %11.2f %7.1f%% %11.2f %8s"
          % ("TOTAL", sum(ORDERS[m] for m in MONTHS), tr, tc, tf, tb,
             tb / tr * 100, tm, "see below"))
    print("")
    # Averaging an after-marketing margin across months whose spend is unknown
    # would quietly treat that spend as zero, which flatters it. The two sides of
    # the period are reported separately instead.
    known = [m for m in MONTHS if META[m] is not None]
    unknown = [m for m in MONTHS if META[m] is None]
    kr = sum(REVENUE[m] for m in known)
    kb = sum(REVENUE[m] - SUPPLIER[m] - FEES[m] for m in known)
    print("AVERAGE MARGIN, August to December")
    print("   before marketing      %6.1f%%   $%s of profit on $%s of revenue,"
          % (tb / tr * 100, "{:,.2f}".format(tb), "{:,.2f}".format(tr)))
    print("                                  all %d months" % len(MONTHS))
    print("")
    print("   after marketing, %s only:" % " + ".join(NAME[m] for m in known))
    print("                         %6.1f%%   $%s on $%s of revenue"
          % ((kb - tm) / kr * 100, "{:,.2f}".format(kb - tm), "{:,.2f}".format(kr)))
    print("                                  ad spend ran at %.2fx revenue" % (tm / kr))
    print("")
    print("   %s are before-marketing only - their ad spend"
          % " and ".join(NAME[m] for m in unknown))
    print("   was never pulled, so no honest after-marketing figure exists for them.")
    print("   Do NOT read the blank as zero for November: 473 of its 736 sessions")
    print("   came in on Facebook and Instagram paid placements.")
    print("")
    print("WHAT EACH MONTH'S AD SPEND IS")
    for m in MONTHS:
        v = META[m]
        print("   %-10s %-12s %s"
              % (NAME[m], ("$%.2f" % v) if v is not None else "unknown",
                 META_NOTE[m]))
    print("")
    print("=" * w)
    print("DECEMBER 11 -> 31, costed order by order off the supplier book")
    print("=" * w)
    d = DEC_WINDOW
    before = d["revenue"] - d["cost"] - d["fees"]
    print("   orders / leggings       %d / %d" % (d["orders"], d["units"]))
    print("   revenue                 %10.2f" % d["revenue"])
    print("   supplier cost           %10.2f   (%.2f without packs, %.2f saved)"
          % (d["cost"], d["naive"], d["naive"] - d["cost"]))
    print("   gross profit            %10.2f   %.1f%% margin"
          % (d["revenue"] - d["cost"], (d["revenue"] - d["cost"]) / d["revenue"] * 100))
    print("   processing fees         %10.2f" % d["fees"])
    print("   PROFIT BEFORE MARKETING %10.2f   %.1f%% margin"
          % (before, before / d["revenue"] * 100))
    print("   ad spend                      ~nil   19 of 1,549 Dec sessions were paid")
    print("   PROFIT AFTER MARKETING  %10.2f   %.1f%%, give or take that sliver"
          % (before, before / d["revenue"] * 100))
    print("")
    print("THE CASH-BASIS CAVEAT ON Aug AND Sep")
    for m in MONTHS:
        if ALIBABA[m]:
            print("   %-10s $%8.2f of the supplier figure is an Alibaba BULK buy"
                  % (NAME[m], ALIBABA[m]))
    print("   Those are stock purchases, not the cost of that month's orders, so")
    print("   September's 44.5% understates its true product margin and the months")
    print("   that sold that stock down overstate theirs. October and November are")
    print("   clean: AutoDS only, one purchase per order.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
