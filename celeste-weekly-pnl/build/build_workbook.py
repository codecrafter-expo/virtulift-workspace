# -*- coding: utf-8 -*-
"""Celeste weekly P&L -> Excel workbook.

Reads data/pnl.json (produced by build/pnl_engine.py) and config/cogs.json and emits a
7-sheet workbook that is WIRED WITH REAL EXCEL FORMULAS end to end.

Design contract
---------------
* The ONLY hand-entered inputs live on the "Supplier Cost Tiers" sheet (yellow cells):
  the 1 / 2 / 5-unit legging ladder, the five non-legging landed costs, and the actual
  outbound shipping paid per order.
* Every COGS cell on "Line Item Detail" is a formula that looks those inputs up.
* "Order Detail" COGS rolls up the line items; net profit is the SPEC-3 waterfall.
* "Summary", "SKU Summary" and "Campaign Summary" are formulas over those two sheets.
  => Typing the supplier ladder into sheet 6 makes the whole workbook compute.
* Nothing is invented. An unresolved input renders the literal text "TBD", never 0.
  SUM/SUMIF ignore text, so partial totals stay honest and TBD never masquerades as zero.

Usage:
    python build/build_workbook.py                       # real config -> real workbook
    python build/build_workbook.py --pnl X --cogs Y --out Z   # throwaway test builds
"""
import argparse
import json
import os
import sys

from openpyxl import Workbook, load_workbook
from openpyxl.formatting.rule import CellIsRule, FormulaRule
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import breakeven as BE  # noqa: E402  (break-even table, derived from pnl.json only)

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def P(*a):
    return os.path.join(ROOT, *a)


DEFAULT_OUT = P("celeste-weekly-pnl-2026-08-22_to_2026-08-30.xlsx")

# ---------------------------------------------------------------- styling ----
MONEY = '"$"#,##0.00'
MONEY0 = '"$"#,##0'
PCT = '0.0%'
NUM = '#,##0'
TEXTFMT = '@'

C_INK = "1F2430"
C_HEAD = "1F2430"
C_ACCENT = "15935E"
C_WARN = "C77D11"
C_BAD = "C0392B"

F_TITLE = Font(name="Calibri", size=16, bold=True, color=C_INK)
F_SUB = Font(name="Calibri", size=10, italic=True, color="5A6472")
F_HDR = Font(name="Calibri", size=10, bold=True, color="FFFFFF")
F_SECT = Font(name="Calibri", size=11, bold=True, color=C_INK)
F_LABEL = Font(name="Calibri", size=10)
F_BOLD = Font(name="Calibri", size=10, bold=True)
F_NOTE = Font(name="Calibri", size=9, italic=True, color="5A6472")
F_INPUT = Font(name="Calibri", size=11, bold=True, color="7A4E00")
F_BIG = Font(name="Calibri", size=12, bold=True, color=C_INK)

FILL_HDR = PatternFill("solid", fgColor=C_HEAD)
FILL_SECT = PatternFill("solid", fgColor="E7EBF0")
FILL_INPUT = PatternFill("solid", fgColor="FFF2B2")
FILL_TBD = PatternFill("solid", fgColor="FDF0D5")
FILL_BAD = PatternFill("solid", fgColor="F8D7DA")
FILL_GOOD = PatternFill("solid", fgColor="D8F0E4")
FILL_PASS = PatternFill("solid", fgColor="EDEDF2")
FILL_BAND = PatternFill("solid", fgColor="F6F8FA")

FONT_TBD = Font(name="Calibri", size=10, italic=True, color="8A6100")
FONT_BAD = Font(name="Calibri", size=10, bold=True, color="7B1B24")
FONT_GOOD = Font(name="Calibri", size=10, color="0E5C3C")

THIN = Side(style="thin", color="C8CEd6")
MED = Side(style="medium", color="C77D11")
B_ALL = Border(left=THIN, right=THIN, top=THIN, bottom=THIN)
B_INPUT = Border(left=MED, right=MED, top=MED, bottom=MED)

# --------------------------------------------------------- sheet geometry ----
SH_SUM = "Summary"
SH_ORD = "Order Detail"
SH_LI = "Line Item Detail"
SH_TX = "Transactions"
SH_SKU = "SKU Summary"
SH_CAMP = "Campaign Summary"
SH_RATES = "Payment Rates"
SH_TIER = "Supplier Cost Tiers"
SH_ASM = "Assumptions & TBD Log"

Q_ORD = "'%s'!" % SH_ORD
Q_LI = "'%s'!" % SH_LI
Q_TX = "'%s'!" % SH_TX
Q_SKU = "'%s'!" % SH_SKU
Q_CAMP = "'%s'!" % SH_CAMP
Q_RATES = "'%s'!" % SH_RATES
Q_TIER = "'%s'!" % SH_TIER

# ---- Payment Rates fixed cell map (FEE PASS 2026-08-30) ----------------------
# Section 1: the CURRENT Shopify rate card (operator screenshot) - 14 families.
PR_CARD_HDR = 6
PR_CARD_FIRST = 7          # ..PR_CARD_LAST = PR_CARD_FIRST + 13 = 20
PR_CARD_LAST = 20
# Section 2: the OBSERVED in-window era table - 6 families x 2 eras.
PR_OBS_HDR = 23
PR_OBS_FIRST = 24
PR_OBS_LAST = 29
PR_CUTOFF_ROW = 31         # the derived era cutoff - a visible INPUT cell
PR_MISMATCH_HDR = 33

CUTOFF_CELL = "%s$B$%d" % (Q_RATES, PR_CUTOFF_ROW)
OBS_FAM_RNG = "%s$A$%d:$A$%d" % (Q_RATES, PR_OBS_FIRST, PR_OBS_LAST)
OBS_RATE_B = "%s$B$%d:$B$%d" % (Q_RATES, PR_OBS_FIRST, PR_OBS_LAST)
OBS_FLAT_B = "%s$C$%d:$C$%d" % (Q_RATES, PR_OBS_FIRST, PR_OBS_LAST)
OBS_RATE_A = "%s$D$%d:$D$%d" % (Q_RATES, PR_OBS_FIRST, PR_OBS_LAST)
OBS_FLAT_A = "%s$E$%d:$E$%d" % (Q_RATES, PR_OBS_FIRST, PR_OBS_LAST)

# Transactions sheet columns (one row per SUCCESS SALE/CAPTURE tender leg).
X_ORDER, X_DATE, X_PROC, X_GW, X_KIND, X_AMT, X_AFEE = 1, 2, 3, 4, 5, 6, 7
X_ANAMES, X_FAM, X_ERA, X_MRATE, X_MFLAT, X_MFEE = 8, 9, 10, 11, 12, 13
X_VAR, X_USED, X_BASIS, X_NOTE = 14, 15, 16, 17

# Row of the last transaction leg; set for real in build() from pnl["transactions"].
TX_LAST = 42

PCT3 = "0.00%"


def tx_rng(col):
    return "{q}${c}$2:${c}${l}".format(q=Q_TX, c=cl(col), l=TX_LAST)

# Supplier Cost Tiers fixed cell map (formulas everywhere else point at these).
#
# COGS PASS 2026-08-30 - EXPANDED TIER SCHEMA.
# The old sheet carried two input columns (unit price, shipping total) and a landed
# formula of `unit_price + shipping/units`. That silently DROPPED import charges and
# the payment processing fee, which together are $4.00 of the $18.36 one-unit landed
# cost (~22%). The sheet now carries the FULL quoted checkout ladder as input cells and
# reconciles each row against the operator's actual checkout total.
T_TITLE = 1
T_URL, T_STATUS, T_DATE = 3, 4, 5
T_PROV = 6                    # provenance of the ladder (how it was obtained)
T_FINDING = 7                 # the flat-unit-price finding
T_DECISION = 8                # landed-cost basis decision + why tax/credit are excluded
T_S1 = 10                     # section header "STEP 1"
T_TIER_HDR = 11
T_TIER_ROWS = (12, 13, 14)    # units 1, 2, 5
T_TIER_NOTE = 15
T_VALID = 16                  # the loud, sheet-level reconciliation verdict
T_S1B = 18                    # section header "STEP 1b - alternate bases"
T_SENS_HDR = 19
T_SENS_ROWS = (20, 21, 22, 23, 24)
T_SENS_DEFAULT = 22           # the row the workbook actually uses
T_SENS_NOTE = 25
T_S2 = 27
T_S2_NOTE = 28
T_NL_HDR = 29
T_NL_ROWS = (30, 31, 32, 33, 34)
T_S3 = 36
T_SHIP_HDR = 37
T_SHIP_ROW = 38
T_BASIS_ROW = 39          # per_order | per_physical_unit  (REPAIR D9)
T_HOW = 41

# Ladder input columns (all six components of the supplier checkout).
TC_UNITS, TC_GOODS, TC_SHIP, TC_IMPORT, TC_TAX, TC_FEE, TC_CREDIT = 1, 2, 3, 4, 5, 6, 7
TC_CHECK, TC_ACTUAL, TC_VAR, TC_VALID = 8, 9, 10, 11
TC_SHIPUNIT, TC_LANDED, TC_STATUS, TC_ORDERS = 12, 13, 14, 15
# The DEFAULT landed-cost basis: goods + shipping + import + payment fee.
# Sales tax (col E) and the promo credit (col G) are deliberately NOT in it.
TC_BASIS_COLS = (TC_GOODS, TC_SHIP, TC_IMPORT, TC_FEE)

TIER_UNITS_RNG = "%s$A$%d:$A$%d" % (Q_TIER, T_TIER_ROWS[0], T_TIER_ROWS[-1])
TIER_LANDED_RNG = "%s$%s$%d:$%s$%d" % (Q_TIER, get_column_letter(TC_LANDED),
                                       T_TIER_ROWS[0], get_column_letter(TC_LANDED),
                                       T_TIER_ROWS[-1])
NL_TYPE_RNG = "%s$A$%d:$A$%d" % (Q_TIER, T_NL_ROWS[0], T_NL_ROWS[-1])
NL_LANDED_RNG = "%s$C$%d:$C$%d" % (Q_TIER, T_NL_ROWS[0], T_NL_ROWS[-1])
SHIP_CELL = "%s$C$%d" % (Q_TIER, T_SHIP_ROW)
BASIS_CELL = "%s$B$%d" % (Q_TIER, T_BASIS_ROW)

# Order Detail columns (1-indexed)
O_ORDER, O_DATE, O_FIN, O_FUL, O_SRC = 1, 2, 3, 4, 5
O_ATTR, O_CAMP, O_CID, O_CKEY = 6, 7, 8, 9
O_UTMC, O_UTMM, O_VISIT = 10, 11, 12
O_UNITS, O_LEG = 13, 14
O_GROSS, O_DISC, O_NET, O_SHIP, O_TOTREV = 15, 16, 17, 18, 19
O_TAX, O_REF = 20, 21
O_COGS, O_OUT, O_FEE, O_MKT = 22, 23, 24, 25
O_CONTRIB, O_NP, O_MARGIN, O_MKTPCT = 26, 27, 28, 29
O_CHARGED, O_VERDICT, O_BLOCK, O_NOTES = 30, 31, 32, 33
# Appended after Notes so no existing column letter shifts (Summary/Campaign
# formulas address Order Detail by letter). REPAIRS D2, D3, D5, D9, D11.
O_SHIPDISC, O_PHYS, O_FEEKNOWN, O_MKTBASIS = 34, 35, 36, 37
# FEE PASS 2026-08-30: appended after marketing basis so no letter shifts.
O_FEEBASIS = 38

# Line Item Detail columns
L_ORDER, L_DATE, L_TITLE, L_SKU, L_VAR, L_TYPE = 1, 2, 3, 4, 5, 6
L_QTY, L_UPRICE, L_GROSS, L_LDISC, L_ODISC, L_NET = 7, 8, 9, 10, 11, 12
L_TIER, L_LANDED, L_COGS, L_ATTR, L_CID, L_BLOCK = 13, 14, 15, 16, 17, 18
L_FIRST = 19   # 1 on the first line of each (order, title) pair - lets SKU Summary
               # count DISTINCT orders per title with plain COUNTIFS (formula sweep)

# SKU Summary columns
S_TITLE, S_TYPE, S_SKU, S_ORDERS, S_UNITS = 1, 2, 3, 4, 5
S_GROSS, S_NET, S_COGS, S_SHARE, S_MKT = 6, 7, 8, 9, 10
S_NP, S_MARGIN, S_STATUS = 11, 12, 13

# Campaign Summary columns
K_NAME, K_ID, K_KEY, K_SPEND, K_IMPR, K_CLICKS = 1, 2, 3, 4, 5, 6
K_RESULTS, K_CPR, K_ORDERS, K_REV, K_MVAL = 7, 8, 9, 10, 11
K_ROAS_S, K_ROAS_M, K_COGS, K_FEE, K_OUT, K_NP, K_NOTE = 12, 13, 14, 15, 16, 17, 18

TBD = "TBD"


def cl(i):
    return get_column_letter(i)


def val(x):
    """Render a pnl.json value for a cell: None -> the literal string TBD."""
    return TBD if x is None else x


def as_text(cell):
    """Force a cell openpyxl guessed was a formula back to literal text.

    A LABEL like "= Net product revenue" begins with equals-SPACE; every real formula
    in this file begins with equals immediately followed by a function or reference.
    Without this, Excel opens those 8 waterfall labels as broken formulas.
    """
    if cell.data_type == "f" and isinstance(cell.value, str) and cell.value[1:2].isspace():
        cell.data_type = "s"
    return cell


def put(ws, r, c, v, *, fmt=None, font=None, fill=None, border=None, align=None, wrap=False):
    cell = as_text(ws.cell(row=r, column=c, value=v))
    if fmt:
        cell.number_format = fmt
    if font:
        cell.font = font
    if fill:
        cell.fill = fill
    if border:
        cell.border = border
    if align or wrap:
        cell.alignment = Alignment(horizontal=align, vertical="top" if wrap else "center",
                                   wrap_text=wrap)
    return cell


def header_row(ws, headers, row=1, widths=None):
    for i, h in enumerate(headers, start=1):
        c = as_text(ws.cell(row=row, column=i, value=h))
        c.font = F_HDR
        c.fill = FILL_HDR
        c.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
        c.border = B_ALL
    ws.row_dimensions[row].height = 34
    if widths:
        for i, w in enumerate(widths, start=1):
            ws.column_dimensions[cl(i)].width = w


def cogs_state(pnl, cogs):
    """What is actually resolved, measured from the data - never asserted in prose.

    Added in the COGS pass 2026-08-30. Before it, several sheets narrated "COGS is
    blocked" from a single `cogs["fetched"]` boolean, which is now True while 8 units
    across 5 orders are still unsourced. Every count below is derived, so the narration
    can no longer drift from the numbers on the same page.
    """
    orders = pnl["orders"]
    lines = pnl["line_items"]
    basis = list(cogs.get("landed_cost_basis") or [])
    tiers = {t["units"]: t for t in cogs.get("supplier_tiers", [])}
    ladder = bool(cogs.get("fetched")) and all(
        all(tiers.get(u, {}).get(c) is not None for c in basis) for u in (1, 2, 5))

    leg_types = set(cogs.get("legging_product_types") or [])
    leg_units = sum(l["qty"] for l in lines if l["product_type"] in leg_types)
    leg_cogs = sum(l["cogs_total"] for l in lines
                   if l["product_type"] in leg_types and l["cogs_total"] is not None)
    tbd_lines = [l for l in lines if l["cogs_total"] is None]
    tbd_types = sorted({l["product_type"] for l in tbd_lines})
    tbd_orders = [o["order"] for o in orders if o["cogs_tbd"]]
    return {
        "ladder_resolved": ladder,
        "tier_units": sorted(tiers),
        "orders_total": len(orders),
        "lines_total": len(lines),
        "lines_costed": len(lines) - len(tbd_lines),
        "lines_tbd": len(tbd_lines),
        "legging_units": leg_units,
        "legging_cogs": round(leg_cogs, 2),
        "orders_cogs_tbd": len(tbd_orders),
        "orders_cogs_tbd_list": tbd_orders,
        "nonleg_units_tbd": sum(l["qty"] for l in tbd_lines),
        "nonleg_types_tbd": tbd_types,
        "orders_np_tbd": sum(1 for o in orders if o["net_profit"] is None),
        "orders_fee_tbd": sum(1 for o in orders if o["processing_fee"] is None),
        "orders_mkt_tbd": sum(1 for o in orders if o["marketing_cost"] is None),
        "outbound_resolved": cogs.get("outbound_shipping_cost_paid") is not None,
    }


def tbd_cf(ws, rng):
    """Any text sitting in a numeric column is an unresolved input -> amber."""
    top = rng.split(":")[0].replace("$", "")
    ws.conditional_formatting.add(
        rng, FormulaRule(formula=["ISTEXT(%s)" % top], fill=FILL_TBD, font=FONT_TBD,
                         stopIfTrue=False))


def profit_cf(ws, rng, anchor):
    ws.conditional_formatting.add(
        rng, FormulaRule(formula=["AND(ISNUMBER(%s),%s<0)" % (anchor, anchor)],
                         fill=FILL_BAD, font=FONT_BAD, stopIfTrue=False))
    ws.conditional_formatting.add(
        rng, FormulaRule(formula=["AND(ISNUMBER(%s),%s>0)" % (anchor, anchor)],
                         fill=FILL_GOOD, font=FONT_GOOD, stopIfTrue=False))


