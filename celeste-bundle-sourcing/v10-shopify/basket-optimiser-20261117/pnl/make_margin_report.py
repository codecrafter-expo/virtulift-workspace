# -*- coding: utf-8 -*-
"""Margin before and after marketing, Aug -> Dec 2026, as markdown lines.

A SECTION of the P&L document. make_report.py imports demoted() and appends it.
Figures come from margins_aug_to_dec.py, which holds the measured inputs.
"""
import os, sys
PNL = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, PNL)
import margins_aug_to_dec as M  # noqa: E402

n = lambda x: "{:,.0f}".format(x)
m = lambda x: "{:,.2f}".format(x)
L = []; w = L.append

before = {k: M.REVENUE[k] - M.SUPPLIER[k] - M.FEES[k] for k in M.MONTHS}
tr = sum(M.REVENUE[k] for k in M.MONTHS)
tb = sum(before[k] for k in M.MONTHS)
known = [k for k in M.MONTHS if M.META[k] is not None]
unknown = [k for k in M.MONTHS if M.META[k] is None]
kr = sum(M.REVENUE[k] for k in known)
kb = sum(before[k] for k in known)
tm = sum(M.META[k] for k in known)

w("# Margin before and after marketing — August to December 2026")
w("")
w("| Month | Orders | Revenue | Supplier | Fees | Profit before mktg | **Margin** "
  "| Ad spend | Profit after mktg | **Margin** |")
w("|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|")
for k in M.MONTHS:
    meta = M.META[k]
    if meta is None:
        spend, after, amarg = "*not pulled*", "—", "—"
    else:
        spend = "$%s" % m(meta)
        after = "$%s" % m(before[k] - meta)
        amarg = "**%.1f%%**" % ((before[k] - meta) / M.REVENUE[k] * 100)
    w("| %s | %d | $%s | $%s | $%s | $%s | **%.1f%%** | %s | %s | %s |"
      % (M.NAME[k], M.ORDERS[k], m(M.REVENUE[k]), m(M.SUPPLIER[k]), m(M.FEES[k]),
         m(before[k]), before[k] / M.REVENUE[k] * 100, spend, after, amarg))
w("| **Total** | **%d** | **$%s** | **$%s** | **$%s** | **$%s** | **%.1f%%** | "
  "**$%s** | | |"
  % (sum(M.ORDERS[k] for k in M.MONTHS), m(tr), m(sum(M.SUPPLIER[k] for k in M.MONTHS)),
     m(sum(M.FEES[k] for k in M.MONTHS)), m(tb), tb / tr * 100, m(tm)))
w("")
w("## The averages")
w("")
w("| | | |")
w("|---|---:|---|")
w("| **Before marketing, all 5 months** | **%.1f%%** | $%s on $%s of revenue |"
  % (tb / tr * 100, m(tb), m(tr)))
w("| **After marketing, Aug–Oct only** | **%.1f%%** | $%s on $%s — ad spend ran at "
  "**%.2fx revenue** |" % ((kb - tm) / kr * 100, m(kb - tm), m(kr), tm / kr))
w("")
w("**November and December carry no after-marketing figure, and the blank is not a")
w("zero.** Their ad spend was never pulled. For November that matters a lot: **473 of")
w("its 736 sessions** arrived on Facebook and Instagram paid placements, so real money")
w("was spent. December is the opposite — only **19 of 1,549** sessions were paid, so its")
w("57.4% is close to a true net margin.")
w("")
w("Averaging an after-marketing margin across all five months would silently treat")
w("November's spend as $0 and flatter the period, which is why it is not done here.")
w("")
w("## Where each number comes from")
w("")
w("| Input | Source |")
w("|---|---|")
w("| Revenue | Shopify Admin API, net paid less sales tax, store time, cancelled and "
  "test orders excluded |")
w("| Fees | `transactions.fees[]` — the real rate and flat fee per leg, never a rate "
  "guess. A **floor**: 60 of 272 orders carry no fee record |")
w("| Supplier, Aug–Nov | Cash actually paid: AutoDS rows that reached ordered/shipped/"
  "delivered/returned, plus paid Alibaba and completed AliExpress |")
w("| Supplier, December | The book's modelled basket — every December order is still "
  "unfulfilled, so no cash has left yet |")
w("| Ad spend, Aug–Sep | Meta Graph API pull, `act_1197919442286046` |")
w("| Ad spend, October | The audited daily export in the *Leggings profit goal "
  "analysis* session |")
w("")
w("### October cross-checks against that session")
w("")
w("| | That session | Here |")
w("|---|---:|---:|")
w("| Supplier cost | $1,159.10 | **$1,159.10** |")
w("| Processing fees | $79.94 | $78.51 |")
w("| Revenue ex-tax | $3,103.58 | $3,064.63 |")
w("| Profit before marketing | $1,864.54 | $1,827.02 |")
w("| Meta ad spend | $5,655.54 | $5,655.54 |")
w("")
w("Supplier cost and ad spend reproduce exactly. Revenue differs by $38.95 because")
w("that build counted two refunds differently; fees differ by $1.43 on the same")
w("missing-record problem. Neither moves the conclusion.")
w("")
w("## Two cautions on the supplier figures")
w("")
w("**September's 44.5%% is understated.** $%s of its supplier cash is an Alibaba"
  % m(M.ALIBABA["2026-09"]))
w("**bulk buy** — stock for later orders, not the cost of September's. August carries")
w("another $%s of the same. On a cash basis that loads the cost into the month the"
  % m(M.ALIBABA["2026-08"]))
w("stock was bought and leaves the months that sold it down looking too good.")
w("October and November are clean: AutoDS only, one purchase per order.")
w("")
w("**August's ad spend starts on the 22nd**, where the Graph pull begins. If anything")
w("ran between the 1st and the 21st it is not in the $%s, and August's 27.3%% would"
  % m(M.META["2026-08"]))
w("fall.")
w("")
w("## What the shape of this says")
w("")
w("Product margin was never the problem. It averaged **%.1f%%** before marketing across"
  % (tb / tr * 100))
w("five months and never dropped below 44.5%, even in the month distorted by a bulk buy.")
w("")
w("Marketing is what broke it. Across the three months with measured spend, ads cost")
w("**%.2fx** the revenue they produced — every $1 of revenue took $%.2f of spend, against"
  % (tm / kr, tm / kr))
w("the ~$0.59 of gross profit that revenue carries. October is the extreme: **%.1f%%**,"
  % ((before["2026-10"] - M.META["2026-10"]) / M.REVENUE["2026-10"] * 100))
w("a $%s loss on $%s of revenue."
  % (m(M.META["2026-10"] - before["2026-10"]), m(M.REVENUE["2026-10"])))
w("")
w("Since the ads stopped, the business is profitable on paper — December is at")
w("**57.4%** with essentially no acquisition cost — but on a tenth of September's")
w("revenue. The open question is not whether the product makes money per order. It is")
# Read off the traffic model rather than typed in, so extending the window moves
# both together. It has already shifted once: $0.5557 on 13-22 Dec, $0.7196 on 13-31.
import make_scale_report as _S  # noqa: E402
w("whether any paid channel can be bought at under the **$%.2f per session** the"
  % _S.pps)
w("traffic model says is the ceiling.")
LINES = L


def demoted():
    out = []
    for ln in LINES:
        head = ln.startswith("#") and (ln.lstrip("#").startswith(" ") or ln == "#")
        out.append("#" + ln if head else ln)
    return out


if __name__ == "__main__":
    print("%d lines; appended to the P&L by make_report.py" % len(LINES))
