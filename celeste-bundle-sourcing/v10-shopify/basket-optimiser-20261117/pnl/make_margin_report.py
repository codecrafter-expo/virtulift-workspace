# -*- coding: utf-8 -*-
"""Margin before and after marketing, Aug -> Dec 2026, as markdown lines.

A SECTION of the P&L document. make_report.py imports demoted() and appends it.
Figures come from margins_aug_to_dec.py, which holds the measured inputs.
"""
import os, sys
PNL = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, PNL)
import margins_aug_to_dec as M  # noqa: E402

m = lambda x: "{:,.2f}".format(x)
n = lambda x: "{:,}".format(x)
L = []; w = L.append

before = {k: M.REVENUE[k] - M.SUPPLIER[k] - M.FEES[k] for k in M.MONTHS}
after = {k: before[k] - M.META[k] for k in M.MONTHS}
tr = sum(M.REVENUE[k] for k in M.MONTHS)
tb = sum(before[k] for k in M.MONTHS)
tm = sum(M.META[k] for k in M.MONTHS)
ti = sum(M.IMPRESSIONS[k] for k in M.MONTHS)
tc = sum(M.CLICKS[k] for k in M.MONTHS)
cpm = lambda k: M.META[k] / M.IMPRESSIONS[k] * 1000

w("# Margin before and after marketing — August to December 2026")
w("")
w("| Month | Orders | Revenue | Supplier | Fees | Profit before mktg | **Margin** "
  "| Ad spend | Profit after mktg | **Margin** |")
w("|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|")
for k in M.MONTHS:
    w("| %s | %d | $%s | $%s | $%s | $%s | **%.1f%%** | $%s | %s$%s | **%.1f%%** |"
      % (M.NAME[k], M.ORDERS[k], m(M.REVENUE[k]), m(M.SUPPLIER[k]), m(M.FEES[k]),
         m(before[k]), before[k] / M.REVENUE[k] * 100, m(M.META[k]),
         "−" if after[k] < 0 else "", m(abs(after[k])),
         after[k] / M.REVENUE[k] * 100))
w("| **Total** | **%d** | **$%s** | **$%s** | **$%s** | **$%s** | **%.1f%%** | "
  "**$%s** | **−$%s** | **%.1f%%** |"
  % (sum(M.ORDERS[k] for k in M.MONTHS), m(tr),
     m(sum(M.SUPPLIER[k] for k in M.MONTHS)),
     m(sum(M.FEES[k] for k in M.MONTHS)), m(tb), tb / tr * 100, m(tm),
     m(abs(tb - tm)), (tb - tm) / tr * 100))
w("")
w("**Before marketing the five months averaged %.1f%%.** After marketing they averaged"
  % (tb / tr * 100))
w("**%.1f%%** — a **$%s** loss. $%s of ads bought $%s of revenue, a ratio of **%.2fx**."
  % ((tb - tm) / tr * 100, m(abs(tb - tm)), m(tm), m(tr), tm / tr))
w("")
w("Only **December** is clearly profitable after marketing, and only because the ads")
w("had essentially stopped. **August** is the near-miss: it broke even at **%.1f%%**, on"
  % (after["2026-08"] / M.REVENUE["2026-08"] * 100))
w("the cheapest traffic of the period.")
w("")
w("## What the ads cost to reach people")
w("")
w("| Month | Spend | Impressions | **CPM** | Clicks | CPC |")
w("|---|---:|---:|---:|---:|---:|")
for k in M.MONTHS:
    w("| %s | $%s | %s | **$%.2f** | %s | $%.2f |"
      % (M.NAME[k], m(M.META[k]), n(M.IMPRESSIONS[k]), cpm(k),
         n(M.CLICKS[k]), M.META[k] / M.CLICKS[k]))
w("| **Total** | **$%s** | **%s** | **$%.2f** | **%s** | **$%.2f** |"
  % (m(tm), n(ti), tm / ti * 1000, n(tc), tm / tc))
w("")
w("**This is the finding the margin table alone hides.** November had the *best* product")
w("margin of the five months — **%.1f%%** before marketing — and still lost money, because"
  % (before["2026-11"] / M.REVENUE["2026-11"] * 100))