# ==============================================================================
#  SHEET 6 - Supplier Cost Tiers   (built first: it owns every input cell)
# ==============================================================================
def build_tiers(wb, cogs, pnl):
    """The supplier ladder sheet - the workbook's only hand-entered inputs.

    EXPANDED SCHEMA (COGS pass 2026-08-30). The operator supplied the Alibaba
    checkout at three quantities (1, 2, 5) as screenshots. Each quote carries SIX
    components, and the previous two-column sheet (unit price + shipping) dropped
    two of them:

        units | goods  | shipping | import | sales tax | pay fee | credit | paid
          1   |  6.99  |  7.37    |  3.49  |   1.12    |  0.51   | -2.00  | 17.48
          2   | 13.98  |  9.87    |  6.96  |   2.20    |  0.93   | -2.00  | 31.94
          5   | 34.95  | 15.63    | 17.38  |   5.49    |  2.14   | -2.00  | 73.59

    Import charges + payment fee are $4.00 of the $18.36 one-unit landed cost (~22%),
    so the old formula understated COGS materially. Every component is now its own
    input cell, the row total is a FORMULA that must reconcile to the operator's
    actual checkout total, and the landed cost is a FORMULA over those cells.
    """
    ws = wb[SH_TIER] if SH_TIER in wb.sheetnames else wb.create_sheet(SH_TIER)
    widths = [46, 13, 13, 13, 12, 12, 11, 15, 17, 12, 30, 13, 17, 14, 15]
    for i, w in enumerate(widths, start=1):
        ws.column_dimensions[cl(i)].width = w

    tiers = {t["units"]: t for t in cogs.get("supplier_tiers", [])}
    basis = list(cogs.get("landed_cost_basis") or [])
    rationale = cogs.get("landed_cost_basis_rationale", {}) or {}

    # Which quantities the sheet must carry. Never extrapolated: only the quantities
    # the supplier actually quoted appear as rows (SPEC 4.1 needs 1, 2 and 5).
    tier_units = [1, 2, 5]

    fetched = bool(cogs.get("fetched"))
    # "Resolved" here means the LADDER resolved, not that every cost in the workbook
    # did. 8 non-legging units across 5 orders are still not sourced, and outbound
    # shipping is still unknown on all 45 orders.
    ladder_ok = fetched and all(
        all(tiers.get(u, {}).get(c) is not None for c in basis) for u in tier_units)

    put(ws, T_TITLE, 1,
        "Supplier Cost Tiers - RESOLVED from the operator's Alibaba checkout screenshots"
        if ladder_ok else "Supplier Cost Tiers - THE ONLY BLOCKED INPUT", font=F_TITLE)
    put(ws, 2, 1,
        "Yellow cells are the ONLY hand-entered numbers in this workbook. Every COGS, "
        "net-profit, margin and verdict cell everywhere else is a live formula pointing "
        "here - edit one component and the whole workbook reflows.", font=F_SUB)
    ws.merge_cells(start_row=2, start_column=1, end_row=2, end_column=15)

    put(ws, T_URL, 1, "Source URL", font=F_BOLD)
    put(ws, T_URL, 2, cogs.get("source_url"))
    ws.merge_cells(start_row=T_URL, start_column=2, end_row=T_URL, end_column=15)

    put(ws, T_STATUS, 1, "Ladder status", font=F_BOLD)
    put(ws, T_STATUS, 2,
        ("RESOLVED - 3 quoted tiers (1 / 2 / 5 units), each reconciled to the cent"
         if ladder_ok else "NOT FETCHED - BLOCKED"),
        font=Font(name="Calibri", size=10, bold=True,
                  color=C_ACCENT if ladder_ok else C_BAD),
        fill=FILL_GOOD if ladder_ok else FILL_BAD)
    ws.merge_cells(start_row=T_STATUS, start_column=2, end_row=T_STATUS, end_column=15)

    put(ws, T_DATE, 1, "Quote date", font=F_BOLD)
    put(ws, T_DATE, 2, "%s   |   supplier: %s   |   variant quoted: %s   |   %s"
        % (cogs.get("fetch_date") or "- (never fetched)",
           cogs.get("supplier_name") or "-",
           cogs.get("variant_quoted") or "-",
           cogs.get("quoted_lead_time") or "-"))
    ws.merge_cells(start_row=T_DATE, start_column=2, end_row=T_DATE, end_column=15)

    put(ws, T_PROV, 1, "PROVENANCE of these numbers", font=F_BOLD)
    put(ws, T_PROV, 2,
        cogs.get("fetch_method")
        or cogs.get("fetch_blocked_reason")
        or "-", font=F_NOTE, wrap=True)
    ws.merge_cells(start_row=T_PROV, start_column=2, end_row=T_PROV, end_column=15)
    ws.row_dimensions[T_PROV].height = 44

    put(ws, T_FINDING, 1, "KEY FINDING - no volume price break", font=F_BOLD)
    put(ws, T_FINDING, 2, cogs.get("FINDING_no_volume_price_break") or "-",
        font=F_NOTE, wrap=True)
    ws.merge_cells(start_row=T_FINDING, start_column=2, end_row=T_FINDING, end_column=15)
    ws.row_dimensions[T_FINDING].height = 44

    # The basis decision, spelled out on the sheet rather than buried in a formula.
    excl = []
    for k in ("sales_tax", "credit"):
        if k in rationale:
            excl.append("%s: %s" % (k.upper(), rationale[k]))
    HUMAN = {"unit_price_total": "goods", "shipping_total": "shipping",
             "import_charges": "import charges",
             "payment_processing_fee": "payment fee"}
    put(ws, T_DECISION, 1, "LANDED-COST BASIS DECISION", font=F_BOLD)
    put(ws, T_DECISION, 2,
        "INCLUDED - the DEFAULT basis, column %s below: %s, divided by units.   |   %s"
        % (cl(TC_LANDED),
           " + ".join("%s (%s)" % (HUMAN.get(k, k), k) for k in basis) or "-",
           "   |   ".join(excl)),
        font=F_NOTE, wrap=True)
    ws.merge_cells(start_row=T_DECISION, start_column=2, end_row=T_DECISION, end_column=15)
    ws.row_dimensions[T_DECISION].height = 62

    # ---- STEP 1: the full quoted ladder ---------------------------------------
    put(ws, T_S1, 1,
        "STEP 1  -  The quoted supplier ladder, component by component   "
        "(yellow = input, everything else is a formula)", font=F_SECT, fill=FILL_SECT)
    for c in range(2, 16):
        put(ws, T_S1, c, None, fill=FILL_SECT)
    header_row(ws, [
        "Units",
        "Goods total  (INPUT)",
        "Shipping total  (INPUT)",
        "Import charges  (INPUT)",
        "Sales tax  (INPUT)",
        "Payment fee  (INPUT)",
        "Credit  (INPUT)",
        "Total paid (check)  = FORMULA",
        "Checkout total as quoted  (INPUT)",
        "Variance",
        "VALIDATION",
        "Shipping / unit",
        "LANDED COST / UNIT",
        "Status",
        "Orders this week at this tier",
    ], row=T_TIER_HDR)

    UC, GC, SC, IC, XC, FC, CC = (cl(TC_UNITS), cl(TC_GOODS), cl(TC_SHIP),
                                  cl(TC_IMPORT), cl(TC_TAX), cl(TC_FEE), cl(TC_CREDIT))
    HC, AC, VC, KC = cl(TC_CHECK), cl(TC_ACTUAL), cl(TC_VAR), cl(TC_VALID)
    PC, LC, TSC, OC = (cl(TC_SHIPUNIT), cl(TC_LANDED), cl(TC_STATUS), cl(TC_ORDERS))

    def isnum_all(cols, r):
        return "AND(%s)" % ",".join("ISNUMBER($%s%d)" % (cl(c), r) for c in cols)

    for r, units in zip(T_TIER_ROWS, tier_units):
        t = tiers.get(units, {})
        put(ws, r, TC_UNITS, units, fmt=NUM, font=F_BOLD, border=B_ALL, align="center")
        for col, key in ((TC_GOODS, "unit_price_total"), (TC_SHIP, "shipping_total"),
                         (TC_IMPORT, "import_charges"), (TC_TAX, "sales_tax"),
                         (TC_FEE, "payment_processing_fee"), (TC_CREDIT, "credit"),
                         (TC_ACTUAL, "total_paid_at_checkout")):
            put(ws, r, col, t.get(key), fmt=MONEY, font=F_INPUT, fill=FILL_INPUT,
                border=B_INPUT, align="center")

        # "Total paid (check)" - a FORMULA summing all six components, never typed.
        put(ws, r, TC_CHECK,
            '=IF({g},SUM(${b}{r}:${e}{r}),"{t}")'.format(
                g=isnum_all((TC_GOODS, TC_SHIP, TC_IMPORT, TC_TAX, TC_FEE, TC_CREDIT), r),
                b=GC, e=CC, r=r, t=TBD),
            fmt=MONEY, font=F_BOLD, border=B_ALL, align="center")
        put(ws, r, TC_VAR,
            '=IF(AND(ISNUMBER(${h}{r}),ISNUMBER(${a}{r})),ROUND(${h}{r}-${a}{r},2),'
            '"{t}")'.format(h=HC, a=AC, r=r, t=TBD),
            fmt=MONEY, border=B_ALL, align="center")
        put(ws, r, TC_VALID,
            '=IF(NOT(ISNUMBER(${v}{r})),"{t} - fill the inputs",'
            'IF(${v}{r}=0,"OK - reconciles to the cent",'
            '"*** MISMATCH - DO NOT TRUST THIS ROW ***"))'.format(v=VC, r=r, t=TBD),
            border=B_ALL, align="center")
        put(ws, r, TC_SHIPUNIT,
            '=IF(ISNUMBER(${s}{r}),${s}{r}/${u}{r},"{t}")'.format(s=SC, u=UC, r=r, t=TBD),
            fmt=MONEY, border=B_ALL, align="center")
        # THE default basis, as a formula over the input cells. Sales tax (col E) and
        # the promo credit (col G) are deliberately absent from this expression.
        put(ws, r, TC_LANDED,
            '=IF({g},(${b}{r}+${s}{r}+${i}{r}+${f}{r})/${u}{r},"{t}")'.format(
                g=isnum_all(TC_BASIS_COLS, r), b=GC, s=SC, i=IC, f=FC, u=UC, r=r, t=TBD),
            fmt=MONEY, font=F_BOLD, border=B_ALL, align="center")
        put(ws, r, TC_STATUS,
            '=IF(ISNUMBER(${l}{r}),"resolved","NEEDS INPUT")'.format(l=LC, r=r),
            border=B_ALL, align="center")
        put(ws, r, TC_ORDERS,
            "=COUNTIF({od}$N$2:$N$46,${u}{r})".format(od=Q_ORD, u=UC, r=r),
            fmt=NUM, border=B_ALL, align="center")

    tbd_cf(ws, "%s%d:%s%d" % (PC, T_TIER_ROWS[0], LC, T_TIER_ROWS[-1]))
    ws.conditional_formatting.add(
        "%s%d:%s%d" % (TSC, T_TIER_ROWS[0], TSC, T_TIER_ROWS[-1]),
        CellIsRule(operator="equal", formula=['"NEEDS INPUT"'], fill=FILL_BAD,
                   font=FONT_BAD))
    ws.conditional_formatting.add(
        "%s%d:%s%d" % (KC, T_TIER_ROWS[0], KC, T_TIER_ROWS[-1]),
        CellIsRule(operator="notEqual", formula=['"OK - reconciles to the cent"'],
                   fill=FILL_BAD, font=FONT_BAD))
    ws.conditional_formatting.add(
        "%s%d:%s%d" % (KC, T_TIER_ROWS[0], KC, T_TIER_ROWS[-1]),
        CellIsRule(operator="equal", formula=['"OK - reconciles to the cent"'],
                   fill=FILL_GOOD, font=FONT_GOOD))

    put(ws, T_TIER_NOTE, 1,
        "LANDED COST / UNIT  =  (goods + shipping + import charges + payment fee) / units "
        "- the DEFAULT basis named in config/cogs.json. Sales tax is EXCLUDED (the "
        "checkout page itself offers a resale exemption, so it is recoverable and not a "
        "cost of goods); the -$2.00 promotional credit is EXCLUDED (identical at all "
        "three quantities and non-repeatable). Both alternatives are priced in STEP 1b "
        "below. The tier is chosen PER CUSTOMER ORDER by the number of legging units in "
        "that order (SPEC 4.1). Only the 1, 2 and 5-unit quantities the supplier actually "
        "quoted appear here - a 59-unit price is NOT extrapolated, because that would be "
        "a fabricated number.", font=F_NOTE, wrap=True)
    ws.merge_cells(start_row=T_TIER_NOTE, start_column=1, end_row=T_TIER_NOTE,
                   end_column=15)
    ws.row_dimensions[T_TIER_NOTE].height = 46

    # ---- the loud, sheet-level reconciliation verdict ---------------------------
    guard = ",".join("ISNUMBER($%s$%d)" % (VC, r) for r in T_TIER_ROWS)
    zeros = ",".join("$%s$%d=0" % (VC, r) for r in T_TIER_ROWS)
    quoted = " / ".join("%.2f" % (tiers.get(u, {}).get("total_paid_at_checkout") or 0)
                        for u in tier_units)
    put(ws, T_VALID, 1,
        '=IF(AND({g},{z}),'
        '"VALIDATED - every component above sums to the operator\'s actual checkout '
        'total, to the cent ({q}). The ladder is trustworthy.",'
        '"*** LADDER DOES NOT RECONCILE - the six components no longer sum to the quoted '
        'checkout total in column {a}. A component has been edited or mistyped. Do NOT '
        'trust any COGS, margin or verdict in this workbook until the variance in column '
        '{v} reads $0.00 on all three rows. ***")'.format(
            g=guard, z=zeros, q=quoted, a=AC, v=VC),
        font=F_BOLD, border=B_ALL, wrap=True)
    ws.merge_cells(start_row=T_VALID, start_column=1, end_row=T_VALID, end_column=15)
    ws.row_dimensions[T_VALID].height = 32
    ws.conditional_formatting.add(
        "A%d:A%d" % (T_VALID, T_VALID),
        FormulaRule(formula=['LEFT($A$%d,9)<>"VALIDATED"' % T_VALID], fill=FILL_BAD,
                    font=FONT_BAD, stopIfTrue=False))
    ws.conditional_formatting.add(
        "A%d:A%d" % (T_VALID, T_VALID),
        FormulaRule(formula=['LEFT($A$%d,9)="VALIDATED"' % T_VALID], fill=FILL_GOOD,
                    font=FONT_GOOD, stopIfTrue=False))

    # ---- STEP 1b: alternate bases (formulas, never typed constants) -------------
    put(ws, T_S1B, 1,
        "STEP 1b  -  ALTERNATE BASES   (what the landed cost would be under every other "
        "basis in config/cogs.json - all formulas over the same input cells)",
        font=F_SECT, fill=FILL_SECT)
    for c in range(2, 16):
        put(ws, T_S1B, c, None, fill=FILL_SECT)
    header_row(ws, ["Basis", "Components included", "1 unit  $/unit", "2 units  $/unit",
                    "5 units  $/unit", "Legging COGS for the week",
                    "Delta vs DEFAULT", "In use?", "", "", "", "", "", "", ""],
               row=T_SENS_HDR)
    ws.merge_cells(start_row=T_SENS_HDR, start_column=9, end_row=T_SENS_HDR,
                   end_column=15)

    # (label, components text, columns summed, use_total_paid_column)
    SENS = [
        ("Goods + shipping only",
         "goods + shipping", (TC_GOODS, TC_SHIP), False),
        ("Goods + shipping + import",
         "goods + shipping + import charges", (TC_GOODS, TC_SHIP, TC_IMPORT), False),
        ("DEFAULT  -  goods + shipping + import + payment fee",
         "goods + shipping + import charges + payment fee", TC_BASIS_COLS, False),
        ("+ sales tax  (only if the resale exemption is NOT filed)",
         "goods + shipping + import charges + payment fee + SALES TAX",
         (TC_GOODS, TC_SHIP, TC_IMPORT, TC_TAX, TC_FEE), False),
        ("Total actually paid, INCLUDING the -$2.00 promo credit",
         "every component, credit included = the checkout total itself",
         (TC_GOODS, TC_SHIP, TC_IMPORT, TC_TAX, TC_FEE, TC_CREDIT), True),
    ]
    for r, (label, comp, cols, use_total) in zip(T_SENS_ROWS, SENS):
        is_default = (r == T_SENS_DEFAULT)
        band = FILL_GOOD if is_default else None
        put(ws, r, 1, label, font=F_BOLD if is_default else F_LABEL, fill=band,
            border=B_ALL, wrap=True)
        put(ws, r, 2, comp, font=F_NOTE, fill=band, border=B_ALL, wrap=True)
        for i, tr in enumerate(T_TIER_ROWS):
            col = 3 + i
            if is_default:
                # Point at the live landed-cost cell, so this row is the same number
                # by construction and can never drift from what the workbook uses.
                f = "=${l}${t}".format(l=LC, t=tr)
            elif use_total:
                f = '=IF(ISNUMBER(${h}${t}),${h}${t}/${u}${t},"{x}")'.format(
                    h=HC, u=UC, t=tr, x=TBD)
            else:
                expr = "+".join("$%s$%d" % (cl(c), tr) for c in cols)
                guard_abs = "AND(%s)" % ",".join(
                    "ISNUMBER($%s$%d)" % (cl(c), tr) for c in cols)
                f = '=IF({g},({e})/${u}${t},"{x}")'.format(
                    g=guard_abs, e=expr, u=UC, t=tr, x=TBD)
            put(ws, r, col, f, fmt=MONEY, font=F_BOLD if is_default else F_LABEL,
                fill=band, border=B_ALL, align="center")
        # Week legging COGS at this basis = sum over tiers of $/unit x units x orders.
        wk = "+".join("$%s%d*$%s$%d*$%s$%d" % (cl(3 + i), r, UC, tr, OC, tr)
                      for i, tr in enumerate(T_TIER_ROWS))
        put(ws, r, 6,
            '=IF(AND(ISNUMBER($C{r}),ISNUMBER($D{r}),ISNUMBER($E{r})),{w},"{x}")'.format(
                r=r, w=wk, x=TBD),
            fmt=MONEY, font=F_BOLD if is_default else F_LABEL, fill=band, border=B_ALL,
            align="center")
        put(ws, r, 7,
            '=IF(AND(ISNUMBER($F{r}),ISNUMBER($F${d})),$F{r}-$F${d},"{x}")'.format(
                r=r, d=T_SENS_DEFAULT, x=TBD),
            fmt=MONEY, fill=band, border=B_ALL, align="center")
        put(ws, r, 8, "USED BY THIS WORKBOOK" if is_default else "reference only",
            font=F_BOLD if is_default else F_NOTE, fill=band, border=B_ALL,
            align="center")

    tbd_cf(ws, "C%d:G%d" % (T_SENS_ROWS[0], T_SENS_ROWS[-1]))
    put(ws, T_SENS_NOTE, 1,
        "These rows are FORMULAS over the STEP 1 input cells, not typed constants - edit "
        "any component above and they all move. They are reference only: the workbook "
        "costs goods on the DEFAULT row (highlighted). To switch bases for real, edit the "
        "one formula in column %s of STEP 1 - every COGS, profit, margin and verdict cell "
        "in the workbook follows it. 'Legging COGS for the week' prices the whole window "
        "at each basis so the size of the choice is visible: filing the resale exemption "
        "is worth the 'Delta vs DEFAULT' figure on the sales-tax row." % cl(TC_LANDED),
        font=F_NOTE, wrap=True)
    ws.merge_cells(start_row=T_SENS_NOTE, start_column=1, end_row=T_SENS_NOTE,
                   end_column=15)
    ws.row_dimensions[T_SENS_NOTE].height = 42

    # ---- STEP 2: non-legging ---------------------------------------------------
    put(ws, T_S2, 1,
        "STEP 2  -  Non-legging landed cost per unit   (yellow = type it in)  -  STILL "
        "OPEN: these SKUs are NOT covered by the Alibaba quote above",
        font=F_SECT, fill=FILL_SECT)
    for c in range(2, 16):
        put(ws, T_S2, c, None, fill=FILL_SECT)
    put(ws, T_S2_NOTE, 1,
        "The supplier ladder in STEP 1 prices LEGGINGS only. These five product types "
        "come from a different (unnamed) source and are the reason 5 of 45 orders still "
        "carry a COGS blocker. 'Shipping protection' is a Kaching cart upsell that ships "
        "no physical good, so its LANDED cost is an explicit $0 - a decision, not a "
        "default; its real cost is a contingent claims liability tracked at week level "
        "(realized claims this window: $0.00, measured).", font=F_NOTE, wrap=True)
    ws.merge_cells(start_row=T_S2_NOTE, start_column=1, end_row=T_S2_NOTE, end_column=15)
    ws.row_dimensions[T_S2_NOTE].height = 30
    header_row(ws, ["Product type", "Landed cost / unit  (INPUT)", "Resolved cost / unit",
                    "Units this week", "Net product revenue this week", "Status", "Note",
                    "", "", "", "", "", "", "", ""],
               row=T_NL_HDR)
    ws.merge_cells(start_row=T_NL_HDR, start_column=7, end_row=T_NL_HDR, end_column=15)

    nl = cogs.get("non_legging_cogs", {}) or {}
    nl_notes = cogs.get("non_legging_cogs_notes", {}) or {}
    nl_types = sorted(k for k in nl.keys() if not k.startswith("_"))
    for r, ptype in zip(T_NL_ROWS, nl_types):
        put(ws, r, 1, ptype, font=F_BOLD, border=B_ALL)
        put(ws, r, 2, nl.get(ptype), fmt=MONEY, font=F_INPUT, fill=FILL_INPUT,
            border=B_INPUT, align="center")
        put(ws, r, 3, '=IF(ISNUMBER($B{0}),$B{0},"{1}")'.format(r, TBD), fmt=MONEY,
            font=F_BOLD, border=B_ALL, align="center")
        put(ws, r, 4, "=SUMIF({0}$F$2:$F$89,$A{1},{0}$G$2:$G$89)".format(Q_LI, r),
            fmt=NUM, border=B_ALL, align="center")
        put(ws, r, 5, "=SUMIF({0}$F$2:$F$89,$A{1},{0}$L$2:$L$89)".format(Q_LI, r),
            fmt=MONEY, border=B_ALL, align="center")
        put(ws, r, 6, '=IF(ISNUMBER($C{0}),"resolved","NEEDS INPUT")'.format(r),
            border=B_ALL, align="center")
        put(ws, r, 7, nl_notes.get(ptype) or nl.get("_note", ""), font=F_NOTE,
            border=B_ALL, wrap=True)
        ws.merge_cells(start_row=r, start_column=7, end_row=r, end_column=15)
        ws.row_dimensions[r].height = 30
    tbd_cf(ws, "C%d:C%d" % (T_NL_ROWS[0], T_NL_ROWS[-1]))
    ws.conditional_formatting.add(
        "F%d:F%d" % (T_NL_ROWS[0], T_NL_ROWS[-1]),
        CellIsRule(operator="equal", formula=['"NEEDS INPUT"'], fill=FILL_BAD,
                   font=FONT_BAD))

    # ---- STEP 3: outbound shipping --------------------------------------------
    put(ws, T_S3, 1,
        "STEP 3  -  Outbound shipping actually paid  (INPUT)  -  STILL OPEN: blocks net "
        "profit on ALL 45 orders", font=F_SECT, fill=FILL_SECT)
    for c in range(2, 16):
        put(ws, T_S3, c, None, fill=FILL_SECT)
    header_row(ws, ["Item", "Cost  (INPUT)", "Resolved", "Orders in window",
                    "Total if resolved", "Status", "Note",
                    "", "", "", "", "", "", "", ""], row=T_SHIP_HDR)
    ws.merge_cells(start_row=T_SHIP_HDR, start_column=7, end_row=T_SHIP_HDR,
                   end_column=15)
    r = T_SHIP_ROW
    put(ws, r, 1, "Outbound shipping cost paid (operator -> customer)", font=F_BOLD,
        border=B_ALL)
    put(ws, r, 2, cogs.get("outbound_shipping_cost_paid"), fmt=MONEY, font=F_INPUT,
        fill=FILL_INPUT, border=B_INPUT, align="center")
    put(ws, r, 3, '=IF(ISNUMBER($B{0}),$B{0},"{1}")'.format(r, TBD), fmt=MONEY,
        font=F_BOLD, border=B_ALL, align="center")
    put(ws, r, 4, "=COUNTA({0}$A$2:$A$46)".format(Q_ORD), fmt=NUM, border=B_ALL,
        align="center")
    put(ws, r, 5,
        '=IF(NOT(ISNUMBER($C{0})),"{1}",IF(COUNTIF({od}$W$2:$W$46,"{1}")>0,"{1}",'
        'SUM({od}$W$2:$W$46)))'.format(r, TBD, od=Q_ORD), fmt=MONEY,
        border=B_ALL, align="center")
    put(ws, r, 6, '=IF(ISNUMBER($C{0}),"resolved","NEEDS INPUT")'.format(r),
        border=B_ALL, align="center")
    put(ws, r, 7, cogs.get("outbound_shipping_note", ""), font=F_NOTE, border=B_ALL,
        wrap=True)
    ws.merge_cells(start_row=r, start_column=7, end_row=r, end_column=15)
    ws.row_dimensions[r].height = 56

    # REPAIR D9 - the basis is an explicit input, not a silent assumption. A per-unit
    # figure entered under a per-order basis understates the two 5-unit orders 5x.
    b = T_BASIS_ROW
    put(ws, b, 1, "Basis for the figure above  (INPUT)", font=F_BOLD, border=B_ALL)
    put(ws, b, 2, (cogs.get("outbound_shipping_cost_basis") or "per_order"),
        font=F_INPUT, fill=FILL_INPUT, border=B_INPUT, align="center")
    put(ws, b, 3, '=IF(OR($B{0}="per_order",$B{0}="per_physical_unit"),"valid",'
                  '"INVALID - type per_order or per_physical_unit")'.format(b),
        border=B_ALL, align="center")
    put(ws, b, 7,
        'Type exactly "per_order" (one flat cost per order) or "per_physical_unit" '
        '(cost x physical units in the order). Order Detail column W reads this cell. '
        'Two orders this week ship 5 units, and #1062 shipped First Class Package '
        'International, so a single domestic per-order scalar understates it. NOTE: the '
        'inbound freight in STEP 1 is the Alibaba -> operator leg ONLY. It is a different '
        'leg from this one and the two must never be conflated.',
        font=F_NOTE, border=B_ALL, wrap=True)
    ws.merge_cells(start_row=b, start_column=7, end_row=b, end_column=15)
    ws.row_dimensions[b].height = 56
    ws.conditional_formatting.add(
        "C%d:C%d" % (b, b),
        CellIsRule(operator="notEqual", formula=['"valid"'], fill=FILL_BAD, font=FONT_BAD))

    tbd_cf(ws, "C%d:E%d" % (r, r))
    ws.conditional_formatting.add(
        "F%d:F%d" % (r, r),
        CellIsRule(operator="equal", formula=['"NEEDS INPUT"'], fill=FILL_BAD,
                   font=FONT_BAD))

    # ---- how it flows ----------------------------------------------------------
    how = [
        "HOW THIS SHEET DRIVES THE WORKBOOK",
        "1. 'Line Item Detail'!N (landed cost / unit) looks up column %s above for "
        "leggings - keyed on the parent order's legging-unit count - and column C of "
        "STEP 2 for every other product type." % cl(TC_LANDED),
        "2. 'Line Item Detail'!O (COGS total) = qty x landed cost / unit.",
        "3. 'Order Detail'!V (COGS) = SUMIF over that order's line items, and returns "
        "TBD if ANY of its lines is still unresolved.",
        "4. 'Order Detail'!AA (net profit) = net product revenue + shipping - COGS - "
        "outbound shipping - processing fee - marketing cost   (SPEC 3).",
        "5. Summary / SKU Summary / Campaign Summary are formulas over those two sheets.",
        "So: edit any yellow cell above and the entire workbook recomputes. There is "
        "nothing else to edit anywhere.",
        "",
        "TBD is a literal string, not a zero. SUM and SUMIF skip text, so a partial total "
        "stays partial instead of silently understating cost.",
        "",
        "WHAT IS STILL OPEN AFTER THE LADDER LANDED: (a) outbound shipping paid - STEP 3, "
        "blocks net profit on all 45 orders; (b) the 4 unsourced non-legging types in "
        "STEP 2 - 8 units across 5 orders; (c) 3 Shop-app orders with no attribution "
        "data. Processing fees are NO LONGER open: the 5 record-less legs are MODELED "
        "from the 'Payment Rates' sheet (an ESTIMATE, flagged - F-01). The supplier "
        "ladder is no longer one of them either.",
    ]
    for i, line in enumerate(how):
        put(ws, T_HOW + i, 1, line, font=F_SECT if i == 0 else F_NOTE, wrap=True)
        ws.merge_cells(start_row=T_HOW + i, start_column=1, end_row=T_HOW + i,
                       end_column=15)

    ws.freeze_panes = "A%d" % T_TIER_HDR
    ws.sheet_view.showGridLines = False
    return ws


# ==============================================================================
#  SHEET - Payment Rates   (FEE PASS 2026-08-30: owns every fee-model input cell)
# ==============================================================================
def build_rates(wb, rates, pnl):
    """The operator's CURRENT Shopify rate card + the OBSERVED in-window era table.

    Yellow cells are INPUTS, exactly like Supplier Cost Tiers: the 14 card families
    (rate + flat), the observed era table (both eras), and the derived era cutoff.
    The Transactions sheet looks its modeled rates up HERE, so editing a rate or the
    cutoff reflows every modeled fee, every fee-used cell, and net profit.
    """
    ws = wb.create_sheet(SH_RATES)
    widths = [34, 14, 12, 14, 12, 96]
    for i, w in enumerate(widths, start=1):
        ws.column_dimensions[cl(i)].width = w

    put(ws, 1, 1, "Payment Rates - the fee model's only inputs", font=F_TITLE)
    put(ws, 2, 1,
        "Doctrine (operator-authorized, Assumptions F-01): a tender leg WITH a Shopify "
        "fee record uses the ACTUAL fee - the model never overrides a measurement. A "
        "captured leg WITHOUT a fee record gets a MODELED fee = ROUND(rate x amount, 2) "
        "+ flat, family per the modeled-leg policy (standard domestic for unpriced card "
        "AND shop_cash legs), era rate chosen by the leg's processedAt against the "
        "cutoff below. Every modeled figure is an ESTIMATE and is flagged as one.",
        font=F_SUB, wrap=True)
    ws.merge_cells(start_row=2, start_column=1, end_row=3, end_column=6)
    ws.row_dimensions[2].height = 30
    put(ws, 4, 1, "Source: %s" % rates.get("source", "-"), font=F_NOTE)
    ws.merge_cells(start_row=4, start_column=1, end_row=4, end_column=6)

    # ---- section 1: the current card -----------------------------------------
    put(ws, PR_CARD_HDR - 1, 1,
        "CURRENT RATE CARD  (operator's Shopify admin screenshot, 2026-08-30 - "
        "yellow = INPUT)", font=F_SECT, fill=FILL_SECT)
    for c in range(2, 7):
        put(ws, PR_CARD_HDR - 1, c, None, fill=FILL_SECT)
    header_row(ws, ["Family key", "Rate  (INPUT)", "Flat fee  (INPUT)",
                    "", "", "Label / note"], row=PR_CARD_HDR)
    ws.merge_cells(start_row=PR_CARD_HDR, start_column=4, end_row=PR_CARD_HDR,
                   end_column=5)
    card = rates["card_current"]
    for i, (key, node) in enumerate(card.items()):
        r = PR_CARD_FIRST + i
        band = FILL_BAND if i % 2 else None
        put(ws, r, 1, key, font=F_BOLD, fill=band, border=B_ALL)
        put(ws, r, 2, node["rate"], fmt=PCT3, font=F_INPUT, fill=FILL_INPUT,
            border=B_INPUT, align="center")
        put(ws, r, 3, node["flat"], fmt=MONEY, font=F_INPUT, fill=FILL_INPUT,
            border=B_INPUT, align="center")
        note = node.get("label", "")
        if node.get("fee_cap") is not None:
            note += "   (fee cap $%.2f)" % node["fee_cap"]
        put(ws, r, 6, note, font=F_NOTE, fill=band, border=B_ALL, wrap=True)
    assert PR_CARD_FIRST + len(card) - 1 == PR_CARD_LAST, "card row map drifted"

    # ---- section 2: observed era table ---------------------------------------
    put(ws, PR_OBS_HDR - 1, 1,
        "OBSERVED IN-WINDOW  (from Shopify's own per-transaction fee records - "
        "authoritative for what was actually charged; yellow = INPUT)",
        font=F_SECT, fill=FILL_SECT)
    for c in range(2, 7):
        put(ws, PR_OBS_HDR - 1, c, None, fill=FILL_SECT)
    header_row(ws, ["Family (as Shopify records it)", "Rate BEFORE cutoff  (INPUT)",
                    "Flat BEFORE  (INPUT)", "Rate ON/AFTER cutoff  (INPUT)",
                    "Flat ON/AFTER  (INPUT)", "Note"], row=PR_OBS_HDR)
    obs = {k: v for k, v in rates["observed_in_window"].items()
           if not k.startswith("_")}
    obs_notes = {
        "domestic_card_not_present":
            "THE ERA FLIP: 2.9%+0.30 through the cutoff, 2.5%+0.30 from it. The only "
            "family observed in both eras with different rates.",
        "paypal_domestic_card_not_present":
            "Identical in both eras and matches the card exactly (3.49%+0.49).",
        "amex_card_not_present":
            "Observed old-era only (card now says 3.1%+0.30).",
        "premium_domestic_card_not_present":
            "Observed old-era only (card now says 3.1%+0.30).",
        "international_card_not_present":
            "Observed old-era only; recorded fee on #1062 ALSO exceeds rate x amount "
            "(see the mismatch notes below).",
        "foreign_exchange_fee":
            "1.5%, no flat. Appears on NO rate card at all - observed on #1062 only.",
    }
    for i, (key, node) in enumerate(obs.items()):
        r = PR_OBS_FIRST + i
        band = FILL_BAND if i % 2 else None
        put(ws, r, 1, key, font=F_BOLD, fill=band, border=B_ALL)
        b = node["before_cutoff"]
        put(ws, r, 2, b["rate"], fmt=PCT3, font=F_INPUT, fill=FILL_INPUT,
            border=B_INPUT, align="center")
        put(ws, r, 3, b["flat"], fmt=MONEY, font=F_INPUT, fill=FILL_INPUT,
            border=B_INPUT, align="center")
        a = node.get("on_after_cutoff")
        if a is None:
            put(ws, r, 4, "n/a - not observed", font=FONT_TBD, fill=FILL_TBD,
                border=B_ALL, align="center")
            put(ws, r, 5, "n/a - not observed", font=FONT_TBD, fill=FILL_TBD,
                border=B_ALL, align="center")
        else:
            put(ws, r, 4, a["rate"], fmt=PCT3, font=F_INPUT, fill=FILL_INPUT,
                border=B_INPUT, align="center")
            put(ws, r, 5, a["flat"], fmt=MONEY, font=F_INPUT, fill=FILL_INPUT,
                border=B_INPUT, align="center")
        put(ws, r, 6, obs_notes.get(key, ""), font=F_NOTE, fill=band, border=B_ALL,
            wrap=True)
    assert PR_OBS_FIRST + len(obs) - 1 == PR_OBS_LAST, "observed row map drifted"
    put(ws, PR_OBS_LAST + 1, 1,
        "A family with no on/after observation falls back to its BEFORE rates in the "
        "Transactions lookup. Modeled legs never need that fallback: the modeled "
        "family is always domestic_card_not_present, observed in both eras.",
        font=F_NOTE, wrap=True)
    ws.merge_cells(start_row=PR_OBS_LAST + 1, start_column=1,
                   end_row=PR_OBS_LAST + 1, end_column=6)

    # ---- the derived era cutoff (INPUT) --------------------------------------
    r = PR_CUTOFF_ROW
    put(ws, r, 1, "RATE-ERA CUTOFF  (derived from data - INPUT)", font=F_BOLD,
        border=B_ALL)
    put(ws, r, 2, rates["rate_era_cutoff"], fmt=TEXTFMT, font=F_INPUT,
        fill=FILL_INPUT, border=B_INPUT, align="center")
    ws.merge_cells(start_row=r, start_column=2, end_row=r, end_column=3)
    put(ws, r, 6, rates.get("rate_era_cutoff_note", ""), font=F_NOTE, border=B_ALL,
        wrap=True)
    ws.row_dimensions[r].height = 64
    put(ws, r + 1, 1,
        "ISO-8601 UTC text compares correctly as text, so the Transactions era flag is "
        "the formula  processedAt >= this cell.  Edit this cell and every modeled "
        "rate, fee, fee-used and net-profit cell downstream reflows.", font=F_NOTE,
        wrap=True)
    ws.merge_cells(start_row=r + 1, start_column=1, end_row=r + 1, end_column=6)

    # ---- card-vs-observed mismatches -----------------------------------------
    put(ws, PR_MISMATCH_HDR, 1, "CARD vs OBSERVED - the mismatches, named",
        font=F_SECT, fill=FILL_SECT)
    for c in range(2, 7):
        put(ws, PR_MISMATCH_HDR, c, None, fill=FILL_SECT)
    mism = list(rates.get("card_vs_observed_mismatches", []))
    mism.append(
        "#1062's international leg is doubly off-card: the recorded "
        "international_card_not_present fee itself ($4.28 on $71.13) exceeds the "
        "recorded 3.9%+0.42 rate-math ($3.19), AND a 1.5% foreign_exchange_fee record "
        "($1.46) rides on top - a fee family on no rate card. Total actual $5.74 vs "
        "$3.19 modeled off the primary family. Measured and kept: the actual always "
        "wins (F-04).")
    for i, m in enumerate(mism):
        rr = PR_MISMATCH_HDR + 1 + i
        put(ws, rr, 1, m, font=F_NOTE, wrap=True)
        ws.merge_cells(start_row=rr, start_column=1, end_row=rr, end_column=6)
        ws.row_dimensions[rr].height = 30
    pol = rates.get("modeled_leg_policy", {})
    rr = PR_MISMATCH_HDR + 1 + len(mism) + 1
    put(ws, rr, 1, "MODELED-LEG POLICY  (which family a record-less leg is priced at)",
        font=F_SECT, fill=FILL_SECT)
    for c in range(2, 7):
        put(ws, rr, c, None, fill=FILL_SECT)
    for i, (k, v) in enumerate(sorted(pol.items())):
        if k.startswith("_"):
            continue
        put(ws, rr + 1 + i, 1, "%s: %s" % (k, v), font=F_NOTE, wrap=True)
        ws.merge_cells(start_row=rr + 1 + i, start_column=1,
                       end_row=rr + 1 + i, end_column=6)

    ws.freeze_panes = "A%d" % PR_CARD_HDR
    ws.sheet_view.showGridLines = False
    return ws


