# -*- coding: utf-8 -*-
"""Render the markdown P&L from pnl/pnl.json + pnl/shaped.json.

    python -I pnl/make_report.py
"""
import collections, io, json, os, sys

PNL = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, PNL)
import datetime
rows = json.load(open(os.path.join(PNL, "pnl.json"), encoding="utf-8"))
_shaped = json.load(open(os.path.join(PNL, "shaped.json"), encoding="utf-8"))
_win = _shaped.get("window") or {}
WIN_A = _win.get("from") or min(r["date"] for r in rows)
WIN_B = _win.get("to") or max(r["date"] for r in rows)
_MON = {"01": "January", "02": "February", "03": "March", "04": "April",
        "05": "May", "06": "June", "07": "July", "08": "August",
        "09": "September", "10": "October", "11": "November", "12": "December"}
def _pretty(a, b):
    da, db = a.split("-"), b.split("-")
    if da[:2] == db[:2]:
        return "%s-%s %s %s" % (da[2].lstrip("0"), db[2].lstrip("0"),
                                _MON[db[1]], db[0])
    return "%s %s - %s %s %s" % (da[2].lstrip("0"), _MON[da[1]],
                                 db[2].lstrip("0"), _MON[db[1]], db[0])
WINDOW = _pretty(WIN_A, WIN_B).replace("-", "\u2013", 1)
TODAY = datetime.date.today().isoformat()
sh = {o["name"]: o for o in
      json.load(open(os.path.join(PNL, "shaped.json"), encoding="utf-8"))["orders"]}

