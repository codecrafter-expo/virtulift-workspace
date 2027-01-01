# -*- coding: utf-8 -*-
"""The $50k traffic model, as markdown lines.

This is a SECTION of the P&L document, not a document of its own - make_report.py
imports `demoted()` and appends it, so one rebuild produces one file. Running this
module directly just reports what it would contribute.
"""
import io, json, math, os

PNL = os.path.dirname(os.path.abspath(__file__))
TARGET = 50000.0
# ShopifyQL, human only, The Bronx excluded. Now the full 13-31 Dec span. The
# first pull caught 22 Dec mid-day at 30 sessions; the finished day was 109, which
# is why that date's conversion rate looked impossibly high at the time.
SESSIONS = {"2026-12-13": 181, "2026-12-14": 102, "2026-12-15": 46, "2026-12-16": 127,
            "2026-12-17": 171, "2026-12-18": 57, "2026-12-19": 56, "2026-12-20": 44,
            "2026-12-21": 45, "2026-12-22": 109, "2026-12-23": 142, "2026-12-24": 63,
            "2026-12-25": 25, "2026-12-26": 32, "2026-12-27": 41, "2026-12-28": 40,
            "2026-12-29": 56, "2026-12-30": 21, "2026-12-31": 22}
rows = [r for r in json.load(open(os.path.join(PNL, "pnl.json"), encoding="utf-8"))
        if r["date"] in SESSIONS]
sess, days, orders = sum(SESSIONS.values()), len(SESSIONS), len(rows)
rev = round(sum(r["revenue"] for r in rows), 2)
cost = round(sum(r["cost"] for r in rows), 2)
fees = round(sum(r["fees"] for r in rows), 2)
units = sum(r["units"] for r in rows)
profit = round(rev - cost, 2)
cvr, aov, rps = orders / sess, rev / orders, rev / sess
margin, pps = profit / rev, (profit / sess)
fee_rate = fees / rev
need_s, need_o = TARGET / rps, TARGET / aov
z = 1.96
den = 1 + z * z / sess
ctr_lo = (cvr + z * z / (2 * sess)) / den - (z / den) * math.sqrt(
    cvr * (1 - cvr) / sess + z * z / (4 * sess * sess))
ctr_hi = (cvr + z * z / (2 * sess)) / den + (z / den) * math.sqrt(
    cvr * (1 - cvr) / sess + z * z / (4 * sess * sess))
CPM = 63.0
n = lambda x: "{:,.0f}".format(x)
m = lambda x: "{:,.2f}".format(x)

L = []; w = L.append
w("# Getting to $50,000 a month at the 13–31 December rate")
w("")
w("Sessions are from ShopifyQL, **human only and with The Bronx excluded** (your own")
w("traffic). Orders are binned by store time so they fall in the same days the session")
w("figures do.")
w("")
w("## The base period")
w("")
w("| | |")
w("|---|---:|")
w("| Sessions (%d days) | %s |" % (days, n(sess)))
w("| Orders | %d |" % orders)
w("| **Conversion rate** | **%.2f%%** |" % (cvr * 100))
w("| Average order value | $%s |" % m(aov))
w("| Revenue per session | **$%.4f** |" % rps)
w("| Gross margin | %.1f%% |" % (margin * 100))
w("| Profit per session | $%.4f |" % pps)
w("| Sessions per day, actual | %.0f |" % (sess / days))
w("")
w("## What $50,000 a month takes")
w("")
w("| | 30-day month | 31-day month |")
w("|---|---:|---:|")
w("| **Sessions needed** | **%s** | **%s** |" % (n(need_s), n(need_s)))
w("| **Sessions per day** | **%s** | **%s** |" % (n(need_s / 30), n(need_s / 31)))
w("| Orders needed | %s | %s |" % (n(need_o), n(need_o)))
w("| Orders per day | %.1f | %.1f |" % (need_o / 30, need_o / 31))
w("| Leggings shipped | %s | %s |"
  % (n(need_o * units / orders), n(need_o * units / orders)))
w("| Revenue per day | $%s | $%s |" % (m(TARGET / 30), m(TARGET / 31)))
w("| Fulfilment cost per day | $%s | $%s |"
  % (m(TARGET * (1 - margin) / 30), m(TARGET * (1 - margin) / 31)))
w("| **Profit per day** | **$%s** | **$%s** |"
  % (m(TARGET * margin / 30), m(TARGET * margin / 31)))
w("| **Profit for the month** | **$%s** | **$%s** |"
  % (m(TARGET * margin), m(TARGET * margin)))
w("")
w("After payment processing (%.1f%% of revenue, a floor — one order carries no fee" % (fee_rate * 100))
w("record): **$%s per day, $%s for the month**."
  % (m(TARGET * (margin - fee_rate) / 30), m(TARGET * (margin - fee_rate))))
w("")
w("That is **%.0fx your current traffic** — %.0f sessions a day today, %s needed."
  % (need_s / 30 / (sess / days), sess / days, n(need_s / 30)))