# ==============================================================================
#  SHEET - Transactions   (one row per SUCCESS captured tender leg)
# ==============================================================================
def build_transactions(wb, pnl):
    """Every SUCCESS SALE/CAPTURE leg, with the fee model wired as live formulas.

    Source-data columns are typed VALUES (order, dates, gateway, kind, amount, the
    actual fee where Shopify recorded one, the family). Everything derived is a
    FORMULA: era flag off the Payment Rates cutoff cell, modeled rate/flat looked up
    from the observed era table, modeled fee = ROUND(rate x amount, 2) + flat
    (matching the engine's rounding exactly), variance, fee used (actual if present
    else modeled) and basis. AUTHORIZATION legs are excluded - they are not fee
    events; their CAPTURE is.
    """
    ws = wb.create_sheet(SH_TX)
    txs = pnl["transactions"]
    first, last = 2, 1 + len(txs)

    headers = [None] * X_NOTE
    headers[X_ORDER - 1] = "Order"
    headers[X_DATE - 1] = "Date (leg)"
    headers[X_PROC - 1] = "processedAt (UTC - drives the era flag)"
    headers[X_GW - 1] = "Gateway"
    headers[X_KIND - 1] = "Kind"
    headers[X_AMT - 1] = "Amount captured"
    headers[X_AFEE - 1] = "Actual fee (Shopify record; sum of records on the leg)"
    headers[X_ANAMES - 1] = "Actual rate name(s)"
    headers[X_FAM - 1] = "Rate family (drives the model)"
    headers[X_ERA - 1] = "Era flag"
    headers[X_MRATE - 1] = "Modeled rate"
    headers[X_MFLAT - 1] = "Modeled flat"
    headers[X_MFEE - 1] = "Modeled fee (ESTIMATE)"
    headers[X_VAR - 1] = "Variance actual - modeled"
    headers[X_USED - 1] = "FEE USED (actual if present, else modeled)"
    headers[X_BASIS - 1] = "Basis"
    headers[X_NOTE - 1] = "Note"
    widths = [9, 11, 22, 16, 10, 12, 14, 30, 30, 15, 10, 10, 12, 12, 13, 20, 60]
    header_row(ws, headers, row=1, widths=widths)

    fam_match = "MATCH($%s{r},%s,0)" % (cl(X_FAM), OBS_FAM_RNG)
    for i, t in enumerate(txs):
        r = first + i
        band = FILL_BAND if i % 2 else None

        def s(col, v, fmt=None, font=None, align=None, wrap=False):
            return put(ws, r, col, v, fmt=fmt, font=font or F_LABEL, fill=band,
                       border=B_ALL, align=align, wrap=wrap)

        s(X_ORDER, t["order"], font=F_BOLD)
        s(X_DATE, t["date"], align="center")
        s(X_PROC, t["processedAt"], fmt=TEXTFMT, align="center")
        s(X_GW, t["gateway"])
        s(X_KIND, t["kind"], align="center")
        s(X_AMT, t["amount"], fmt=MONEY)
        if t["actual_fee"] is None:
            s(X_AFEE, "(no fee record)", font=FONT_TBD, align="center")
        else:
            s(X_AFEE, t["actual_fee"], fmt=MONEY)
        s(X_ANAMES, t["actual_rate_names"] or "-", font=F_NOTE)
        s(X_FAM, t["modeled_family"], fmt=TEXTFMT)
        # era flag: a FORMULA off the leg timestamp vs the Payment Rates cutoff cell.
        # ISO-8601 UTC strings compare correctly as text.
        s(X_ERA,
          '=IF($%s%d>=%s,"on/after cutoff","before cutoff")'
          % (cl(X_PROC), r, CUTOFF_CELL), align="center")
        # modeled rate / flat: era lookup into the observed table, falling back to
        # the before-cutoff rates when the family has no on/after observation.
        for col, rng_a, rng_b, fmt in ((X_MRATE, OBS_RATE_A, OBS_RATE_B, PCT3),
                                       (X_MFLAT, OBS_FLAT_A, OBS_FLAT_B, MONEY)):
            m = fam_match.format(r=r)
            f = ('=IF(ISERROR({m}),"{t}",IF(AND(${e}{r}="on/after cutoff",'
                 'ISNUMBER(INDEX({a},{m}))),INDEX({a},{m}),INDEX({b},{m})))'
                 ).format(m=m, t=TBD, e=cl(X_ERA), r=r, a=rng_a, b=rng_b)
            s(col, f, fmt=fmt, align="center")
        # modeled fee: ROUND(rate x amount, 2) + flat - the engine's exact rounding.
        s(X_MFEE,
          '=IF(AND(ISNUMBER($%s%d),ISNUMBER($%s%d)),'
          'ROUND(ROUND($%s%d*$%s%d,2)+$%s%d,2),"%s")'
          % (cl(X_MRATE), r, cl(X_MFLAT), r, cl(X_MRATE), r, cl(X_AMT), r,
             cl(X_MFLAT), r, TBD),
          fmt=MONEY, font=F_BOLD)
        s(X_VAR,
          '=IF(ISNUMBER($%s%d),ROUND($%s%d-$%s%d,2),"n/a - no fee record")'
          % (cl(X_AFEE), r, cl(X_AFEE), r, cl(X_MFEE), r), fmt=MONEY,
          align="center")
        s(X_USED,
          '=IF(ISNUMBER($%s%d),$%s%d,$%s%d)'
          % (cl(X_AFEE), r, cl(X_AFEE), r, cl(X_MFEE), r), fmt=MONEY, font=F_BOLD)
        s(X_BASIS,
          '=IF(ISNUMBER($%s%d),"actual","MODELED (ESTIMATE)")' % (cl(X_AFEE), r),
          align="center")
        s(X_NOTE, t.get("note"), font=F_NOTE, wrap=True)

    # totals row: fee used = actual + modeled, each a formula.
    tot = last + 2
    put(ws, tot, X_ORDER, "TOTAL (all captured legs)", font=F_BOLD)
    put(ws, tot, X_AMT, "=SUM(%s%d:%s%d)" % (cl(X_AMT), first, cl(X_AMT), last),
        fmt=MONEY, font=F_BOLD, border=B_ALL)
    put(ws, tot, X_AFEE, "=SUM(%s%d:%s%d)" % (cl(X_AFEE), first, cl(X_AFEE), last),
        fmt=MONEY, font=F_BOLD, border=B_ALL)
    put(ws, tot, X_MFEE,
        '=SUMIF(%s%d:%s%d,"MODELED (ESTIMATE)",%s%d:%s%d)'
        % (cl(X_BASIS), first, cl(X_BASIS), last, cl(X_MFEE), first, cl(X_MFEE), last),
        fmt=MONEY, font=F_BOLD, border=B_ALL)
    put(ws, tot, X_USED, "=SUM(%s%d:%s%d)" % (cl(X_USED), first, cl(X_USED), last),
        fmt=MONEY, font=F_BOLD, border=B_ALL)
    put(ws, tot, X_BASIS,
        '=COUNTIF(%s%d:%s%d,"MODELED (ESTIMATE)")&" modeled leg(s)"'
        % (cl(X_BASIS), first, cl(X_BASIS), last), border=B_ALL, align="center")
    put(ws, tot + 1, X_ORDER,
        "Modeled-fee column at the TOTAL row sums MODELED legs only (the estimate "
        "added to the week); the actual column sums Shopify's records; FEE USED = "
        "actual + modeled. Order Detail's processing-fee column is a SUMIF over the "
        "FEE USED column, so every order and week figure is back-traceable to a leg "
        "on this sheet and a rate on '%s'." % SH_RATES, font=F_NOTE, wrap=True)
    ws.merge_cells(start_row=tot + 1, start_column=1, end_row=tot + 1,
                   end_column=X_NOTE)
    ws.row_dimensions[tot + 1].height = 30

    # amber = modeled (ESTIMATE) rows, on the used/basis/modeled-fee columns.
    for c in (X_MFEE, X_USED, X_BASIS):
        rng = "{0}{1}:{0}{2}".format(cl(c), first, last)
        ws.conditional_formatting.add(
            rng, FormulaRule(
                formula=['LEFT($%s%d,7)="MODELED"' % (cl(X_BASIS), first)],
                fill=FILL_TBD, font=FONT_TBD, stopIfTrue=False))
    # variance cells that are non-zero numbers go loud (only #1062 today).
    vr = "{0}{1}:{0}{2}".format(cl(X_VAR), first, last)
    ws.conditional_formatting.add(
        vr, FormulaRule(
            formula=['AND(ISNUMBER(%s%d),ABS(%s%d)>=0.005)'
                     % (cl(X_VAR), first, cl(X_VAR), first)],
            fill=FILL_BAD, font=FONT_BAD, stopIfTrue=False))
    ws.auto_filter.ref = "A1:%s%d" % (cl(X_NOTE), last)
    ws.freeze_panes = "C2"
    return ws


# ==============================================================================
#  SHEET 2 - Order Detail
# ==============================================================================
def build_orders(wb, pnl, camp_key, cogs):
    ws = wb.create_sheet(SH_ORD)
    orders = pnl["orders"]
    n = len(orders)
    first, last = 2, 1 + n

    # STEP-2 tier-sheet rows per non-legging product type (their type-name cells are
    # the in-workbook source the legging/physical unit formulas subtract against).
    nl = cogs.get("non_legging_cogs", {}) or {}
    nl_types = sorted(k for k in nl.keys() if not k.startswith("_"))
    nl_row = {t: T_NL_ROWS[i] for i, t in enumerate(nl_types)}
    non_phys = list(cogs.get("non_physical_product_types") or [])

    headers = [None] * O_FEEBASIS
    headers[O_ORDER - 1] = "Order"
    headers[O_DATE - 1] = "Date"
    headers[O_FIN - 1] = "Financial status"
    headers[O_FUL - 1] = "Fulfilment status"
    headers[O_SRC - 1] = "Source"
    headers[O_ATTR - 1] = "Attribution bucket"
    headers[O_CAMP - 1] = "Campaign (Meta)"
    headers[O_CID - 1] = "Campaign ID"
    headers[O_CKEY - 1] = "Campaign key"
    headers[O_UTMC - 1] = "utm_campaign (as Shopify recorded it)"
    headers[O_UTMM - 1] = "utm_medium"
    headers[O_VISIT - 1] = "Visit source"
    headers[O_UNITS - 1] = "Units"
    headers[O_LEG - 1] = "Legging units (drives COGS tier)"
    headers[O_GROSS - 1] = "Gross product revenue"
    headers[O_DISC - 1] = "- Product discounts (shipping discounts excluded)"
    headers[O_NET - 1] = "= Net product revenue"
    headers[O_SHIP - 1] = "+ Shipping charged (what the customer actually PAID)"
    headers[O_TOTREV - 1] = "= Total net revenue"
    headers[O_TAX - 1] = "Sales tax collected (PASS-THROUGH - excluded from profit)"
    headers[O_REF - 1] = "Refunds"
    headers[O_COGS - 1] = "- COGS (landed)"
    headers[O_OUT - 1] = "- Outbound shipping paid"
    headers[O_FEE - 1] = "- Processing fee USED (actual + MODELED estimate)"
    headers[O_MKT - 1] = "- Marketing cost (cost per result)"
    headers[O_CONTRIB - 1] = "= Contribution before marketing"
    headers[O_NP - 1] = "= NET PROFIT"
    headers[O_MARGIN - 1] = "Net margin %"
    headers[O_MKTPCT - 1] = "Marketing % of TOTAL net revenue (product + shipping)"
    headers[O_CHARGED - 1] = "Order total charged (incl. tax)"
    headers[O_VERDICT - 1] = "Verdict"
    headers[O_BLOCK - 1] = "Blockers (this order's TBDs)"
    headers[O_NOTES - 1] = "Notes"
    headers[O_SHIPDISC - 1] = "Shipping discount (NOT a product discount)"
    headers[O_PHYS - 1] = "Physical units (excl. shipping protection)"
    headers[O_FEEKNOWN - 1] = "Processing fee ACTUAL portion (Shopify fee records only)"
    headers[O_MKTBASIS - 1] = "Marketing cost basis (measured / rule)"
    headers[O_FEEBASIS - 1] = "Fee basis (actual / MODELED estimate / mixed)"

    widths = [10, 11, 15, 15, 14, 16, 34, 20, 13, 40, 12, 14, 7, 11,
              13, 11, 13, 12, 13, 16, 10, 12, 13, 13, 14, 15, 13, 11, 13, 14, 15, 30, 52,
              14, 12, 16, 14, 16]
    header_row(ws, headers, row=1, widths=widths)

    for i, o in enumerate(orders):
        r = first + i
        band = FILL_BAND if i % 2 else None
        cid = o.get("campaign_id")
        key = camp_key.get(cid) if cid else None

        def s(col, v, fmt=None, font=None, align=None):
            return put(ws, r, col, v, fmt=fmt, font=font or F_LABEL, fill=band,
                       border=B_ALL, align=align)

        s(O_ORDER, o["order"], font=F_BOLD)
        s(O_DATE, o["date"], align="center")
        s(O_FIN, o["financial_status"])
        s(O_FUL, o["fulfillment_status"])
        s(O_SRC, str(o["source_name"]), fmt=TEXTFMT)
        s(O_ATTR, o["attribution"], font=F_BOLD)
        s(O_CAMP, o.get("campaign_name"))
        s(O_CID, cid, fmt=TEXTFMT)
        s(O_CKEY, key, fmt=TEXTFMT, align="center")
        s(O_UTMC, o.get("utm_campaign"))
        s(O_UTMM, o.get("utm_medium"))
        s(O_VISIT, o.get("visit_source"))
        # FORMULA SWEEP 2026-08-30: units, legging units, physical units, gross and
        # discounts are all DERIVED from Line Item Detail, so they are formulas now.
        s(O_UNITS, "=SUMIF({li}$A$2:$A$89,$A{r},{li}$G$2:$G$89)".format(li=Q_LI, r=r),
          fmt=NUM, align="center")
        nl_terms = "".join(
            "-SUMPRODUCT(({li}$A$2:$A$89=$A{r})*({li}$F$2:$F$89={ti}$A${row})"
            "*{li}$G$2:$G$89)".format(li=Q_LI, r=r, ti=Q_TIER, row=nl_row[t])
            for t in nl_types)
        s(O_LEG, "=$%s%d%s" % (cl(O_UNITS), r, nl_terms), fmt=NUM, align="center")

        # --- money: raw Shopify facts stay values, everything derived is a formula
        s(O_GROSS,
          "=ROUND(SUMIF({li}$A$2:$A$89,$A{r},{li}$I$2:$I$89),2)".format(li=Q_LI, r=r),
          fmt=MONEY)
        s(O_DISC,
          "=ROUND(SUMIF({li}$A$2:$A$89,$A{r},{li}$J$2:$J$89)"
          "+SUMIF({li}$A$2:$A$89,$A{r},{li}$K$2:$K$89),2)".format(li=Q_LI, r=r),
          fmt=MONEY)
        s(O_NET, "=ROUND(${g}{r}-${d}{r},2)".format(g=cl(O_GROSS), d=cl(O_DISC), r=r),
          fmt=MONEY)
        s(O_SHIP, o["shipping_charged"], fmt=MONEY)
        s(O_TOTREV, "=${n}{r}+${s}{r}".format(n=cl(O_NET), s=cl(O_SHIP), r=r),
          fmt=MONEY, font=F_BOLD)
        s(O_TAX, o["sales_tax_collected"], fmt=MONEY,
          font=Font(name="Calibri", size=10, italic=True, color="5A6472"))
        s(O_REF, o["refunded"], fmt=MONEY)

        # COGS rolls up the line items and refuses to total while any line is TBD
        s(O_COGS,
          '=IF(COUNTIFS({li}$A$2:$A$89,$A{r},{li}$O$2:$O$89,"{t}")>0,"{t}",'
          'SUMIF({li}$A$2:$A$89,$A{r},{li}$O$2:$O$89))'.format(li=Q_LI, r=r, t=TBD),
          fmt=MONEY)
        # REPAIR D9: one scalar was applied identically to a 1-unit and a 5-unit
        # order while config/cogs.json invited a "per-order OR per-unit" figure.
        # The basis is now an explicit input and the formula honours it.
        s(O_OUT,
          '=IF(NOT(ISNUMBER({sc})),"{t}",'
          'IF({bc}="per_physical_unit",{sc}*${pu}{r},{sc}))'.format(
              sc=SHIP_CELL, bc=BASIS_CELL, pu=cl(O_PHYS), r=r, t=TBD),
          fmt=MONEY)
        # FEE PASS: the fee is a SUMIF over the Transactions FEE USED column, so it
        # is never TBD - every captured leg is priced (actual) or modeled (F-01), and
        # a zero-value seeding order has no legs, so the SUMIF returns a genuine $0.
        s(O_FEE,
          "=ROUND(SUMIF({tx},$A{r},{used}),2)".format(
              tx=tx_rng(X_ORDER), used=tx_rng(X_USED), r=r), fmt=MONEY)
        s(O_MKT,
          '=IF(OR($F{r}="Seeding/Gifted",$F{r}="Organic"),0,'
          'IF($I{r}="","{t}",IFERROR(INDEX({cp}$H$2:$H$4,'
          'MATCH($I{r},{cp}$C$2:$C$4,0)),"{t}")))'.format(r=r, t=TBD, cp=Q_CAMP),
          fmt=MONEY)

        s(O_CONTRIB,
          '=IF(OR(NOT(ISNUMBER(${c}{r})),NOT(ISNUMBER(${o}{r})),NOT(ISNUMBER(${f}{r}))),'
          '"{t}",${tr}{r}-${c}{r}-${o}{r}-${f}{r})'.format(
              c=cl(O_COGS), o=cl(O_OUT), f=cl(O_FEE), tr=cl(O_TOTREV), r=r, t=TBD),
          fmt=MONEY)
        s(O_NP,
          '=IF(OR(NOT(ISNUMBER(${k}{r})),NOT(ISNUMBER(${m}{r}))),"{t}",'
          '${k}{r}-${m}{r})'.format(k=cl(O_CONTRIB), m=cl(O_MKT), r=r, t=TBD),
          fmt=MONEY, font=F_BOLD)
        s(O_MARGIN,
          '=IF(OR(NOT(ISNUMBER(${p}{r})),${tr}{r}=0),"{t}",${p}{r}/${tr}{r})'.format(
              p=cl(O_NP), tr=cl(O_TOTREV), r=r, t=TBD), fmt=PCT)
        # REPAIR (math verifier defect 3): this divided by net PRODUCT revenue while
        # the Summary headline divided by product + shipping. One denominator now.
        s(O_MKTPCT,
          '=IF(OR(NOT(ISNUMBER(${m}{r})),${tr}{r}=0),"{t}",${m}{r}/${tr}{r})'.format(
              m=cl(O_MKT), tr=cl(O_TOTREV), r=r, t=TBD), fmt=PCT)
        # FORMULA SWEEP: total charged = total net revenue + pass-through tax (the
        # per-order identity the engine asserts; refunds are $0 across the window).
        s(O_CHARGED, "=ROUND(${s}{r}+${t}{r},2)".format(
            s=cl(O_TOTREV), t=cl(O_TAX), r=r), fmt=MONEY)

        # SPEC 5: an order whose verdict could flip on a TBD never renders green.
        s(O_VERDICT,
          '=IF(ISNUMBER(${mg}{r}),'
          'IF(${mg}{r}>0.25,"Profitable",IF(${mg}{r}>=0.05,"Thin","Unprofitable")),'
          'IF(AND(ISNUMBER(${np}{r}),${tr}{r}=0),"n/a - zero-revenue gift",'
          '"Pending inputs"))'.format(mg=cl(O_MARGIN), np=cl(O_NP), tr=cl(O_TOTREV), r=r),
          align="center")

        # FEE PASS: the processing fee is no longer a possible blocker - every
        # captured leg is priced or modeled (F-01). Blockers reduce to COGS /
        # marketing / outbound shipping.
        parts = [
            ('NOT(ISNUMBER(${c}{r}))'.format(c=cl(O_COGS), r=r), "COGS"),
            ('NOT(ISNUMBER(${m}{r}))'.format(m=cl(O_MKT), r=r), "marketing cost"),
            ('NOT(ISNUMBER(${o}{r}))'.format(o=cl(O_OUT), r=r), "outbound shipping"),
        ]
        cat = "&".join('IF(%s,"; %s","")' % (cond, label) for cond, label in parts)
        s(O_BLOCK, '=IF(LEN({c})=0,"none",MID({c},3,255))'.format(c=cat))

        note = " ".join(x for x in [o.get("processing_fee_note"), o.get("marketing_note")]
                        if x)
        s(O_NOTES, note or None, font=F_NOTE)
        s(O_SHIPDISC, o.get("shipping_discount", 0.0), fmt=MONEY)
        phys_terms = "".join(
            "-SUMPRODUCT(({li}$A$2:$A$89=$A{r})*({li}$F$2:$F$89={ti}$A${row})"
            "*{li}$G$2:$G$89)".format(li=Q_LI, r=r, ti=Q_TIER, row=nl_row[t])
            for t in non_phys)
        s(O_PHYS, "=$%s%d%s" % (cl(O_UNITS), r, phys_terms), fmt=NUM, align="center")
        # ACTUAL portion: SUMIF over the Transactions actual-fee column (text on
        # record-less legs is skipped, so this is the measured floor per order).
        s(O_FEEKNOWN,
          "=ROUND(SUMIF({tx},$A{r},{af}),2)".format(
              tx=tx_rng(X_ORDER), af=tx_rng(X_AFEE), r=r), fmt=MONEY)
        s(O_MKTBASIS, o.get("marketing_cost_basis") or TBD, align="center")
        s(O_FEEBASIS,
          '=IF(COUNTIF({tx},$A{r})=0,"none - no captured payment",'
          'IF(COUNTIFS({tx},$A{r},{bs},"MODELED*")=0,"actual",'
          'IF(COUNTIFS({tx},$A{r},{bs},"actual")=0,"MODELED (ESTIMATE)",'
          '"MIXED (incl. ESTIMATE)")))'.format(
              tx=tx_rng(X_ORDER), bs=tx_rng(X_BASIS), r=r), align="center")

    rng = lambda c: "{0}{1}:{0}{2}".format(cl(c), first, last)
    for c in (O_COGS, O_OUT, O_FEE, O_MKT, O_CONTRIB, O_NP, O_MARGIN, O_MKTPCT):
        tbd_cf(ws, rng(c))
    profit_cf(ws, rng(O_NP), "$%s%d" % (cl(O_NP), first))
    ws.conditional_formatting.add(
        rng(O_VERDICT),
        CellIsRule(operator="equal", formula=['"Pending inputs"'], fill=FILL_TBD,
                   font=FONT_TBD))
    ws.conditional_formatting.add(
        rng(O_VERDICT),
        CellIsRule(operator="equal", formula=['"Unprofitable"'], fill=FILL_BAD,
                   font=FONT_BAD))
    ws.conditional_formatting.add(
        rng(O_VERDICT),
        CellIsRule(operator="equal", formula=['"Profitable"'], fill=FILL_GOOD,
                   font=FONT_GOOD))
    # pass-through tax column is greyed so it can never read as revenue
    ws.conditional_formatting.add(
        rng(O_TAX), FormulaRule(formula=["TRUE"], fill=FILL_PASS, stopIfTrue=False))
    # modeled / mixed fee rows are flagged ESTIMATE (amber) on the fee columns
    for c in (O_FEE, O_FEEBASIS):
        ws.conditional_formatting.add(
            rng(c), FormulaRule(
                formula=['OR(LEFT(${b}{r},7)="MODELED",LEFT(${b}{r},5)="MIXED")'.format(
                    b=cl(O_FEEBASIS), r=first)],
                fill=FILL_TBD, font=FONT_TBD, stopIfTrue=False))

    ws.auto_filter.ref = "A1:%s%d" % (cl(O_FEEBASIS), last)
    ws.freeze_panes = "C2"
    return ws


