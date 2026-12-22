# -*- coding: utf-8 -*-
"""How many sessions does $50,000 of revenue in a month take, at the 13-22 Dec rate?

    python -I pnl/scale_to_50k.py

Sessions come from ShopifyQL, human-only and with The Bronx excluded (the owner's
own traffic). Orders are binned by STORE time so they sit in the same days the
session figures do.
"""
import json, os

PNL = os.path.dirname(os.path.abspath(__file__))
TARGET = 50000.0

# ShopifyQL, FROM sessions, human_or_bot_session='human' AND session_city!='The Bronx'
SESSIONS = {
    "2026-12-13": 181, "2026-12-14": 102, "2026-12-15": 46, "2026-12-16": 127,
    "2026-12-17": 171, "2026-12-18": 57, "2026-12-19": 56, "2026-12-20": 42,
    "2026-12-21": 45, "2026-12-22": 30,
}
PARTIAL_DAY = "2026-12-22"       # still running when this was measured

rows = [r for r in json.load(open(os.path.join(PNL, "pnl.json"), encoding="utf-8"))
        if r["date"] in SESSIONS]

sess = sum(SESSIONS.values())
days = len(SESSIONS)
orders = len(rows)
rev = round(sum(r["revenue"] for r in rows), 2)
cost = round(sum(r["cost"] for r in rows), 2)
fees = round(sum(r["fees"] for r in rows), 2)
units = sum(r["units"] for r in rows)
profit = round(rev - cost, 2)

cvr = orders / sess
aov = rev / orders
rps = rev / sess                   # revenue per session
margin = profit / rev
pps = profit / sess                # profit per session

bar = "=" * 78
print(bar)
print("BASE PERIOD  13-22 Dec 2026, store time (%d days, %s still running)"
      % (days, PARTIAL_DAY))
print(bar)
print("sessions (human, Bronx excluded)   %8d" % sess)
print("orders                             %8d" % orders)
print("conversion rate                    %8.3f%%" % (cvr * 100))
print("leggings sold                      %8d" % units)
print("revenue (net paid, ex sales tax)   %8.2f" % rev)
print("average order value                %8.2f" % aov)
print("revenue per session                %8.4f" % rps)
print("fulfilment cost                    %8.2f" % cost)
print("gross profit                       %8.2f   (%.1f%% margin)" % (profit, margin * 100))
print("profit per session                 %8.4f" % pps)
print("sessions per day (actual)          %8.1f" % (sess / days))
print("")

for month_days in (30, 31):
    need_sess = TARGET / rps
    need_ord = TARGET / aov
    tot_profit = TARGET * margin
    print(bar)
    print("TO REACH $%s REVENUE IN %d DAYS, at %.3f%% conversion and $%.2f AOV"
          % ("{:,.0f}".format(TARGET), month_days, cvr * 100, aov))
    print(bar)
    print("sessions needed, whole month      %9s" % "{:,.0f}".format(need_sess))
    print("sessions needed PER DAY           %9s" % "{:,.0f}".format(need_sess / month_days))
    print("orders needed, whole month        %9s" % "{:,.0f}".format(need_ord))
    print("orders needed PER DAY             %9s" % "{:,.1f}".format(need_ord / month_days))
    print("leggings shipped                  %9s"
          % "{:,.0f}".format(need_ord * (units / orders)))
    print("")
    print("revenue per day                   %9s" % "{:,.2f}".format(TARGET / month_days))
    print("fulfilment cost per day           %9s"
          % "{:,.2f}".format(TARGET * (1 - margin) / month_days))
    print("PROFIT PER DAY                    %9s" % "{:,.2f}".format(tot_profit / month_days))
    print("PROFIT FOR THE MONTH              %9s" % "{:,.2f}".format(tot_profit))
    print("")
    fee_rate = fees / rev
    af = TARGET * (margin - fee_rate)
    print("after payment fees (%.1f%% of revenue, a FLOOR - one order has no record):"
          % (fee_rate * 100))
    print("   profit per day                 %9s" % "{:,.2f}".format(af / month_days))
    print("   profit for the month           %9s" % "{:,.2f}".format(af))
    print("")
    print("multiple of current traffic       %9s"
          % ("%.1fx" % (need_sess / month_days / (sess / days))))
    print("most you can pay per session      %9s   before the month breaks even"
          % "{:,.4f}".format(tot_profit / need_sess))
    print("   same figure after fees         %9s" % "{:,.4f}".format(af / need_sess))
    print("")

# ---------------------------------------------------------------- confidence
# 24 conversions is a small sample. Quoting 2.800% as if it were exact hides a
# range that changes the traffic requirement by more than twofold, so the Wilson
# interval is reported alongside it rather than left implicit.
import math
z = 1.96
n, k = sess, orders
p = k / n
denom = 1 + z * z / n
centre = (p + z * z / (2 * n)) / denom
half = (z / denom) * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n))
lo, hi = centre - half, centre + half

print("=" * 78)
print("HOW MUCH TO TRUST 2.800%%  (%d conversions out of %d sessions)" % (k, n))
print("=" * 78)
print("95%% confidence interval        %.3f%% to %.3f%%" % (lo * 100, hi * 100))
need_ord = TARGET / aov
for label, c in (("pessimistic %.2f%%" % (lo * 100), lo),
                 ("measured    %.2f%%" % (p * 100), p),
                 ("optimistic  %.2f%%" % (hi * 100), hi)):
    s = need_ord / c
    print("%-22s sessions %9s   per day over 30 %8s"
          % (label, "{:,.0f}".format(s), "{:,.0f}".format(s / 30)))
print("")

# ------------------------------------------------------- where traffic is from
# ShopifyQL, same window: 650 of 857 sessions are social -> instagram, and only
# ONE session carries a paid campaign ("Interest Testing"). This is organic reach,
# so the binding constraint is content output, not ad budget.
print("=" * 78)
print("WHAT WOULD PAID TRAFFIC HAVE TO DO")
print("=" * 78)
CPM = 63.0          # measured Meta CPM for this account, see meta-cpm-drivers
breakeven_cps = (TARGET * margin) / (TARGET / rps)
print("breakeven cost per session     $%.4f" % breakeven_cps)
print("required CTR at a $%.0f CPM      %.1f%%   (typical is 1-2%%)"
      % (CPM, (CPM / breakeven_cps) / 1000 * 100))
for ctr in (0.01, 0.02):
    cpc = CPM / (1000 * ctr)
    print("at %.0f%% CTR a session costs    $%.2f  -> %.1fx the $%.4f it can earn"
          % (ctr * 100, cpc, cpc / breakeven_cps, breakeven_cps))
print("")
print("profit per session must reach  $%.2f for paid to break even at 2%% CTR"
      % (CPM / 20.0))
print("it is currently                $%.4f  (%.1fx short)"
      % (pps, (CPM / 20.0) / pps))