w("its **CPM was $%.2f**, **%.1fx** September's **$%.2f**. The same dollar bought a fraction"
  % (cpm("2026-11"), cpm("2026-11") / cpm("2026-09"), cpm("2026-09")))
w("of the reach. CPM rose every month from August's **$%.2f** to November's, and CPC"
  % cpm("2026-08"))
w("roughly doubled, from **$%.2f** to **$%.2f**."
  % (M.META["2026-08"] / M.CLICKS["2026-08"],
     M.META["2026-11"] / M.CLICKS["2026-11"]))
w("")
w("So the account was getting steadily more expensive to buy, not steadily better at")
w("converting. That is consistent with the earlier read that the **$63 CPM** was driven")
w("by audience and learning-phase churn rather than by the creative.")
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
w("| Ad spend | Meta Graph API, account `act_1197919442286046`, `time_increment=monthly` |")
w("")
w("### Two ad-spend figures this pull corrected")
w("")
w("| Month | Previously | Measured | Why it moved |")
w("|---|---:|---:|---|")
w("| August | $918.66 | **$1,356.04** | The old figure came from a pull starting 22 Aug. "
  "$437.38 ran before it, so August's margin was overstated — it was **27.3%%**, it is "
  "**%.1f%%** |" % (after["2026-08"] / M.REVENUE["2026-08"] * 100))
w("| November | *not pulled* | **$1,712.51** | Never exported. Its 473 paid sessions said "
  "the money was real; this is how much |")
w("| December | *assumed nil* | **$102.23** | Small, but not zero — 1,230 impressions |")
w("")
w("October agrees with the audited export to **11 cents** ($5,655.65 against $5,655.54),")
w("which is the cross-check that the other four months are read the same way.")
w("")
w("### October cross-checks against the earlier build")
w("")
w("| | *Leggings profit goal analysis* | Here |")
w("|---|---:|---:|")
w("| Supplier cost | $1,159.10 | **$1,159.10** |")
w("| Processing fees | $79.94 | $78.51 |")
w("| Revenue ex-tax | $3,103.58 | $3,064.63 |")
w("| Profit before marketing | $1,864.54 | $1,827.02 |")
w("| Meta ad spend | $5,655.54 | $5,655.65 |")
w("")
w("Supplier cost reproduces exactly and ad spend to 11 cents. Revenue differs by $38.95")
w("because that build counted two refunds differently; fees differ by $1.43 on the")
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
w("**Ad spend is binned in the ad account's timezone, the revenue in the store's.** A")
w("boundary day can land in a different month on each side. It does not move a total.")
w("")
w("## What the shape of this says")
w("")
w("Product margin was never the problem. It averaged **%.1f%%** before marketing across"
  % (tb / tr * 100))
w("five months and never dropped below 44.5%, even in the month distorted by a bulk buy.")
w("")
w("Marketing is what broke it, and it broke it twice over: ads cost **%.2fx** the revenue"
  % (tm / tr))
w("they produced, *and* the cost of reach climbed **%.1fx** from August to November while"
  % (cpm("2026-11") / cpm("2026-08")))
w("volume collapsed. October is the worst month in dollars — a **$%s** loss — but"
  % m(abs(after["2026-10"])))
w("November is the more damning one, because it shows the account getting more")
w("expensive even as spend was pulled back.")
w("")
import make_scale_report as _S  # noqa: E402
w("Since the ads stopped, the business is profitable — December is at **%.1f%%** after"
  % (after["2026-12"] / M.REVENUE["2026-12"] * 100))
w("its $102.23 of residual spend — but on a tenth of September's revenue. The open")
w("question is not whether the product makes money per order. It is whether any paid")
w("channel can be bought at under the **$%.2f per session** the traffic model says is"
  % _S.pps)
w("the ceiling — and nothing in this account has ever come close to that.")
LINES = L


def demoted():
    out = []
    for ln in LINES:
        head = ln.startswith("#") and (ln.lstrip("#").startswith(" ") or ln == "#")
        out.append("#" + ln if head else ln)
    return out


if __name__ == "__main__":
    print("%d lines" % len(LINES))