# ==============================================================================
#  SHEET 3 - Line Item Detail
# ==============================================================================
def build_lines(wb, pnl, camp_key):
    ws = wb.create_sheet(SH_LI)
    lines = pnl["line_items"]
    first, last = 2, 1 + len(lines)

    headers = [None] * L_FIRST
    headers[L_ORDER - 1] = "Order"
    headers[L_DATE - 1] = "Date"
    headers[L_TITLE - 1] = "Product title"
    headers[L_SKU - 1] = "SKU (Shopify)"
    headers[L_VAR - 1] = "Variant"
    headers[L_TYPE - 1] = "Product type"
    headers[L_QTY - 1] = "Qty"
    headers[L_UPRICE - 1] = "Unit price"
    headers[L_GROSS - 1] = "Gross revenue"
    headers[L_LDISC - 1] = "- Line discount"
    headers[L_ODISC - 1] = "- Order discount allocated"
    headers[L_NET - 1] = "= Net product revenue"
    headers[L_TIER - 1] = "COGS tier (legging units in order)"
    headers[L_LANDED - 1] = "Landed cost / unit"
    headers[L_COGS - 1] = "COGS total"
    headers[L_ATTR - 1] = "Attribution"
    headers[L_CID - 1] = "Campaign ID"
    headers[L_BLOCK - 1] = "Blockers"
    headers[L_FIRST - 1] = "First line of this product in its order (1 = yes)"
    widths = [10, 11, 62, 16, 22, 24, 6, 11, 13, 13, 17, 15, 15, 14, 12, 15, 20, 12, 12]
    header_row(ws, headers, row=1, widths=widths)

    for i, l in enumerate(lines):
        r = first + i
        band = FILL_BAND if i % 2 else None

        def s(col, v, fmt=None, font=None, align=None):
            return put(ws, r, col, v, fmt=fmt, font=font or F_LABEL, fill=band,
                       border=B_ALL, align=align)

        s(L_ORDER, l["order"], font=F_BOLD)
        s(L_DATE, l["date"], align="center")
        s(L_TITLE, l["title"])
        s(L_SKU, l.get("sku") or "(none set in Shopify)", fmt=TEXTFMT)
        s(L_VAR, l.get("variant"))
        s(L_TYPE, l["product_type"])
        s(L_QTY, l["qty"], fmt=NUM, align="center")
        s(L_UPRICE, l["unit_price"], fmt=MONEY)
        s(L_GROSS, "=ROUND(${q}{r}*${u}{r},2)".format(q=cl(L_QTY), u=cl(L_UPRICE), r=r),
          fmt=MONEY)
        s(L_LDISC, l["line_discount"], fmt=MONEY)
        s(L_ODISC, l["order_discount_allocated"], fmt=MONEY)
        s(L_NET, "=ROUND(${g}{r}-${a}{r}-${b}{r},2)".format(
            g=cl(L_GROSS), a=cl(L_LDISC), b=cl(L_ODISC), r=r), fmt=MONEY)

        # tier = the number of legging units on the parent order (SPEC 4.1)
        s(L_TIER,
          '=IF(ISNUMBER(MATCH($F{r},{nlt},0)),"n/a (non-legging)",'
          'IFERROR(INDEX({od}$N$2:$N$46,MATCH($A{r},{od}$A$2:$A$46,0)),"?"))'.format(
              r=r, nlt=NL_TYPE_RNG, od=Q_ORD), align="center")
        # landed cost: non-legging table, else the legging ladder
        s(L_LANDED,
          '=IF(ISNUMBER(MATCH($F{r},{nlt},0)),'
          'INDEX({nll},MATCH($F{r},{nlt},0)),'
          'IFERROR(INDEX({tl},MATCH($M{r},{tu},0)),"{t}"))'.format(
              r=r, nlt=NL_TYPE_RNG, nll=NL_LANDED_RNG, tl=TIER_LANDED_RNG,
              tu=TIER_UNITS_RNG, t=TBD), fmt=MONEY)
        # deliberately NOT rounded per line: the engine sums unrounded line costs and
        # rounds once at order level, and the workbook must agree with it to the cent.
        s(L_COGS, '=IF(ISNUMBER($N{r}),$G{r}*$N{r},"{t}")'.format(r=r, t=TBD),
          fmt=MONEY, font=F_BOLD)
        s(L_ATTR, l["attribution"])
        s(L_CID, l.get("campaign_id"), fmt=TEXTFMT)
        s(L_BLOCK, '=IF(ISNUMBER($O{r}),"none","COGS")'.format(r=r), align="center")
        # running-range COUNTIFS: 1 only on the first line of this (order, title)
        # pair, so COUNTIFS over this column counts DISTINCT orders per title.
        s(L_FIRST,
          '=IF(COUNTIFS($A$2:$A{r},$A{r},$C$2:$C{r},$C{r})=1,1,0)'.format(r=r),
          fmt=NUM, align="center")

    rng = lambda c: "{0}{1}:{0}{2}".format(cl(c), first, last)
    for c in (L_LANDED, L_COGS):
        tbd_cf(ws, rng(c))
    ws.conditional_formatting.add(
        rng(L_BLOCK),
        CellIsRule(operator="equal", formula=['"COGS"'], fill=FILL_TBD, font=FONT_TBD))
    ws.auto_filter.ref = "A1:%s%d" % (cl(L_FIRST), last)
    ws.freeze_panes = "C2"
    return ws


# ==============================================================================
#  SHEET 4 - SKU Summary
# ==============================================================================
def build_skus(wb, pnl, sku_codes):
    ws = wb.create_sheet(SH_SKU)
    skus = pnl["skus"]
    first, last = 2, 1 + len(skus)

    headers = [None] * S_STATUS
    headers[S_TITLE - 1] = "Product title (SKU-level reporting keys on TITLE - see note)"
    headers[S_TYPE - 1] = "Product type"
    headers[S_SKU - 1] = "Shopify SKU"
    headers[S_ORDERS - 1] = "Orders"
    headers[S_UNITS - 1] = "Units"
    headers[S_GROSS - 1] = "Gross revenue"
    headers[S_NET - 1] = "Net product revenue"
    headers[S_COGS - 1] = "COGS"
    headers[S_SHARE - 1] = "Share of net revenue"
    headers[S_MKT - 1] = "Marketing (allocated pro-rata - see Assumptions A-08)"
    headers[S_NP - 1] = "Net profit (net rev - COGS - allocated mktg)"
    headers[S_MARGIN - 1] = "Net margin %"
    headers[S_STATUS - 1] = "Status"
    widths = [64, 24, 26, 9, 9, 14, 16, 13, 14, 18, 20, 12, 18]
    header_row(ws, headers, row=1, widths=widths)

    net_rng = "$%s$%d:$%s$%d" % (cl(S_NET), first, cl(S_NET), last)
    for i, s0 in enumerate(skus):
        r = first + i
        band = FILL_BAND if i % 2 else None

        def s(col, v, fmt=None, font=None, align=None):
            return put(ws, r, col, v, fmt=fmt, font=font or F_LABEL, fill=band,
                       border=B_ALL, align=align)

        s(S_TITLE, s0["title"], font=F_BOLD)
        s(S_TYPE, s0["product_type"])
        s(S_SKU, sku_codes.get(s0["title"], "(none set in Shopify)"), fmt=TEXTFMT)
        # FORMULA SWEEP: distinct orders per title, counted off the first-line flag
        # (Line Item Detail column S) - a plain COUNTIFS, no array formula needed.
        s(S_ORDERS,
          '=COUNTIFS({li}$C$2:$C$89,$A{r},{li}$S$2:$S$89,1)'.format(li=Q_LI, r=r),
          fmt=NUM, align="center")
        s(S_UNITS, "=SUMIF({li}$C$2:$C$89,$A{r},{li}$G$2:$G$89)".format(li=Q_LI, r=r),
          fmt=NUM, align="center")
        s(S_GROSS, "=SUMIF({li}$C$2:$C$89,$A{r},{li}$I$2:$I$89)".format(li=Q_LI, r=r),
          fmt=MONEY)
        s(S_NET, "=SUMIF({li}$C$2:$C$89,$A{r},{li}$L$2:$L$89)".format(li=Q_LI, r=r),
          fmt=MONEY, font=F_BOLD)
        s(S_COGS,
          '=IF(COUNTIFS({li}$C$2:$C$89,$A{r},{li}$O$2:$O$89,"{t}")>0,"{t}",'
          'SUMIF({li}$C$2:$C$89,$A{r},{li}$O$2:$O$89))'.format(li=Q_LI, r=r, t=TBD),
          fmt=MONEY)
        s(S_SHARE, '=IF(SUM({n})=0,"{t}",$G{r}/SUM({n}))'.format(n=net_rng, r=r, t=TBD),
          fmt=PCT)
        s(S_MKT,
          '=IF(NOT(ISNUMBER($I{r})),"{t}",ROUND($I{r}*SUM({od}$Y$2:$Y$46),2))'.format(
              r=r, t=TBD, od=Q_ORD), fmt=MONEY)
        s(S_NP,
          '=IF(OR(NOT(ISNUMBER($H{r})),NOT(ISNUMBER($J{r}))),"{t}",'
          '$G{r}-$H{r}-$J{r})'.format(r=r, t=TBD), fmt=MONEY, font=F_BOLD)
        s(S_MARGIN,
          '=IF(OR(NOT(ISNUMBER($K{r})),$G{r}=0),"{t}",$K{r}/$G{r})'.format(r=r, t=TBD),
          fmt=PCT)
        s(S_STATUS, '=IF(ISNUMBER($K{r}),"complete","COGS pending")'.format(r=r),
          align="center")

    tot = last + 2
    put(ws, tot, S_TITLE, "TOTAL", font=F_BOLD)
    for col, fmt in ((S_UNITS, NUM), (S_GROSS, MONEY), (S_NET, MONEY)):
        put(ws, tot, col, "=SUM({0}{1}:{0}{2})".format(cl(col), first, last), fmt=fmt,
            font=F_BOLD, border=B_ALL)
    for col in (S_COGS, S_MKT, S_NP):
        put(ws, tot, col,
            '=IF(COUNTIF({0}{1}:{0}{2},"{t}")>0,"{t}",SUM({0}{1}:{0}{2}))'.format(
                cl(col), first, last, t=TBD), fmt=MONEY, font=F_BOLD, border=B_ALL)
    put(ws, tot + 2, S_TITLE,
        "The main legging carries sku=null in Shopify (SPEC 4.2 data-quality flag), so "
        "SKU-level reporting keys on product title. Marketing here is an ALLOCATION of "
        "the $ attributed at order level, pro-rata by net-revenue share - it is not a "
        "measured per-SKU cost. Outbound shipping and processing fees are per-order and "
        "are deliberately NOT pushed down to SKU; see Order Detail for the full waterfall.",
        font=F_NOTE, wrap=True)
    ws.merge_cells(start_row=tot + 2, start_column=1, end_row=tot + 3, end_column=13)

    rng = lambda c: "{0}{1}:{0}{2}".format(cl(c), first, last)
    for c in (S_COGS, S_SHARE, S_MKT, S_NP, S_MARGIN):
        tbd_cf(ws, rng(c))
    profit_cf(ws, rng(S_NP), "$%s%d" % (cl(S_NP), first))
    ws.auto_filter.ref = "A1:%s%d" % (cl(S_STATUS), last)
    ws.freeze_panes = "B2"
    return ws


# ==============================================================================
#  SHEET 5 - Campaign Summary
# ==============================================================================
def build_campaigns(wb, pnl, camp_key, cogs):
    ws = wb.create_sheet(SH_CAMP)
    camps = pnl["campaigns"]
    first, last = 2, 1 + len(camps)
    st = cogs_state(pnl, cogs)
    # Repair R-11 fixed the engine so it no longer emits the pre-ladder note
    # "Blocked on COGS ladder." This substitution is kept as a BACKSTOP: if the
    # workbook is ever built against an older pnl.json, the stale sentence is
    # replaced by one derived from the measured state rather than rendered as-is.
    NP_NOTE_WAS = "Blocked on COGS ladder."
    NP_NOTE_NOW = (
        "The supplier ladder is RESOLVED, so this is no longer blocked on COGS alone. It "
        "is blocked on outbound shipping paid (unknown on all %d orders) and, where a "
        "matched order contains one, on the %d unsourced non-legging unit(s)."
        % (st["orders_total"], st["nonleg_units_tbd"])
        if st["ladder_resolved"] else NP_NOTE_WAS)

    headers = [None] * K_NOTE
    headers[K_NAME - 1] = "Campaign (Meta name)"
    headers[K_ID - 1] = "Campaign ID"
    headers[K_KEY - 1] = "Campaign key"
    headers[K_SPEND - 1] = "Spend"
    headers[K_IMPR - 1] = "Impressions"
    headers[K_CLICKS - 1] = "Clicks"
    headers[K_RESULTS - 1] = "Results (Meta purchases)"
    headers[K_CPR - 1] = "Cost per result"
    headers[K_ORDERS - 1] = "Shopify matched orders"
    headers[K_REV - 1] = "Shopify attributed revenue"
    headers[K_MVAL - 1] = "Meta-reported purchase value"
    headers[K_ROAS_S - 1] = "ROAS (Shopify-attributed)"
    headers[K_ROAS_M - 1] = "ROAS (Meta-reported)"
    headers[K_COGS - 1] = "COGS of matched orders"
    headers[K_FEE - 1] = "Processing fees (matched)"
    headers[K_OUT - 1] = "Outbound shipping (matched)"
    headers[K_NP - 1] = "Net profit after COGS & full spend"
    headers[K_NOTE - 1] = "Note"
    widths = [44, 20, 12, 12, 12, 9, 13, 13, 13, 15, 15, 13, 13, 14, 14, 14, 16, 58]
    header_row(ws, headers, row=1, widths=widths)

    for i, c0 in enumerate(camps):
        r = first + i
        band = FILL_BAND if i % 2 else None
        key = camp_key[c0["campaign_id"]]

        def s(col, v, fmt=None, font=None, align=None):
            return put(ws, r, col, v, fmt=fmt, font=font or F_LABEL, fill=band,
                       border=B_ALL, align=align, wrap=(col == K_NOTE))

        s(K_NAME, c0["name"], font=F_BOLD)
        s(K_ID, c0["campaign_id"], fmt=TEXTFMT)
        s(K_KEY, key, fmt=TEXTFMT, align="center")
        s(K_SPEND, c0["spend"], fmt=MONEY, font=F_BOLD)
        s(K_IMPR, c0["impressions"], fmt=NUM, align="center")
        s(K_CLICKS, c0["clicks"], fmt=NUM, align="center")
        s(K_RESULTS, c0["meta_purchases"], fmt=NUM, align="center")
        # rounded to the cent to match the canonical engine / SPEC 2.2 ($55.52, $27.04),
        # so the attributed total lands on $606.40 and the unallocated on $94.76
        # (post-R-03: #1040 moved Organic -> Paid, so the old 550.88 / 150.28 is stale).
        s(K_CPR,
          '=IF($G{r}=0,"TBD - undefined (no results)",ROUND($D{r}/$G{r},2))'.format(r=r),
          fmt=MONEY)
        s(K_ORDERS, "=COUNTIF({od}$I$2:$I$46,$C{r})".format(od=Q_ORD, r=r), fmt=NUM,
          align="center")
        s(K_REV, "=SUMIF({od}$I$2:$I$46,$C{r},{od}$S$2:$S$46)".format(od=Q_ORD, r=r),
          fmt=MONEY)
        s(K_MVAL, c0["meta_purchase_value"], fmt=MONEY)
        s(K_ROAS_S, '=IF($D{r}=0,"{t}",ROUND($J{r}/$D{r},2))'.format(r=r, t=TBD),
          fmt='0.00"x"')
        s(K_ROAS_M, '=IF($D{r}=0,"{t}",ROUND($K{r}/$D{r},2))'.format(r=r, t=TBD),
          fmt='0.00"x"')
        s(K_COGS,
          '=IF(COUNTIFS({od}$I$2:$I$46,$C{r},{od}$V$2:$V$46,"{t}")>0,"{t}",'
          'SUMIF({od}$I$2:$I$46,$C{r},{od}$V$2:$V$46))'.format(od=Q_ORD, r=r, t=TBD),
          fmt=MONEY)
        s(K_FEE,
          '=IF(COUNTIFS({od}$I$2:$I$46,$C{r},{od}$X$2:$X$46,"{t}")>0,"{t}",'
          'SUMIF({od}$I$2:$I$46,$C{r},{od}$X$2:$X$46))'.format(od=Q_ORD, r=r, t=TBD),
          fmt=MONEY)
        # REPAIR D9: orders x flat scalar was only correct on a per-order basis.
        # Sum the per-order outbound column instead, which already honours the basis.
        s(K_OUT,
          '=IF(COUNTIFS({od}$I$2:$I$46,$C{r},{od}$W$2:$W$46,"{t}")>0,"{t}",'
          'SUMIF({od}$I$2:$I$46,$C{r},{od}$W$2:$W$46))'.format(od=Q_ORD, r=r, t=TBD),
          fmt=MONEY)
        s(K_NP,
          '=IF(OR(NOT(ISNUMBER($N{r})),NOT(ISNUMBER($O{r})),NOT(ISNUMBER($P{r}))),"{t}",'
          '$J{r}-$N{r}-$O{r}-$P{r}-$D{r})'.format(r=r, t=TBD), fmt=MONEY, font=F_BOLD)
        np_note = c0.get("net_profit_note")
        if np_note == NP_NOTE_WAS:
            np_note = NP_NOTE_NOW
        note = " ".join(x for x in [c0.get("cost_per_result_note"), np_note] if x)
        s(K_NOTE, note or None, font=F_NOTE)

    tot = last + 2
    put(ws, tot, K_NAME, "TOTAL", font=F_BOLD)
    for col in (K_SPEND, K_IMPR, K_CLICKS, K_RESULTS, K_ORDERS, K_REV, K_MVAL):
        fmt = MONEY if col in (K_SPEND, K_REV, K_MVAL) else NUM
        put(ws, tot, col, "=SUM({0}{1}:{0}{2})".format(cl(col), first, last), fmt=fmt,
            font=F_BOLD, border=B_ALL)
    for col in (K_COGS, K_FEE, K_OUT, K_NP):
        put(ws, tot, col,
            '=IF(COUNTIF({0}{1}:{0}{2},"{t}")>0,"{t}",SUM({0}{1}:{0}{2}))'.format(
                cl(col), first, last, t=TBD), fmt=MONEY, font=F_BOLD, border=B_ALL)

    r = tot + 2
    put(ws, r, K_NAME, "Marketing cost attributed to orders (sum of cost per result)",
        font=F_BOLD)
    put(ws, r, K_SPEND, "=SUM({od}$Y$2:$Y$46)".format(od=Q_ORD), fmt=MONEY, font=F_BOLD)
    put(ws, r + 1, K_NAME, "Unallocated Meta spend (deliberately NOT spread - SPEC 2.3)",
        font=F_BOLD)
    put(ws, r + 1, K_SPEND, "=${s}{t}-${s}{r}".format(s=cl(K_SPEND), t=tot, r=r),
        fmt=MONEY, font=Font(name="Calibri", size=10, bold=True, color=C_WARN))
    put(ws, r + 3, K_NAME,
        "Net profit here charges each campaign its FULL spend, not the per-result "
        "attributed slice, so these figures will NOT sum to the order-level net profit "
        "total (Assumption A-09). The 0-result campaign spent real money and produced no "
        "attributable order - that spend lands in Unallocated, not on any order.",
        font=F_NOTE, wrap=True)
    ws.merge_cells(start_row=r + 3, start_column=1, end_row=r + 4, end_column=18)

    rng = lambda c: "{0}{1}:{0}{2}".format(cl(c), first, last)
    for c in (K_CPR, K_ROAS_S, K_ROAS_M, K_COGS, K_FEE, K_OUT, K_NP):
        tbd_cf(ws, rng(c))
    profit_cf(ws, rng(K_NP), "$%s%d" % (cl(K_NP), first))
    ws.auto_filter.ref = "A1:%s%d" % (cl(K_NOTE), last)
    ws.freeze_panes = "B2"
    return ws


