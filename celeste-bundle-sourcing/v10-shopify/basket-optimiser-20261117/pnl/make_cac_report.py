# -*- coding: utf-8 -*-
"""CAC per month, and the ad spend a 17% net margin needs, as markdown lines.

A SECTION of the P&L document. make_report.py imports demoted() and appends it.
All arithmetic lives in cac.py; this only formats it.
"""
import os, sys
PNL = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, PNL)
import cac as C  # noqa: E402
import margins_aug_to_dec as M  # noqa: E402

m = lambda x: "{:,.2f}".format(x)
L = []; w = L.append
MO = M.MONTHS

spend = sum(M.META[k] for k in MO)
orders = sum(M.ORDERS[k] for k in MO)
new = sum(M.NEW[k] for k in MO)
rev = sum(M.REVENUE[k] for k in MO)
gross = {k: M.REVENUE[k] - M.SUPPLIER[k] - M.FEES[k] for k in MO}
tg = sum(gross[k] for k in MO)
cac = lambda k: M.META[k] / M.NEW[k]

A = C.solve(C.TGT_REVENUE, C.TGT_ORDERS, C.FEE_RATE)
B = C.solve(C.TGT_ORDERS * C.TGT_AOV, C.TGT_ORDERS, C.FEE_RATE)
D = C.solve(C.TGT_REVENUE, int(round(C.TGT_REVENUE / C.TGT_AOV)), C.FEE_RATE)
per_order = M.SUPPLIER["2026-12"] / M.ORDERS["2026-12"]
REAL = C.solve(C.TGT_REVENUE, C.TGT_ORDERS, C.FEE_RATE, cogs_each=per_order)
NOFEE = C.solve(C.TGT_REVENUE, C.TGT_ORDERS, 0.0)

w("# Customer acquisition cost, and what a 17% net margin would take")
w("")
w("## What a customer actually cost, August to December")
w("")
w("| Month | Ad spend | Orders | New customers | **CAC** | Cost per order | "
  "Gross profit per order | CAC − gross |")
w("|---|---:|---:|---:|---:|---:|---:|---:|")
for k in MO:
    gap = cac(k) - gross[k] / M.ORDERS[k]
    w("| %s | $%s | %d | %d | **$%.2f** | $%.2f | $%.2f | %s$%.2f |"
      % (M.NAME[k], m(M.META[k]), M.ORDERS[k], M.NEW[k], cac(k),
         M.META[k] / M.ORDERS[k], gross[k] / M.ORDERS[k],
         "−" if gap < 0 else "+", abs(gap)))
w("| **Total** | **$%s** | **%d** | **%d** | **$%.2f** | **$%.2f** | **$%.2f** | "
  "**+$%.2f** |"
  % (m(spend), orders, new, spend / new, spend / orders, tg / orders,
     spend / new - tg / orders))
w("")
w("**CAC is spend per *new* customer.** Only **12 of 273** orders came from a repeat")
w("buyer, so CAC and cost-per-order barely differ — there is no second purchase")
w("subsidising the first.")
w("")
w("**Gross profit per order** is revenue less supplier cost and fees: what one order")
w("contributes before any ad money. A customer is only worth buying while CAC stays")
w("under it, and the last column is the gap — negative means the customer was worth")
w("more than they cost. **December is the only month in the black, and only because")
w("the ads had stopped.** August came in **7 cents** over: breakeven to the cent, on")
w("the cheapest traffic the account ever bought. Every other month paid more for a")
w("customer than that customer produced — October by **$%.2f** an order."
  % (cac("2026-10") - gross["2026-10"] / M.ORDERS["2026-10"]))
w("")
w("November is the worst CAC of the five at **$%.2f**, on the month with the *best*"
  % cac("2026-11"))
w("product margin. That is the CPM story again: the reach got expensive faster than")
w("the spend came down.")
w("")
w("## The 17% target — your inputs do not reconcile")
w("")
w("You gave $12,400 of revenue, 182 orders and a $62.79 AOV. Those three cannot all")
w("hold at once, so all three readings are solved rather than one picked silently:")
w("")
w("| | Implies |")
w("|---|---|")
w("| $12,400 ÷ 182 orders | an AOV of **$%.2f**, not $62.79 |" % (C.TGT_REVENUE / C.TGT_ORDERS))
w("| 182 orders × $62.79 | **$%s** of revenue, not $12,400 |" % m(C.TGT_ORDERS * C.TGT_AOV))
w("| $12,400 ÷ $62.79 | **%.1f** orders, not 182 |" % (C.TGT_REVENUE / C.TGT_AOV))
w("")
w("| Reading | Revenue | Orders | AOV | COGS | **Ad spend** | **CAC** | ROAS |")
w("|---|---:|---:|---:|---:|---:|---:|---:|")
for lbl, r in [("**A** — revenue and orders as given", A),
               ("**B** — orders × AOV", B),
               ("**C** — revenue ÷ AOV", D)]:
    w("| %s | $%s | %d | $%.2f | $%s | **$%s** | **$%.2f** | %.2fx |"
      % (lbl, m(r["rev"]), r["orders"], r["aov"], m(r["cogs"]), m(r["ads"]),
         r["cac"], r["roas"]))