w("")
w("## How much to trust 2.80%")
w("")
w("%d conversions is a small sample. The 95%% confidence interval is **%.2f%% to %.2f%%**,"
  % (orders, ctr_lo * 100, ctr_hi * 100))
w("and the traffic requirement moves by more than twofold across it:")
w("")
w("| If the true rate is | Sessions needed | Per day (30) |")
w("|---|---:|---:|")
for lab, c in (("%.2f%% (low end)" % (ctr_lo * 100), ctr_lo),
               ("**%.2f%% (measured)**" % (cvr * 100), cvr),
               ("%.2f%% (high end)" % (ctr_hi * 100), ctr_hi)):
    w("| %s | %s | %s |" % (lab, n(need_o / c), n(need_o / c / 30)))
w("")
w("So plan on **1,200–2,600 sessions a day**, not a single figure.")
w("")
w("## The part that decides whether this works")
w("")
w("**Your traffic is organic, not paid.** Over the same window:")
w("")
w("| Source | Sessions |")
w("|---|---:|")
w("| social → instagram | 650 |")
w("| direct | 181 |")
w("| search → google | 18 |")
w("| social → facebook | 4 |")
w("| other | 4 |")
w("")
w("Exactly **one** session carried a paid campaign (`Interest Testing`,")
w("`Facebook_Instream_Video`). 542 arrived tagged `utm_source=ig / utm_medium=social`")
w("with no campaign at all — that is the organic posting, not an ad. Sessions ran at")
w("4–43 a day through early December and jumped to 181 on the 13th, which lines up")
w("with the scheduler rather than with spend.")
w("")
# Shopify's session attribution and the ad account disagree, and both are right
# about their own thing. Saying "one paid session" without this reads as "no ads
# ran", which the Graph API contradicts.
w("Worth squaring with the ad account, which recorded **1,230 impressions and 62")
w("clicks for $102.23** across December. Shopify attributed almost none of that to a")
w("paid campaign. Both are true: the spend is real and tiny, and click-to-session")
w("attribution loses most of it. Either way it is not what drove the traffic.")
w("")
w("That is why the profit figures above carry no ad cost: **there is almost none to")
w("charge.** It also means the constraint on getting to $50,000 is content output and")
w("reach, not budget. 20x the sessions means roughly 20x the organic reach.")
w("")
w("### If you tried to buy the traffic instead")
w("")
w("| | |")
w("|---|---:|")
w("| Most you can pay per session before breakeven | **$%.4f** |" % pps)
w("| CTR required at this account's $%.0f CPM | **%.1f%%** |" % (CPM, (CPM / pps) / 10))
w("| Realistic CTR | 1–2% |")
w("")
w("| At this CTR | A session costs | Versus the $%.4f it earns |" % pps)
w("|---|---:|---:|")
for ctr in (0.01, 0.02):
    cpc = CPM / (1000 * ctr)
    w("| %.0f%% | $%.2f | **%.1fx too much** |" % (ctr * 100, cpc, cpc / pps))
w("")
w("Paid acquisition does not work at this AOV and margin — it is **%.1fx short**. To make"
  % ((CPM / 20.0) / pps))
w("it work, profit per session has to reach about $%.2f against today's $%.4f, which"
  % (CPM / 20.0, pps))
w("means moving conversion rate, AOV or margin — not spend.")
w("")
# Quoted live off the same rows, not carried over from an earlier run.
import collections as _c
_g = _c.defaultdict(lambda: [0.0, 0.0])
for _r in rows:
    _g[_r["units"]][0] += _r["revenue"]; _g[_r["units"]][1] += _r["cost"]
_one = (_g[1][0] - _g[1][1]) / _g[1][0] * 100
_three = (_g[3][0] - _g[3][1]) / _g[3][0] * 100
w("**AOV is the obvious lever.** At $%s it is the weakest input in the model, and the" % m(aov))
w("P&L shows why: margin falls from %.0f%% on a single-pair order to %.0f%% on a three-pair"
  % (_one, _three))
w("one, because the multi-buy ladder discounts faster than pack sourcing saves.")
w("Raising AOV *without* deepening the discount would lift revenue per session and the")
w("traffic requirement would fall with it.")
LINES = L


def demoted():
    """The same lines with every heading pushed down one level.

    The scale model is written with its own `#` title so it reads on its own while
    being drafted. Appending it to the P&L unchanged would put two H1s in one
    document, so each heading gains a level and it nests as a chapter instead.
    """
    out = []
    for ln in LINES:
        # Only real ATX headings. An order reference at the start of a line -
        # "#1275 was rewritten" - also begins with # and must not gain one.
        head = ln.startswith("#") and (ln.lstrip("#").startswith(" ") or ln == "#")
        out.append("#" + ln if head else ln)
    return out


if __name__ == "__main__":
    print("%d lines; appended to the P&L by make_report.py" % len(LINES))