# ==============================================================================
#  SHEET 1 - Summary
# ==============================================================================
def build_summary(wb, pnl, cogs):
    ws = wb[SH_SUM]
    for i, w in enumerate([54, 20, 96], start=1):
        ws.column_dimensions[cl(i)].width = w
    ws.sheet_view.showGridLines = False

    sm = pnl["summary"]
    w = sm["window"]
    OD = Q_ORD

    put(ws, 1, 1, "Celeste L'Amour - Weekly P&L", font=F_TITLE)
    put(ws, 2, 1, "%s -> %s   |   %s   |   USD   |   store: celestelamour.com"
        % (w["start"], w["end"], w["timezone"]), font=F_SUB)
    put(ws, 3, 1, "Dataset generated %s by build/pnl_engine.py. Every derived cell in this "
                  "workbook is a live Excel formula." % pnl.get("generated", "-"),
        font=F_SUB)

    # Three states, not two. "The ladder resolved" is NOT "net profit is live": the
    # supplier quote covers leggings only, and outbound shipping is still unknown.
    st = cogs_state(pnl, cogs)
    if not st["ladder_resolved"]:
        banner = ("COGS LADDER NOT RESOLVED - Alibaba page is CAPTCHA-blocked. Every "
                  "net-profit cell reads TBD until the yellow inputs on 'Supplier Cost "
                  "Tiers' are filled. TBD is never a zero.")
        bcol, bfill = C_BAD, FILL_BAD
    elif st["orders_np_tbd"]:
        banner = (
            "COGS LADDER RESOLVED - the supplier ladder is live from the operator's "
            "Alibaba checkout screenshots (1 / 2 / 5 units) and %d of %d line items are "
            "costed, %s of legging COGS across %d units. NET PROFIT IS STILL TBD ON ALL "
            "%d ORDERS: outbound shipping paid is not exposed by Shopify (blocks all "
            "%d), and %d non-legging units across %d orders are not covered by the "
            "Alibaba quote. TBD is never a zero."
            % (st["lines_costed"], st["lines_total"],
               "$%.2f" % st["legging_cogs"], st["legging_units"],
               st["orders_total"], st["orders_total"], st["nonleg_units_tbd"],
               st["orders_cogs_tbd"]))
        bcol, bfill = C_WARN, FILL_TBD
    else:
        banner = "COGS RESOLVED end to end - net profit is live on all 45 orders."
        bcol, bfill = C_ACCENT, FILL_GOOD
    put(ws, 4, 1, banner,
        font=Font(name="Calibri", size=10, bold=True, color=bcol),
        fill=bfill, wrap=True)
    ws.merge_cells(start_row=4, start_column=1, end_row=5, end_column=3)
    ws.row_dimensions[4].height = 22
    ws.row_dimensions[5].height = 22

    r = [7]
    marks = {}

    def sect(title):
        put(ws, r[0], 1, title, font=F_SECT, fill=FILL_SECT)
        put(ws, r[0], 2, None, fill=FILL_SECT)
        put(ws, r[0], 3, None, fill=FILL_SECT)
        r[0] += 1

    def line(label, formula, fmt=MONEY, note=None, key=None, bold=False, font=None,
             fill=None):
        put(ws, r[0], 1, label, font=F_BOLD if bold else (font or F_LABEL), fill=fill)
        put(ws, r[0], 2, formula, fmt=fmt, font=F_BIG if bold else (font or F_LABEL),
            fill=fill, align="right")
        if note:
            put(ws, r[0], 3, note, font=F_NOTE, wrap=True)
        if key:
            marks[key] = r[0]
        r[0] += 1

    def gap():
        r[0] += 1

    # ---------------- revenue
    sect("REVENUE  (SPEC 3 waterfall)")
    line("Gross product revenue", "=SUM({0}$O$2:$O$46)".format(OD), key="gross")
    line("- Product discounts (shipping discounts excluded)",
         "=SUM({0}$P$2:$P$46)".format(OD),
         note="REPAIR: totalDiscountsSet also carries SHIPPING_LINE discount "
              "applications. Two orders (#1052, #1055) carry a 100%-off shipping "
              "discount; booking it here would have moved $9.80 out of product revenue "
              "and left $9.80 of shipping revenue the customer never paid.")
    line("= Net product revenue", "=SUM({0}$Q$2:$Q$46)".format(OD), bold=True, key="net")
    line("+ Shipping charged to customer (actually PAID, post-discount)",
         "=SUM({0}$R$2:$R$46)".format(OD),
         note="Read from shippingLine.discountedPriceSet, not totalShippingPriceSet. "
              "The pre-discount figure is $191.39; $9.80 of it was discounted away.")
    line("   memo: shipping discounts given", "=SUM({0}$AH$2:$AH$46)".format(OD),
         font=Font(name="Calibri", size=10, italic=True, color="5A6472"),
         note="Shown as a memo. It is a shipping-side discount, never a product "
              "discount, and never allocated across product lines.")
    line("= TOTAL NET REVENUE", "=SUM({0}$S$2:$S$46)".format(OD), bold=True, key="totrev")
    line("Refunds", "=SUM({0}$U$2:$U$46)".format(OD),
         note="All $0.00 this window. A non-zero refund would need to be netted off "
              "revenue before margin - see Assumptions A-14.")
    gap()

    # ---------------- pass-through
    sect("PASS-THROUGH LIABILITY  -  NOT REVENUE, NOT IN NET PROFIT")
    line("Sales tax collected (pass-through)", "=SUM({0}$T$2:$T$46)".format(OD),
         key="tax", fill=FILL_PASS,
         font=Font(name="Calibri", size=10, italic=True, color="5A6472"),
         note="SPEC 3.2. Money held on behalf of the tax authority. It is excluded from "
              "every revenue, profit and margin figure on this sheet by construction - "
              "no formula above or below references this cell.")
    gap()

    # ---------------- costs
    sect("COSTS")
    line("- COGS (landed, from the tier ladder)",
         '=IF(COUNTIF({0}$V$2:$V$46,"{t}")>0,"{t}",SUM({0}$V$2:$V$46))'.format(OD, t=TBD),
         key="cogs",
         note="Formula over Order Detail, which rolls up Line Item Detail, which looks up "
              "'Supplier Cost Tiers'. The legging ladder IS resolved - %s of landed cost "
              "across %d legging units, priced per order at the 1 / 2 / 5-unit tier. This "
              "cell still reads TBD because %d order(s) contain %d unit(s) of "
              "non-legging stock (%s) that the Alibaba quote does not cover; SUMIF must "
              "not total a partial cost."
              % ("$%.2f" % st["legging_cogs"], st["legging_units"],
                 st["orders_cogs_tbd"], st["nonleg_units_tbd"],
                 ", ".join(st["nonleg_types_tbd"]) or "-"))
    line("- Outbound shipping actually paid",
         '=IF(COUNTIF({0}$W$2:$W$46,"{t}")>0,"{t}",SUM({0}$W$2:$W$46))'.format(OD, t=TBD),
         key="outbound",
         note="Not exposed in the Shopify Admin order payload. Input cell: "
              "'Supplier Cost Tiers'!B%d." % T_SHIP_ROW)
    line("- Processing fees USED (actual + MODELED estimate)",
         "=SUM({0}$X$2:$X$46)".format(OD),
         key="fees",
         note="FEE PASS 2026-08-30 (Assumptions F-01, operator-authorized). Every "
              "captured tender leg is now priced: an actual Shopify fee record where "
              "one exists (the model NEVER overrides a measurement), a MODELED "
              "estimate off the observed era rates on 'Payment Rates' where none does. "
              "This cell sums Order Detail column X, which SUMIFs the Transactions "
              "sheet's FEE USED column - fully back-traceable.")
    line("  ...of which ACTUAL (Shopify fee records)",
         "=SUM({0}$AJ$2:$AJ$46)".format(OD), key="fees_actual",
         font=Font(name="Calibri", size=10, italic=True, color="5A6472"),
         note="$42.98 fully-settled + $8.27 on the settled legs of the 5 split-tender / "
              "unsettled orders = $51.25, the old known floor (R-10). Measured only.")
    line("  ...of which MODELED (ESTIMATE off the rate card)",
         "=$B${f}-$B${fa}".format(f=marks["fees"], fa=marks["fees_actual"]),
         key="fees_modeled",
         font=Font(name="Calibri", size=10, italic=True, color="8A6100"),
         note="5 captured legs with no fee record: #1054 and #1079's card legs and the "
              "shop_cash legs of #1062 / #1070 / #1072, each at the standard-family era "
              "rate. Flagged ESTIMATE on Transactions, Order Detail and here. A PayPal / "
              "Amex / premium card on #1054 / #1079 would run higher (F-03).")
    line("  ...orders whose fee contains a modeled leg",
         '=COUNTIF({0}$AL$2:$AL$46,"MODELED*")+COUNTIF({0}$AL$2:$AL$46,"MIXED*")'
         .format(OD), fmt=NUM,
         note="Fee basis per order is Order Detail column AL: actual / MODELED "
              "(ESTIMATE) / MIXED. The fee blocker is gone; blockers reduce to COGS, "
              "marketing and outbound shipping.")
    line("- Marketing cost attributed to orders", "=SUM({0}$Y$2:$Y$46)".format(OD),
         key="mkt_attr",
         note="Sum of per-order cost per result. Organic and Seeding orders carry a "
              "genuine $0; 3 Unattributed orders carry TBD.")
    gap()

    # ---------------- profit
    sect("PROFIT")
    line("= NET PROFIT (week)",
         '=IF(COUNTIF({0}$AA$2:$AA$46,"{t}")>0,"{t}",SUM({0}$AA$2:$AA$46))'.format(
             OD, t=TBD), bold=True, key="np")
    line("Net margin %",
         '=IF(NOT(ISNUMBER($B${np})),"{t}",$B${np}/$B${tr})'.format(
             np=marks["np"], tr=marks["totrev"], t=TBD), fmt=PCT, bold=True, key="margin")
    line("Orders with a net profit computed",
         '=45-COUNTIF({0}$AA$2:$AA$46,"{t}")'.format(OD, t=TBD), fmt=NUM,
         note="Out of 45. The supplier ladder is no longer what holds this at 0, and "
              "neither are processing fees (now modeled where unrecorded, F-01): "
              "outbound shipping paid is unknown on all 45 orders. It reaches 45 only "
              "when outbound shipping, the %d unsourced non-legging units and the %d "
              "unattributed marketing costs all resolve."
              % (st["nonleg_units_tbd"], st["orders_mkt_tbd"]))
    line("Verdict",
         '=IF(NOT(ISNUMBER($B${m})),"Pending inputs",'
         'IF($B${m}>0.25,"Profitable",IF($B${m}>=0.05,"Thin","Unprofitable")))'.format(
             m=marks["margin"]), fmt=None, bold=True, key="verdict",
         note="SPEC 5 thresholds: >25% Profitable, 5-25% Thin, <5% Unprofitable. While "
              "any input is blocked the verdict renders 'Pending inputs' - never a green "
              "pill.")
    gap()

    # ---------------- profit ceiling
    # NET PROFIT above is genuinely TBD. But every unknown left in the week is a COST,
    # so charging the costs that ARE known gives a strict UPPER bound on the result -
    # which is enough to establish the SIGN. Kept in its own section, clearly labelled,
    # so it can never be mistaken for net profit. Mirrors summary.week_profit_ceiling
    # in data/pnl.json and the dashboard hero.
    sect("PROFIT CEILING  -  an UPPER bound on the result, NOT net profit")
    line("COGS known (line level, a FLOOR)", "=SUM({0}$O$2:$O$89)".format(Q_LI),
         key="cogs_known",
         note="Sums the Line Item Detail COGS column, which skips the TBD text, so this "
              "is every unit that HAS a price: %s of legging COGS across %d units. It is "
              "larger than the sum of Order Detail COGS, because an order mixing a priced "
              "legging with an unsourced item reads TBD wholesale. Repair C-01."
              % ("$%.2f" % st["legging_cogs"], st["legging_units"]))
    line("Processing fees CHARGED (USED: actual + modeled)",
         "=$B${f}".format(f=marks["fees"]),
         key="fees_floor",
         note="The fee-used total from the COSTS block: $51.25 of Shopify-recorded "
              "fees plus $5.83 of MODELED estimate on the 5 record-less legs (F-01). "
              "Charging less would drop money Shopify has already reported (R-10) or "
              "value an unpriced leg at $0 (D-08).")
    line("= WEEK PROFIT CEILING  (attributed marketing)",
         "=$B${tr}-$B${ff}-$B${ck}-SUM({od}$Y$2:$Y$46)".format(
             tr=marks["totrev"], ff=marks["fees_floor"], ck=marks["cogs_known"], od=OD),
         bold=True, key="ceiling",
         note="Total net revenue - fee floor - COGS known - the marketing that per-result "
              "attribution assigns.")
    line("= WEEK PROFIT CEILING  (FULL Meta spend)",
         "=$B${tr}-$B${ff}-$B${ck}-SUM({c}$D$2:$D$4)".format(
             tr=marks["totrev"], ff=marks["fees_floor"], ck=marks["cogs_known"],
             c=Q_CAMP), bold=True, key="ceiling_full",
         note="The same line charging every dollar that actually left the bank, including "
              "the spend no order can be matched to.")
    line("What the ceiling EXCLUDES (all of it cost)",
         "outbound shipping on all %d orders; %d unsourced physical unit(s); any "
         "excess of the real fee over the MODELED estimate on %d leg(s)"
         % (st["orders_total"], st["nonleg_units_tbd"], st["orders_fee_tbd"]),
         fmt=None,
         font=Font(name="Calibri", size=10, bold=True, color=C_WARN),
         note="Every excluded item is a COST held at $0, so the real week is WORSE than "
              "the ceiling, never better. That is why this is a floor on the loss and "
              "must never be quoted as the result.")
    gap()

    # ---------------- volume
    sect("VOLUME & AVERAGES")
    line("Orders", "=COUNTA({0}$A$2:$A$46)".format(OD), fmt=NUM, key="orders")
    line("Orders with revenue", '=COUNTIF({0}$S$2:$S$46,">0")'.format(OD), fmt=NUM,
         key="rev_orders",
         note="Counted on TOTAL NET REVENUE, not on the tax-inclusive charge, so the "
              "gate can never be tripped by pass-through tax alone. The other 8 are $0 "
              "seeding/gifted orders (source app 274629623809).")
    line("Line items", "=COUNTA({0}$A$2:$A$89)".format(Q_LI), fmt=NUM)
    line("Units (all line-item quantities)", "=SUM({0}$G$2:$G$89)".format(Q_LI),
         fmt=NUM,
         note="88 line items carry 91 units. SPEC 6 has been corrected to 91; 88 was the "
              "line-item count (D-03).")
    line("Units (PHYSICAL - excludes shipping protection)",
         "=SUM({0}$AI$2:$AI$46)".format(OD), fmt=NUM,
         note="24 of the 91 units are 'Shipping protection', a Kaching cart upsell that "
              "ships nothing. Any per-unit goods metric should use this figure.")
    line("AOV (revenue orders, EXCLUDING pass-through sales tax)",
         '=IF($B${ro}=0,"{t}",SUMIF({od}$S$2:$S$46,">0",{od}$S$2:$S$46)/$B${ro})'
         .format(ro=marks["rev_orders"], od=OD, t=TBD), key="aov",
         note="REPAIR: this used to average the tax-INCLUSIVE order total ($36.04). "
              "Sales tax is a pass-through liability and is never revenue (SPEC 3.2), so "
              "AOV now averages net product revenue + shipping charged ($35.85).")
    gap()

    # ---------------- marketing
    sect("MARKETING  (both CAC views, per the brief)")
    line("Total Meta spend", "=SUM({0}$D$2:$D$4)".format(Q_CAMP), key="spend",
         note="Windsor.ai facebook connector, account 1197919442286046. The Meta Ads MCP "
              "returns HTTP 402 (billing), so the same account was read through a "
              "different pipe (SPEC 1).")
    line("  attributed per result", "=SUM({0}$Y$2:$Y$46)".format(OD))
    line("  unallocated (NOT spread)",
         '=$B${s}-SUM({od}$Y$2:$Y$46)'.format(s=marks["spend"], od=OD),
         font=Font(name="Calibri", size=10, color=C_WARN),
         note="Belongs to the 0-result campaign and to the gap between Meta's 15 "
              "reported purchases and the 14 orders carrying a matching UTM. One of "
              "Meta's 15 is a CAPI duplicate of #1078. SPEC 2.3: do not spread it.")
    line("Blended CAC  -  view 1: / all orders",
         '=$B${s}/$B${o}'.format(s=marks["spend"], o=marks["orders"]), bold=True,
         note="Spend divided by all 45 orders, seeding included.")
    line("Blended CAC  -  view 2: / revenue orders",
         '=$B${s}/$B${ro}'.format(s=marks["spend"], ro=marks["rev_orders"]), bold=True,
         note="Spend divided by the 37 orders that actually produced revenue. This is the "
              "harsher and more honest acquisition read.")
    line("Marketing as % of total net revenue",
         '=$B${s}/$B${tr}'.format(s=marks["spend"], tr=marks["totrev"]), fmt=PCT,
         bold=True,
         note="The headline that lands before COGS even arrives.")
    gap()

    # ---------------- SKU extremes
    sect("BEST & WORST SKU")
    sku_rng = "{0}$A$2:$A$9".format(Q_SKU)
    net_rng = "{0}$G$2:$G$9".format(Q_SKU)
    np_rng = "{0}$K$2:$K$9".format(Q_SKU)
    line("Best SKU by net product revenue",
         '=INDEX({s},MATCH(MAX({n}),{n},0))'.format(s=sku_rng, n=net_rng), fmt=None)
    line("   its net product revenue", "=MAX({n})".format(n=net_rng))
    line("Worst SKU by net product revenue",
         '=INDEX({s},MATCH(MIN({n}),{n},0))'.format(s=sku_rng, n=net_rng), fmt=None)
    line("   its net product revenue", "=MIN({n})".format(n=net_rng))
    line("Best SKU by NET PROFIT",
         '=IF(COUNTIF({p},"{t}")>0,"{t} - COGS pending",'
         'INDEX({s},MATCH(MAX({p}),{p},0)))'.format(p=np_rng, s=sku_rng, t=TBD),
         fmt=None,
         note="Ranking by profit needs every SKU costed. The legging ladder is resolved, "
              "but %d SKU(s) of type %s are not covered by the supplier quote, so the "
              "profit ranking stays TBD and the revenue ranking above is shown instead - "
              "it is the strongest true statement available."
              % (st["lines_tbd"], ", ".join(st["nonleg_types_tbd"]) or "-"))
    line("Worst SKU by NET PROFIT",
         '=IF(COUNTIF({p},"{t}")>0,"{t} - COGS pending",'
         'INDEX({s},MATCH(MIN({p}),{p},0)))'.format(p=np_rng, s=sku_rng, t=TBD),
         fmt=None)
    gap()

    # ---------------- attribution mix
    sect("ATTRIBUTION MIX")
    for bucket, note in (
        ("Paid", "utm_campaign present and matched to a Meta campaign; carries cost per "
                 "result."),
        ("Organic", "Has a customer journey and no UTM on EITHER the first or the "
                    "last visit; $0 marketing cost. That $0 is a rule, not a "
                    "measurement - see column AK."),
        ("Seeding/Gifted", "Source app 274629623809, $0 revenue; genuine $0 cost, not a "
                           "TBD."),
        ("Unattributed", "Shop app 3890849 - Shopify records no journey data at all, "
                         "so paid vs organic cannot be determined. Marketing cost is "
                         "TBD. After a UTC-5 rebin every Meta purchase is matched to a "
                         "named order, so none of these can be an orphan Meta "
                         "conversion - but Shop-app checkout strips attribution, so a "
                         "paid origin cannot be excluded either."),
    ):
        line(bucket, '=COUNTIF({0}$F$2:$F$46,"{1}")'.format(OD, bucket), fmt=NUM,
             note=note)
    gap()

    sect("BLOCKED INPUTS  (see 'Supplier Cost Tiers' and 'Assumptions & TBD Log')")
    line("Orders with NO blockers (fully computable)",
         '=COUNTIF({0}$AF$2:$AF$46,"none")'.format(OD), fmt=NUM, key="clear",
         note="Reads the Blockers column on Order Detail, which is itself a formula over "
              "the four cost cells.")
    line("Orders carrying at least one blocker",
         '=45-$B${c}'.format(c=marks["clear"]), fmt=NUM,
         note="Goes to 0 when outbound shipping, the %d unsourced non-legging units and "
              "the %d unattributed marketing costs all resolve. The supplier ladder "
              "came off this list on 2026-08-30, and processing fees came off it the "
              "same day (modeled where unrecorded, F-01)."
              % (st["nonleg_units_tbd"], st["orders_mkt_tbd"]))
    line("Line items with COGS unresolved",
         '=COUNTIF({0}$O$2:$O$89,"{t}")'.format(Q_LI, t=TBD), fmt=NUM,
         note="%d of %d. Was 88 of 88 while the ladder was blocked; the remainder are the "
              "non-legging types (%s) that the Alibaba quote does not price. Goes to 0 "
              "when STEP 2 on 'Supplier Cost Tiers' is filled."
              % (st["lines_tbd"], st["lines_total"],
                 ", ".join(st["nonleg_types_tbd"]) or "-"))

    for key in ("cogs", "outbound", "np", "margin", "verdict"):
        cell = "B%d" % marks[key]
        tbd_cf(ws, "%s:%s" % (cell, cell))
    npc = "$B$%d" % marks["np"]
    ws.conditional_formatting.add(
        "B%d" % marks["np"],
        FormulaRule(formula=["AND(ISNUMBER(%s),%s<0)" % (npc, npc)], fill=FILL_BAD,
                    font=FONT_BAD))
    ws.conditional_formatting.add(
        "B%d" % marks["np"],
        FormulaRule(formula=["AND(ISNUMBER(%s),%s>0)" % (npc, npc)], fill=FILL_GOOD,
                    font=FONT_GOOD))
    ws.conditional_formatting.add(
        "B%d" % marks["verdict"],
        CellIsRule(operator="equal", formula=['"Pending inputs"'], fill=FILL_TBD,
                   font=FONT_TBD))

    ws.freeze_panes = "A7"
    return ws