w("")
w("### Reading A, the one your numbers state outright")
w("")
w("| | |")
w("|---|---:|")
w("| Revenue | $%s |" % m(A["rev"]))
w("| Cost of goods — 182 × $20.00 | −$%s |" % m(A["cogs"]))
w("| Processing fees @ %.2f%% | −$%s |" % (C.FEE_RATE * 100, m(A["fees"])))
w("| **Contribution** | **$%s** |" % m(A["rev"] - A["cogs"] - A["fees"]))
w("| **Maximum ad spend** | **$%s** |" % m(A["ads"]))
w("| Net profit | $%s |" % m(A["net"]))
w("| **Net margin** | **%.0f%%** |" % (C.TGT_NET_MARGIN * 100))
w("")
w("**So: spend at most $%s on ads, and acquire each of the 182 customers for no"
  % m(A["ads"]))
w("more than $%.2f.** That is a required ROAS of **%.2fx**."
  % (A["cac"], A["roas"]))
w("")
w("The fee rate is December's measured **%.2f%%** — the cleanest month on record, 1 of"
  % (C.FEE_RATE * 100))
w("48 orders missing a fee record. On the five-month blended **%.2f%%** (a floor,"
  % (C.FEE_RATE_FLOOR * 100))
w("depressed by 60 orders with no record) the budget is $%s and CAC $%.2f. Excluding"
  % (m(C.solve(C.TGT_REVENUE, C.TGT_ORDERS, C.FEE_RATE_FLOOR)["ads"]),
     C.solve(C.TGT_REVENUE, C.TGT_ORDERS, C.FEE_RATE_FLOOR)["cac"]))
w("fees entirely: $%s and $%.2f." % (m(NOFEE["ads"]), NOFEE["cac"]))
w("")
w("## How far that is from what the account has done")
w("")
w("| | The target | Aug–Dec actual |")
w("|---|---:|---:|")
w("| CAC | **$%.2f** | $%.2f |" % (A["cac"], spend / new))
w("| AOV | **$%.2f** | $%.2f |" % (A["aov"], rev / orders))
w("| ROAS | **%.2fx** | %.2fx |" % (A["roas"], rev / spend))
w("| Net margin | **%.0f%%** | %.1f%% |"
  % (C.TGT_NET_MARGIN * 100, (tg - spend) / rev * 100))
w("")
w("**The $%.2f CAC ceiling has been met in exactly one month** — August, at $%.2f."
  % (A["cac"], cac("2026-08")))
w("September ($%.2f), October ($%.2f) and November ($%.2f) were all over it, November"
  % (cac("2026-09"), cac("2026-10"), cac("2026-11")))
w("by **%.1fx**." % (cac("2026-11") / A["cac"]))
w("")
w("**But CAC is the easier half of this target.** It also assumes an AOV of $%.2f"
  % A["aov"])
w("against the **$%.2f** actually achieved across five months — **%.0f%% higher**. That"
  % (rev / orders, (A["aov"] / (rev / orders) - 1) * 100))
w("single assumption does most of the work: it is what lets $20 of goods leave room")
w("for both a 17%% margin and $%.2f of advertising. At the real $%.2f AOV and $20 of"
  % (A["cac"], rev / orders))
w("goods, 182 orders produce $%s of revenue and the whole thing collapses — a 17%%"
  % m(C.TGT_ORDERS * (rev / orders)))
w("margin would leave just $%.2f a customer for ads."
  % C.solve(C.TGT_ORDERS * (rev / orders), C.TGT_ORDERS, C.FEE_RATE)["cac"])
w("")
w("One input runs the other way, in your favour. **$20 an order is above what the book")
w("actually charges.** December's 48 orders cost $%s for 93 garments — **$%.2f a"
  % (m(M.SUPPLIER["2026-12"]), M.SUPPLIER["2026-12"] / 93))
w("garment, $%.2f an order**. Costing the target at that frees $%.2f more for ads:"
  % (per_order, REAL["ads"] - A["ads"]))
w("budget **$%s**, CAC **$%.2f**." % (m(REAL["ads"]), REAL["cac"]))
w("")
w("### The answer, with its honest range")
w("")
w("| | Ad spend | CAC |")
w("|---|---:|---:|")
w("| At $20 an order (your figure) | $%s | **$%.2f** |" % (m(A["ads"]), A["cac"]))
w("| At December's real $%.2f an order | $%s | **$%.2f** |"
  % (per_order, m(REAL["ads"]), REAL["cac"]))
w("")
w("**Roughly $6,100–$6,850 of ad spend, and a CAC ceiling of $33–$38.** The spread is")
w("the cost assumption, not the arithmetic. Either end of it has been cleared once, in")
w("the account's cheapest month, and never since.")
LINES = L


def demoted():
    out = []
    for ln in LINES:
        head = ln.startswith("#") and (ln.lstrip("#").startswith(" ") or ln == "#")
        out.append("#" + ln if head else ln)
    return out


if __name__ == "__main__":
    print("%d lines" % len(LINES))