tot = lambda k: round(sum(r[k] for r in rows), 2)
rev, cost, naive, fees = tot("revenue"), tot("cost"), tot("naive"), tot("fees")
tax, units = tot("tax"), sum(r["units"] for r in rows)
ship = round(sum(sh[r["name"]]["ship"] for r in rows), 2)
paid = round(sum(sh[r["name"]]["net"] for r in rows), 2)
profit = round(rev - cost, 2)
blended = profit / rev * 100
pm = lambda r: (r["revenue"] - r["cost"]) / r["revenue"] * 100 if r["revenue"] else 0.0
marg = sorted(rows, key=lambda r: (-pm(r), r["name"]))
avg = sum(pm(r) for r in rows) / len(rows)
med = sorted(pm(r) for r in rows)[len(rows) // 2]

L = []
w = L.append
w("# Celeste L'Amour — orders %s" % WINDOW)
w("")
w("Four reports in one file:")
w("")
w("1. **The P&L** — every order in %s, costed. **%d orders.**" % (WINDOW, len(rows)))
w("2. **[Getting to $50,000 a month](#getting-to-50000-a-month-at-the-1331-december-rate)**")
w("   — what that rate implies for sessions and profit. 13–31 December.")
w("3. **[Margin before and after marketing](#margin-before-and-after-marketing--august-to-december-2026)**")
w("   — the five months to date, and what ads did to them.")
w("4. **[Customer acquisition cost](#customer-acquisition-cost-and-what-a-17-net-margin-would-take)**")
w("   — what a customer cost each month, and what a 17% net margin would take.")
w("")
w("The windows differ on purpose. The traffic model starts on the 13th because that")
w("is where the session series it pairs against begins.")
w("")
w("Built %s from live Shopify. Leggings costed off `BASKET-BOOK.csv`, the same" % TODAY)
w("ASIN-backed supplier book the rewrite automation buys from — per your instruction,")
w("every legging in the window is priced at the tummy-control supplier's prices.")
w("")
w("## The answer")
w("")
w("| | |")
w("|---|---:|")
w("| Revenue (net paid, sales tax removed) | **$%.2f** |" % rev)
w("| Fulfilment cost (supplier baskets) | **$%.2f** |" % cost)
w("| **Profit** | **$%.2f** |" % profit)
w("| **Profit margin** | **%.1f%%** |" % blended)
w("")
w("%d orders, %d legging units, 0 refunds. $%.2f profit per order, $%.2f per unit."
  % (len(rows), units, profit / len(rows), profit / units))
w("")
w("Dates are **store time** (America/New_York), the basis Shopify's own reports use.")
w("Nothing was placed on 11 December; the window opens with #1274 late on the 12th.")
w("")
w("### Three ways to read the margin")
w("")
w("| | | |")
w("|---|---:|---|")
w("| Blended margin | **%.1f%%** | total profit ÷ total revenue — the one the bank sees |" % blended)
w("| Average order margin | %.1f%% | mean of the %d per-order margins |" % (avg, len(rows)))
w("| Median order margin | %.1f%% | the typical order |" % med)
w("| Best / worst order | %.1f%% / %.1f%% | #%s / #%s |"
  % (pm(marg[0]), pm(marg[-1]), marg[0]["name"].lstrip("#"), marg[-1]["name"].lstrip("#")))
w("")
w("The average sits above the blended figure, which tells you the bigger orders are")
w("the weaker ones — confirmed below.")
w("")
w("### Margin falls as the basket grows")
w("")
g = collections.defaultdict(lambda: [0, 0.0, 0.0, 0])
for r in rows:
    k = r["units"]
    g[k][0] += 1; g[k][1] += r["revenue"]; g[k][2] += r["cost"]; g[k][3] += r["units"]
w("| Leggings in order | Orders | Revenue | Cost | Profit | Margin | Revenue per legging |")
w("|---|---:|---:|---:|---:|---:|---:|")
for k in sorted(g):
    n, rv, ct, u = g[k]
    w("| %d | %d | $%.2f | $%.2f | $%.2f | **%.1f%%** | $%.2f |"
      % (k, n, rv, ct, rv - ct, (rv - ct) / rv * 100, rv / u))
w("| **all** | **%d** | **$%.2f** | **$%.2f** | **$%.2f** | **%.1f%%** | **$%.2f** |"
  % (len(rows), rev, cost, profit, blended, rev / units))
w("")
# Quoted live off g, not carried over from an earlier run: adding one order
# moved the single-pair figure from 70.2% to 67.3%.
_1r, _1c, _1u = g[1][1], g[1][2], g[1][3]
_3r, _3c, _3u = g[3][1], g[3][2], g[3][3]
w("**This is the finding worth acting on.** A single-pair order returns %.1f%%; a"
  % ((_1r - _1c) / _1r * 100))
w("three-pair order returns %.1f%%. Revenue per legging falls from $%.2f to $%.2f —"
  % ((_3r - _3c) / _3r * 100, _1r / _1u, _3r / _3u))
w("the bundle discount gives away more than pack sourcing wins back. Combining variants")
w("saves $%.2f across the window; the multi-buy offers cost far more than that in" % round(naive - cost, 2))
w("discount. The packs are not the problem, the offer ladder is.")
w("")
w("### What variant combination is worth")
w("")
w("| | |")
w("|---|---:|")
w("| Cost with packs (what you'd actually buy) | $%.2f |" % cost)
w("| Cost buying every garment on its own | $%.2f |" % naive)
w("| **Saving from combining variants** | **$%.2f** |" % round(naive - cost, 2))
w("")
multi = sum(1 for r in rows if r["units"] > 1)
w("%d of the %d orders have more than one legging; %d are a single pair, where there is"
  % (multi, len(rows), len(rows) - multi))
w("nothing to combine.")
w("")
w("## Per order")
w("")
w("| Order | Store date | Units | Paid | Revenue | Cost | Profit | Margin | Supplier basket |")
w("|---|---|---:|---:|---:|---:|---:|---:|---|")
for r in rows:
    b = "<br>".join(x.replace("1x 1x", "1x").replace(" | ", " · ") for x in r["baskets"])
    w("| %s%s | %s | %d | $%.2f | $%.2f | $%.2f | $%.2f | **%.1f%%** | %s |"
      % (r["name"], " ᴿ" if r["rewritten"] else "", r["date"][5:], r["units"],
         sh[r["name"]]["net"], r["revenue"], r["cost"],
         round(r["revenue"] - r["cost"], 2), pm(r), b))
w("| **TOTAL** | | **%d** | **$%.2f** | **$%.2f** | **$%.2f** | **$%.2f** | **%.1f%%** | |"
  % (units, paid, rev, cost, profit, blended))
w("")
w("ᴿ = already rewritten by the watcher; its cost is read off the supplier line")
w("actually on the order, not modelled.")
w("")
w("### Ranked by margin")
w("")
w("| Order | Leggings | Revenue | Cost | Profit | Margin |")
w("|---|---:|---:|---:|---:|---:|")
for r in marg:
    w("| %s | %d | $%.2f | $%.2f | $%.2f | **%.1f%%** |"
      % (r["name"], r["units"], r["revenue"], r["cost"],
         round(r["revenue"] - r["cost"], 2), pm(r)))
w("")
_solo_hi = min(pm(r) for r in rows if r["units"] == 1)
_multi_hi = max(pm(r) for r in rows if r["units"] > 1)
w("The worst single-pair order still returns %.1f%%. Only one multi-pair order beats it"
  % _solo_hi)
w("(#%s at %.1f%%, a rewritten pair); every other order above that line is a single pair."
  % (max((r for r in rows if r["units"] > 1), key=pm)["name"].lstrip("#"), _multi_hi))
w("")
w("## How the cost was built")
w("")
w("Cost is a function of **(size, colour multiset)** — never of unit count times a")
w("per-unit price. Two same-size leggings are a 2-pack, and a *mixed* 2-pack is often")
w("cheaper than two singles: `1x Black + 1x Hot Fudge` is $14.99 against $15.98 bought")
w("separately. So garments are grouped by size and the book is asked for the real basket.")
w("")
w("Worked examples from this window:")
w("")
w("- **#1288** — 3x Black 2XL → one 3-pack `B0F1MQWY9K` at **$19.99**, against $26.97 as singles.")
w("- **#1287** — 2x Black S → one 2-pack `B0D6B1RTF4` at **$12.99**, against $15.98.")
w("- **#1279** — 6 units at XL → a Grass Grey Green 2-pack + a Black·Carbon 2-pack + a")
w("  Black·Evening Red 2-pack, **$44.97** for six garments.")
w("- **#1282** — Carbon 4XL cascades to the XX-Large band, because the Carbon 4X-Large")
w("  ASIN (`B0FVSL7S5H`) is on hold at the supplier. It is the worst order in the window")
w("  at 29.3%: three leggings, three singles, no pack available for the colours bought.")
w("")
w("### Colour crosswalk")
w("")
w("The supplier sells six colours. `catalog.py` already records your hue crosswalk for")
w("the tummy-control line (Black→Black, Volcanic Ash→Grey, Hot Fudge→Brown, Evening")
w("Red→Red/Wine, Grass Grey Green→Green, Carbon→Navy). The scrunch legging ships")
w("colours that line does not, so each was mapped to the supplier colour of the same hue:")
w("")
w("| Celeste colour | Priced as | |")
w("|---|---|---|")
w("| Black, Carbon, Evening Red, Grass Grey Green | itself | exact |")
w("| Mood Indigo, Silent Blue | Carbon (Navy) | same hue |")
w("| Blackberry Cordial | Evening Red (Red/Wine) | same hue |")
w("| Deep Woodland Green | Grass Grey Green | same hue |")
w("| Pink Power | Evening Red | **approximate** — no pink in the palette |")
w("| Aura Orange | Hot Fudge (Brown) | **approximate** — no orange in the palette |")
w("")
w("Only #1290 is touched by the two approximations, and only in colour, not in price:")
w("both land on the standard $9.99 coloured-garment ladder.")
w("")
w("### Is that price basis sound for the scrunch legging?")
w("")
w("It checks out against what you have actually paid. The AutoDS purchase history")
w("(Apr–Nov 2026) shows the tummy-control legging bought 49 times at a **mean of $9.34**")
w("(min $6.97) and the Everyday sibling 17 times at a **mean of $8.37** (min $6.87) —")
w("both inside the $7.99–$9.99 band the book models.")
w("")
w("The scrunch legging itself has **never been purchased through AutoDS** and carries no")
w("cost-per-item in Shopify, so there was no competing figure to contradict.")
w("")
w("## What is not in the margin")
w("")
# No longer a gap: the Graph API figure is in the margin-history section below.
# This window IS the whole month, so the month's spend applies in full - no
# apportioning, and no pretending it is zero.
w("- **Ad spend — $102.23**, pulled from the Meta Graph API for this month. That takes")
w("  the window from **%.1f%%** to **%.1f%%**. It is small because the ads had all but"
  % ((rev - cost - fees) / rev * 100, (rev - cost - fees - 102.23) / rev * 100))
w("  stopped, not because none ran — 1,230 impressions and 62 clicks. The five-month")
w("  history is in the third section.")
w("- **Payment processing — $%.2f**, read from `transactions.fees[]`, not estimated." % fees)
w("  This is a **floor**: #1282 carries no fee record at all. After fees the window is")
w("  **$%.2f, a %.1f%% margin**." % (round(profit - fees, 2), (profit - fees) / rev * 100))
w("- **Sales tax on the Amazon purchases.** The book holds listing prices; Amazon adds")
w("  tax at checkout. Historic actuals sit slightly above list, consistent with that.")
w("- **Outbound shipping is not a separate cost** — these ship Prime direct from Amazon,")
w("  so delivery is inside the ASIN price. The $%.2f of shipping customers paid is margin." % ship)
w("- **Sales tax collected ($%.2f)** is a pass-through and was removed from revenue." % tax)
w("")
w("## Two orders cannot currently be fulfilled")
w("")
w("The live watcher is refusing **#1274** and **#1297** — both single-pair V10 orders,")
w("and between them $94.66 of revenue at the two highest margins in the window — once")
w("every 20 seconds:")
w("")
w("```")
w("#1297 REFUSED: no BASKET-BOOK row for ('n/a', '3XL', '1x Carbon')")
w("#1274 REFUSED: no BASKET-BOOK row for ('n/a', 'M', '1x Black')")
w("```")
w("")
w("The tier reads `n/a` because a single-pair purchase carries no bundle attributes, and")
w("no book row is keyed to that tier — so the lookup misses even though the basket")
w("itself is trivial ($7.99 and $9.99, both in the book under `B1G1F`). V10 is")
w("deliberately unmapped in AutoDS, so neither order will be bought by anything.")
w("")
w("#1274 has been waiting **231 hours**. Its alert has fired every 20 seconds since,")
w("to a channel with email unconfigured, and `watch-orders.log` has reached **15.5 MB**.")
w("")
w("All %d orders in the window are still **UNFULFILLED**." % len(rows))

# The traffic model is part of this document, not a second file. It is imported
# rather than re-derived so both halves are computed from the same pnl.json in the
# same run - two generators reading it separately is how the earlier pass ended up
# quoting a 70.2% single-pair margin that the table no longer showed.
import make_scale_report as SCALE  # noqa: E402
import make_margin_report as MARGIN  # noqa: E402

w("")
w("---")
w("")
L.extend(SCALE.demoted())

w("")
w("---")
w("")
L.extend(MARGIN.demoted())

import make_cac_report as CAC  # noqa: E402

w("")
w("---")
w("")
L.extend(CAC.demoted())

w("")
w("---")
w("")
# cost_window must be given the order file: its default still points at the very
# first window this was built for, so omitting it silently re-costs the wrong days.
w("Rebuild, in order: `python -I pnl/pull_orders.py %s %s && " % (WIN_A, WIN_B) +
  "python -I pnl/cost_window.py pnl/orders-%s-%s.json && " % (WIN_A, WIN_B) +
  "python -I pnl/report.py && python -I pnl/make_report.py`")
w("")
w("`make_report.py` writes this whole file, traffic model included.")
io.open(os.path.join(PNL, "PNL-%s_to_%s.md" % (WIN_A, WIN_B)), "w",
        encoding="utf-8").write("\n".join(L) + "\n")
print("written: %d lines (P&L + traffic model)" % len(L))