# ==============================================================================
#  SHEET 7 - Assumptions & TBD Log
# ==============================================================================
def build_assumptions(wb, pnl, cogs):
    ws = wb.create_sheet(SH_ASM)
    st = cogs_state(pnl, cogs)
    tiers = {t["units"]: t for t in cogs.get("supplier_tiers", [])}
    rat = cogs.get("landed_cost_basis_rationale", {}) or {}
    sens = cogs.get("landed_cost_sensitivity", {}) or {}

    def _lc(u):
        t = tiers.get(u, {})
        try:
            return (t["unit_price_total"] + t["shipping_total"] + t["import_charges"]
                    + t["payment_processing_fee"]) / u
        except (KeyError, TypeError, ZeroDivisionError):
            return None

    _ladder_txt = " | ".join(
        "%d unit%s -> $%.2f/unit" % (u, "" if u == 1 else "s", _lc(u))
        for u in (1, 2, 5) if _lc(u) is not None) or "not resolved"
    _tbd_orders = ", ".join(st["orders_cogs_tbd_list"]) or "-"
    _tbd_types = ", ".join(st["nonleg_types_tbd"]) or "-"
    put(ws, 1, 1, "Assumptions & TBD Log", font=F_TITLE)
    put(ws, 2, 1, "Every judgement call, every unknown, and the exact input that closes "
                  "it. Nothing on this sheet is a guess dressed as a number.", font=F_SUB)
    header_row(ws, ["ID", "Type", "Area", "Statement", "Why it matters / impact if wrong",
                    "RESOLVED BY - the specific input", "Status", "Source"],
               row=4, widths=[8, 18, 20, 74, 62, 62, 16, 24])

    TIERCELL = "'%s'!B%d:C%d" % (SH_TIER, T_TIER_ROWS[0], T_TIER_ROWS[-1])
    NLCELL = "'%s'!B%d:B%d" % (SH_TIER, T_NL_ROWS[0], T_NL_ROWS[-1])
    SHIPCELL = "'%s'!B%d" % (SH_TIER, T_SHIP_ROW)

    rows = [
        # ---- TBDs
        ("T-01", "TBD - NOW RESOLVED", "COGS",
         "The supplier landed-cost ladder for 1, 2 and 5 legging units was the single "
         "blocking input. IT IS NOW RESOLVED: %s. Every row's six components reconcile "
         "to the operator's actual checkout total to the cent (17.48 / 31.94 / 73.59), "
         "and the workbook asserts that reconciliation live in 'Supplier Cost "
         "Tiers'!A%d." % (_ladder_txt, T_VALID),
         "It is the largest single cost line: %s of landed cost across %d legging units, "
         "%d of 45 orders now carry a resolved COGS figure, and %d of %d line items are "
         "costed. Net profit is still null on all 45 - see T-03 (outbound shipping) and "
         "T-02 (the unsourced non-legging units) - so the ladder alone did not unblock "
         "the week."
         % ("$%.2f" % st["legging_cogs"], st["legging_units"],
            st["orders_total"] - st["orders_cogs_tbd"], st["lines_costed"],
            st["lines_total"]),
         "RESOLVED by the operator's Alibaba checkout screenshots at 3 quantities - see "
         "C-01 for provenance and C-02 for the basis decision. The values live in %s and "
         "everything downstream is a formula over them." % TIERCELL,
         "RESOLVED", "SPEC 4 / config/cogs.json"),
        ("C-01", "Provenance", "COGS",
         "HOW THE LADDER WAS OBTAINED. %s"
         % (cogs.get("fetch_method") or "-"),
         "Provenance matters more than usual here because the page could not be "
         "machine-read: the numbers are transcribed from screenshots the operator "
         "supplied, not scraped. The check that makes them trustworthy is arithmetic, not "
         "authority - each row's six components sum to that row's printed checkout total "
         "to the cent, which a mistranscription would almost certainly break.",
         "Nothing to resolve. If the supplier is re-quoted, replace the six component "
         "cells for each tier and confirm the VALIDATION column still reads OK. Supplier: "
         "%s. Variant quoted: %s. Lead time: %s."
         % (cogs.get("supplier_name") or "-", cogs.get("variant_quoted") or "-",
            cogs.get("quoted_lead_time") or "-"),
         "RESOLVED", "operator screenshots 2026-08-30"),
        ("C-02", "Decision", "COGS",
         "LANDED-COST BASIS. Landed cost per unit = (goods + shipping + import charges + "
         "payment processing fee) / units. Sales tax and the -$2.00 promotional credit "
         "are BOTH EXCLUDED. SALES TAX: %s CREDIT: %s"
         % (rat.get("sales_tax", "-"), rat.get("credit", "-")),
         "The basis moves the number materially, so it is a decision that must be visible "
         "rather than buried in a formula. At 1 unit: goods+shipping alone is $%.2f, the "
         "DEFAULT basis is $%.2f, and including sales tax would be $%.2f. Import charges "
         "plus the payment fee are $4.00 of the $18.36 one-unit landed cost (~22%%) - the "
         "previous two-column sheet dropped both. The promo credit is the opposite risk: "
         "including it would flatter COGS by a SHRINKING per-unit amount ($2.00/unit at 1 "
         "unit, $0.40 at 5) and make the tier curve look steeper than it is."
         % (sens.get("goods_plus_shipping_only", {}).get("1", 0),
            sens.get("DEFAULT_goods_shipping_import_payfee", {}).get("1", 0),
            sens.get("plus_sales_tax_if_exemption_not_filed", {}).get("1", 0)),
         "Every alternative basis is priced as a live formula in STEP 1b of 'Supplier "
         "Cost Tiers', including the week's total legging COGS under each and the delta "
         "against the default - so the cost of the decision is on the page. If the resale "
         "exemption is NOT filed, the sales-tax row becomes the correct basis: switch by "
         "editing the one formula in column %s of STEP 1."
         % cl(TC_LANDED),
         "STATED", "config/cogs.json landed_cost_basis"),
        ("C-03", "Finding", "COGS",
         "THERE IS NO VOLUME PRICE BREAK. %s"
         % (cogs.get("FINDING_no_volume_price_break") or "-"),
         "The brief assumed landed cost falls with units per shipment, and it does "
         "($18.36 -> $14.02, -23.6%). But the mechanism is NOT a supplier discount - the "
         "piece price is flat $6.99 at 1, 2 and 5 units. It is entirely amortised freight "
         "and duty. That changes what to negotiate: consolidating shipments is the lever, "
         "asking this supplier for a quantity discount at these volumes is not.",
         "Nothing to resolve - it is a measured property of the three quotes. Re-test at "
         "a genuinely wholesale quantity (the quoted range stops at 5); the ladder here "
         "is NOT extrapolated beyond 5 units, because quoting a 59-unit price from three "
         "small-quantity checkouts would be a fabricated number.",
         "STATED", "config/cogs.json"),
        ("C-04", "Assumption - CAVEAT", "COGS",
         "PER-ORDER TIERING MAY BE THE WRONG SHAPE ENTIRELY. %s"
         % (cogs.get("tier_assignment_caveat") or "-"),
         "This is the largest open judgement call left in the COGS number. Per-order "
         "tiering (what the brief specified and what this workbook implements) prices "
         "31 units at the 1-unit tier, 18 at the 2-unit tier and 10 at the 5-unit tier. "
         "If the operator in fact buys in bulk and picks from stock, ONE blended landed "
         "cost applies to the whole buy and every multi-unit order here is costed "
         "differently. The three quotes ship to the operator's own Chicago address with a "
         "Sep 08-17 window - i.e. AFTER the orders in this week - which is the signature "
         "of a stock purchase, not a per-customer dropship.",
         "Confirm the actual purchasing pattern with the operator's supplier records. If "
         "it is bulk, replace the per-order tier lookup on 'Line Item Detail'!N with a "
         "single blended landed cost. Both readings are quantified in BREAKEVEN.md. "
         "Separately, 6 orders carry 'AliExpress Order #' note attributes - AliExpress is "
         "a different channel from this Alibaba B2B quote, so part of the week may not be "
         "sourced at these prices at all.",
         "OPEN", "config/cogs.json tier_assignment_caveat"),
        ("T-02", "TBD", "COGS",
         "Landed cost per unit is still unknown for the non-legging product types (%s). "
         "The Alibaba quote in T-01 prices LEGGINGS ONLY - it does not cover these SKUs. "
         "'Shipping protection' is the one exception and is an EXPLICIT $0, not a "
         "default: it is a Kaching cart upsell that ships no physical good, so its landed "
         "cost genuinely is zero; its real cost is a contingent claims liability tracked "
         "at week level (realized claims this window: $0.00, measured across all 45 "
         "orders)." % _tbd_types,
         "%d line items / %d units, and it is why %d of 45 orders (%s) still carry a COGS "
         "blocker after the ladder landed. Leaving them at $0 would silently inflate "
         "profit on exactly those orders - and #1077 and #1078 contain leggings too, so "
         "their resolved legging cost is being withheld from the rollup by these units."
         % (st["lines_tbd"], st["nonleg_units_tbd"], st["orders_cogs_tbd"], _tbd_orders),
         "Type landed cost per unit into %s (enter 0 explicitly if a cost genuinely is "
         "zero - an entered 0 is a decision, a blank is an unknown)." % NLCELL,
         "OPEN", "SPEC 4.2"),
        ("C-05", "TBD", "COGS",
         "%d of 45 orders still report COGS as TBD: %s. Every one of them is blocked by "
         "T-02, not by the supplier ladder." % (st["orders_cogs_tbd"], _tbd_orders),
         "#1062, #1070 and #1072 contain ZERO legging units, so the ladder could never "
         "have unblocked them. #1077 and #1078 DO contain leggings whose landed cost is "
         "now known - their order-level COGS is withheld only because one non-legging "
         "line in each is unsourced, and SUMIF must not total a partial cost. The other "
         "40 orders carry a resolved COGS figure.",
         "Fill the four unsourced product types in STEP 2 of 'Supplier Cost Tiers' (%s). "
         "That closes all five." % NLCELL,
         "OPEN", "data/pnl.json"),
        ("T-03", "TBD", "Shipping",
         "Actual outbound shipping cost paid (operator -> customer) is not exposed "
         "anywhere in the Shopify Admin order payload. Shipping CHARGED to the customer "
         "($181.59 actually paid, $191.39 before discounts) is known; shipping PAID by "
         "the business is not. This is a DIFFERENT LEG from the inbound freight in the "
         "supplier ladder - the $7.37 / $9.87 / $15.63 there is Alibaba -> operator and "
         "must never be read as the outbound cost.",
         "Applies to all 45 orders, so it is now the single input that gates net profit "
         "on all 45 - the supplier ladder is no longer what holds the week.",
         "Type the figure into %s AND set the basis cell below it to per_order or "
         "per_physical_unit. Order Detail column W and every downstream profit cell pick "
         "it up." % SHIPCELL,
         "OPEN", "SPEC 3 / config/cogs.json"),
        ("T-04", "TBD - NOW RESOLVED (MODELED)", "Processing fees",
         "%d orders carried an unknown processing fee. Two (#1054, #1079) are captured "
         "via shopify_payments with no fee record returned at all; three (#1062, #1070, "
         "#1072) are split-tender, where only the shopify_payments leg is priced and "
         "the shop_cash leg is not. $42.98 of real fees are known on the other orders, "
         "with a further $8.27 known on those five themselves ($42.98 + $8.27 = $51.25, "
         "the measured floor). RESOLVED 2026-08-30 by the operator-authorized fee model "
         "(F-01): the 5 record-less legs now carry a MODELED fee totalling $5.83, so "
         "every order's fee USED is a number and the week charges $57.08."
         % st["orders_fee_tbd"],
         "The fee blocker is gone from every order; blockers reduce to COGS / marketing "
         "/ outbound shipping. The modeled $5.83 is an ESTIMATE and is flagged as one "
         "on Transactions (basis column), Order Detail (column AL) and Summary. The "
         "actual portion stays visible on its own (Order Detail column AJ) so measured "
         "money is never mixed silently with modeled money.",
         "When Shopify settles those legs and returns fee records, the actual replaces "
         "the model automatically: re-run the extraction, then python "
         "build/pnl_engine.py and the workbook build. The model NEVER overrides a "
         "measurement, so a settled record always wins.",
         "RESOLVED - MODELED (est.)", "SPEC 3.3 / F-01"),
        ("F-01", "Authorization", "Processing fees",
         "OPERATOR AUTHORIZATION TO MODEL FEES. The operator supplied the store's "
         "current Shopify payment-rate card (screenshot, 2026-08-30) and instructed "
         "that payment rates be taken into account per order. This SUPERSEDES the "
         "original never-estimate rule FOR PROCESSING FEES ONLY: a captured tender leg "
         "with no Shopify fee record is priced as rate x amount + flat from "
         "config/payment_rates.json, at the observed era rate for the leg's date. "
         "Every other unknown (COGS on the 8 unsourced units, outbound shipping, "
         "unattributed marketing) remains TBD and is never estimated.",
         "A leg WITH a fee record always uses the ACTUAL fee - the model never "
         "overrides a measurement. Fee basis is labelled per leg, per order and at "
         "week level (actual / MODELED (ESTIMATE) / MIXED), so modeled money can "
         "never masquerade as measured money. Week fees: $51.25 actual + $5.83 "
         "modeled = $57.08 used.",
         "The inputs live on the 'Payment Rates' sheet (yellow cells): the 14-family "
         "card, the observed era table and the era cutoff. Edit any of them and every "
         "modeled fee, fee-used, net-profit and ceiling cell reflows.",
         "AUTHORIZED", "operator instruction 2026-08-30"),
        ("F-02", "Derivation", "Processing fees",
         "RATE-ERA CUTOFF, DERIVED FROM DATA. The standard domestic rate flipped "
         "2.9%+0.30 -> 2.5%+0.30 mid-window (Plus Trial rate drop). Derived boundary: "
         "the last leg charged 2.9% is #1077's SALE at 2026-08-29T00:10:00Z; the first "
         "charged 2.5% is #1078's CAPTURE at 2026-08-29T05:09:38Z. The cutoff is set "
         "to the FIRST new-era timestamp (2026-08-29T05:09:38Z); the true flip lies in "
         "the 5h01m gap between them, with no transaction inside it to narrow further.",
         "Era selection moves every modeled fee: #1079 (Aug 29, after) models at 2.5% "
         "while #1054 and the three shop_cash legs (Aug 26-28, before) model at 2.9%. "
         "The engine re-derives the cutoff on every run and asserts it equals "
         "config/payment_rates.json, so the recorded value cannot drift from the data.",
         "The cutoff is a visible INPUT cell ('Payment Rates'!B%d); the Transactions "
         "era column is a formula comparing each leg's processedAt against it (ISO "
         "UTC text compares correctly as text)." % PR_CUTOFF_ROW,
         "DERIVED", "config/payment_rates.json / engine assertion"),
        ("F-03", "Assumption - CAVEAT", "Processing fees",
         "UNKNOWN CARD FAMILY ON #1054 / #1079. A card leg with no fee record does not "
         "say what KIND of card it was. The model assumes the STANDARD domestic family "
         "(2.9% / 2.5% + 0.30) per the modeled-leg policy - $1.73 on #1054 and $2.41 "
         "on #1079.",
         "If either was actually PayPal (3.49%+0.49), Amex or premium (3.5%+0.30 old "
         "era) or international (3.9%+0.42 + 1.5% FX), the real fee runs higher: on "
         "#1079's $84.39 the spread is $2.41 (standard, new era) to ~$4.71 "
         "(international + FX). The estimate is therefore a LOW-side one, consistent "
         "with every ceiling in this workbook being an upper bound on profit. The "
         "shop_cash legs do not carry this caveat: Shop Cash bills at the standard "
         "Cards/wallets/Shop Cash rate per the card.",
         "Settled fee records name the family and replace the model automatically "
         "(see T-04).",
         "STATED", "config/payment_rates.json modeled_leg_policy"),
        ("F-04", "Finding", "Processing fees",
         "THE FX FEE IS ON NO RATE CARD - AND #1062'S INTERNATIONAL LEG IS OFF-CARD "
         "TWICE. #1062's $71.13 card leg carries TWO fee records: "
         "international_card_not_present $4.28 (recorded rate 3.9% + 0.42 - but 3.9% "
         "x 71.13 + 0.42 = $3.19, so the recorded amount exceeds its own recorded "
         "rate-math by $1.09) plus a foreign_exchange_fee of $1.46 at 1.5% (which is "
         "1.5% of ~$97.33, not of $71.13 - consistent with an FX conversion on a "
         "larger presentment amount). Neither appears on the operator's rate card.",
         "Actual $5.74 vs $3.19 modeled off the primary family: the only non-zero "
         "actual-vs-model variance among all 36 priced legs (the other 35 reproduce "
         "to the cent). Doctrine holds: the ACTUAL fee is what the order is charged; "
         "the model is only a cross-check. But card-vs-observed mismatches like this "
         "mean the rate card alone under-prices international orders materially.",
         "Nothing to resolve in this workbook - it is a measured Shopify record. "
         "Worth raising with Shopify support if international volume grows; the "
         "mismatch list on 'Payment Rates' names it.",
         "MEASURED", "Shopify fee records / #1062"),
        ("T-05", "TBD", "Attribution",
         "3 orders arrive through the Shop app (source 3890849) with no customer-journey "
         "or UTM data at all, so paid vs organic cannot be determined and no cost per "
         "result can be assigned.",
         "Their marketing cost is unknown, not zero. Calling them organic would flatter "
         "CAC; calling them paid would flatter organic volume.",
         "A post-purchase 'how did you hear about us' survey, or Shopify Shop-app "
         "attribution once available. Then set the marketing cost on those rows.",
         "OPEN", "SPEC 2"),
        ("T-06", "TBD (deliberate)", "Marketing",
         "$94.76 of the $701.16 Meta spend is unallocated: $39.28 of it belongs to the "
         "0-result campaign, and the rest is the per-result residual against the 14 "
         "orders carrying a matching UTM. (Was $150.28 before repair R-03 moved #1040 "
         "from Organic to Paid.)",
         "Spreading it across orders would manufacture precision that does not exist and "
         "would make per-order CAC look smoother than reality.",
         "Nothing resolves this cleanly - it is a real limit of click attribution. It is "
         "reported as a named line on Summary and Campaign Summary instead.",
         "BY DESIGN", "SPEC 2.3"),
        ("T-07", "TBD", "Channel coverage",
         "Windsor has only the facebook connector attached to this workspace. No TikTok "
         "or Google Ads connector is present.",
         "If spend ran on those channels in this window it is NOT in this workbook, and "
         "both CAC views and the marketing-% -of-revenue figure are understated.",
         "Connect the TikTok / Google Ads connectors in Windsor and re-run "
         "build/pnl_engine.py, then rebuild this workbook.",
         "OPEN", "SPEC 7"),
        ("T-08", "TBD", "Profit",
         "Net profit is still null for all 45 orders in the delivered state, even though "
         "T-01 (the supplier ladder) is now RESOLVED.",
         "T-01 was never the only gate. Outbound shipping paid (T-03) is unknown on all "
         "45 orders on its own, so resolving COGS alone cannot produce a single net-profit "
         "figure. The workbook degrades to TBD rather than to zero: SUM and SUMIF skip "
         "text, so no total silently understates cost. What the ladder DID unblock is the "
         "cost side - %s of legging COGS is now a hard number, and BREAKEVEN.md can be "
         "read against it: the week breaks even at $9.73 per legging unit against full "
         "Meta spend, while the resolved ladder costs 1-unit orders $18.36."
         % ("$%.2f" % st["legging_cogs"]),
         "Closes when T-02 and T-03 are entered (and fully for all 45 orders once T-05 "
         "closes too). T-01 is done; T-04 is resolved by the fee model (F-01), so the "
         "fee blocker is gone from every order.",
         "OPEN", "SPEC 3"),
        # ---- assumptions
        ("A-01", "Assumption", "COGS",
         "COGS is sourced per customer order: the tier used is the one matching the "
         "number of legging units in THAT order. A 2-pack order takes the 2-unit landed "
         "cost, not twice the 1-unit cost.",
         "If the store actually buys in bulk and picks from stock, every multi-unit order "
         "is costed too cheaply and blended margin is overstated. Now live rather than "
         "hypothetical: with the ladder resolved, this assumption prices 31 units at "
         "$18.36, 18 at $15.87 and 10 at $14.02.",
         "SEE C-04 - the resolved quotes carry evidence AGAINST this shape (they ship to "
         "the operator's own address, arriving after the week's orders). 6 orders do "
         "carry 'AliExpress Order #...' note attributes, i.e. per-order dropship, but "
         "AliExpress is a different channel from this Alibaba quote. Confirm with the "
         "operator's actual purchase records.",
         "STATED - see C-04", "SPEC 4.1"),
        ("A-02", "Assumption - SUPERSEDED", "COGS",
         "OLD: landed cost per unit = unit_price + (shipping_total / units). This is NO "
         "LONGER the formula. It is replaced by C-02: (goods + shipping + import charges "
         "+ payment fee) / units.",
         "The old two-term formula silently dropped import charges and the payment "
         "processing fee. On the 1-unit quote that is $3.49 + $0.51 = $4.00 against an "
         "$18.36 landed cost - it understated COGS by ~22%, and import duty alone is ~50% "
         "of the $6.99 goods cost. Any margin computed on the old basis was too "
         "flattering.",
         "SUPERSEDED. 'Supplier Cost Tiers' now carries all six quoted components as "
         "input cells and the landed cost is a formula over four of them (column %s). "
         "The excluded two are priced as alternates in STEP 1b." % cl(TC_LANDED),
         "SUPERSEDED", "SPEC 4 / C-02"),
        ("A-03", "Assumption", "Attribution",
         "Shopify utm_campaign strings are mapped to Meta campaigns despite not "
         "byte-matching: the UTM carries a stale '(Img)' token and drops a 'Bronny "
         "Method' token.",
         "A wrong mapping would misassign cost per result across 14 orders and both "
         "campaign ROAS figures.",
         "Four independent tests agree, and the strongest was added on audit: "
         "(1) adset-name - the observed utm_medium values are Lulu, Fabletics, Broad, "
         "Spanx and Yoga; Lulu, Fabletics and Spanx exist ONLY in the mapped campaigns. "
         "(2) utm_term is a Meta object ID: all five term IDs land on the campaign whose "
         "adset roster contains that term's medium, by strict unique longest common "
         "prefix, 5 for 5. (3) date-alignment - 0 of 14 matched orders fall outside their "
         "campaign's spend window, while the rival mapping puts 6 of 7 orders after "
         "...630073 stopped serving. (4) volume - after rebinning to Meta's UTC-5 "
         "reporting day, 9 of 10 campaign x adset x day cells reconcile to the cent and "
         "...860073 is exact in every cell. The (Img) token is SWAPPED between campaigns, "
         "not stale: reading it literally inverts the truth.",
         "STATED", "SPEC 2.1"),
        ("A-04", "Assumption", "Marketing",
         "Per-order marketing cost = the matched campaign's cost per result "
         "(spend / Meta-reported purchases), not a per-order share of spend.",
         "Cost per result uses META's purchase count. On ...310073 that is $499.65/9 = "
         "$55.52; dividing the same spend by the 8 MATCHED Shopify orders gives $62.46. "
         "The alternative is equally defensible and materially harsher - it is reported "
         "on Campaign Summary as cost per matched Shopify order but deliberately not "
         "applied, so the choice is visible rather than buried.",
         "Order Detail column Y is a live INDEX/MATCH into 'Campaign Summary' column H - "
         "change the cost-per-result formula there and all 14 paid orders follow.",
         "STATED", "SPEC 2.2"),
        ("A-05", "Assumption", "Revenue",
         "Sales tax ($6.88) is a pass-through liability: its own column, never revenue, "
         "never in net profit. Same treatment for any shipping tax.",
         "Counting it as revenue would inflate the top line and every margin below it.",
         "Structural - no formula on the Summary revenue or profit blocks references the "
         "tax cell. Verify by inspecting Summary!B (tax row) - nothing points at it.",
         "STATED", "SPEC 3.2"),
        ("A-06", "Assumption", "Discounts",
         "Two discount mechanics coexist. Line-level discounts are already netted in the "
         "line's discountedTotal; order-level discounts are not, and are allocated "
         "pro-rata by discounted line value.",
         "Without the allocation, order-level discounts would vanish from line and SKU "
         "reporting and SKU margins would be overstated.",
         "REPAIRED and re-verified. The previous claim was FALSE: totalDiscountsSet also "
         "carries SHIPPING_LINE discount applications, so a free-shipping discount was "
         "being allocated across product lines while shipping was read pre-discount. The "
         "two errors were equal and opposite ($9.80), so the order-total reconciliation "
         "passed and hid it. Now: sum(net product revenue) = $1,145.02 = sum "
         "subtotalPriceSet, PER ORDER as well as in total, and $1,145.02 + $181.59 "
         "shipping + $6.88 tax = $1,333.49 = sum totalPriceSet. The engine now asserts "
         "the per-order identity, which the total-level check could never catch.",
         "VERIFIED", "SPEC 3.1"),
        ("A-07", "Assumption", "Marketing",
         "Organic orders and Seeding/Gifted orders carry a genuine $0 marketing cost, and "
         "seeding orders carry a genuine $0 processing fee (no payment was captured).",
         "A genuine zero is different from an unknown. Mislabelling either way corrupts "
         "CAC.",
         "Order Detail column Y hard-codes 0 only for those two buckets; every other "
         "unknown is TBD.",
         "STATED", "SPEC 2 / 3.3"),
        ("A-08", "Assumption", "SKU reporting",
         "SKU-level marketing on 'SKU Summary' is an ALLOCATION, not a measurement: the "
         "order-level attributed spend is spread pro-rata by each title's share of net "
         "product revenue.",
         "Marketing is measured at campaign and order level only. Any SKU-level marketing "
         "number is a modelling choice and should not be quoted as measured.",
         "The allocation is a visible formula (SKU Summary column J = share x attributed "
         "spend). Replace it with a measured allocation if creative-level data becomes "
         "available.",
         "STATED", "workbook design"),
        ("A-09", "Assumption", "Campaign reporting",
         "'Campaign Summary' net profit charges each campaign its FULL spend, not the "
         "per-result attributed slice.",
         "Campaign net profits therefore will NOT sum to the order-level net-profit "
         "total. That is intentional - a campaign should be judged on the money it "
         "actually consumed.",
         "Both readings are on the sheet: full spend in column D, attributed total and "
         "unallocated remainder in the block below the totals row.",
         "STATED", "workbook design"),
        ("A-10", "Assumption", "Waterfall",
         "Contribution before marketing = total net revenue - COGS - outbound shipping - "
         "processing fees, following the SPEC 3 waterfall.",
         "RESOLVED on audit. data/pnl.json used to omit outbound shipping AND to value an "
         "UNKNOWN processing fee at $0 inside a rendered dollar figure (it gated on COGS "
         "only). The engine now follows the same waterfall as this sheet and gates on "
         "every input it consumes, so the two deliverables no longer disagree.",
         "Order Detail column Z. This sheet and pnl_engine.py now compute it identically; "
         "change both together if the definition changes.",
         "RESOLVED", "SPEC 3 / pnl_engine.py"),
        ("A-11", "Assumption", "Window",
         "Window is 2026-08-22T00:00:00-04:00 -> 2026-08-31T00:00:00-04:00 in store time "
         "(America/New_York, EDT), inclusive of all of Aug 30.",
         "An order at the boundary would move between weeks and shift every total.",
         "Fixed by the Shopify query in the extraction step; re-run with a different "
         "created_at filter to change it.",
         "STATED", "SPEC intro"),
        ("A-12", "Assumption", "Method",
         "All Shopify and Meta access was read-only. No writes or mutations were issued.",
         "n/a - stated so the provenance of every number is auditable.",
         "n/a", "STATED", "SPEC 1"),
        ("A-13", "Assumption", "Verdicts",
         "Verdict thresholds: >25% Profitable, 5-25% Thin, <5% or negative Unprofitable. "
         "Any order whose verdict would flip on a TBD renders 'Pending inputs' and never "
         "a green pill.",
         "A green pill on an order whose COGS is unknown would be an unearned "
         "reassurance.",
         "Order Detail column AE and Summary verdict row - both gate on ISNUMBER of the "
         "margin cell. Thresholds are editable in those formulas.",
         "STATED", "SPEC 5"),
        ("A-14", "Assumption", "Refunds",
         "Refunds are $0.00 across all 45 orders this window, so no refund adjustment is "
         "applied to revenue or margin.",
         "If a later pull shows refunds, they must be netted off revenue before margin - "
         "the current formulas do not subtract column U.",
         "Order Detail column U carries the per-order figure; add it to the waterfall in "
         "column Z if refunds ever become non-zero.",
         "STATED", "SPEC 6"),
        # ---- data-quality flags
        ("D-01", "Data-quality flag", "SKU data",
         "The main legging - 57 units, the bulk of the week - has no SKU set in Shopify "
         "(sku: null).",
         "SKU-level reporting cannot key on SKU. It keys on product title instead, which "
         "breaks silently if a title is edited.",
         "Set the SKU on that product in Shopify, then re-run the extraction.",
         "OPEN", "SPEC 4.2"),
        ("D-02", "Data-quality flag", "COGS",
         "Only 2 of 88 line items have Shopify's own cost-per-item populated.",
         "That field is not a usable COGS fallback, which is why the supplier ladder is "
         "the single blocking input rather than a nice-to-have.",
         "Populate cost-per-item on the Shopify products, or fill the supplier ladder.",
         "OPEN", "SPEC 4.2"),
        ("D-03", "Data-quality flag", "Units",
         "88 line items carry 91 units, of which only 67 are PHYSICAL: 24 units are "
         "Shipping protection, a Kaching cart upsell that ships nothing.",
         "SPEC 6 used to print units 88 - that was the line-item count, and it has been "
         "corrected to 91. A per-unit GOODS metric should key off 67, not 91 and not 88.",
         "Both figures are on Summary and labelled. Order Detail column AI carries "
         "physical units per order.",
         "RESOLVED", "SPEC 6 / data/pnl.json"),
        ("D-04", "Data-quality flag", "Attribution",
         "Meta reports 15 purchases; 14 Shopify orders now carry a matching UTM. The old "
         "explanation - view-through and modelled conversions - was REFUTED on audit and "
         "both missing units are now explained.",
         "Unit 1 was #1040, a real order the engine misfiled as Organic because its LAST "
         "visit was direct while its FIRST visit carried a Meta UTM; it is now Paid. "
         "Unit 2 is a Meta-side CAPI duplicate of #1078 (Meta's Fabletics 08-29 cell "
         "reads 2 purchases / $44.85 = $39.95 + $4.90, i.e. one order fired twice with "
         "the $16.96 upsell line missing) - consistent with the known CAPI double-count "
         "defect on this account. Unallocated spend fell from $150.28 to $94.76.",
         "The remaining $94.76 is the 0-result campaign ($39.28) plus the per-result "
         "residual. Fixing the CAPI dedup removes the phantom 15th purchase and moves "
         "cost per result on ...310073.",
         "RESOLVED", "SPEC 2.1 / 2.3"),
        ("D-05", "Data-quality flag", "Source",
         "The Meta Ads MCP returns 'Error 402 - subscription payment issue' on every "
         "call, including listAdAccounts. That is a billing failure, not an auth failure.",
         "Spend numbers come from Windsor.ai instead. Same ad account "
         "(1197919442286046), different pipe; daily rows were re-aggregated and "
         "reconciled to Windsor's own campaign totals - exact match on spend, clicks, "
         "impressions, purchases and value.",
         "Clear the Meta MCP billing issue to restore a second independent read.",
         "OPEN", "SPEC 1"),
        ("D-07", "Data-quality flag", "Discounts",
         "Order-level discounts are allocated pro-rata across EVERY line in the order, "
         "but 20 of the 36 discount applications this week carry "
         "targetSelection = ENTITLED, i.e. they are restricted to specific products.",
         "Order and week totals are unaffected; per-SKU splits are not. $42.62 of "
         "discount landed on 'Shipping protection' lines this week (its net revenue "
         "reads $60.12 against $102.29 gross). If the codes were leggings-only, that "
         "discount belongs on the legging lines instead and every SKU margin moves.",
         "NOT FIXED IN THIS PASS - the fact is available but was not extracted. "
         "Shopify's lineItems { discountAllocations { allocatedAmountSet } } gives the "
         "measured per-line allocation. Re-run the read-only Shopify extraction "
         "requesting that field, then allocate from it instead of pro-rata.",
         "OPEN", "audit / Shopify Admin API"),
        ("D-08", "Data-quality flag", "Processing fees",
         "Three orders (#1062, #1070, #1072) were paid with a SPLIT TENDER: a "
         "shopify_payments leg that carries a fee record and a shop_cash leg that does "
         "not. $27.18 of tender was captured with no fee record attached.",
         "The engine used to report those orders' fees as KNOWN, silently valuing the "
         "unpriced leg at $0 - the exact thing its own stated policy forbids at order "
         "level. They are now TBD, with the settled portion still shown as a floor "
         "(Order Detail column AJ). Known fees for the week therefore read $42.98 with "
         "$8.27 more known on TBD orders, not a flat $51.25.",
         "Re-pull transactions once the Shop Cash legs settle, or confirm with Shopify "
         "that Shop Cash tender carries no processing fee - an explicit confirmed $0 is "
         "a decision, a missing record is not. MEANWHILE those legs carry a MODELED "
         "(ESTIMATE) fee per F-01: Shop Cash bills at the standard Cards/wallets/Shop "
         "Cash rate on the operator's card, so $0.59 / $0.59 / $0.51 are charged rather "
         "than $0.",
         "MODELED (F-01)", "audit / SPEC 3.3"),
        ("D-09", "Data-quality flag", "Order pattern",
         "The organic orders cluster tightly: #1056-#1061 are six orders in 43 minutes "
         "at $14.90/$19.19, and #1065-#1071 six more on 08-27 - all direct, no referrer, "
         "no discount code, all landing on the same legging PDP.",
         "There is NO evidence they are paid (Meta's purchases are fully accounted for "
         "by named orders after the UTC-5 rebin), so attribution is not affected. But "
         "the pattern is worth a fraud / duplicate / test-order review before the week "
         "is quoted as organic demand.",
         "Manual review of those orders in Shopify - payment risk scores, customer "
         "records, shipping addresses.",
         "OPEN", "audit"),
        ("R-01", "Repair", "Revenue split",
         "MATERIAL. Shipping was read from totalShippingPriceSet (PRE-discount) while "
         "totalDiscountsSet already included SHIPPING_LINE discount applications, so a "
         "free-shipping discount was allocated across product lines AND $9.80 of "
         "shipping revenue was booked that the customer never paid.",
         "Product revenue was understated $9.80 and shipping overstated $9.80. The two "
         "cancelled, so order totals and the $1,326.61 week total were right and the "
         "bug survived a total-level reconciliation. Every SKU margin was wrong: the "
         "main legging read $864.28 and is $873.63.",
         "FIXED. Shipping now reads shippingLine.discountedPriceSet; the shipping "
         "discount is stripped from the product residual and reported on its own (Order "
         "Detail column AH). The engine now asserts the per-order identity "
         "sum(line net) == subtotalPriceSet, which the total-level check could not catch.",
         "FIXED", "audit / SPEC 3.1"),
        ("R-02", "Repair", "Revenue",
         "AOV averaged the TAX-INCLUSIVE order total, so $6.88 of pass-through sales tax "
         "was inside a headline revenue metric.",
         "AOV read $36.04; ex-tax it is $35.85. A direct contradiction of SPEC 3.2 "
         "printed on a page whose own footer promises tax is never revenue.",
         "FIXED. AOV = (net product revenue + shipping charged) / revenue orders, and "
         "the 'orders with revenue' gate now counts on total net revenue rather than on "
         "the tax-inclusive charge.",
         "FIXED", "audit / SPEC 3.2"),
        ("R-03", "Repair", "Attribution",
         "#1040 was classified Organic with $0 marketing against $44.85 of revenue. It "
         "carries a first-click Meta UTM (campaign ...310073, medium Spanx, term "
         "120249438556070073) and a DIRECT last visit, so a last-click-only rule dropped "
         "it - while SPEC's own Organic rule requires 'no UTM'.",
         "It also explains half the Meta-vs-Shopify volume gap: its $44.85 is exactly "
         "Meta's otherwise-unmatched ...310073 / Lulu purchase on 08-24. Attribution is "
         "now Paid 14 / Organic 20 / Seeding 8 / Unattributed 3; attributed spend rose "
         "$550.88 -> $606.40 and unallocated fell $150.28 -> $94.76. #1040 is now one of "
         "the most unprofitable orders in the week rather than a free one.",
         "FIXED. The rule is now last NON-DIRECT click: fall back to the firstVisit UTM "
         "when the last visit carries none. #1040 is the only order in the window this "
         "affects.",
         "FIXED", "audit / SPEC 2"),
        ("R-04", "Repair", "Waterfall",
         "'Contribution before marketing' in data/pnl.json coerced an UNKNOWN processing "
         "fee to $0 - the code was `(proc_fee or 0.0)` behind a COGS-only gate - and "
         "omitted outbound shipping despite the label.",
         "Latent, not yet visible: it would have rendered a hard dollar figure for #1054 "
         "and #1079 the moment the COGS ladder landed, with the unknown fee valued at "
         "zero, and the dashboard printed it as a plain money row with no TBD chip.",
         "FIXED. It now gates on COGS, outbound shipping AND the processing fee, and "
         "follows the SPEC 3 waterfall. See A-10 - the workbook and the JSON now agree.",
         "FIXED", "audit / SPEC 3"),
        ("R-05", "Repair", "Metric definition",
         "'Marketing % of net revenue' divided by net PRODUCT revenue per order but by "
         "product + shipping in the summary headline - one metric name, two "
         "denominators, shown side by side.",
         "#1039 read 87.5% per order against 81.3% on the summary definition. Nothing "
         "was arithmetically wrong; the dashboard was simply incoherent.",
         "FIXED. Both now divide by TOTAL net revenue (product + shipping).",
         "FIXED", "audit"),
        ("R-06", "Repair", "Silent zeros",
         "The engine's money reader was `float(x or 0.0)`, which would turn ANY absent "
         "field into a $0.00 revenue or cost across the whole waterfall with no blocker "
         "raised. The dashboard also rendered an all-unknown ad cost and CAC as a "
         "confident '$0.00' (sumKnown skipped nulls in the numerator while the "
         "denominator still counted them).",
         "No money field is actually missing in this window, so nothing was wrong today - "
         "but it is the single function that would silently fabricate a zero later. On "
         "the dashboard the defect WAS live: the Unattributed channel chip showed "
         "$0.00 ad cost and $0.00 CAC, visually identical to the genuine $0 of the "
         "Seeding chip.",
         "FIXED. The reader raises on a genuinely absent node unless the caller opts out. "
         "The dashboard renders TBD when every contributing value is unknown, and CAC is "
         "undefined whenever any order in the selection has an unknown marketing cost.",
         "FIXED", "audit"),
        ("R-07", "Repair", "Verdicts",
         "SKU pills derived a colour from PRODUCT CONTRIBUTION margin, which excludes "
         "marketing (52.9% of net revenue) and outbound shipping, and could therefore "
         "render green on a figure that cannot establish profitability.",
         "A green pill on a SKU whose marketing and outbound costs are not in the number "
         "is exactly the unearned reassurance SPEC 5 forbids at order level.",
         "FIXED. A contribution-basis pill can no longer be green: a positive "
         "contribution renders the neutral 'Contribution positive' state with its "
         "remaining blockers named. A NEGATIVE contribution still renders Unprofitable, "
         "because marketing can only make it worse.",
         "FIXED", "audit / SPEC 5"),
        ("R-08", "Repair", "Robustness",
         "CampaignCard called .toFixed() directly on ROAS, which the engine emits as null "
         "whenever a campaign's spend is 0.",
         "Not reachable with this week's data, but it was the one place on the page that "
         "would have crashed rather than shown TBD.",
         "FIXED. Null-guarded like every other figure on the page.",
         "FIXED", "audit"),
        ("R-09", "Repair", "COGS",
         "An order mixing a PRICED legging with an UNSOURCED non-legging item (#1077, "
         "#1078) had its whole COGS nulled, so summing Order Detail COGS gave $958.30 "
         "while the true known total is $995.02.",
         "Two live artifacts carried two different week COGS, and no consumer could "
         "reproduce the headline from data/pnl.json. The $36.72 gap is 2 x $18.36 of "
         "genuinely KNOWN legging cost.",
         "FIXED. Orders now also emit cogs_known_portion (a floor) and cogs_tbd_units, "
         "exactly as processing fees already did. The Summary PROFIT CEILING block sums "
         "the LINE level, which is authoritative.",
         "FIXED", "COGS-integration audit"),
        ("R-10", "Repair", "Processing fees",
         "The week headline charged processing_fees_known ($42.98) and dropped the $8.27 "
         "Shopify had already reported on the settled legs of the 5 unsettled orders.",
         "It disagreed with BREAKEVEN.md, which already charged $51.25 - and it "
         "disagreed in the FLATTERING direction, understating the loss by $8.27.",
         "FIXED. summary.processing_fees_known_floor ($51.25) is now the charged figure "
         "in the engine, this workbook and the dashboard.",
         "FIXED", "COGS-integration audit"),
        ("R-11", "Repair", "Reporting",
         "summary carried NO week COGS and NO week profit field, and every "
         "campaigns[].net_profit_note still read 'Blocked on COGS ladder.' after the "
         "ladder resolved.",
         "The week result existed only in prose. It was not derivable from data/pnl.json "
         "by the workbook, the dashboard, or any other consumer.",
         "FIXED. summary now emits total_cogs_known, week_profit_scenarios (all six fee x "
         "marketing combinations), week_profit_ceiling, week_profit_ceiling_full_spend "
         "and week_net_profit (null, with a note saying why). Campaign notes rewritten.",
         "FIXED", "COGS-integration audit"),
        ("R-12", "Repair", "Break-even",
         "build/breakeven.py read only pnl.json, so BREAKEVEN.md could state a break-even "
         "but could not compare it against what the goods actually cost.",
         "The single most useful comparison in the project - $9.73 needed vs $16.86 paid "
         "- was missing from the document whose whole subject is break-even.",
         "FIXED. breakeven.py now also reads config/cogs.json. BREAKEVEN.md carries the "
         "ladder, the actual-vs-break-even gap per order, the five-basis sensitivity "
         "matrix and a lever analysis.",
         "FIXED", "COGS-integration audit"),
        ("D-10", "Confirmed, NOT fixed", "COGS",
         "The 5 COGS-TBD orders are NOT excluded from the week: their $259.09 of revenue "
         "(19.5%% of the week) is counted in full while 8 physical units carry no cost.",
         "Arithmetically identical to costing those 8 units at zero, so the reported loss "
         "is understated by whatever they cost. Excluding the orders wholesale would "
         "distort the revenue chain instead.",
         "NOT FIXED - it needs a supplier price. Named and quantified instead "
         "(summary.unsourced_physical_units, summary.revenue_on_cogs_tbd_orders), and "
         "every published week figure is labelled a CEILING because of it.",
         "OPEN", "COGS-integration audit"),
        ("D-11", "Confirmed, NOT fixed", "Marketing",
         "The cost-per-result denominator divides campaign ...310073's spend by META's 9 "
         "purchases, one of which SPEC 2.1 establishes is a CAPI duplicate of #1078.",
         "Dividing real spend by a known-phantom result deflates cost per real order. On "
         "the matched-order denominator the week is -$381.58 rather than -$326.06, a "
         "$55.52 understatement.",
         "NOT FIXED BY DESIGN - SPEC 2.2 keeps the Meta-count basis and REPORTS the "
         "alternative rather than burying the choice. Emitted as "
         "summary.marketing_cost_matched_order_basis and as BE-alt in BREAKEVEN.md.",
         "BY DESIGN", "SPEC 2.2 / COGS-integration audit"),
        ("D-06", "Data-quality flag", "Marketing",
         "Campaign ...630073 'Creative Testing (Img)' spent $39.28 and produced 0 "
         "purchases, so its cost per result is undefined - not zero, not infinite.",
         "It is real spend with no attributable order. Forcing a cost per result would "
         "either divide by zero or invent an attribution.",
         "Nothing to resolve; it is reported as undefined and its spend sits in the "
         "unallocated line.",
         "BY DESIGN", "SPEC 2.2"),
    ]

    r = 5
    for i, row in enumerate(rows):
        band = FILL_BAND if i % 2 else None
        for c, v in enumerate(row, start=1):
            font = F_BOLD if c in (1, 7) else (F_LABEL if c <= 3 else F_NOTE)
            put(ws, r, c, v, font=font, fill=band, border=B_ALL, wrap=True,
                align="left" if c > 1 else "center")
        ws.row_dimensions[r].height = 60
        r += 1

    stat = "G5:G%d" % (r - 1)
    ws.conditional_formatting.add(stat, CellIsRule(
        operator="equal", formula=['"BLOCKED"'], fill=FILL_BAD, font=FONT_BAD))
    ws.conditional_formatting.add(stat, CellIsRule(
        operator="equal", formula=['"OPEN"'], fill=FILL_TBD, font=FONT_TBD))
    ws.conditional_formatting.add(stat, CellIsRule(
        operator="equal", formula=['"VERIFIED"'], fill=FILL_GOOD, font=FONT_GOOD))
    ws.conditional_formatting.add(stat, CellIsRule(
        operator="equal", formula=['"FIXED"'], fill=FILL_GOOD, font=FONT_GOOD))
    ws.conditional_formatting.add(stat, CellIsRule(
        operator="equal", formula=['"RESOLVED"'], fill=FILL_GOOD, font=FONT_GOOD))
    ws.auto_filter.ref = "A4:H%d" % (r - 1)
    ws.freeze_panes = "A5"

    _breakeven_block(ws, pnl, r + 2, cogs)
    return ws


