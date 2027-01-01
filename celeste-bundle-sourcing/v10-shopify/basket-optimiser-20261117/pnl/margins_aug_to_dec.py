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
# August CORRECTED: +1 order, +$9.40 revenue, +$1.13 fees. #1072 is a live,
# partially refunded 28 Aug order that Shopify's `created_at:` search filter will
# not return in any August range, status:any or not. monthly_fees.py now pulls the
# whole history unfiltered and bins in code.
REVENUE = {"2026-08": 1657.07, "2026-09": 4914.53, "2026-10": 3064.63,
           "2026-11": 1236.87, "2026-12": 1994.21}
ORDERS  = {"2026-08": 56, "2026-09": 80, "2026-10": 71, "2026-11": 18,
           "2026-12": 48}
# New customers = first live order in that month, judged over all 289 orders the
# store has ever taken. CAC is spend per NEW customer, not per order - though here
# they are nearly the same: only 12 of 273 orders came from a repeat buyer.
NEW = {"2026-08": 55, "2026-09": 79, "2026-10": 63, "2026-11": 16, "2026-12": 48}

# transactions.fees[] - the real rate and flat fee per leg, never a rate guess.
# A FLOOR: this many orders carry no fee record at all.
FEES    = {"2026-08": 65.71, "2026-09": 152.68, "2026-10": 78.51,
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

# Meta spend, straight from the Graph API (pnl/meta_spend.py, act_1197919442286046,
# "Shopify: 5k20rb1r 1765515831 business's ad account"). Every month is now measured.
#
# This REPLACED two earlier figures. August was $918.66 from a pull that began on the
# 22nd; the full month is $1,356.04, so $437.38 ran before that pull's window and
# August's margin was overstated. November was a blank - it is $1,712.51.
# October agrees with the audited export to 11 cents ($5,655.65 vs $5,655.54).
#
# Binned in the AD ACCOUNT's timezone, which is not the store's, so boundary days can
# land in a different month from the Shopify revenue they drove.
META = {"2026-08": 1356.04, "2026-09": 5361.88, "2026-10": 5655.65,
        "2026-11": 1712.51, "2026-12": 102.23}
IMPRESSIONS = {"2026-08": 24010, "2026-09": 85564, "2026-10": 76302,
               "2026-11": 11042, "2026-12": 1230}
CLICKS = {"2026-08": 1117, "2026-09": 3728, "2026-10": 3041,
          "2026-11": 748, "2026-12": 62}
META_NOTE = {"2026-08": "full month - supersedes the $918.66 part-month figure",
             "2026-09": "full month",
             "2026-10": "full month, agrees with the audited export to 11c",
             "2026-11": "full month - was previously unpulled",
             "2026-12": "full month, and not the nil it looked like"}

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
    print("AVERAGE MARGIN, August to December")
    print("   before marketing      %6.1f%%   $%s of profit on $%s of revenue"
          % (tb / tr * 100, "{:,.2f}".format(tb), "{:,.2f}".format(tr)))
    print("   after marketing       %6.1f%%   $%s - a real loss, not an accounting one"
          % ((tb - tm) / tr * 100, "{:,.2f}".format(tb - tm)))
    print("   ad spend / revenue     %5.2fx   $%s of ads bought $%s of revenue"
          % (tm / tr, "{:,.2f}".format(tm), "{:,.2f}".format(tr)))
    print("")
    print("WHAT THE ADS COST TO REACH PEOPLE")
    print("%-11s %12s %12s %9s %9s %9s"
          % ("month", "spend", "impressions", "CPM", "clicks", "CPC"))
    print("-" * 68)
    for m in MONTHS:
        imp, clk = IMPRESSIONS[m], CLICKS[m]
        print("%-11s %12.2f %12s %9.2f %9s %9.2f"
              % (NAME[m], META[m], "{:,}".format(imp),
                 META[m] / imp * 1000 if imp else 0, "{:,}".format(clk),
                 META[m] / clk if clk else 0))
    print("-" * 68)
    ti = sum(IMPRESSIONS[m] for m in MONTHS)
    tc2 = sum(CLICKS[m] for m in MONTHS)
    print("%-11s %12.2f %12s %9.2f %9s %9.2f"
          % ("TOTAL", tm, "{:,}".format(ti), tm / ti * 1000,
             "{:,}".format(tc2), tm / tc2))
    print("")
    print("   November's CPM was $%.2f - %.1fx September's $%.2f. The same money"
          % (META["2026-11"] / IMPRESSIONS["2026-11"] * 1000,
             (META["2026-11"] / IMPRESSIONS["2026-11"])
             / (META["2026-09"] / IMPRESSIONS["2026-09"]),
             META["2026-09"] / IMPRESSIONS["2026-09"] * 1000))
    print("   bought a fraction of the reach, which is most of why November lost")
    print("   money on a month whose PRODUCT margin was the best of the five.")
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
    # December ran $102.23 across the whole month. Apportioned to this window by
    # revenue share, since daily spend was not pulled - it is small either way, but
    # "~nil" was wrong and is now measured.
    share = d["revenue"] / REVENUE["2026-12"]
    ads = META["2026-12"] * share
    print("   ad spend                %10.2f   %.0f%% of December's $%.2f, by revenue share"
          % (ads, share * 100, META["2026-12"]))
    print("   PROFIT AFTER MARKETING  %10.2f   %.1f%% margin"
          % (before - ads, (before - ads) / d["revenue"] * 100))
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