# ------------------------------------------------------------------------------
#  Break-even block, appended below the log on the same sheet.
#  Mirrors BREAKEVEN.md (build/breakeven.py) - one implementation, two renderings.
# ------------------------------------------------------------------------------
def _breakeven_block(ws, pnl, start, cogs=None):
    cogs = cogs or {}
    # breakeven.py now needs the ladder so it can put ACTUAL landed cost beside BE(0).
    lad = BE.ladder(cogs) if cogs.get("supplier_tiers") else {}
    rows = BE.breakeven_rows(pnl, lad)
    weeks, units, rev, fees = BE.week_table(pnl)
    s = pnl["summary"]
    tiers = {t["units"]: t for t in cogs.get("supplier_tiers", [])}

    def _lc(u):
        return lad.get(u)

    blended = (round(s["legging_cogs"] / s["legging_units"], 2)
               if s.get("legging_units") else 0.0)

    r = start
    put(ws, r, 1, "BREAK-EVEN LANDED COST PER LEGGING UNIT", font=F_TITLE)
    r += 1
    put(ws, r, 1,
        "The COGS ladder is RESOLVED, so every break-even figure below now sits beside "
        "the actual landed cost it must be compared against. Every figure is an "
        "arithmetic rearrangement of data/pnl.json and config/cogs.json - no business "
        "logic is recomputed. Full version, including the lever analysis and the "
        "five-basis sensitivity matrix: BREAKEVEN.md in the project root.",
        font=F_SUB, wrap=True)
    ws.merge_cells(start_row=r, start_column=1, end_row=r, end_column=8)
    r += 1
    if _lc(1) is not None:
        put(ws, r, 1,
            "THE LADDER IS NOW KNOWN - read every break-even figure below against it. "
            "Actual landed cost is $%.2f/unit at the 1-unit tier, $%.2f at 2 units and "
            "$%.2f at 5 units. The week breaks even at $%.2f per legging unit against "
            "full Meta spend. Actual cost exceeds break-even at every tier the store "
            "actually bought at, which is why the week's result is negative before "
            "outbound shipping is even entered."
            % (_lc(1), _lc(2), _lc(5),
               [w for w in weeks if w["label"].startswith("FULL")][0]["be0"]),
            font=Font(name="Calibri", size=10, bold=True, color=C_BAD), fill=FILL_BAD,
            wrap=True)
        ws.merge_cells(start_row=r, start_column=1, end_row=r, end_column=8)
        ws.row_dimensions[r].height = 30
    r += 2

    put(ws, r, 1, "pool = net product revenue + shipping charged - processing fee - "
                  "marketing cost      |      BE(m) = (pool - m x total net revenue) / "
                  "legging units in the order", font=F_NOTE)
    ws.merge_cells(start_row=r, start_column=1, end_row=r, end_column=8)
    r += 1
    put(ws, r, 1,
        "EVERY FIGURE IS AN UPPER BOUND. Each remaining TBD is held at its most "
        "favourable value: outbound shipping $0 and non-legging COGS $0. Processing "
        "fees are the fee USED (actual + MODELED estimate, F-01); on the 5 modeled "
        "legs the standard-family estimate is the LOW side (F-03). The true "
        "break-even is at or below the number shown, never above.",
        font=Font(name="Calibri", size=9, italic=True, bold=True, color="8A6100"),
        wrap=True)
    ws.merge_cells(start_row=r, start_column=1, end_row=r, end_column=8)
    ws.row_dimensions[r].height = 26
    r += 2

    # ---- week-level (FORMULA SWEEP: every derived cell is a live formula) ------
    REV = "SUM({od}$S$2:$S$46)".format(od=Q_ORD)
    FEE = "SUM({od}$X$2:$X$46)".format(od=Q_ORD)
    LEGU = "SUM({od}$N$2:$N$46)".format(od=Q_ORD)
    MKT_F = {
        "Assigned": "=ROUND(SUM({od}$Y$2:$Y$46),2)".format(od=Q_ORD),
        "Spend / matched": ("=SUMPRODUCT(ROUND({c}$D$2:$D$4/({c}$I$2:$I$4"
                            "+({c}$I$2:$I$4=0)),2)*{c}$I$2:$I$4)").format(c=Q_CAMP),
        "FULL": "=SUM({c}$D$2:$D$4)".format(c=Q_CAMP),
        "No marketing": 0.0,
    }
    put(ws, r, 1, "THE WEEK, PLAINLY", font=F_SECT, fill=FILL_SECT)
    for c in range(2, 9):
        put(ws, r, c, None, fill=FILL_SECT)
    r += 1
    header_row(ws, ["Marketing treatment", "Marketing charged", "BE(0) / legging unit",
                    "at 5% margin", "at 25% margin", "", "", ""], row=r)
    r += 1
    for w in weeks:
        mk = next((f for k, f in MKT_F.items() if w["label"].startswith(k)), None)
        put(ws, r, 1, w["label"], font=F_BOLD, border=B_ALL)
        put(ws, r, 2, mk if mk is not None else w["marketing"], fmt=MONEY,
            border=B_ALL, align="center")
        put(ws, r, 3, "=ROUND((%s-%s-$B%d)/%s,2)" % (REV, FEE, r, LEGU),
            fmt=MONEY, font=F_BOLD, border=B_ALL, align="center")
        put(ws, r, 4, "=ROUND((%s-%s-$B%d-0.05*(%s))/%s,2)" % (REV, FEE, r, REV, LEGU),
            fmt=MONEY, border=B_ALL, align="center")
        put(ws, r, 5, "=ROUND((%s-%s-$B%d-0.25*(%s))/%s,2)" % (REV, FEE, r, REV, LEGU),
            fmt=MONEY, border=B_ALL, align="center")
        r += 1
    r += 1
    full = [w for w in weeks if w["label"].startswith("FULL")][0]
    put(ws, r, 1,
        "STATEMENT: the week breaks even at a landed cost of $%.2f per legging unit, "
        "and the leggings actually cost $%.2f blended - %.0f%% over. ($%.2f total net "
        "revenue - $%.2f processing fees USED ($%.2f actual: $%.2f known + $%.2f on the "
        "settled legs of the 5 split/unsettled orders; + $%.2f MODELED estimate, F-01) "
        "- $%.2f Meta spend = $%.2f, over %d legging units.) The $%.2f row above is the "
        "flattering one: it charges only the spend that per-result attribution assigns "
        "and forgets the $%.2f that still left the bank. To clear the SPEC 5 25%% "
        "threshold, landed cost must be at or below $%.2f per legging unit against full "
        "spend - below the $6.99 the garment itself costs, so it is not reachable by "
        "sourcing."
        % (full["be0"], blended, 100.0 * (blended - full["be0"]) / full["be0"],
           rev, fees, s.get("processing_fees_actual_total", 0.0),
           s["processing_fees_known"],
           s["processing_fees_known_partial_on_tbd_orders"],
           s.get("processing_fees_modeled_total", 0.0),
           s["total_meta_spend"], full["pool"], units,
           weeks[0]["be0"], s["marketing_spend_unallocated"], full["be25"]),
        font=F_BOLD, wrap=True)
    ws.merge_cells(start_row=r, start_column=1, end_row=r + 1, end_column=8)
    ws.row_dimensions[r].height = 30
    r += 3

    # ---- per order
    put(ws, r, 1, "PER ORDER", font=F_SECT, fill=FILL_SECT)
    for c in range(2, 9):
        put(ws, r, c, None, fill=FILL_SECT)
    r += 1
    header_row(ws, ["Order", "Channel", "Legging units", "Total net revenue",
                    "Processing fee USED", "Marketing cost", "Pool", "BE(0) / unit",
                    "ACTUAL landed / unit", "Gap (BE0 - actual)",
                    "Profit ceiling", "Unsourced units?"], row=r)
    hdr2 = r
    r += 1
    # FORMULA SWEEP: every numeric cell below is a formula pulling the order's row
    # off Order Detail (INDEX/MATCH on the order name) or Line Item Detail, so this
    # table can never drift from the sheets it summarizes.
    for i, x in enumerate(rows):
        band = FILL_BAND if i % 2 else None

        def od(col):
            return ("INDEX({o}${c}$2:${c}$46,MATCH($A{r},{o}$A$2:$A$46,0))"
                    .format(o=Q_ORD, c=col, r=r))

        put(ws, r, 1, x["order"], font=F_BOLD, fill=band, border=B_ALL)
        put(ws, r, 2, "=%s" % od("F"), fill=band, border=B_ALL)
        put(ws, r, 3, "=%s" % od("N"), fmt=NUM, fill=band, border=B_ALL,
            align="center")
        put(ws, r, 4, "=%s" % od("S"), fmt=MONEY, fill=band, border=B_ALL)
        put(ws, r, 5, "=%s" % od("X"), fmt=MONEY, fill=band, border=B_ALL)
        put(ws, r, 6, "=%s" % od("Y"), fmt=MONEY, fill=band, border=B_ALL)
        put(ws, r, 7,
            '=IF(ISNUMBER($F{r}),ROUND($D{r}-$E{r}-$F{r},2),"{t}")'.format(r=r, t=TBD),
            fmt=MONEY, fill=band, border=B_ALL)
        put(ws, r, 8,
            '=IF(OR($C{r}=0,NOT(ISNUMBER($G{r}))),"n/a",ROUND($G{r}/$C{r},2))'
            .format(r=r), fmt=MONEY, font=F_BOLD, fill=band, border=B_ALL,
            align="center")
        put(ws, r, 9,
            '=IF($C{r}=0,"n/a",IFERROR(INDEX({tl},MATCH($C{r},{tu},0)),"{t}"))'
            .format(r=r, tl=TIER_LANDED_RNG, tu=TIER_UNITS_RNG, t=TBD),
            fmt=MONEY, fill=band, border=B_ALL, align="center")
        put(ws, r, 10,
            '=IF(AND(ISNUMBER($H{r}),ISNUMBER($I{r})),ROUND($H{r}-$I{r},2),"n/a")'
            .format(r=r), fmt=MONEY, font=F_BOLD, fill=band, border=B_ALL,
            align="center")
        # Profit ceiling = pool - COGS ALREADY KNOWN on the order (the SUMIF skips
        # TBD text). A ceiling, not a profit: outbound shipping and any unsourced
        # unit are held at $0.
        put(ws, r, 11,
            '=IF(ISNUMBER($G{r}),ROUND($G{r}-SUMIF({li}$A$2:$A$89,$A{r},'
            '{li}$O$2:$O$89),2),"{t}")'.format(r=r, li=Q_LI, t=TBD),
            fmt=MONEY, font=F_BOLD, fill=band, border=B_ALL, align="center")
        put(ws, r, 12,
            '=IF(COUNTIFS({li}$A$2:$A$89,$A{r},{li}$O$2:$O$89,"{t}")>0,'
            '"+unsourced at $0","")'.format(r=r, li=Q_LI, t=TBD),
            fill=band, border=B_ALL, align="center")
        r += 1
    last = r - 1
    profit_cf(ws, "H%d:H%d" % (hdr2 + 1, last), "$H$%d" % (hdr2 + 1))
    profit_cf(ws, "J%d:J%d" % (hdr2 + 1, last), "$J$%d" % (hdr2 + 1))
    put(ws, last + 1, 1,
        "ACTUAL is the landed cost the ladder assigns that order (tier chosen by its "
        "legging count). GAP = BE(0) - ACTUAL; negative means the order loses that much "
        "per legging unit. PROFIT CEILING = pool - the COGS already known on the order, "
        "with outbound shipping and any unsourced unit held at $0 - so it is an UPPER "
        "bound on the order's result, never the result itself. '+unsourced at $0' marks "
        "an order that also carries a physical unit with no supplier price, whose real "
        "result is worse still. The fee column is the fee USED (actual + modeled "
        "ESTIMATE, F-01) - 5 orders contain a modeled leg.", font=F_NOTE, wrap=True)
    ws.merge_cells(start_row=last + 1, start_column=1, end_row=last + 2, end_column=12)
    ws.row_dimensions[last + 1].height = 28
    r += 2
    r += 1

    # ---- risk register
    put(ws, r, 1, "VERDICT-FLIP RISK REGISTER (SPEC 5 guardrail)", font=F_SECT,
        fill=FILL_SECT)
    for c in range(2, 9):
        put(ws, r, c, None, fill=FILL_SECT)
    r += 1
    put(ws, r, 1,
        "The guardrail is currently INVERTED for these orders: a knowable verdict is "
        "being withheld, not a false green shown. Nothing below changes what renders "
        "today - every order is Pending inputs - it is what the data already entails.",
        font=F_NOTE, wrap=True)
    ws.merge_cells(start_row=r, start_column=1, end_row=r, end_column=8)
    r += 1

    neg = [x for x in rows if x["pool"] is not None and x["pool"] < 0]
    gift = [x for x in rows if x["attribution"] == "Seeding/Gifted"]
    never = [x for x in rows if x["be25"] is not None and x["be25"] < 0
             and x not in neg and x not in gift]
    impl = [x for x in rows if x["be25"] is not None and 0 <= x["be25"] < 8
            and x not in gift]
    noleg = [x for x in rows if x["legging_units"] == 0]
    reg = [
        ("Certainly unprofitable at ANY non-negative COGS",
         ", ".join("%s (%.2f/unit)" % (x["order"], x["be0"]) for x in neg),
         "Revenue minus fees minus assigned ad cost is already negative before a single "
         "dollar of goods."),
        ("Certainly unprofitable - zero-revenue gifts",
         ", ".join(x["order"] for x in gift),
         "Pool is exactly $0.00, so net profit = -COGS with certainty. %d legging units "
         "of pure cost." % sum(x["legging_units"] for x in gift)),
        ("Can never clear the 25% threshold",
         ", ".join("%s (needs <= %.2f)" % (x["order"], x["be25"]) for x in never),
         "Mathematically impossible at any non-negative landed cost."),
        ("Green only at an implausible landed cost",
         ", ".join("%s (%.2f)" % (x["order"], x["be25"]) for x in impl),
         "Clears 25% only below the stated landed cost per legging unit."),
        ("Break-even undefined - zero legging units",
         ", ".join(x["order"] for x in noleg),
         "Filling the supplier ladder will NOT unblock these. They are gated on "
         "non_legging_cogs plus a marketing TBD that nothing in this dataset resolves."),
    ]
    header_row(ws, ["Category", "Orders", "Why", "", "", "", "", ""], row=r)
    r += 1
    for i, (cat, orders_s, why) in enumerate(reg):
        band = FILL_BAND if i % 2 else None
        put(ws, r, 1, cat, font=F_BOLD, fill=band, border=B_ALL, wrap=True)
        put(ws, r, 2, orders_s or "-", fill=band, border=B_ALL, wrap=True)
        put(ws, r, 3, why, font=F_NOTE, fill=band, border=B_ALL, wrap=True)
        ws.merge_cells(start_row=r, start_column=3, end_row=r, end_column=8)
        ws.row_dimensions[r].height = 34
        r += 1
    r += 1
    put(ws, r, 1,
        "The only comfortably-green candidates in the week are the organic orders - and "
        "every one of them is green ONLY because marketing is booked at a hard $0.00 by "
        "rule, in a week where $%.2f of real spend is deliberately unallocated. That "
        "assumption is now flagged per order in Order Detail column AK "
        "(marketing cost basis: measured vs rule)."
        % s["marketing_spend_unallocated"], font=F_NOTE, wrap=True)
    ws.merge_cells(start_row=r, start_column=1, end_row=r + 1, end_column=8)
    return ws


# ==============================================================================
#  build / verify
# ==============================================================================
def build(pnl_path, cogs_path, out_path, rates_path=None):
    global TX_LAST
    pnl = json.load(open(pnl_path, encoding="utf-8"))
    cogs = json.load(open(cogs_path, encoding="utf-8"))
    rates = json.load(open(rates_path or P("config", "payment_rates.json"),
                           encoding="utf-8"))
    TX_LAST = 1 + len(pnl["transactions"])

    camp_key = {}
    for c in pnl["campaigns"]:
        camp_key[c["campaign_id"]] = "C-" + c["campaign_id"][-6:]

    sku_codes = {}
    for l in pnl["line_items"]:
        if l.get("sku"):
            sku_codes.setdefault(l["title"], l["sku"])

    wb = Workbook()
    wb.active.title = SH_SUM
    build_tiers(wb, cogs, pnl)          # first: it owns the COGS input cells
    build_rates(wb, rates, pnl)         # second: it owns the fee-model input cells
    build_transactions(wb, pnl)
    build_orders(wb, pnl, camp_key, cogs)
    build_lines(wb, pnl, camp_key)
    build_skus(wb, pnl, sku_codes)
    build_campaigns(wb, pnl, camp_key, cogs)
    build_summary(wb, pnl, cogs)
    build_assumptions(wb, pnl, cogs)
    order = [SH_SUM, SH_ORD, SH_LI, SH_TX, SH_SKU, SH_CAMP, SH_RATES, SH_TIER, SH_ASM]
    wb._sheets = [wb[n] for n in order]
    wb.properties.title = "Celeste Weekly P&L 2026-08-22 to 2026-08-30"
    wb.save(out_path)
    return out_path


def verify(path, expect_orders=45, expect_lines=88, quiet=False):
    """Reopen the saved file and assert the structure actually landed."""
    results = []

    def chk(name, cond, detail=""):
        results.append((name, bool(cond), detail))

    wb = load_workbook(path)  # formulas as strings
    want = [SH_SUM, SH_ORD, SH_LI, SH_TX, SH_SKU, SH_CAMP, SH_RATES, SH_TIER, SH_ASM]
    chk("all 9 sheets exist with the right names", wb.sheetnames == want,
        "got %s" % wb.sheetnames)

    ws = wb[SH_ORD]
    n_ord = sum(1 for r in range(2, ws.max_row + 1) if ws.cell(r, 1).value)
    chk("Order Detail row count == %d orders" % expect_orders, n_ord == expect_orders,
        "got %d (max_row=%d)" % (n_ord, ws.max_row))

    wl = wb[SH_LI]
    n_li = sum(1 for r in range(2, wl.max_row + 1) if wl.cell(r, 1).value)
    chk("Line Item Detail row count == %d line items" % expect_lines,
        n_li == expect_lines, "got %d (max_row=%d)" % (n_li, wl.max_row))

    def isf(c):
        v = c.value
        return isinstance(v, str) and v.startswith("=")

    # ---- EXPANDED TIER SCHEMA (COGS pass 2026-08-30) ----------------------
    wt = wb[SH_TIER]
    GC, SC, IC, XC, FC, CC = (cl(TC_GOODS), cl(TC_SHIP), cl(TC_IMPORT), cl(TC_TAX),
                              cl(TC_FEE), cl(TC_CREDIT))
    HC, AC, VC, KC, LC = (cl(TC_CHECK), cl(TC_ACTUAL), cl(TC_VAR), cl(TC_VALID),
                          cl(TC_LANDED))

    chk("tier sheet carries all six quoted components as input columns "
        "(goods, shipping, import, sales tax, payment fee, credit)",
        all(wt.cell(T_TIER_HDR, c).value for c in
            (TC_GOODS, TC_SHIP, TC_IMPORT, TC_TAX, TC_FEE, TC_CREDIT)),
        "headers: %s" % [wt.cell(T_TIER_HDR, c).value for c in
                         (TC_GOODS, TC_SHIP, TC_IMPORT, TC_TAX, TC_FEE, TC_CREDIT)])

    comp_cells = [wt.cell(r, c) for r in T_TIER_ROWS
                  for c in (TC_GOODS, TC_SHIP, TC_IMPORT, TC_TAX, TC_FEE, TC_CREDIT,
                            TC_ACTUAL)]
    chk("all 21 ladder component cells are typed VALUES, not formulas (they are inputs)",
        all(isinstance(c.value, (int, float)) for c in comp_cells),
        "non-numeric: %s" % [c.coordinate for c in comp_cells
                             if not isinstance(c.value, (int, float))])

    tier_check = [wt.cell(r, TC_CHECK) for r in T_TIER_ROWS]
    chk("'Total paid (check)' is a FORMULA summing all six components, never typed",
        all(isf(c) for c in tier_check)
        and all(("SUM($%s%d:$%s%d)" % (GC, r, CC, r)) in wt.cell(r, TC_CHECK).value
                for r in T_TIER_ROWS),
        "; ".join(str(c.value) for c in tier_check))

    tier_landed = [wt.cell(r, TC_LANDED) for r in T_TIER_ROWS]
    chk("LANDED COST / UNIT is a FORMULA over the goods/shipping/import/payment-fee "
        "input cells",
        all(isf(c) for c in tier_landed)
        and all(all(("$%s%d" % (cl(bc), r)) in wt.cell(r, TC_LANDED).value
                    for bc in TC_BASIS_COLS) for r in T_TIER_ROWS),
        "; ".join(str(c.value) for c in tier_landed))
    chk("LANDED COST / UNIT formula EXCLUDES sales tax and the promo credit "
        "(the stated DEFAULT basis)",
        all(("$%s%d" % (XC, r)) not in wt.cell(r, TC_LANDED).value
            and ("$%s%d" % (CC, r)) not in wt.cell(r, TC_LANDED).value
            for r in T_TIER_ROWS))

    # The reconciliation the sheet asserts in Excel, asserted here in Python too.
    recon = []
    for r in T_TIER_ROWS:
        comps = sum(wt.cell(r, c).value for c in
                    (TC_GOODS, TC_SHIP, TC_IMPORT, TC_TAX, TC_FEE, TC_CREDIT))
        recon.append((wt.cell(r, TC_UNITS).value, round(comps, 2),
                      round(wt.cell(r, TC_ACTUAL).value, 2)))
    chk("each tier's six components reconcile to the operator's checkout total "
        "to the cent",
        all(abs(a - b) < 0.005 for _, a, b in recon),
        "; ".join("%du: sum %.2f vs quoted %.2f" % x for x in recon))

    chk("landed cost per unit evaluates to the config ladder "
        "(1u $18.36 / 2u $15.87 / 5u $14.02)",
        all(abs(sum(wt.cell(r, c).value for c in TC_BASIS_COLS)
                / wt.cell(r, TC_UNITS).value - want) < 0.005
            for r, want in zip(T_TIER_ROWS, (18.36, 15.87, 14.02))))

    chk("per-tier VALIDATION cells are formulas that fire loudly on a mismatch",
        all(isf(wt.cell(r, TC_VALID)) and "MISMATCH" in wt.cell(r, TC_VALID).value
            and isf(wt.cell(r, TC_VAR)) for r in T_TIER_ROWS))
    vcell = wt.cell(T_VALID, 1)
    chk("sheet-level validation cell is a formula over all three variance cells and "
        "says so loudly when it disagrees",
        isf(vcell) and all(("$%s$%d" % (VC, r)) in vcell.value for r in T_TIER_ROWS)
        and "DOES NOT RECONCILE" in vcell.value and "VALIDATED" in vcell.value,
        str(vcell.value)[:120])

    sens_cells = [wt.cell(r, c) for r in T_SENS_ROWS for c in range(3, 8)]
    chk("all %d alternate-basis cells are FORMULAS, never typed constants"
        % len(sens_cells),
        all(isf(c) for c in sens_cells),
        "typed: %s" % [c.coordinate for c in sens_cells if not isf(c)])
    chk("alternate-basis rows cover every basis named in "
        "config/cogs.json landed_cost_sensitivity",
        len(T_SENS_ROWS) == 5
        and all(wt.cell(r, 1).value for r in T_SENS_ROWS))
    chk("the DEFAULT alternate-basis row points AT the live landed-cost cells "
        "(cannot drift from what the workbook uses)",
        all(wt.cell(T_SENS_DEFAULT, 3 + i).value == "=$%s$%d" % (LC, tr)
            for i, tr in enumerate(T_TIER_ROWS)),
        "; ".join(str(wt.cell(T_SENS_DEFAULT, 3 + i).value) for i in range(3)))
    chk("the sales-tax and promo-credit alternates are present and reference the "
        "excluded component cells",
        any(("$%s$%d" % (XC, T_TIER_ROWS[0])) in str(wt.cell(r, 3).value)
            for r in T_SENS_ROWS)
        and any(("$%s$%d" % (HC, T_TIER_ROWS[0])) in str(wt.cell(r, 3).value)
                for r in T_SENS_ROWS))

    chk("Supplier non-legging + outbound resolver cells are formulas",
        all(isf(wt.cell(r, 3)) for r in T_NL_ROWS) and isf(wt.cell(T_SHIP_ROW, 3)))

    li_landed = [wl.cell(r, L_LANDED) for r in range(2, 2 + expect_lines)]
    li_cogs = [wl.cell(r, L_COGS) for r in range(2, 2 + expect_lines)]
    chk("all %d line-item landed-cost cells are formulas" % expect_lines,
        all(isf(c) for c in li_landed))
    chk("line-item landed-cost formulas REFERENCE the Supplier Cost Tiers cells",
        all(SH_TIER in c.value for c in li_landed),
        "sample: %s" % li_landed[0].value)
    chk("all %d line-item COGS cells are formulas" % expect_lines,
        all(isf(c) for c in li_cogs))

    o_cogs = [ws.cell(r, O_COGS) for r in range(2, 2 + expect_orders)]
    o_np = [ws.cell(r, O_NP) for r in range(2, 2 + expect_orders)]
    o_mkt = [ws.cell(r, O_MKT) for r in range(2, 2 + expect_orders)]
    chk("all %d order COGS cells are formulas rolling up Line Item Detail" % expect_orders,
        all(isf(c) and SH_LI in c.value for c in o_cogs))
    chk("all %d order net-profit cells are formulas" % expect_orders,
        all(isf(c) for c in o_np))
    chk("order outbound-shipping cells point at the Supplier Cost Tiers input",
        all(isf(ws.cell(r, O_OUT)) and SH_TIER in ws.cell(r, O_OUT).value
            for r in range(2, 2 + expect_orders)))
    chk("order marketing cells are formulas into Campaign Summary cost per result",
        all(isf(c) and SH_CAMP in c.value for c in o_mkt))

    # ---- FEE PASS: Payment Rates + Transactions wiring ---------------------
    wr = wb[SH_RATES]
    n_card = sum(1 for r in range(PR_CARD_FIRST, PR_CARD_LAST + 1)
                 if wr.cell(r, 1).value)
    chk("Payment Rates carries all 14 card families with rate + flat as typed INPUT "
        "values", n_card == 14 and all(
            isinstance(wr.cell(r, 2).value, (int, float))
            and isinstance(wr.cell(r, 3).value, (int, float))
            for r in range(PR_CARD_FIRST, PR_CARD_LAST + 1)),
        "families: %d" % n_card)
    chk("Payment Rates carries the 6-family observed era table with before-cutoff "
        "rate + flat as INPUT values",
        all(wr.cell(r, 1).value
            and isinstance(wr.cell(r, 2).value, (int, float))
            and isinstance(wr.cell(r, 3).value, (int, float))
            for r in range(PR_OBS_FIRST, PR_OBS_LAST + 1)))
    chk("the era flip is on the sheet: domestic before 2.9% / on-after 2.5%",
        abs(wr.cell(PR_OBS_FIRST, 2).value - 0.029) < 1e-9
        and abs(wr.cell(PR_OBS_FIRST, 4).value - 0.025) < 1e-9)
    chk("the derived era cutoff is a visible INPUT cell holding the ISO timestamp",
        wr.cell(PR_CUTOFF_ROW, 2).value == "2026-08-29T05:09:38Z",
        repr(wr.cell(PR_CUTOFF_ROW, 2).value))
    rates_text = " ".join(str(c.value) for row in wr.iter_rows() for c in row
                          if c.value is not None)
    chk("Payment Rates names the card-vs-observed mismatches incl. the 1.5% FX fee "
        "absent from the card",
        "foreign-exchange fee" in rates_text or "foreign_exchange_fee" in rates_text)

    wx = wb[SH_TX]
    n_tx = sum(1 for r in range(2, wx.max_row + 1)
               if wx.cell(r, 1).value and str(wx.cell(r, 1).value).startswith("#"))
    chk("Transactions carries one row per SUCCESS captured leg (41)", n_tx == 41,
        "got %d" % n_tx)
    tx_first, tx_last_row = 2, 1 + n_tx
    chk("no AUTHORIZATION legs on the Transactions sheet",
        all(wx.cell(r, X_KIND).value in ("SALE", "CAPTURE")
            for r in range(tx_first, tx_last_row + 1)))
    # every derived Transactions column is a formula on every row
    for col, name in ((X_ERA, "era flag"), (X_MRATE, "modeled rate"),
                      (X_MFLAT, "modeled flat"), (X_MFEE, "modeled fee"),
                      (X_VAR, "variance"), (X_USED, "fee used"), (X_BASIS, "basis")):
        chk("all %d Transactions '%s' cells are FORMULAS" % (n_tx, name),
            all(isf(wx.cell(r, col)) for r in range(tx_first, tx_last_row + 1)))
    chk("Transactions era formula compares processedAt against the Payment Rates "
        "cutoff cell",
        all(SH_RATES in wx.cell(r, X_ERA).value
            and ("$%s%d" % (cl(X_PROC), r)) in wx.cell(r, X_ERA).value
            for r in range(tx_first, tx_last_row + 1)))
    chk("Transactions modeled rate/flat are era lookups into the Payment Rates "
        "observed table (INDEX/MATCH on the family)",
        all(SH_RATES in wx.cell(r, X_MRATE).value
            and "MATCH" in wx.cell(r, X_MRATE).value
            and SH_RATES in wx.cell(r, X_MFLAT).value
            for r in range(tx_first, tx_last_row + 1)))
    chk("Transactions modeled fee formula is ROUND(rate*amount,2)+flat (the engine's "
        "exact rounding)",
        all("ROUND(ROUND($%s%d*$%s%d,2)+$%s%d,2)" % (cl(X_MRATE), r, cl(X_AMT), r,
                                                     cl(X_MFLAT), r)
            in wx.cell(r, X_MFEE).value
            for r in range(tx_first, tx_last_row + 1)),
        "sample: %s" % wx.cell(tx_first, X_MFEE).value)
    chk("Transactions fee-used formula prefers the actual and falls back to the model",
        all(wx.cell(r, X_USED).value ==
            "=IF(ISNUMBER($%s%d),$%s%d,$%s%d)" % (cl(X_AFEE), r, cl(X_AFEE), r,
                                                  cl(X_MFEE), r)
            for r in range(tx_first, tx_last_row + 1)))
    n_nofee = sum(1 for r in range(tx_first, tx_last_row + 1)
                  if not isinstance(wx.cell(r, X_AFEE).value, (int, float)))
    chk("exactly 5 legs carry no actual fee record (the modeled ESTIMATE set)",
        n_nofee == 5, "got %d" % n_nofee)

    # Order Detail is wired INTO Transactions: fee used, actual portion, basis
    chk("all %d order processing-fee cells are SUMIFs over the Transactions FEE USED "
        "column (never TBD, never typed)" % expect_orders,
        all(isf(ws.cell(r, O_FEE)) and SH_TX in ws.cell(r, O_FEE).value
            and ("$%s$" % cl(X_USED)) in ws.cell(r, O_FEE).value
            for r in range(2, 2 + expect_orders)),
        "sample: %s" % ws.cell(2, O_FEE).value)
    chk("order actual-fee-portion cells (AJ) are SUMIFs over the Transactions actual "
        "column",
        all(isf(ws.cell(r, O_FEEKNOWN)) and SH_TX in ws.cell(r, O_FEEKNOWN).value
            for r in range(2, 2 + expect_orders)))
    chk("order fee-basis cells (AL) are formulas classifying actual / MODELED / MIXED",
        all(isf(ws.cell(r, O_FEEBASIS)) and "MODELED" in ws.cell(r, O_FEEBASIS).value
            for r in range(2, 2 + expect_orders)))
    chk("the fee blocker is gone from the Blockers formula (COGS / marketing / "
        "outbound only)",
        all("processing fee" not in str(ws.cell(r, O_BLOCK).value)
            for r in range(2, 2 + expect_orders)))
    li_first_cells = [wl.cell(r, L_FIRST) for r in range(2, 2 + expect_lines)]
    chk("Line Item Detail first-line flags are running COUNTIFS formulas (drive the "
        "SKU distinct-order count)",
        all(isf(c) and "COUNTIFS" in c.value for c in li_first_cells))

    # ---- repair-pass assertions -------------------------------------------
    chk("no label cell was saved as a broken formula (leading '= ')",
        not [c for sh in wb for row in sh.iter_rows() for c in row
             if c.data_type == "f" and isinstance(c.value, str)
             and c.value[1:2].isspace()])
    chk("Order Detail carries the repair + fee-pass columns (shipping discount, "
        "physical units, actual fee portion, marketing basis, fee basis)",
        all(ws.cell(1, col).value for col in
            (O_SHIPDISC, O_PHYS, O_FEEKNOWN, O_MKTBASIS, O_FEEBASIS)),
        "headers: %s" % [ws.cell(1, c).value for c in
                         (O_SHIPDISC, O_PHYS, O_FEEKNOWN, O_MKTBASIS, O_FEEBASIS)])
    chk("shipping charged column reflects the POST-discount figure "
        "(sum == $181.59, not $191.39)",
        abs(sum(ws.cell(r, O_SHIP).value or 0
                for r in range(2, 2 + expect_orders)) - 181.59) < 0.005)
    chk("shipping discounts are booked in their own column, never as product discounts",
        abs(sum(ws.cell(r, O_SHIPDISC).value or 0
                for r in range(2, 2 + expect_orders)) - 9.80) < 0.005)
    # FORMULA SWEEP: gross / discounts / units / legging / physical / charged are now
    # formulas over Line Item Detail (their numeric agreement with the engine -
    # including the $1,145.02 net-product-revenue identity - is proven live by
    # build/verify_formulas.py, which evaluates them with an Excel engine).
    chk("order gross-revenue and discount cells are SUMIF formulas over Line Item "
        "Detail (formula sweep)",
        all(isf(ws.cell(r, c)) and SH_LI in ws.cell(r, c).value
            for r in range(2, 2 + expect_orders) for c in (O_GROSS, O_DISC)))
    chk("order units / legging-units / physical-units cells are formulas over Line "
        "Item Detail (formula sweep)",
        all(isf(ws.cell(r, c)) for r in range(2, 2 + expect_orders)
            for c in (O_UNITS, O_LEG, O_PHYS)))
    chk("order legging/physical unit formulas subtract against the STEP-2 type-name "
        "cells on Supplier Cost Tiers",
        all(SH_TIER in ws.cell(r, O_LEG).value and SH_TIER in ws.cell(r, O_PHYS).value
            for r in range(2, 2 + expect_orders)))
    chk("order total-charged cells are formulas (= total net revenue + tax)",
        all(isf(ws.cell(r, O_CHARGED)) for r in range(2, 2 + expect_orders)))
    chk("marketing %-of-revenue uses TOTAL net revenue, not product revenue only",
        all(("$%s" % cl(O_TOTREV)) in ws.cell(r, O_MKTPCT).value
            for r in range(2, 2 + expect_orders)))
    chk("outbound shipping formula honours the per-order / per-unit basis input",
        all(("$B$%d" % T_BASIS_ROW) in ws.cell(r, O_OUT).value
            for r in range(2, 2 + expect_orders)))
    wsm = wb[SH_SUM]
    aov = [wsm.cell(r, 2).value for r in range(1, wsm.max_row + 1)
           if isinstance(wsm.cell(r, 1).value, str)
           and wsm.cell(r, 1).value.startswith("AOV")]
    chk("AOV formula averages TOTAL NET REVENUE (col S), never the tax-inclusive "
        "charge (col AD)",
        len(aov) == 1 and "$S$" in aov[0] and "$AD$" not in aov[0], str(aov))
    wsa = wb[SH_ASM]
    asm_text = " ".join(str(c.value) for row in wsa.iter_rows() for c in row
                        if c.value is not None)
    chk("Assumptions sheet carries the break-even table",
        "BREAK-EVEN LANDED COST PER LEGGING UNIT" in asm_text
        and "VERDICT-FLIP RISK REGISTER" in asm_text
        and "breaks even at a landed cost" in asm_text)
    chk("Assumptions sheet logs every repair (R-01..R-08) and the new flags D-07..D-09",
        all(("R-0%d" % i) in asm_text for i in range(1, 9))
        and all(("D-0%d" % i) in asm_text for i in (7, 8, 9)))
    chk("Assumptions sheet logs the COGS-integration repairs R-09..R-12 and the two "
        "confirmed-but-unfixed findings D-10, D-11",
        all(x in asm_text for x in ("R-09", "R-10", "R-11", "R-12", "D-10", "D-11")))
    chk("Assumptions log states the $958.30 vs $995.02 order-level/line-level COGS gap",
        "958.30" in asm_text and "995.02" in asm_text and "36.72" in asm_text)
    chk("Assumptions log states the $51.25 fee floor and why $42.98 flatters the week",
        "51.25" in asm_text and "42.98" in asm_text and "8.27" in asm_text
        and "flatter" in asm_text.lower())

    # ---- COGS-pass narration assertions -----------------------------------
    chk("Assumptions log records the ladder's PROVENANCE (operator screenshots, "
        "CAPTCHA-blocked page)",
        "C-01" in asm_text and "screenshot" in asm_text.lower()
        and "CAPTCHA" in asm_text)
    chk("Assumptions log records the BASIS DECISION and why sales tax and the promo "
        "credit are excluded",
        "C-02" in asm_text and "resale exemption" in asm_text
        and "promotional credit" in asm_text and "import charges" in asm_text)
    chk("Assumptions log records the FLAT UNIT PRICE finding (no volume price break)",
        "C-03" in asm_text and "NO VOLUME PRICE BREAK" in asm_text.upper()
        and "6.99" in asm_text)
    chk("Assumptions log records the per-order-vs-blended TIER CAVEAT",
        "C-04" in asm_text and "blended" in asm_text.lower()
        and "AliExpress" in asm_text)
    chk("Assumptions log records the 5 orders still COGS-TBD, by name",
        "C-05" in asm_text
        and all(o in asm_text for o in ("#1062", "#1070", "#1072", "#1077", "#1078")))
    chk("Assumptions log no longer narrates T-01 as BLOCKED",
        "T-01" in asm_text and "RESOLVED" in asm_text
        and "is not fetched" not in asm_text)
    chk("Assumptions log marks the old 2-term landed formula as SUPERSEDED",
        "SUPERSEDED" in asm_text and "unit_price + (shipping_total / units)" in asm_text)

    sum_text = " ".join(str(c.value) for row in wb[SH_SUM].iter_rows() for c in row
                        if c.value is not None)
    chk("Summary banner no longer claims the COGS ladder is unresolved",
        "COGS LADDER NOT RESOLVED" not in sum_text
        and "COGS LADDER RESOLVED" in sum_text)
    chk("Summary carries the PROFIT CEILING block, labelled as an upper bound and "
        "explicitly NOT net profit",
        "PROFIT CEILING" in sum_text and "UPPER bound" in sum_text
        and "NOT net profit" in sum_text
        and "What the ceiling EXCLUDES" in sum_text)
    chk("Summary is honest that net profit is STILL blocked (outbound shipping + the "
        "unsourced non-legging units)",
        "NET PROFIT IS STILL TBD" in sum_text and "outbound shipping" in sum_text)
    chk("tier sheet no longer titles itself 'THE ONLY BLOCKED INPUT'",
        "THE ONLY BLOCKED INPUT" not in " ".join(
            str(c.value) for row in wt.iter_rows() for c in row if c.value is not None))

    chk("line-item landed-cost formulas point at the NEW landed-cost column (%s), "
        "not the old column E" % LC,
        all(("$%s$%d" % (LC, T_TIER_ROWS[0])) in wl.cell(r, L_LANDED).value
            for r in range(2, 2 + expect_lines)),
        "sample: %s" % wl.cell(2, L_LANDED).value)

    wsu = wb[SH_SKU]
    chk("SKU Summary money cells are formulas",
        all(isf(wsu.cell(r, c)) for r in range(2, 10)
            for c in (S_UNITS, S_GROSS, S_NET, S_COGS, S_MKT, S_NP, S_MARGIN)))
    chk("SKU Summary distinct-order counts are COUNTIFS formulas off the first-line "
        "flag (formula sweep - was a typed value)",
        all(isf(wsu.cell(r, S_ORDERS)) and "COUNTIFS" in wsu.cell(r, S_ORDERS).value
            for r in range(2, 10)))
    wc = wb[SH_CAMP]
    chk("Campaign Summary derived cells are formulas",
        all(isf(wc.cell(r, c)) for r in range(2, 5)
            for c in (K_CPR, K_ORDERS, K_REV, K_ROAS_S, K_ROAS_M, K_COGS, K_NP)))
    wsm = wb[SH_SUM]
    n_sum_f = sum(1 for row in wsm.iter_rows(min_col=2, max_col=2) for c in row if isf(c))
    chk("Summary sheet is formula-driven (>= 25 formula cells)", n_sum_f >= 25,
        "got %d" % n_sum_f)

    chk("freeze panes set on every sheet",
        all(wb[n].freeze_panes for n in want),
        ", ".join("%s=%s" % (n, wb[n].freeze_panes) for n in want))
    chk("autofilter set on the detail sheets",
        all(wb[n].auto_filter.ref for n in (SH_ORD, SH_LI, SH_TX, SH_SKU, SH_CAMP)))
    chk("Assumptions log carries the fee-pass rows: F-01 authorization, F-02 cutoff "
        "derivation, F-03 unknown-family caveat, F-04 FX finding, T-04 resolved",
        all(x in asm_text for x in ("F-01", "F-02", "F-03", "F-04"))
        and "OPERATOR AUTHORIZATION TO MODEL FEES" in asm_text
        and "2026-08-29T05:09:38Z" in asm_text
        and "RESOLVED - MODELED" in asm_text
        and "57.08" in asm_text and "5.83" in asm_text)
    chk("conditional formatting present on Order Detail net profit",
        len(list(wb[SH_ORD].conditional_formatting)) >= 3)
    chk("currency number format applied to money cells",
        ws.cell(2, O_GROSS).number_format == MONEY
        and ws.cell(2, O_NP).number_format == MONEY)
    chk("percent number format applied to margin cells",
        ws.cell(2, O_MARGIN).number_format == PCT)

    if not quiet:
        print("\nVERIFICATION - %s" % path)
        print("-" * 96)
        for name, ok, detail in results:
            print("  [%s] %s%s" % ("PASS" if ok else "FAIL", name,
                                   ("   -> " + detail) if (detail and not ok) else ""))
        print("-" * 96)
        print("  %d/%d assertions passed" % (sum(1 for _, o, _ in results if o),
                                             len(results)))
    return results


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--pnl", default=P("data", "pnl.json"))
    ap.add_argument("--cogs", default=P("config", "cogs.json"))
    ap.add_argument("--rates", default=P("config", "payment_rates.json"))
    ap.add_argument("--out", default=DEFAULT_OUT)
    ap.add_argument("--no-verify", action="store_true")
    a = ap.parse_args()
    out = build(a.pnl, a.cogs, a.out, a.rates)
    print("workbook written: %s" % out)
    if not a.no_verify:
        res = verify(out)
        if not all(ok for _, ok, _ in res):
            sys.exit(1)


if __name__ == "__main__":
    main()
