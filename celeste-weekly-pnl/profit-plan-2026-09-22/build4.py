"""Build the Celeste Profit Plan workbook. Usage: python build4.py <data_dir> <out.xlsx>"""
import json, re, sys, os
from collections import defaultdict
from datetime import datetime, date, timedelta
import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.formatting.rule import FormulaRule
from openpyxl.worksheet.datavalidation import DataValidation
from openpyxl.workbook.defined_name import DefinedName
from openpyxl.utils import get_column_letter as CL

D, OUT = sys.argv[1], sys.argv[2]
P = json.load(open(os.path.join(D, "prepared.json"), encoding="utf-8"))
ORDERS = sorted(P["orders"], key=lambda o: o["number"]); ALI = P["alibaba"]; AE = P["aliexpress"]; SC = P["shopcamp"]; SS = P["sessions"]; M = P["meta"]
TODAY = date(2026, 9, 21); START = date(2026, 8, 22)
DAYS = [(START + timedelta(days=i)) for i in range((TODAY - START).days + 1)]
ds = lambda d: d.strftime("%Y-%m-%d")

F = "Arial"; NAVY = "1B2A41"; NAVY2 = "2F3E5A"; ROSE = "B83B5E"; ROSE_L = "FBEAF0"; BG = "F3F5F8"; LINE = "D5DAE1"
TXT = "1F2933"; MUTED = "6B7280"; INFILL = "FFF2B3"; BLUE = "0000FF"; GRN = "1E7B4A"; GRN_L = "D8F0E2"; RED = "B03A2E"; RED_L = "F9DCD8"
AMB = "8A5A00"; AMB_L = "FCEBC7"; WHITE = "FFFFFF"; GRAY_L = "E9ECF1"; LINKC = "0563C1"
thin = Side(style="thin", color=LINE); BOX = Border(left=thin, right=thin, top=thin, bottom=thin)
fill = lambda c: PatternFill("solid", start_color=c, end_color=c)
MONEY = "$#,##0.00;[Red]-$#,##0.00"; MONEY0 = "$#,##0;[Red]-$#,##0"; MONEYD = "$#,##0.00;-$#,##0.00;-"
wb = openpyxl.Workbook()


from openpyxl.worksheet.hyperlink import Hyperlink


def put(ws, ref, v=None, b=False, sz=10, col=TXT, bg=None, fmt=None, h=None, it=False, wrap=False, border=None, va="center", link=None, loc=None):
    c = ws[ref]
    if loc:
        c.hyperlink = Hyperlink(ref=ref, location=loc, display=str(v) if v is not None else "")
        link = link or "internal"
    if v is not None: c.value = v
    c.font = Font(name=F, bold=b, size=sz, color=(LINKC if link else col), italic=it, underline=("single" if link else None))
    if bg: c.fill = fill(bg)
    if fmt: c.number_format = fmt
    c.alignment = Alignment(horizontal=h, vertical=va, wrap_text=wrap)
    if border: c.border = border
    if link and link != "internal": c.hyperlink = link
    return c


def area(ws, r1, c1, r2, c2, bg=None, border=None, merge=False):
    for r in range(r1, r2 + 1):
        for c in range(c1, c2 + 1):
            cell = ws.cell(r, c)
            if bg: cell.fill = fill(bg)
            if border: cell.border = border
    if merge and (r1 != r2 or c1 != c2): ws.merge_cells(start_row=r1, start_column=c1, end_row=r2, end_column=c2)


def inp(ws, ref, v, fmt=None, h="right"):
    return put(ws, ref, v, col=BLUE, bg=INFILL, fmt=fmt, h=h, border=BOX, b=True)


def hdr(ws, r, labels, c0=2, bg=NAVY2, height=32, widths=None):
    for i, l in enumerate(labels):
        put(ws, f"{CL(c0+i)}{r}", l, b=True, col=WHITE, bg=bg, h="center" if i else "left", wrap=True, sz=9, border=BOX)
    ws.row_dimensions[r].height = height


initials = lambda s: "".join(w[0].upper() for w in re.sub(r"[^A-Za-z ]", " ", s or "").split()[:3] if w) or "—"

# =====================================================================================
# SHEET: Orders (full ledger)
# =====================================================================================
wo = wb.active; wo.title = "Orders"
wo.sheet_view.showGridLines = False; wo.freeze_panes = "C6"
put(wo, "A1", "ORDERS — every Shopify order Aug 22 – Sep 21 2026, with exact supplier cost and profit per order", b=True, sz=14, col=WHITE, bg=NAVY)
wo.merge_cells("A1:AL1")
put(wo, "A2", "Blue = pulled from Shopify / Alibaba / AliExpress. Black = formula. Click an order # to open it in Shopify; click a supplier order # to open it on Alibaba / AliExpress. Meta ad cost is the day's Meta spend split evenly across that day's Meta orders.", sz=9, it=True, col=MUTED)
wo.merge_cells("A2:AL2")
OH = ["Shopify order", "Store date", "Channel", "P&L bucket", "Customer", "Items sold", "Legging pairs", "Other items", "Product sales (net)", "Shipping charged", "Revenue ex-tax",
      "Sales tax", "Refunds", "Shopify fee", "Fee source", "Alibaba order", "Alibaba cost ex-tax", "Alibaba card fee", "AliExpress order", "AliExpress cost", "Supplier units covered",
      "Units not covered", "Estimate for uncovered", "SUPPLIER COST USED", "Cost source", "Profit before ads", "Meta orders that day", "Meta ad cost (allocated)", "Shop Campaigns cost",
      "NET PROFIT after ads", "Verdict", "Supplier status", "Traffic source", "Discount codes", "Payment type", "Shopify fulfilment",
      "Supplier cost — ACTUAL (as ordered)", "Supplier cost — MODELLED (new supplier)"]
hdr(wo, 5, OH, c0=1, height=44)
OC = {n: CL(i + 1) for i, n in enumerate(OH)}  # name -> column letter
O0 = 6; O1 = O0 + len(ORDERS) - 1
# sheet refs filled later
INP = {}  # Profit Plan input refs
AL0 = AE0 = None


def orders_rows():
    for i, o in enumerate(ORDERS):
        r = O0 + i
        put(wo, f"A{r}", o["name"], b=True, border=BOX, link=o["url"])
        put(wo, f"B{r}", datetime.strptime(o["date"], "%Y-%m-%d"), fmt="yyyy-mm-dd", h="center", border=BOX, col=BLUE)
        put(wo, f"C{r}", o["channel"], sz=9, border=BOX, col=BLUE)
        put(wo, f"D{r}", o["bucket"], sz=9, b=True, border=BOX, col=(ROSE if o["bucket"] == "Meta" else NAVY))
        put(wo, f"E{r}", initials(o["ship_name"]) + f" · {o['ship_city'][:14]}, {o['ship_state']}" if o["ship_city"] else initials(o["ship_name"]), sz=8, border=BOX, col=BLUE)
        put(wo, f"F{r}", o["items_text"][:80], sz=8, border=BOX, col=BLUE)
        put(wo, f"G{r}", o["pairs"], h="center", border=BOX, col=BLUE); put(wo, f"H{r}", o["other"], h="center", border=BOX, col=BLUE)
        put(wo, f"I{r}", o["product_net"], fmt=MONEYD, border=BOX, col=BLUE); put(wo, f"J{r}", o["shipping"], fmt=MONEYD, border=BOX, col=BLUE)
        put(wo, f"K{r}", f"=I{r}+J{r}", fmt=MONEY, border=BOX, b=True)
        put(wo, f"L{r}", o["tax"], fmt=MONEYD, border=BOX, col=BLUE); put(wo, f"M{r}", o["refunds"], fmt=MONEYD, border=BOX, col=BLUE)
        if o["fee"] is None and o["product_net"] + o["shipping"] > 0:
            put(wo, f"N{r}", f"=(K{r}+L{r})*{INP['SPI']}+{INP['FIX']}", fmt=MONEY, border=BOX)
        else:
            put(wo, f"N{r}", o["fee"] or 0, fmt=MONEYD, border=BOX, col=BLUE)
        put(wo, f"O{r}", o["fee_note"], sz=8, border=BOX)
        if o["ali_ids"]:
            put(wo, f"P{r}", o["ali_ids"][0] + (f" +{len(o['ali_ids'])-1}" if len(o["ali_ids"]) > 1 else ""), sz=8, border=BOX, link=f"https://biz.alibaba.com/ta/detail.htm?orderId={o['ali_ids'][0]}")
        else: put(wo, f"P{r}", "—", h="center", border=BOX, sz=8)
        put(wo, f"Q{r}", f"=SUMIFS('Alibaba Orders'!$R:$R,'Alibaba Orders'!$S:$S,A{r},'Alibaba Orders'!$U:$U,\"Yes\")", fmt=MONEYD, border=BOX)
        put(wo, f"R{r}", f"=Q{r}*{INP['AFEE']}", fmt=MONEYD, border=BOX)
        if o["ae_ids"]:
            put(wo, f"S{r}", o["ae_ids"][0] + (f" +{len(o['ae_ids'])-1}" if len(o["ae_ids"]) > 1 else ""), sz=8, border=BOX, link=f"https://www.aliexpress.us/p/order/detail.html?orderId={o['ae_ids'][0]}")
        elif o["ae_refs"]:
            put(wo, f"S{r}", "expired: " + o["ae_refs"][0], sz=8, border=BOX, col=MUTED, link=f"https://www.aliexpress.us/p/order/detail.html?orderId={o['ae_refs'][0]}")
        else: put(wo, f"S{r}", "—", h="center", border=BOX, sz=8)
        put(wo, f"T{r}", f"=SUMIFS('AliExpress Orders'!$M:$M,'AliExpress Orders'!$N:$N,A{r},'AliExpress Orders'!$O:$O,\"Yes\")", fmt=MONEYD, border=BOX)
        put(wo, f"U{r}", f"=SUMIFS('Alibaba Orders'!$F:$F,'Alibaba Orders'!$S:$S,A{r},'Alibaba Orders'!$U:$U,\"Yes\")+SUMIFS('AliExpress Orders'!$J:$J,'AliExpress Orders'!$N:$N,A{r},'AliExpress Orders'!$O:$O,\"Yes\")", fmt="0", h="center", border=BOX)
        put(wo, f"V{r}", f"=MAX(0,G{r}+H{r}-U{r})", fmt="0", h="center", border=BOX)
        tier = f"IF(G{r}=0,0,IF(G{r}=1,{INP['C1']},IF(G{r}=2,{INP['C2']},IF(G{r}=3,{INP['C3']},{INP['C3']}+(G{r}-3)*{INP['C1']}))))"
        put(wo, f"W{r}", f"=IF(U{r}=0,({tier}+H{r}*{INP['NONLEG']})*(1+{INP['AFEE']}),V{r}*{INP['C1']}*(1+{INP['AFEE']}))", fmt=MONEYD, border=BOX)
        put(wo, f"AK{r}", f"=Q{r}+R{r}+T{r}+W{r}", fmt=MONEYD, border=BOX)
        lg = f"IF(G{r}=1,{INP['NP1']},G{r}*{INP['NP2']})"
        put(wo, f"AL{r}", f"=IF(G{r}=0,AK{r},({lg}+IF({lg}>={INP['NTHR']},0,{INP['NSHIP']}))*(1+{INP['NTAX']})+IF(H{r}=0,0,IF(T{r}>0,T{r},H{r}*{INP['NONLEG']}*(1+{INP['AFEE']}))))", fmt=MONEYD, border=BOX)
        put(wo, f"X{r}", f"=IF({MODELLED},AL{r},AK{r})", fmt=MONEY, border=BOX, b=True)
        src = f'=IF(U{r}=0,IF(G{r}+H{r}=0,"n/a",IF(AJ{r}<>"FULFILLED","ESTIMATE — not yet ordered from supplier","ESTIMATE — no supplier order found (marked fulfilled)")),IF(V{r}>0,"Exact + estimate for "&V{r}&" uncovered item(s)",IF(AND(Q{r}>0,T{r}>0),"Exact — Alibaba + AliExpress",IF(Q{r}>0,"Exact — Alibaba","Exact — AliExpress"))))'
        put(wo, f"Y{r}", f'=IF({MODELLED},"MODELLED — new AliExpress supplier",' + src[1:] + ')', sz=8, border=BOX)
        put(wo, f"Z{r}", f"=K{r}-M{r}-N{r}-X{r}", fmt=MONEY, border=BOX, b=True)
        put(wo, f"AA{r}", f'=COUNTIFS($B${O0}:$B${O1},B{r},$D${O0}:$D${O1},"Meta")', fmt="0", h="center", border=BOX)
        put(wo, f"AB{r}", f'=IF(D{r}="Meta",SUMIFS(\'Daily Data\'!$B:$B,\'Daily Data\'!$A:$A,B{r})/AA{r},0)', fmt=MONEYD, border=BOX)
        put(wo, f"AC{r}", o["shop_spend"], fmt=MONEYD, border=BOX, col=BLUE)
        put(wo, f"AD{r}", f"=Z{r}-AB{r}-AC{r}", fmt=MONEY, border=BOX, b=True)
        put(wo, f"AE{r}", f'=IF(K{r}=0,"FREE SAMPLE",IF(AD{r}>0,"PROFIT","LOSS"))', h="center", border=BOX, b=True, sz=9)
        put(wo, f"AF{r}", (o["ali_status"] + (" | paid " + o["ali_paid"] if o["ali_paid"] else "")) if o["ali_ids"] else (o["ae_status"] if o["ae_ids"] else ("NOT YET ORDERED from supplier" if o["fulfillment"] != "FULFILLED" and o["pairs"] + o["other"] > 0 else "")), sz=8, border=BOX, col=(RED if (not o["ali_ids"] and not o["ae_ids"] and o["fulfillment"] != "FULFILLED" and o["pairs"] + o["other"] > 0) else TXT))
        put(wo, f"AG{r}", o["source"][:40], sz=8, border=BOX, col=BLUE)
        put(wo, f"AH{r}", o["codes"][:60], sz=8, border=BOX, col=BLUE)
        g = (o["gateway"] or "").lower()
        ptype = ("No payment ($0 sample)" if o["product_net"] + o["shipping"] == 0 else ("Shop Pay Installments" if o["fee"] is None else ("PayPal via Shopify" if ("paypal" in g and "shopify_payments" not in g) else ("Shop Cash + card (Shop app)" if "shop_cash" in g else "Shopify Payments (card / wallet)"))))
        put(wo, f"AI{r}", ptype, sz=8, border=BOX, col=BLUE); put(wo, f"AJ{r}", o["fulfillment"], sz=8, border=BOX, col=BLUE)
    r = O1 + 1
    put(wo, f"A{r}", "TOTAL", b=True, bg=GRAY_L, border=BOX)
    for c in ["G", "H", "I", "J", "K", "L", "M", "N", "Q", "R", "T", "U", "V", "W", "X", "Z", "AB", "AC", "AD", "AK", "AL"]:
        put(wo, f"{c}{r}", f"=SUM({c}{O0}:{c}{O1})", fmt=MONEY if c not in "GHUV" else "0", b=True, bg=GRAY_L, border=BOX)
    put(wo, f"AE{r}", f'=COUNTIF(AE{O0}:AE{O1},"PROFIT")&" profit / "&COUNTIF(AE{O0}:AE{O1},"LOSS")&" loss"', b=True, bg=GRAY_L, border=BOX, sz=9)
    wo.conditional_formatting.add(f"AE{O0}:AE{O1}", FormulaRule(formula=[f'AE{O0}="PROFIT"'], font=Font(name=F, color=WHITE, bold=True), fill=fill(GRN)))
    wo.conditional_formatting.add(f"AE{O0}:AE{O1}", FormulaRule(formula=[f'AE{O0}="LOSS"'], font=Font(name=F, color=WHITE, bold=True), fill=fill(RED)))
    wo.conditional_formatting.add(f"Y{O0}:Y{O1}", FormulaRule(formula=[f'LEFT(Y{O0},5)="Exact"'], fill=fill(GRN_L)))
    wo.conditional_formatting.add(f"Y{O0}:Y{O1}", FormulaRule(formula=[f'LEFT(Y{O0},8)="ESTIMATE"'], fill=fill(AMB_L)))
    for c, w in zip([CL(i) for i in range(1, 39)], [10, 11, 11, 13, 22, 34, 8, 8, 11, 10, 11, 9, 9, 10, 20, 20, 11, 9, 20, 11, 9, 9, 11, 12, 30, 12, 9, 12, 11, 12, 11, 24, 16, 26, 22, 18, 13, 13]):
        wo.column_dimensions[c].width = w


# =====================================================================================
# SHEET: Alibaba Orders
# =====================================================================================
wa = wb.create_sheet("Alibaba Orders")
wa.sheet_view.showGridLines = False; wa.freeze_panes = "B6"
put(wa, "A1", "ALIBABA ORDERS — Yiwu Nessaj Clothing Co., Ltd. — every order in your Alibaba account (re-checked Sep 22 2026)", b=True, sz=14, col=WHITE, bg=NAVY); wa.merge_cells("A1:V1")
put(wa, "A2", "Source: https://biz.alibaba.com/order/list.htm → each order's detail page. Click an order # to open it. Cost ex-tax = Total − sales tax (you hold a resale exemption). Closed orders, your own samples and the $25 China-domestic order are listed but not counted.", sz=9, it=True, col=MUTED); wa.merge_cells("A2:V2")
AH_ = ["Alibaba order #", "Order date (PDT)", "Status", "Paid on", "Items (color/size × qty)", "Pairs", "Ship-to (initials)", "City, State", "Item subtotal", "Shipping fee", "Shipping discount",
       "Adjusted by supplier", "Credit", "Import charges (separate line)", "Sales tax (excluded)", "Total paid", "Cost ex-tax", "Cost ex-tax (counted)", "Matched Shopify order", "Match method", "Counted as COGS?", "Payment method"]
hdr(wa, 5, AH_, c0=1, height=40)
AL0 = 6
for i, a in enumerate(sorted(ALI, key=lambda x: x["order_date"])):
    r = AL0 + i; st = a.get("ship_to") or {}
    put(wa, f"A{r}", a["id"], border=BOX, link=a["order_url"])
    put(wa, f"B{r}", datetime.strptime(a["order_date"][:19], "%Y-%m-%d %H:%M:%S"), fmt="yyyy-mm-dd hh:mm", h="center", border=BOX, col=BLUE)
    put(wa, f"C{r}", a["status"], sz=9, border=BOX, col=BLUE, bg=(AMB_L if "payment" in a["status"].lower() else None))
    put(wa, f"D{r}", (a.get("paid_on") or "")[:10] or "—", h="center", sz=9, border=BOX, col=BLUE)
    put(wa, f"E{r}", " + ".join(f"{x['spec']} ×{x['qty']:g}" for x in a["products"]) or "(no item line)", sz=8, border=BOX, col=BLUE)
    put(wa, f"F{r}", a["qty"] if a["qty"] == a["qty"] else 0, h="center", border=BOX, col=BLUE)
    put(wa, f"G{r}", initials(st.get("name")), h="center", border=BOX)
    put(wa, f"H{r}", f"{st.get('city','')}, {st.get('state','')}"[:30], sz=8, border=BOX, col=BLUE)
    for c, k in zip("IJKLMNOP", ["item_subtotal", "shipping_fee", "shipping_discount", "adjusted_amount", "credit", "import_charges_separate", "sales_tax", "total"]):
        put(wa, f"{c}{r}", a.get(k) or 0, fmt=MONEYD, border=BOX, col=BLUE)
    put(wa, f"Q{r}", f"=P{r}-O{r}", fmt=MONEY, border=BOX, b=True)
    put(wa, f"R{r}", f'=IF(U{r}="Yes",Q{r},0)', fmt=MONEYD, border=BOX, b=True)
    put(wa, f"S{r}", a["match"] or "—", h="center", border=BOX, b=bool(a["match"]))
    put(wa, f"T{r}", a["how"] or "—", sz=9, border=BOX)
    put(wa, f"U{r}", a["use"], sz=9, border=BOX, bg=(GRN_L if a["use"] == "Yes" else GRAY_L))
    put(wa, f"V{r}", (a.get("payment") or "")[:40], sz=8, border=BOX, col=BLUE)
AL1 = AL0 + len(ALI) - 1
put(wa, f"A{AL1+1}", "TOTAL", b=True, bg=GRAY_L, border=BOX)
for c in "FIJKLMNOPQR":
    put(wa, f"{c}{AL1+1}", f"=SUM({c}{AL0}:{c}{AL1})", fmt=MONEY if c != "F" else "0", b=True, bg=GRAY_L, border=BOX)
put(wa, f"A{AL1+3}", f'="Orders still waiting for payment: "&COUNTIF(C{AL0}:C{AL1},"Waiting for payment")&"  ·  Counted as customer COGS: "&COUNTIF(U{AL0}:U{AL1},"Yes")&" orders, "&TEXT(R{AL1+1},"$#,##0.00")', b=True)
for c, w in zip([CL(i) for i in range(1, 23)], [21, 16, 24, 11, 36, 6, 9, 22, 10, 10, 10, 10, 8, 10, 10, 10, 11, 11, 11, 11, 24, 24]):
    wa.column_dimensions[c].width = w

# =====================================================================================
# SHEET: AliExpress Orders
# =====================================================================================
we = wb.create_sheet("AliExpress Orders")
we.sheet_view.showGridLines = False; we.freeze_panes = "B6"
put(we, "A1", "ALIEXPRESS ORDERS — dropship orders found in your AliExpress account (re-scraped Sep 22 2026)", b=True, sz=14, col=WHITE, bg=NAVY); we.merge_cells("A1:P1")
put(we, "A2", "16 orders come from the 'AliExpress Order #' notes Shopify stored on the order; 3 more were found in the AliExpress order list and matched by ship-to name. 'Expired' = never paid, so $0 cost. Click an order # to open it.", sz=9, it=True, col=MUTED); we.merge_cells("A2:P2")
EH_ = ["AliExpress order #", "Status", "Placed", "Paid on", "Store", "Product", "Variant", "Unit price", "Qty", "Units counted", "Subtotal", "Total paid", "Cost counted", "Matched Shopify order", "Counted as COGS?", "How matched"]
hdr(we, 5, EH_, c0=1, height=36)
AE0 = 6
for i, x in enumerate(sorted(AE, key=lambda z: (z["shopify_ref"], z["order_id"]))):
    r = AE0 + i; canc = bool(x.get("cancelled"))
    put(we, f"A{r}", x["order_id"], border=BOX, link=x["order_url"])
    put(we, f"B{r}", x["status"], sz=9, border=BOX, col=BLUE, bg=(GRAY_L if canc else None))
    put(we, f"C{r}", x.get("placed") or "", sz=9, border=BOX, col=BLUE, h="center"); put(we, f"D{r}", x.get("paid") or "—", sz=9, border=BOX, col=BLUE, h="center")
    put(we, f"E{r}", x.get("store") or "", sz=8, border=BOX, col=BLUE); put(we, f"F{r}", (x.get("product") or "")[:60], sz=8, border=BOX, col=BLUE)
    put(we, f"G{r}", x.get("variant") or "", sz=8, border=BOX, col=BLUE)
    put(we, f"H{r}", x.get("unit_price") or 0, fmt=MONEYD, border=BOX, col=BLUE); put(we, f"I{r}", x.get("qty") or 0, h="center", border=BOX, col=BLUE)
    put(we, f"J{r}", f'=IF(O{r}="Yes",I{r},0)', h="center", border=BOX)
    put(we, f"K{r}", x.get("subtotal") or 0, fmt=MONEYD, border=BOX, col=BLUE); put(we, f"L{r}", x.get("total") or 0, fmt=MONEYD, border=BOX, col=BLUE)
    put(we, f"M{r}", f'=IF(O{r}="Yes",L{r},0)', fmt=MONEYD, border=BOX, b=True)
    put(we, f"N{r}", x["shopify_ref"], h="center", border=BOX, b=True)
    put(we, f"O{r}", "No - expired, never paid" if canc else "Yes", sz=9, border=BOX, bg=(GRAY_L if canc else GRN_L))
    put(we, f"P{r}", (x.get("source") or "")[:70], sz=8, border=BOX)
AE1 = AE0 + len(AE) - 1
put(we, f"A{AE1+1}", "TOTAL", b=True, bg=GRAY_L, border=BOX)
for c in "IJKLM":
    put(we, f"{c}{AE1+1}", f"=SUM({c}{AE0}:{c}{AE1})", fmt=MONEY if c in "KLM" else "0", b=True, bg=GRAY_L, border=BOX)
for c, w in zip([CL(i) for i in range(1, 17)], [20, 16, 12, 12, 26, 40, 22, 9, 6, 8, 10, 10, 11, 12, 22, 40]):
    we.column_dimensions[c].width = w

# =====================================================================================
# SHEET: Daily Data
# =====================================================================================
wd = wb.create_sheet("Daily Data")
wd.sheet_view.showGridLines = False; wd.freeze_panes = "B6"
put(wd, "A1", "DAILY DATA — Meta Ads (Windsor.ai), Shop Campaigns (ShopifyQL shop_campaign_insights), Shopify sessions with bots removed", b=True, sz=14, col=WHITE, bg=NAVY); wd.merge_cells("A1:Z1")
put(wd, "A2", "Clean sessions = raw − non-US − desktop (crawlers + your own test visits) − bot bursts (zero-cart-add pools of 50+ sessions) − owner QA / bot direct pools (a day's direct-mobile pool of 100+ sessions with 0 completed checkouts: Sep 4, 5, 6, 17). Paid sessions = clean social sessions landing on the product pages your Meta ads pointed to that day. Click a date to open it in Ads Manager. Every day in the window is a complete store day.", sz=9, it=True, col=MUTED); wd.merge_cells("A2:Z2")
DH = ["Date", "Meta spend", "Impressions", "Link clicks", "Landing page views", "Meta pixel add to carts", "Meta pixel checkouts", "Meta purchases", "Meta purchase value", "Shop Campaigns spend",
      "Raw Shopify sessions", "− Bot bursts", "− Desktop", "− International", "Clean sessions", "Clean add-to-carts", "Clean reached checkout", "Clean completed checkout",
      "Paid sessions (Meta → PDP)", "Paid add-to-carts", "Paid reached checkout", "Paid completed checkout", "Shopify orders (all)", "Meta orders", "Partial day?", "Note",
      "− Owner QA / bot direct pools (sessions)", "QA pool add-to-carts", "QA pool reached checkout", "QA pool completed checkout"]
hdr(wd, 5, DH, c0=1, height=44)
md = {x["date"]: x for x in M["daily"]}; scd = {x["store_date"]: x for x in SC["daily"]}; ssd = {x["date"]: x for x in SS["days"]}
DD0 = 6
for i, d in enumerate(DAYS):
    r = DD0 + i; k = ds(d); m = md.get(k, {}); s = ssd.get(k, {}); sc = scd.get(k, {})
    if (s.get("paid_rows_in_burst") or [0])[0] > 0 and s.get("literal_row_rule"):
        lr = s["literal_row_rule"]; s = dict(s, burst=lr["burst"], clean=lr["clean"], paid=lr["paid"], note="POOLED-RULE OVERRIDDEN (paid Meta sessions were inside the zero-cart pool, so the literal per-row rule is used for this day). " + (s.get("note") or ""))
    put(wd, f"A{r}", d, fmt="ddd mmm d", h="center", border=BOX, link=f"https://adsmanager.facebook.com/adsmanager/manage/campaigns?act=1197919442286046&date={k}_{k}")
    vals = [m.get("spend", 0), m.get("impressions", 0), m.get("link_clicks", 0), m.get("actions_landing_page_view", 0), m.get("actions_offsite_conversion_fb_pixel_add_to_cart", 0),
            m.get("actions_offsite_conversion_fb_pixel_initiate_checkout", 0), m.get("actions_offsite_conversion_fb_pixel_purchase", 0), m.get("action_values_offsite_conversion_fb_pixel_purchase", 0)]
    for c, v, fm in zip("BCDEFGHI", vals, [MONEYD, "#,##0", "#,##0", "#,##0", "#,##0", "#,##0", "#,##0", MONEYD]):
        put(wd, f"{c}{r}", v or 0, fmt=fm, border=BOX, col=BLUE)
    put(wd, f"J{r}", sc.get("shop_campaign_ad_spend", 0) or 0, fmt=MONEYD, border=BOX, col=BLUE, link="https://admin.shopify.com/store/5k20rb-1r/marketing")
    for c, key in zip("KLMN", ["raw", "burst", "desktop", "intl"]):
        put(wd, f"{c}{r}", (s.get(key) or [0])[0], fmt="#,##0", border=BOX, col=BLUE)
    cl = list(s.get("clean") or [0, 0, 0, 0]); pd_ = s.get("paid") or [0, 0, 0, 0]
    dr_ = (s.get("clean_by_referrer") or {}).get("direct") or [0, 0, 0, 0]
    qa = list(dr_) if (dr_[0] >= 100 and dr_[3] == 0) else [0, 0, 0, 0]
    for c, val in zip(["AA", "AB", "AC", "AD"], qa): put(wd, f"{c}{r}", val, fmt="#,##0", border=BOX, col=BLUE)
    put(wd, f"O{r}", f"=K{r}-L{r}-M{r}-N{r}-AA{r}", fmt="#,##0", border=BOX, b=True, bg=GRN_L)
    for c, val, qc in zip("PQR", cl[1:4], ["AB", "AC", "AD"]): put(wd, f"{c}{r}", f"={val}-{qc}{r}", fmt="#,##0", border=BOX)
    for c, v in zip("STUV", pd_[0:4]): put(wd, f"{c}{r}", v, fmt="#,##0", border=BOX, col=BLUE)
    put(wd, f"W{r}", f"=COUNTIFS(Orders!$B:$B,A{r})", fmt="0", border=BOX)
    put(wd, f"X{r}", f'=COUNTIFS(Orders!$B:$B,A{r},Orders!$D:$D,"Meta")', fmt="0", border=BOX)
    put(wd, f"Y{r}", "PARTIAL" if (m.get("partial_day") or s.get("partial_day")) else "", h="center", sz=8, border=BOX, col=RED, b=True)
    put(wd, f"Z{r}", (s.get("note") or ""), sz=8, border=BOX, wrap=True); wd.row_dimensions[r].height = 30
DD1 = DD0 + len(DAYS) - 1
put(wd, f"A{DD1+1}", "TOTAL", b=True, bg=GRAY_L, border=BOX)
for c in ["B", "C", "D", "E", "F", "G", "H", "I", "J", "K", "L", "M", "N", "O", "P", "Q", "R", "S", "T", "U", "V", "W", "X", "AA", "AB", "AC", "AD"]:
    put(wd, f"{c}{DD1+1}", f"=SUM({c}{DD0}:{c}{DD1})", fmt=MONEY if c in "BIJ" else "#,##0", b=True, bg=GRAY_L, border=BOX)
for c, w in zip([CL(i) for i in range(1, 31)], [12] + [11] * 24 + [60] + [12] * 4):
    wd.column_dimensions[c].width = w

# =====================================================================================
# SHEET: Line Items
# =====================================================================================
wl = wb.create_sheet("Line Items")
wl.sheet_view.showGridLines = False; wl.freeze_panes = "A6"
put(wl, "A1", "LINE ITEMS — every product line on every order (used for the product tables on Profit Plan)", b=True, sz=14, col=WHITE, bg=NAVY); wl.merge_cells("A1:L1")
put(wl, "A2", "Line supplier cost = the order's supplier cost split evenly across the physical units in that order (shipping protection carries no cost).", sz=9, it=True, col=MUTED); wl.merge_cells("A2:L2")
hdr(wl, 5, ["Order", "Store date", "P&L bucket", "Product", "Variant (color / size)", "Product type", "Kind", "Units", "Line revenue (net)", "Order physical units", "Line supplier cost", "Line profit before ads"], c0=1, height=36)
LI0 = 6; r = LI0
for o in ORDERS:
    orow = O0 + ORDERS.index(o)
    for li in o["lines"]:
        if li["qty"] == 0: continue
        put(wl, f"A{r}", o["name"], border=BOX, b=True, link=o["url"]); put(wl, f"B{r}", datetime.strptime(o["date"], "%Y-%m-%d"), fmt="yyyy-mm-dd", h="center", border=BOX, col=BLUE)
        put(wl, f"C{r}", o["bucket"], sz=9, border=BOX); put(wl, f"D{r}", li["title"][:60], sz=9, border=BOX, col=BLUE); put(wl, f"E{r}", li["variant"][:30], sz=9, border=BOX, col=BLUE)
        put(wl, f"F{r}", li["type"][:24], sz=9, border=BOX, col=BLUE); put(wl, f"G{r}", li["kind"], sz=9, border=BOX, h="center")
        put(wl, f"H{r}", li["qty"], h="center", border=BOX, col=BLUE); put(wl, f"I{r}", li["net"], fmt=MONEYD, border=BOX, col=BLUE)
        put(wl, f"J{r}", f"=Orders!$G${orow}+Orders!$H${orow}", h="center", border=BOX)
        put(wl, f"K{r}", f'=IF(OR(G{r}="protection",J{r}=0),0,Orders!$X${orow}*H{r}/J{r})', fmt=MONEYD, border=BOX)
        put(wl, f"L{r}", f"=I{r}-K{r}", fmt=MONEY, border=BOX)
        r += 1
LI1 = r - 1
put(wl, f"A{LI1+1}", "TOTAL", b=True, bg=GRAY_L, border=BOX)
for c in "HIKL": put(wl, f"{c}{LI1+1}", f"=SUM({c}{LI0}:{c}{LI1})", fmt=MONEY if c != "H" else "0", b=True, bg=GRAY_L, border=BOX)
for c, w in zip("ABCDEFGHIJKL", [9, 11, 13, 42, 24, 20, 10, 7, 12, 10, 12, 12]): wl.column_dimensions[c].width = w

# =====================================================================================
# SHEET: Meta Ads (ad level)
# =====================================================================================
wm = wb.create_sheet("Meta Ads")
wm.sheet_view.showGridLines = False; wm.freeze_panes = "A6"
put(wm, "A1", "META ADS — every ad, Aug 22 – Sep 21 2026 (Windsor.ai, Meta's default attribution)", b=True, sz=14, col=WHITE, bg=NAVY); wm.merge_cells("A1:N1")
put(wm, "A2", "Ads Manager: https://adsmanager.facebook.com/adsmanager/manage/ads?act=1197919442286046&date=2026-08-22_2026-09-20", sz=9, it=True, col=MUTED, link="https://adsmanager.facebook.com/adsmanager/manage/ads?act=1197919442286046&date=2026-08-22_2026-09-20"); wm.merge_cells("A2:N2")
hdr(wm, 5, ["Campaign", "Ad set", "Ad", "Spend", "Impressions", "Link clicks", "Pixel add to carts", "Pixel checkouts", "Pixel purchases", "Purchase value", "CPM", "Link CTR", "Cost per purchase", "ROAS"], c0=1, height=36)
ads = sorted(M.get("ads_window", []), key=lambda a: -(a.get("spend") or 0))
MA0 = 6
for i, a in enumerate(ads):
    r = MA0 + i
    put(wm, f"A{r}", (a.get("campaign") or "")[:50], sz=8, border=BOX, col=BLUE); put(wm, f"B{r}", (a.get("adset_name") or "")[:36], sz=8, border=BOX, col=BLUE); put(wm, f"C{r}", (a.get("ad_name") or "")[:44], sz=8, border=BOX, col=BLUE)
    vals = [a.get("spend", 0), a.get("impressions", 0), a.get("link_clicks", 0), a.get("actions_offsite_conversion_fb_pixel_add_to_cart", a.get("add_to_cart", 0)),
            a.get("actions_offsite_conversion_fb_pixel_initiate_checkout", a.get("initiate_checkout", 0)), a.get("actions_offsite_conversion_fb_pixel_purchase", a.get("purchases", 0)),
            a.get("action_values_offsite_conversion_fb_pixel_purchase", a.get("value", 0))]
    for c, v, fm in zip("DEFGHIJ", vals, [MONEYD, "#,##0", "#,##0", "#,##0", "#,##0", "#,##0", MONEYD]): put(wm, f"{c}{r}", v or 0, fmt=fm, border=BOX, col=BLUE)
    put(wm, f"K{r}", f"=IF(E{r}>0,D{r}/E{r}*1000,0)", fmt="$0.00", border=BOX); put(wm, f"L{r}", f"=IF(E{r}>0,F{r}/E{r},0)", fmt="0.00%", border=BOX)
    put(wm, f"M{r}", f'=IF(I{r}>0,D{r}/I{r},"—")', fmt="$0.00", border=BOX, h="right"); put(wm, f"N{r}", f"=IF(D{r}>0,J{r}/D{r},0)", fmt='0.00"x"', border=BOX)
MA1 = MA0 + max(len(ads), 1) - 1
put(wm, f"A{MA1+1}", "TOTAL", b=True, bg=GRAY_L, border=BOX)
for c in "DEFGHIJ": put(wm, f"{c}{MA1+1}", f"=SUM({c}{MA0}:{c}{MA1})", fmt=MONEY if c in "DJ" else "#,##0", b=True, bg=GRAY_L, border=BOX)
put(wm, f"M{MA1+1}", f"=D{MA1+1}/I{MA1+1}", fmt="$0.00", b=True, bg=GRAY_L, border=BOX); put(wm, f"N{MA1+1}", f"=J{MA1+1}/D{MA1+1}", fmt='0.00"x"', b=True, bg=GRAY_L, border=BOX)
for c, w in zip("ABCDEFGHIJKLMN", [44, 30, 40, 10, 11, 10, 10, 10, 10, 11, 8, 8, 11, 8]): wm.column_dimensions[c].width = w

# =====================================================================================
# SHEET: Profit Plan (master)
# =====================================================================================
ws = wb.create_sheet("Profit Plan", 0)
ws.sheet_view.showGridLines = False; ws.sheet_view.zoomScale = 90
LAST = 17
ws.column_dimensions["A"].width = 2; ws.column_dimensions["B"].width = 46
for c in range(3, LAST + 1): ws.column_dimensions[CL(c)].width = 13.5
ws.column_dimensions["R"].width = 2
S = "'Profit Plan'!"
OR = lambda col: f"Orders!${col}${O0}:${col}${O1}"
DR = lambda col: f"'Daily Data'!${col}${DD0}:${col}${DD1}"
LR = lambda col: f"'Line Items'!${col}${LI0}:${col}${LI1}"
TOC = []


def section(r, key, title, sub=None):
    area(ws, r, 2, r, LAST, bg=NAVY, merge=True)
    put(ws, f"B{r}", title, b=True, sz=12, col=WHITE, bg=NAVY); ws.row_dimensions[r].height = 24
    TOC.append((key, title, r))
    if sub:
        area(ws, r + 1, 2, r + 1, LAST, merge=True); put(ws, f"B{r+1}", sub, it=True, col=MUTED, sz=9, wrap=True); ws.row_dimensions[r + 1].height = 26
        return r + 2
    return r + 1


def header_row(r, labels, start_col=2, bg=NAVY2, height=32):
    for i, lab in enumerate(labels):
        put(ws, f"{CL(start_col+i)}{r}", lab, b=True, col=WHITE, bg=bg, h="center" if i else "left", wrap=True, sz=9, border=BOX)
    ws.row_dimensions[r].height = height


# ---- title, control panel
area(ws, 1, 2, 1, LAST, bg=NAVY, merge=True)
put(ws, "B1", '="CELESTE L\'AMOUR  ·  UltraSculpt™ Leggings  ·  Actual P&L Aug 22 – Sep 21 2026  +  "&TEXT($C$5,"$#,##0")&"/Day Net Profit Plan"', b=True, sz=18, col=WHITE, bg=NAVY); ws.row_dimensions[1].height = 36
area(ws, 2, 2, 2, LAST, bg=NAVY, merge=True)
n_orders, n_ali, n_ae = len(ORDERS), len(ALI), len(AE)
put(ws, "B2", f"Everything on this sheet is built from the other tabs: Orders ({n_orders} Shopify orders), Alibaba Orders ({n_ali}), AliExpress Orders ({n_ae}), Daily Data (Meta · Shop Campaigns · bot-cleaned sessions), Line Items, Meta Ads. Data refreshed Sep 22 2026; every day through Sep 21 is a complete store day.", col="C9D1DE", bg=NAVY, sz=9)
area(ws, 3, 2, 3, LAST, bg=ROSE_L, merge=True)
put(ws, "B3", "HOW TO USE:  yellow cells with blue text are inputs — change them and everything recalculates. Blue text without yellow = data pulled from Shopify / Meta / Alibaba / AliExpress. Black = formulas. Section links in row 11.", col=ROSE, bg=ROSE_L, sz=9, b=True)
ws.row_dimensions[4].height = 6
labels = [("Daily net profit goal", 2000, "$#,##0"), ("Planning window (days)", 7, "0"), ("Scenario to display", "C · $2K Realistic Plan", None),
          ("Baseline start (for the plan's 'Now' column)", date(2026, 9, 7), "mmm d, yyyy"), ("Baseline end (complete days only)", date(2026, 9, 21), "mmm d, yyyy"), ("Profit goal for the window", None, "$#,##0")]
for i, (lab, v, fm) in enumerate(labels):
    r = 5 + i; put(ws, f"B{r}", lab, b=True); area(ws, r, 3, r, 4, merge=True); ws.row_dimensions[r].height = 20
    if v is None: put(ws, f"C{r}", "=C5*C6", b=True, fmt=fm, h="right", bg=GRAY_L, border=BOX)
    else: inp(ws, f"C{r}", v, fm, h="center" if isinstance(v, (str, date)) else "right")
GOAL, WDAYS, BS, BE = "$C$5", "$C$6", "$C$8", "$C$9"
dv1 = DataValidation(type="list", formula1='"7,14,30"', allow_blank=False); ws.add_data_validation(dv1); dv1.add("C6")
BASIS_OPTS = '"ACTUAL (as ordered),MODELLED (new supplier)"'

# ---- inputs block (cost assumptions) lives in §8 but referenced everywhere: define refs now, write later
# rows reserved: we place inputs at fixed rows in section 8; compute later. Use placeholders via dict filled when written.
# To keep formulas simple we write the inputs block FIRST at rows 13-22 (as "0 · COST & FEE INPUTS")
r = 13
r = section(r, "inputs", "0 · COST & FEE INPUTS (used by every table in the workbook)",
            "Exact supplier costs come from the Alibaba / AliExpress tabs order by order. These inputs are only used (a) to estimate orders that have no supplier order yet and (b) in the plan.")
ali_yes = [a for a in ALI if a["use"] == "Yes"]
avg = lambda q: (lambda L: round(sum(L) / len(L), 2) if L else None)([(a["total"] or 0) - (a.get("sales_tax") or 0) for a in ali_yes if (a["qty"] if a["qty"] == a["qty"] else 0) == q])
C1v, C2v, C3v = avg(1) or 16.43, avg(2) or 25.57, avg(3) or 40.08
inputs = [("C1", "Supplier cost — 1-pair order (ex-tax, delivered DDP)", C1v, "$0.00", f"Actual average of your {sum(1 for a in ali_yes if a['qty']==1)} one-pair Alibaba orders. Used only for orders not yet placed with the supplier."),
          ("C2", "Supplier cost — 2-pair order", C2v, "$0.00", f"Actual average of your {sum(1 for a in ali_yes if a['qty']==2)} two-pair Alibaba orders."),
          ("C3", "Supplier cost — 3-pair order", C3v, "$0.00", f"Actual average of your {sum(1 for a in ali_yes if a['qty']==3)} three-pair Alibaba orders."),
          ("AFEE", "Alibaba card processing fee (% of Alibaba order)", 0.0299, "0.00%", "From your 3-pair checkout: $1.20 on $40.08 = 2.99%. Applied on top of every Alibaba order's ex-tax cost."),
          ("NONLEG", "Cost per non-legging item with no supplier order (estimate)", 16.43, "$0.00", "ASSUMPTION — used only when a dress/pants/top has no Alibaba/AliExpress order."),
          ("FEEPCT", "Shopify payment processing — % (plan only)", 0.034, "0.00%", "Actual fees are used order by order. Blended actual for the period is shown in §1; 3.4% + $0.30 is used for the plan."),
          ("FIX", "Shopify fixed fee per order", 0.30, "$0.00", "Per paid order."),
          ("SPI", "Shop Pay Installments fee (% of order)", 0.059, "0.0%", "ESTIMATE — Shopify does not expose the fee on installment orders; 5.9% + $0.30 from your payment-rates page."),
          ("RET", "Returns reserve for the plan (% of revenue)", 0.03, "0.0%", "ASSUMPTION — (refund figure filled in from §1 below); apparel returns usually show up later, so the plan reserves 3%. Plan only, not in the actual P&L."),
          ("OVERHEAD", "Fixed overhead per day (plan)", 0, "$#,##0", "Your goal is profit after COGS + marketing, so this starts at $0. Add Shopify plan + apps ÷ 30 to include it."),
          ("SHOPBID", "Shop Campaigns cost per new customer (plan)", 16.48, "$0.00", "Shopify's Shop Campaigns charge per acquired customer: 9 of the 10 billed Shop orders were charged $16.48 (new customers); #1062 was charged $13.19. The plan uses the new-customer rate."),
          ("BASIS", "SUPPLIER COST BASIS for leggings  ←  switch the whole workbook", "MODELLED (new supplier)", None, "ACTUAL (as ordered) = what you really paid Alibaba / AliExpress, order by order. MODELLED (new supplier) = every legging pair re-priced at the AliExpress listing below; non-legging items keep their real cost. §1B always shows both side by side."),
          ("NP1", "New supplier — price per pair on a 1-pair order", 6.49, "$0.00", "aliexpress.us/item/3256807117586077 (S-3XL Y2K Seamless Gym Leggings), page price read Sep 22 2026. The same page shows a DSers API price of $7.63/pair — set this to 7.63 to see the stable-price case."),
          ("NP2", "New supplier — price per pair from 2 pairs up", 6.17, "$0.00", "The listing's own quantity break: “$6.17 ≥ 2 pieces”."),
          ("NSHIP", "New supplier — shipping per supplier order", 1.99, "$0.00", "AliExpress Selection Standard, charged only below the free-shipping threshold (verified on the listing: at 2 units the shipping line flips to Free shipping)."),
          ("NTHR", "New supplier — free-shipping threshold", 10.00, "$0.00", "Free shipping over $10.00 of Choice items, so any 2+ pair order ships free."),
          ("NTAX", "New supplier — sales tax charged by AliExpress (%)", 0.06, "0.0%", "Your two most recent AliExpress orders were charged 5.97% and 6.04% on item + shipping. Your resale exemption is applied on Alibaba but has not been applied on AliExpress — set this to 0% if you register it there.")]
for k, lab, v, fm, note in inputs:
    INP[k] = f"{S}$C${r}"; put(ws, f"B{r}", lab, border=BOX); inp(ws, f"C{r}", v, fm); area(ws, r, 4, r, LAST, merge=True)
    put(ws, f"D{r}", note, sz=9, it=True, col=(ROSE if note.startswith(("ASSUMPTION", "ESTIMATE")) else MUTED)); r += 1
INP_END = r
BASIS_ROW = int(INP["BASIS"].split("$")[-1])
dvb = DataValidation(type="list", formula1=BASIS_OPTS, allow_blank=False); ws.add_data_validation(dvb); dvb.add(f"C{BASIS_ROW}")
ws[f"C{BASIS_ROW}"].font = Font(name=F, color=ROSE, bold=True, size=10)
MODELLED = f'LEFT({INP["BASIS"]},8)="MODELLED"'
# now that INP exists, write the Orders rows (they reference INP)
orders_rows()

# ---- §1 ACTUAL P&L
r = INP_END + 1
PNL_TITLE_ROW = r
r = section(r, "pnl", "1 · ACTUAL P&L — Aug 22 to Sep 21 2026, every order, every channel (edit the yellow dates for any range)",
            "Revenue is ex-tax (sales tax is pass-through). Supplier cost follows the basis switch in §0 — on ACTUAL it is the exact Alibaba / AliExpress cost per order (card fee included), on MODELLED every legging pair is re-priced at the new AliExpress supplier (§1B shows both). Orders not yet placed with a supplier use the §0 estimates. Supplier cost AND refunds are booked against the order's own date (#1056 and #1072 were refunded Sep 15–17 but sit in Week 1). Ad spend is by day (Meta day = Chicago time).")
PR = r
periods = [("Week 1\nAug 22–28", date(2026, 8, 22), date(2026, 8, 28)), ("Week 2\nAug 29–Sep 4", date(2026, 8, 29), date(2026, 9, 4)), ("Week 3\nSep 5–11", date(2026, 9, 5), date(2026, 9, 11)),
           ("Week 4\nSep 12–18", date(2026, 9, 12), date(2026, 9, 18)), ("Sep 19–21", date(2026, 9, 19), date(2026, 9, 21)), ("BASELINE\n(plan 'Now')", "=$C$8", "=$C$9"),
           ("CUSTOM\n(edit dates)", date(2026, 9, 13), date(2026, 9, 21)), ("TOTAL\nAug 22–Sep 21", date(2026, 8, 22), date(2026, 9, 21))]
put(ws, f"B{PR}", "Period", b=True, bg=GRAY_L, border=BOX); put(ws, f"B{PR+1}", "Start date", b=True, bg=GRAY_L, border=BOX); put(ws, f"B{PR+2}", "End date", b=True, bg=GRAY_L, border=BOX)
PC = [CL(3 + i) for i in range(len(periods))]  # C..J
for c, (lab, s, e) in zip(PC, periods):
    put(ws, f"{c}{PR}", lab, b=True, col=WHITE, bg=(ROSE if lab.startswith("TOTAL") else NAVY2), h="center", wrap=True, border=BOX)
    if isinstance(s, str): put(ws, f"{c}{PR+1}", s, fmt="mmm d", h="center", border=BOX, bg=GRAY_L); put(ws, f"{c}{PR+2}", e, fmt="mmm d", h="center", border=BOX, bg=GRAY_L)
    elif lab.startswith("CUSTOM"): inp(ws, f"{c}{PR+1}", s, "mmm d", h="center"); inp(ws, f"{c}{PR+2}", e, "mmm d", h="center")
    else: put(ws, f"{c}{PR+1}", s, fmt="mmm d", h="center", border=BOX, col=BLUE); put(ws, f"{c}{PR+2}", e, fmt="mmm d", h="center", border=BOX, col=BLUE)
ws.row_dimensions[PR].height = 30
TOTC = PC[-1]; BASEC = PC[5]
ws[f"B{PNL_TITLE_ROW}"] = f'="1 · P&L — Aug 22 to Sep 21 2026, every order, every channel  ·  supplier cost basis: "&{INP["BASIS"]}'


def W(c, col, extra=""):  # SUMIFS window on Orders
    return f'{OR(col)},{OR("B")},">="&{c}${PR+1},{OR("B")},"<="&{c}${PR+2}{extra}'


def DW(c, col):  # SUMIFS window on Daily Data
    return f'{DR(col)},{DR("A")},">="&{c}${PR+1},{DR("A")},"<="&{c}${PR+2}'


CNT = lambda c, extra="": f'COUNTIFS({OR("B")},">="&{c}${PR+1},{OR("B")},"<="&{c}${PR+2}{extra})'
plines = [
    ("days", "Days in period", lambda c: f"={c}{PR+2}-{c}{PR+1}+1", "0"),
    ("orders", "Orders (all channels)", lambda c: "=" + CNT(c), "#,##0"),
    ("paid", "   … paid orders (excl. free creator samples)", lambda c: "=" + CNT(c, f',{OR("K")},">0"'), "#,##0"),
    ("pairs", "Legging pairs sold", lambda c: f"=SUMIFS({W(c,'G')})", "#,##0"),
    ("otheru", "Other items sold (dresses, pants, tops)", lambda c: f"=SUMIFS({W(c,'H')})", "#,##0"),
    ("rev", "REVENUE ex-tax (products + protection + shipping)", lambda c: f"=SUMIFS({W(c,'K')})", MONEY),
    ("refund", "− Refunds", lambda c: f"=-SUMIFS({W(c,'M')})", MONEYD),
    ("cogs_x", "− Supplier cost — orders already placed with a supplier", lambda c: f"=-SUMIFS({W(c,'X', ',' + OR('U') + ', ' + chr(34) + '>0' + chr(34))})", MONEY),
    ("cogs_e", "− Supplier cost — orders not yet placed (estimated)", lambda c: f"=-SUMIFS({W(c,'X', ',' + OR('U') + ',0')})", MONEYD),
    ("fees", "− Shopify payment processing", lambda c: f"=-SUMIFS({W(c,'N')})", MONEY),
    ("gp", "PROFIT BEFORE ADS", None, MONEY),
    ("meta", "− Meta ad spend", lambda c: f"=-SUMIFS({DW(c,'B')})", MONEY),
    ("shop", "− Shop Campaigns spend", lambda c: f"=-SUMIFS({DW(c,'J')})", MONEYD),
    ("net", "NET PROFIT", None, MONEY),
    ("npd", "Net profit per day", None, MONEY),
    ("margin", "Net margin (of revenue)", None, "0.0%;[Red]-0.0%"),
    ("gpo", "Profit before ads per order", None, MONEY),
    ("mer", "Blended ROAS / MER (revenue ÷ all ad spend)", None, '0.00"x"'),
    ("roas", "Meta ROAS (Meta-reported value ÷ spend)", lambda c: f"=IFERROR(SUMIFS({DW(c,'I')})/SUMIFS({DW(c,'B')}),0)", '0.00"x"'),
    ("aov", "Average order value (paid orders, ex-tax)", None, MONEY),
    ("cpo", "Meta spend per Meta order", None, MONEY),
    ("nprof", "Orders profitable after ads", lambda c: "=" + CNT(c, f',{OR("AE")},"PROFIT"'), "#,##0"),
    ("nloss", "Orders at a loss after ads", lambda c: "=" + CNT(c, f',{OR("AE")},"LOSS"'), "#,##0"),
    ("exact", "Orders with exact supplier cost", lambda c: "=" + CNT(c, f',{OR("U")},">0"'), "#,##0"),
]
PL = {}
r = PR + 3
for k, lab, fn, fm in plines: PL[k] = r; r += 1
for k, lab, fn, fm in plines:
    rr = PL[k]; strong = k in ("gp", "net", "npd", "rev")
    put(ws, f"B{rr}", lab, b=strong, bg=(GRAY_L if strong else None), border=BOX)
    for c in PC:
        if fn: f = fn(c)
        elif k == "gp": f = f"=SUM({c}{PL['rev']}:{c}{PL['fees']})"
        elif k == "net": f = f"={c}{PL['gp']}+{c}{PL['meta']}+{c}{PL['shop']}"
        elif k == "npd": f = f"={c}{PL['net']}/{c}{PL['days']}"
        elif k == "margin": f = f"=IFERROR({c}{PL['net']}/{c}{PL['rev']},0)"
        elif k == "gpo": f = f"=IFERROR({c}{PL['gp']}/{c}{PL['paid']},0)"
        elif k == "mer": f = f"=IFERROR({c}{PL['rev']}/-({c}{PL['meta']}+{c}{PL['shop']}),0)"
        elif k == "aov": f = f"=IFERROR({c}{PL['rev']}/{c}{PL['paid']},0)"
        elif k == "cpo": f = f"=IFERROR(-{c}{PL['meta']}/{CNT(c, ',' + OR('D') + ',\"Meta\"')},0)"
        put(ws, f"{c}{rr}", f, fmt=fm, h="right", b=strong, border=BOX, bg=(ROSE_L if c == TOTC else (GRAY_L if strong else None)))
for k in ("gp", "net", "npd"):
    ws.conditional_formatting.add(f"C{PL[k]}:J{PL[k]}", FormulaRule(formula=[f"C{PL[k]}<0"], font=Font(name=F, color=RED, bold=True)))
    ws.conditional_formatting.add(f"C{PL[k]}:J{PL[k]}", FormulaRule(formula=[f"C{PL[k]}>0"], font=Font(name=F, color=GRN, bold=True)))
PL_END = r
ret_row = int(INP["RET"].split("$")[-1])
ws[f"D{ret_row}"] = f'="ASSUMPTION — "&TEXT(-{TOTC}{PL["refund"]},"$0.00")&" refunded so far on "&COUNTIF({OR("M")},">0")&" of "&{TOTC}{PL["paid"]}&" paid orders ("&TEXT(IFERROR(-{TOTC}{PL["refund"]}/{TOTC}{PL["rev"]},0),"0.0%")&" of revenue); apparel returns usually show up later, so the plan reserves "&TEXT({INP["RET"]},"0%")&". Plan only, not in the actual P&L."'
# channel table (TOTAL dates)
r += 1
put(ws, f"B{r}", "P&L BY CHANNEL — uses the TOTAL column's dates", b=True, col=WHITE, bg=NAVY2); area(ws, r, 2, r, LAST, bg=NAVY2)
r += 1; CH = r
header_row(CH, ["Line", "Meta ads", "Shop (app + Shop Campaigns)", "Organic & codes", "Free creator samples", "TOTAL", "", "How to read"], height=30)
buckets = ["Meta", "Shop", "Organic & codes", "UGC seeding"]
bw = lambda bk, col: f'SUMIFS({OR(col)},{OR("B")},">="&{TOTC}${PR+1},{OR("B")},"<="&{TOTC}${PR+2},{OR("D")},"{bk}")'
bc = lambda bk, extra="": f'COUNTIFS({OR("B")},">="&{TOTC}${PR+1},{OR("B")},"<="&{TOTC}${PR+2},{OR("D")},"{bk}"{extra})'
clines = [("Orders", lambda bk: "=" + bc(bk), "#,##0", "Attribution = Shopify customer journey: Meta if the first OR last visit came from facebook / instagram (59 of 61 converted on a Meta last visit; #1040, #1091 by first visit only)."),
          ("Legging pairs", lambda bk: "=" + bw(bk, "G"), "#,##0", ""),
          ("Revenue ex-tax", lambda bk: "=" + bw(bk, "K"), MONEY, ""),
          ("− Supplier cost", lambda bk: "=-" + bw(bk, "X"), MONEY, "Free samples cost real money to ship."),
          ("− Shopify fees & refunds", lambda bk: f"=-{bw(bk,'N')}-{bw(bk,'M')}", MONEY, ""),
          ("− Ad spend", lambda bk: {"Meta": f"=-SUMIFS({DW(TOTC,'B')})", "Shop": f"=-SUMIFS({DW(TOTC,'J')})"}.get(bk, "=0"), MONEY, "Meta spend charged to the Meta bucket, Shop Campaigns to Shop."),
          ("NET PROFIT", None, MONEY, ""),
          ("Net profit per order", None, MONEY, ""),
          ("Orders profitable / at a loss (after ads)", lambda bk: f'={bc(bk, "," + OR("AE") + ",\"PROFIT\"")}&" / "&{bc(bk, "," + OR("AE") + ",\"LOSS\"")}', None, "Per-order verdicts from the Orders tab.")]
CHR = {}
for i, (lab, fn, fm, note) in enumerate(clines):
    rr = CH + 1 + i; CHR[lab] = rr; strong = lab in ("NET PROFIT",)
    put(ws, f"B{rr}", lab, b=strong, bg=(GRAY_L if strong else None), border=BOX)
    for j, bk in enumerate(buckets):
        c = CL(3 + j)
        if fn: f = fn(bk)
        elif lab == "NET PROFIT": f = f"=SUM({c}{CHR['Revenue ex-tax']}:{c}{CHR['− Ad spend']})"
        else: f = f'=IFERROR({c}{CHR["NET PROFIT"]}/{c}{CHR["Orders"]},0)'
        put(ws, f"{c}{rr}", f, fmt=fm, h="right", b=strong, border=BOX)
    if lab.startswith("Orders profitable"): put(ws, f"G{rr}", f'=COUNTIFS({OR("B")},">="&{TOTC}${PR+1},{OR("B")},"<="&{TOTC}${PR+2},{OR("AE")},"PROFIT")&" / "&COUNTIFS({OR("B")},">="&{TOTC}${PR+1},{OR("B")},"<="&{TOTC}${PR+2},{OR("AE")},"LOSS")', h="right", b=True, border=BOX, bg=ROSE_L)
    elif lab == "Net profit per order": put(ws, f"G{rr}", f'=IFERROR(G{CHR["NET PROFIT"]}/G{CHR["Orders"]},0)', fmt=fm, h="right", b=True, border=BOX, bg=ROSE_L)
    else: put(ws, f"G{rr}", f"=SUM(C{rr}:F{rr})", fmt=fm, h="right", b=True, border=BOX, bg=ROSE_L)
    area(ws, rr, 9, rr, LAST, merge=True); put(ws, f"I{rr}", note, sz=8, it=True, col=MUTED)
ws.conditional_formatting.add(f"C{CHR['NET PROFIT']}:G{CHR['NET PROFIT']}", FormulaRule(formula=[f"C{CHR['NET PROFIT']}<0"], font=Font(name=F, color=RED, bold=True)))
ws.conditional_formatting.add(f"C{CHR['NET PROFIT']}:G{CHR['NET PROFIT']}", FormulaRule(formula=[f"C{CHR['NET PROFIT']}>0"], font=Font(name=F, color=GRN, bold=True)))
r = CH + len(clines) + 1
put(ws, f"B{r}", f'="Check: channel total net = TOTAL column net → "&IF(ABS(G{CHR["NET PROFIT"]}-{TOTC}{PL["net"]})<0.05,"✓ ties","✗ off by "&TEXT(G{CHR["NET PROFIT"]}-{TOTC}{PL["net"]},"0.00"))', sz=9, it=True, col=GRN, b=True)
r += 1

# ---- §1B SUPPLIER SWAP
r += 1
r = section(r, "swap", "1B · SUPPLIER SWAP — every legging pair bought from the new AliExpress supplier instead",
            "Both columns are always shown, whatever §0's basis switch says. ACTUAL = what you really paid Alibaba / AliExpress, order by order. MODELLED = every legging pair re-priced at aliexpress.us/item/3256807117586077 ($6.49 for a single pair, $6.17/pair from two up, $1.99 shipping waived once the supplier order clears $10, plus the sales tax AliExpress charges you). Non-legging items keep their real cost. Break-even CPA and break-even ROAS are on Meta orders only, after supplier cost, Shopify fees and the returns reserve.")
header_row(r, ["Line", "ACTUAL (as ordered)", "MODELLED (new supplier)", "Change", "How to read"], height=30)
SWH = r
mx = "," + OR("D") + ',"Meta"'
_rev, _ref, _fee = f"{TOTC}{PL['rev']}", f"{TOTC}{PL['refund']}", f"{TOTC}{PL['fees']}"
_meta, _shop = f"{TOTC}{PL['meta']}", f"{TOTC}{PL['shop']}"
_days, _ords, _pairs = f"{TOTC}{PL['days']}", f"{TOTC}{PL['orders']}", f"{TOTC}{PL['pairs']}"
mrev, mord = f"SUMIFS({W(TOTC,'K',mx)})", CNT(TOTC, mx)
mfee = f"(SUMIFS({W(TOTC,'N',mx)})+SUMIFS({W(TOTC,'M',mx)}))"
cost = {"C": f"SUMIFS({W(TOTC,'AK')})", "D": f"SUMIFS({W(TOTC,'AL')})"}
mcost = {"C": f"SUMIFS({W(TOTC,'AK',mx)})", "D": f"SUMIFS({W(TOTC,'AL',mx)})"}
ordcost = lambda n: (f"AVERAGEIFS({OR('AK')},{OR('B')},\">=\"&{TOTC}${PR+1},{OR('B')},\"<=\"&{TOTC}${PR+2},{OR('G')},{n},{OR('H')},0)",
                     f"({n}*{INP['NP2'] if n > 1 else INP['NP1']}+IF({n}*{INP['NP2'] if n > 1 else INP['NP1']}>={INP['NTHR']},0,{INP['NSHIP']}))*(1+{INP['NTAX']})")
net = lambda c: f"{_rev}+{_ref}+{_fee}+{_meta}+{_shop}-{cost[c]}"
cm = lambda c: f"({mrev}-{mcost[c]}-{mfee}-{mrev}*{INP['RET']})/{mord}"
swap_rows = [
    ("pairs", "Legging pairs bought for customers", lambda c: f"={_pairs}", "#,##0", "Same either way — only the price per pair changes."),
    ("cost", "Supplier cost — whole window", lambda c: f"={cost[c]}", MONEY, "Includes the Alibaba card fee on the actual side and AliExpress shipping + tax on the modelled side."),
    ("perpair", "   … average cost per legging pair", lambda c: f"=IFERROR({cost[c]}/{_pairs},0)", "$0.00", ""),
    ("o1", "Cost of a 1-pair order", lambda c: "=" + ordcost(1)[0 if c == "C" else 1], "$0.00", "Modelled: $6.49 + $1.99 shipping, +tax — a single pair does not clear the $10 free-shipping threshold."),
    ("o2", "Cost of a 2-pair order", lambda c: "=" + ordcost(2)[0 if c == "C" else 1], "$0.00", "Modelled: 2 × $6.17 = $12.34, ships free, +tax."),
    ("o3", "Cost of a 3-pair order", lambda c: "=" + ordcost(3)[0 if c == "C" else 1], "$0.00", "Modelled: 3 × $6.17 = $18.51, ships free, +tax."),
    ("net", "NET PROFIT — whole window", lambda c: f"={net(c)}", MONEY, "Same revenue, same fees, same ad spend — only supplier cost moves."),
    ("npd", "NET PROFIT / DAY", lambda c: f"=({net(c)})/{_days}", "$#,##0.00;[Red]-$#,##0.00", "This is the number you asked for."),
    ("ppo", "Net profit per order (all channels)", lambda c: f"=IFERROR(({net(c)})/{_ords},0)", "$0.00;[Red]-$0.00", ""),
    ("aov", "Meta AOV (revenue per Meta order)", lambda c: f"=IFERROR({mrev}/{mord},0)", "$0.00", "Same either way."),
    ("cm", "BREAK-EVEN Meta CPA at today's order mix", lambda c: f"=IFERROR({cm(c)},0)", "$0.00", "The most you can pay Meta for one purchase and still break even, after supplier cost, Shopify fees and the returns reserve, at the order mix you actually sold in this window. §8 and §9 show a higher figure because the plan assumes a richer 1 / 2 / 3-pair mix."),
    ("beroas", "BREAK-EVEN Meta ROAS at today's order mix", lambda c: f"=IFERROR(({mrev}/{mord})/({cm(c)}),0)", '0.00"x"', "AOV ÷ break-even CPA. Below this ROAS a Meta order loses money."),
    ("cpa", "Your actual Meta CPA in this window", lambda c: f"=IFERROR(-{_meta}/{mord},0)", "$0.00", "Same either way — the supplier does not change what Meta charges."),
    ("gap", "Head-room per Meta order (break-even CPA − actual CPA)", lambda c: f"=IFERROR({cm(c)}+{_meta}/{mord},0)", "$0.00;[Red]-$0.00", "Negative means every Meta order loses money at today's CPA."),
    ("tppo", "Profit per Meta order at the plan's target CPA", None, "$0.00;[Red]-$0.00", ""),
    ("tord", "Meta orders / day needed for the goal at that CPA", None, "#,##0", ""),
    ("tspd", "Meta spend / day needed for the goal at that CPA", None, "$#,##0", ""),
]
SWAPR = {}
rr = SWH + 1
for key, lab, fn, fm, note in swap_rows:
    SWAPR[key] = rr
    strong = key in ("net", "npd", "cm", "beroas")
    put(ws, f"B{rr}", lab, b=strong, bg=(GRAY_L if strong else None), border=BOX)
    if fn:
        for c in ("C", "D"): put(ws, f"{c}{rr}", fn(c), fmt=fm, h="right", b=strong, border=BOX)
        put(ws, f"E{rr}", f"=D{rr}-C{rr}", fmt=fm if fm != "#,##0" else "#,##0", h="right", border=BOX, col=MUTED)
    area(ws, rr, 6, rr, LAST, merge=True); put(ws, f"F{rr}", note, sz=8, it=True, col=MUTED)
    rr += 1
for k in ("net", "npd", "ppo", "gap", "tppo"):
    for c in ("C", "D", "E"):
        ws.conditional_formatting.add(f"{c}{SWAPR[k]}", FormulaRule(formula=[f"{c}{SWAPR[k]}<0"], font=Font(name=F, color=RED, bold=True)))
        ws.conditional_formatting.add(f"{c}{SWAPR[k]}", FormulaRule(formula=[f"{c}{SWAPR[k]}>0"], font=Font(name=F, color=GRN, bold=True)))
r = rr
SWAP_VERDICT = r
r += 2

# ---- §2 DAILY
r = section(r, "daily", "2 · NET PROFIT DAY BY DAY — Aug 22 to Sep 21 (store days, EDT)",
            "Supplier cost and refunds are booked on the Shopify order date (not when you paid Alibaba or issued the refund). Cart / checkout / completed-checkout rates are Shopify session rates on clean sessions; 'Online-store orders ÷ clean sessions' excludes $0 creator samples and Shop-app orders. Meta CPA = Meta spend ÷ Meta-attributed orders that day.")
DH2 = r
header_row(DH2, ["Date", "Orders (all)", "Pairs", "Revenue (net of refunds)", "Supplier cost", "Shopify fees", "Meta spend", "Shop spend", "NET PROFIT", "Cumulative net", "Clean sessions", "Add-to-cart rate", "Reached-checkout rate", "Completed-checkout rate (sessions)", "Online-store orders ÷ clean sessions", "Meta CPA"], height=40)
r += 1; DY0 = r
for i, d in enumerate(DAYS):
    rr = DY0 + i; dr = DD0 + i
    put(ws, f"B{rr}", f"='Daily Data'!A{dr}", fmt="ddd mmm d, yyyy", h="left", border=BOX)
    put(ws, f"C{rr}", f"=COUNTIFS({OR('B')},B{rr})", fmt="0", h="right", border=BOX)
    put(ws, f"D{rr}", f"=SUMIFS({OR('G')},{OR('B')},B{rr})", fmt="0", h="right", border=BOX)
    put(ws, f"E{rr}", f"=SUMIFS({OR('K')},{OR('B')},B{rr})-SUMIFS({OR('M')},{OR('B')},B{rr})", fmt=MONEY0, h="right", border=BOX)
    put(ws, f"F{rr}", f"=-SUMIFS({OR('X')},{OR('B')},B{rr})", fmt=MONEY0, h="right", border=BOX)
    put(ws, f"G{rr}", f"=-SUMIFS({OR('N')},{OR('B')},B{rr})", fmt=MONEY0, h="right", border=BOX)
    put(ws, f"H{rr}", f"=-'Daily Data'!B{dr}", fmt=MONEY0, h="right", border=BOX)
    put(ws, f"I{rr}", f"=-'Daily Data'!J{dr}", fmt="$#,##0;[Red]-$#,##0;-", h="right", border=BOX)
    put(ws, f"J{rr}", f"=SUM(E{rr}:I{rr})", fmt=MONEY0, h="right", border=BOX, b=True)
    put(ws, f"K{rr}", f"=SUM($J${DY0}:J{rr})", fmt=MONEY0, h="right", border=BOX)
    put(ws, f"L{rr}", f"='Daily Data'!O{dr}", fmt="#,##0", h="right", border=BOX)
    put(ws, f"M{rr}", f"=IFERROR('Daily Data'!P{dr}/'Daily Data'!O{dr},0)", fmt="0.0%", h="right", border=BOX)
    put(ws, f"N{rr}", f"=IFERROR('Daily Data'!Q{dr}/'Daily Data'!O{dr},0)", fmt="0.0%", h="right", border=BOX)
    put(ws, f"O{rr}", f"=IFERROR('Daily Data'!R{dr}/'Daily Data'!O{dr},0)", fmt="0.00%", h="right", border=BOX)
    put(ws, f"P{rr}", f'=IFERROR(COUNTIFS({OR("B")},B{rr},{OR("C")},"Online Store",{OR("K")},">0")/L{rr},0)', fmt="0.00%", h="right", border=BOX)
    put(ws, f"Q{rr}", f"=IF('Daily Data'!X{dr}>0,-H{rr}/'Daily Data'!X{dr},\"—\")", fmt="$0.00", h="right", border=BOX)
DY1 = DY0 + len(DAYS) - 1
r = DY1 + 1
put(ws, f"B{r}", "TOTAL", b=True, bg=GRAY_L, border=BOX)
for c in "CDEFGHIJ": put(ws, f"{c}{r}", f"=SUM({c}{DY0}:{c}{DY1})", fmt=MONEY0 if c in "EFGHIJ" else "0", b=True, bg=GRAY_L, border=BOX, h="right")
put(ws, f"L{r}", f"=SUM(L{DY0}:L{DY1})", fmt="#,##0", b=True, bg=GRAY_L, border=BOX, h="right")
put(ws, f"M{r}", f"=IFERROR('Daily Data'!P{DD1+1}/'Daily Data'!O{DD1+1},0)", fmt="0.0%", b=True, bg=GRAY_L, border=BOX, h="right")
put(ws, f"N{r}", f"=IFERROR('Daily Data'!Q{DD1+1}/'Daily Data'!O{DD1+1},0)", fmt="0.0%", b=True, bg=GRAY_L, border=BOX, h="right")
put(ws, f"O{r}", f"=IFERROR('Daily Data'!R{DD1+1}/'Daily Data'!O{DD1+1},0)", fmt="0.00%", b=True, bg=GRAY_L, border=BOX, h="right")
put(ws, f"P{r}", f'=IFERROR(COUNTIFS({OR("C")},"Online Store",{OR("K")},">0")/L{r},0)', fmt="0.00%", b=True, bg=GRAY_L, border=BOX, h="right"); put(ws, f"Q{r}", f"=IF('Daily Data'!X{DD1+1}>0,-H{r}/'Daily Data'!X{DD1+1},\"—\")", fmt="$0.00", b=True, bg=GRAY_L, border=BOX, h="right")
put(ws, f"K{r}", None, bg=GRAY_L, border=BOX)
DYT = r
ws.conditional_formatting.add(f"J{DY0}:J{DY1}", FormulaRule(formula=[f"J{DY0}<0"], fill=fill(RED_L), font=Font(name=F, color=RED, bold=True)))
ws.conditional_formatting.add(f"J{DY0}:J{DY1}", FormulaRule(formula=[f"J{DY0}>0"], fill=fill(GRN_L), font=Font(name=F, color=GRN, bold=True)))
r += 1
put(ws, f"B{r}", f'="Check: daily total = TOTAL period net → "&IF(ABS(J{DYT}-{TOTC}{PL["net"]})<0.05,"✓ ties","✗ off by "&TEXT(J{DYT}-{TOTC}{PL["net"]},"0.00"))&"   ·   Window: Aug 22 – Sep 21 2026, all complete store days (refreshed Sep 22)."', sz=9, it=True, col=GRN, b=True)

# ---- §3 FUNNEL
r += 2
r = section(r, "funnel", "3 · FUNNEL & CONVERSION ON CLEAN SESSIONS (bots, crawlers and your own test visits removed)",
            "'All clean' = sessions left after removing non-US, desktop, bot bursts and your own QA/test pools (Daily Data). Some bot-like direct-mobile traffic under the thresholds is still in 'clean' (~200 homepage sessions Aug 24–26, 127 leggings-page sessions Sep 7), so Week 1 and baseline all-clean rates run a little low. 'Paid' = clean sessions from Meta ads to the product pages the ads pointed at. Cart / checkout / completed rates are Shopify session rates; 'Paid checkout → order' uses Meta-attributed orders.")
FH = r
header_row(FH, ["Metric"] + [p[0] for p in periods], height=30)
put(ws, f"{TOTC}{FH}", periods[-1][0], b=True, col=WHITE, bg=ROSE, h="center", wrap=True, border=BOX)
flines = [
    ("grp", "ALL CLEAN SESSIONS"),
    ("s_raw", "Raw Shopify sessions (what Shopify shows you)", lambda c: f"=SUMIFS({DW(c,'K')})", "#,##0"),
    ("s_removed", "   removed as bots / desktop / international / owner QA", lambda c: f"=SUMIFS({DW(c,'L')})+SUMIFS({DW(c,'M')})+SUMIFS({DW(c,'N')})+SUMIFS({DW(c,'AA')})", "#,##0"),
    ("s_clean", "Clean sessions", lambda c: f"=SUMIFS({DW(c,'O')})", "#,##0"),
    ("s_atc", "Sessions that added to cart", lambda c: f"=SUMIFS({DW(c,'P')})", "#,##0"),
    ("s_rc", "Sessions that reached checkout", lambda c: f"=SUMIFS({DW(c,'Q')})", "#,##0"),
    ("s_cc", "Sessions that completed checkout", lambda c: f"=SUMIFS({DW(c,'R')})", "#,##0"),
    ("s_ord", "Online-store paid orders (excl. $0 creator samples & Shop-app orders)", lambda c: "=" + CNT(c, f',{OR("C")},"Online Store",{OR("K")},">0"'), "#,##0"),
    ("s_ord_all", "   all orders incl. Shop app + free samples (reference)", lambda c: "=" + CNT(c), "#,##0"),
    ("r_atc", "Add-to-cart rate", None, "0.00%"),
    ("r_rc", "Reached-checkout rate", None, "0.00%"),
    ("r_cc", "Completed-checkout rate (sessions)", None, "0.00%"),
    ("r_ord", "Online-store order conversion (online-store orders ÷ clean sessions)", None, "0.00%"),
    ("r_a2c", "Cart → checkout", None, "0.0%"),
    ("r_c2p", "Checkout → completed", None, "0.0%"),
    ("grp2", "PAID (META) SESSIONS ONLY"),
    ("p_s", "Paid clean sessions", lambda c: f"=SUMIFS({DW(c,'S')})", "#,##0"),
    ("p_lpv", "   vs Meta landing page views", lambda c: f"=SUMIFS({DW(c,'E')})", "#,##0"),
    ("p_atc", "Paid sessions that added to cart", lambda c: f"=SUMIFS({DW(c,'T')})", "#,##0"),
    ("p_rc", "Paid sessions that reached checkout", lambda c: f"=SUMIFS({DW(c,'U')})", "#,##0"),
    ("p_cc", "Paid sessions that completed checkout", lambda c: f"=SUMIFS({DW(c,'V')})", "#,##0"),
    ("p_ord", "Meta-attributed orders (Shopify journey)", lambda c: "=" + CNT(c, f',{OR("D")},"Meta"'), "#,##0"),
    ("p_mp", "Meta-reported purchases (pixel)", lambda c: f"=SUMIFS({DW(c,'H')})", "#,##0"),
    ("pr_atc", "Paid add-to-cart rate", None, "0.00%"),
    ("pr_rc", "Paid reached-checkout rate", None, "0.00%"),
    ("pr_cc", "Paid completed-checkout rate", None, "0.00%"),
    ("pr_ord", "Paid order conversion (Meta orders ÷ paid sessions)", None, "0.00%"),
    ("pr_a2c", "Paid cart → checkout", None, "0.0%"),
    ("pr_c2p", "Paid checkout → order (Meta orders ÷ paid reached-checkout sessions)", None, "0.0%"),
    ("grp3", "META DELIVERY"),
    ("m_sp", "Meta spend", lambda c: f"=SUMIFS({DW(c,'B')})", MONEY),
    ("m_imp", "Impressions", lambda c: f"=SUMIFS({DW(c,'C')})", "#,##0"),
    ("m_clk", "Link clicks", lambda c: f"=SUMIFS({DW(c,'D')})", "#,##0"),
    ("m_cpm", "CPM", None, "$0.00"),
    ("m_ctr", "Link CTR", None, "0.00%"),
    ("m_cpc", "CPC", None, "$0.00"),
    ("m_c2s", "Link click → paid session", None, "0.0%"),
    ("m_cpa", "Meta cost per Meta-attributed order", None, "$0.00"),
    ("m_cpp", "Meta cost per pixel purchase", None, "$0.00"),
]
FR = {}
r = FH + 1
for item in flines: FR[item[0]] = r; r += 1
for item in flines:
    k = item[0]; rr = FR[k]
    if k.startswith("grp"):
        area(ws, rr, 2, rr, LAST, bg=GRAY_L); put(ws, f"B{rr}", item[1], b=True, col=NAVY, bg=GRAY_L, sz=9); continue
    _, lab, fn, fm = item
    put(ws, f"B{rr}", lab, border=BOX, b=lab.startswith(("Clean sessions", "Order conversion", "Paid order conversion", "Meta cost per Meta")))
    for c in PC:
        if fn: f = fn(c)
        else:
            f = {"r_atc": f"=IFERROR({c}{FR['s_atc']}/{c}{FR['s_clean']},0)", "r_rc": f"=IFERROR({c}{FR['s_rc']}/{c}{FR['s_clean']},0)", "r_cc": f"=IFERROR({c}{FR['s_cc']}/{c}{FR['s_clean']},0)",
                 "r_ord": f"=IFERROR({c}{FR['s_ord']}/{c}{FR['s_clean']},0)", "r_a2c": f"=IFERROR({c}{FR['s_rc']}/{c}{FR['s_atc']},0)", "r_c2p": f"=IFERROR({c}{FR['s_cc']}/{c}{FR['s_rc']},0)",
                 "pr_atc": f"=IFERROR({c}{FR['p_atc']}/{c}{FR['p_s']},0)", "pr_rc": f"=IFERROR({c}{FR['p_rc']}/{c}{FR['p_s']},0)", "pr_cc": f"=IFERROR({c}{FR['p_cc']}/{c}{FR['p_s']},0)",
                 "pr_ord": f"=IFERROR({c}{FR['p_ord']}/{c}{FR['p_s']},0)", "pr_a2c": f"=IFERROR({c}{FR['p_rc']}/{c}{FR['p_atc']},0)", "pr_c2p": f"=IFERROR({c}{FR['p_ord']}/{c}{FR['p_rc']},0)",
                 "m_cpm": f"=IFERROR({c}{FR['m_sp']}/{c}{FR['m_imp']}*1000,0)", "m_ctr": f"=IFERROR({c}{FR['m_clk']}/{c}{FR['m_imp']},0)", "m_cpc": f"=IFERROR({c}{FR['m_sp']}/{c}{FR['m_clk']},0)",
                 "m_c2s": f"=IFERROR({c}{FR['p_s']}/{c}{FR['m_clk']},0)", "m_cpa": f"=IFERROR({c}{FR['m_sp']}/{c}{FR['p_ord']},0)", "m_cpp": f"=IFERROR({c}{FR['m_sp']}/{c}{FR['p_mp']},0)"}[k]
        put(ws, f"{c}{rr}", f, fmt=fm, h="right", border=BOX, bg=(ROSE_L if c == TOTC else None))
FUN_END = r

# ---- §4 PRODUCTS
r += 1
r = section(r, "products", "4 · WHAT IS ACTUALLY SELLING — by product and by order size (TOTAL period, from the Line Items tab)",
            "Line supplier cost = the order's exact supplier cost split across its physical units. Profit before ads only — ad spend is not split by product.")
prod_titles = defaultdict(lambda: [0, 0, 0.0]); var_rows = defaultdict(lambda: [0, 0.0])
for o in ORDERS:
    for li in o["lines"]:
        if li["qty"] == 0 or li["kind"] == "protection": continue
        t = li["title"]; prod_titles[t][0] += li["qty"]; prod_titles[t][1] += 1; prod_titles[t][2] += li["net"]
        if li["kind"] == "legging": var_rows[(t, li["variant"])][0] += li["qty"]; var_rows[(t, li["variant"])][1] += li["net"]
PH = r
header_row(PH, ["Product", "Units sold", "Orders", "Revenue (net)", "Supplier cost", "Profit before ads", "Profit per unit", "Share of units", "Avg price per unit", "Notes"], height=30)
r += 1; PP0 = r
for t, v in sorted(prod_titles.items(), key=lambda kv: -kv[1][2]):
    put(ws, f"B{r}", t[:60], border=BOX, sz=9)
    put(ws, f"C{r}", f'=SUMIFS({LR("H")},{LR("D")},B{r})', fmt="#,##0", h="right", border=BOX)
    put(ws, f"D{r}", f'=SUMPRODUCT(({LR("D")}=B{r})/COUNTIFS({LR("A")},{LR("A")},{LR("D")},{LR("D")}))', fmt="#,##0", h="right", border=BOX)
    put(ws, f"E{r}", f'=SUMIFS({LR("I")},{LR("D")},B{r})', fmt=MONEY, h="right", border=BOX)
    put(ws, f"F{r}", f'=-SUMIFS({LR("K")},{LR("D")},B{r})', fmt=MONEY, h="right", border=BOX)
    put(ws, f"G{r}", f"=E{r}+F{r}", fmt=MONEY, h="right", border=BOX, b=True)
    put(ws, f"H{r}", f"=IFERROR(G{r}/C{r},0)", fmt=MONEY, h="right", border=BOX)
    put(ws, f"I{r}", f"=IFERROR(C{r}/$C${PP0+len(prod_titles)},0)", fmt="0%", h="right", border=BOX)
    put(ws, f"J{r}", f"=IFERROR(E{r}/C{r},0)", fmt=MONEY, h="right", border=BOX)
    area(ws, r, 11, r, LAST, merge=True); put(ws, f"K{r}", "", sz=8)
    r += 1
PP1 = r - 1
put(ws, f"B{r}", "TOTAL (physical units)", b=True, bg=GRAY_L, border=BOX)
for c in "CDEFG": put(ws, f"{c}{r}", f"=SUM({c}{PP0}:{c}{PP1})", fmt=MONEY if c in "EFG" else "#,##0", b=True, bg=GRAY_L, border=BOX, h="right")
put(ws, f"H{r}", f"=IFERROR(G{r}/C{r},0)", fmt=MONEY, b=True, bg=GRAY_L, border=BOX, h="right"); put(ws, f"I{r}", 1, fmt="0%", b=True, bg=GRAY_L, border=BOX, h="right"); put(ws, f"J{r}", f"=IFERROR(E{r}/C{r},0)", fmt=MONEY, b=True, bg=GRAY_L, border=BOX, h="right")
ws.conditional_formatting.add(f"G{PP0}:G{PP1}", FormulaRule(formula=[f"G{PP0}<0"], font=Font(name=F, color=RED, bold=True)))
r += 1
put(ws, f"B{r}", f'="Check: product revenue + shipping protection "&TEXT(SUMIFS({LR("I")},{LR("G")},"protection"),"$#,##0.00")&" = Line Items total → "&IF(ABS(E{r-1}+SUMIFS({LR("I")},{LR("G")},"protection")-\'Line Items\'!$I${LI1+1})<0.05,"✓ ties","✗ check")&". Supplier cost here excludes the returned units of #1072 ("&TEXT(Orders!$X$115-F{r-1}*-1,"$0.00")&" stays in the P&L); ad spend is not split by product."', sz=9, it=True, col=MUTED)
r += 1
# order-size economics (Meta orders, TOTAL period)
put(ws, f"B{r}", "ORDER SIZE ECONOMICS — Meta orders, TOTAL period (what each order size really earns)", b=True, col=WHITE, bg=NAVY2); area(ws, r, 2, r, LAST, bg=NAVY2); r += 1
TH_ = r
header_row(TH_, ["Order size", "Orders", "Share", "Avg revenue ex-tax", "Avg supplier cost", "Avg Shopify fee", "Profit before ads / order", "Profit per pair", "Avg Meta ad cost / order", "Net after ads / order", "Orders profitable after ads"], height=36)
TIER = {}
for i, (lab, cond) in enumerate([("1 pair", "1"), ("2 pairs", "2"), ("3+ pairs", ">=3")]):
    rr = TH_ + 1 + i; TIER[i + 1] = rr
    cr = f'{OR("D")},"Meta",{OR("G")},"{cond}",{OR("B")},">="&{TOTC}${PR+1},{OR("B")},"<="&{TOTC}${PR+2}'
    put(ws, f"B{rr}", lab, b=True, border=BOX)
    put(ws, f"C{rr}", f"=COUNTIFS({cr})", fmt="0", h="right", border=BOX)
    put(ws, f"D{rr}", f"=IFERROR(C{rr}/SUM($C${TH_+1}:$C${TH_+3}),0)", fmt="0%", h="right", border=BOX)
    for c, col in zip("EFGH", ["K", "X", "N", "Z"]): put(ws, f"{c}{rr}", f"=IFERROR(AVERAGEIFS({OR(col)},{cr}),0)", fmt=MONEY, h="right", border=BOX, b=(c == "H"))
    put(ws, f"I{rr}", f"=IFERROR(H{rr}/AVERAGEIFS({OR('G')},{cr}),0)", fmt=MONEY, h="right", border=BOX)
    put(ws, f"J{rr}", f"=IFERROR(AVERAGEIFS({OR('AB')},{cr}),0)", fmt=MONEY, h="right", border=BOX)
    put(ws, f"K{rr}", f"=IFERROR(AVERAGEIFS({OR('AD')},{cr}),0)", fmt=MONEY, h="right", border=BOX, b=True)
    put(ws, f"L{rr}", f'=COUNTIFS({cr},{OR("AE")},"PROFIT")&" of "&C{rr}', h="right", border=BOX)
    ws.conditional_formatting.add(f"K{rr}", FormulaRule(formula=[f"K{rr}<0"], font=Font(name=F, color=RED, bold=True)))
    ws.conditional_formatting.add(f"K{rr}", FormulaRule(formula=[f"K{rr}>0"], font=Font(name=F, color=GRN, bold=True)))
r = TH_ + 4
area(ws, r, 2, r + 1, LAST, merge=True, bg=AMB_L)
put(ws, f"B{r}", f'="A 3+-pair order leaves "&TEXT(H{TH_+3},"$0")&" before ads vs "&TEXT(H{TH_+1},"$0")&" for a single pair ("&TEXT(IFERROR(H{TH_+3}/H{TH_+1},0),"0.0")&"×). Today "&TEXT(D{TH_+3},"0%")&" of Meta orders are 3+ packs and "&TEXT(D{TH_+1},"0%")&" are single pairs. Moving the mix toward multi-packs is the cheapest profit lever you have."', sz=9, b=True, col=NAVY, wrap=True)
r += 3
# legging variants top
put(ws, f"B{r}", "LEGGINGS BY COLOR / SIZE (top 15 by units)", b=True, col=WHITE, bg=NAVY2); area(ws, r, 2, r, 7, bg=NAVY2)
put(ws, f"I{r}", "HOW THEY WERE PAID FOR (Shopify)", b=True, col=WHITE, bg=NAVY2); area(ws, r, 9, r, 13, bg=NAVY2); r += 1
header_row(r, ["Product · variant (color / size)", "Units", "Revenue", "Share of legging units"], height=24)
for i, l in enumerate(["Payment", "Orders", "Fees paid", "Avg fee %"]): put(ws, f"{CL(9+i)}{r}", l, b=True, col=WHITE, bg=NAVY2, h="center", sz=9, border=BOX)
VR0 = r + 1; r += 1
vlist = sorted(var_rows.items(), key=lambda kv: -kv[1][0])[:15]
tot_leg_units = sum(v[0] for v in var_rows.values())
SHORT = {"UltraSculpt™ Leggings": "UltraSculpt", "UltraSculpt™ Leggings High Rise": "UltraSculpt High Rise"}
for (t, v), (u, net) in vlist:
    short = SHORT.get(t, "L'Amour UltraSculpt" if "L'Amour" in t or "L’Amour" in t else t[:22])
    put(ws, f"B{r}", f"{short} · {v[:30] or '(no variant)'}", border=BOX, sz=9); put(ws, f"C{r}", u, fmt="#,##0", h="right", border=BOX, col=BLUE); put(ws, f"D{r}", round(net, 2), fmt=MONEY, h="right", border=BOX, col=BLUE)
    put(ws, f"E{r}", f"=C{r}/{tot_leg_units}", fmt="0%", h="right", border=BOX); r += 1
VR1 = r - 1
gw_rows = ["Shopify Payments (card / wallet)", "Shop Pay Installments", "PayPal via Shopify", "Shop Cash + card (Shop app)", "No payment ($0 sample)"]
rr = VR0
for lab in gw_rows:
    put(ws, f"I{rr}", lab, border=BOX, sz=9); put(ws, f"J{rr}", f'=COUNTIF({OR("AI")},I{rr})', fmt="0", h="right", border=BOX); put(ws, f"K{rr}", f'=SUMIFS({OR("N")},{OR("AI")},I{rr})', fmt=MONEY, h="right", border=BOX)
    put(ws, f"L{rr}", f'=IFERROR(K{rr}/SUMIFS({OR("K")},{OR("AI")},I{rr}),0)', fmt="0.0%", h="right", border=BOX, sz=9); rr += 1
put(ws, f"I{rr}", "TOTAL", b=True, bg=GRAY_L, border=BOX); put(ws, f"J{rr}", f"=SUM(J{VR0}:J{rr-1})", fmt="0", h="right", border=BOX, b=True, bg=GRAY_L); put(ws, f"K{rr}", f"=SUM(K{VR0}:K{rr-1})", fmt=MONEY, h="right", border=BOX, b=True, bg=GRAY_L)
put(ws, f"L{rr}", f'=IF(ABS(K{rr}-Orders!$N${O1+1})<0.05,"✓ ties P&L","✗")', sz=8, h="center", border=BOX, bg=GRAY_L); rr += 1
put(ws, f"I{rr}", "Shop Pay Installments fees are estimated (5.9% + $0.30) — Shopify does not report them.", sz=8, it=True, col=MUTED); rr += 1
r = max(VR1, rr) + 1

# ---- §5 ORDER BY ORDER
r += 1
r = section(r, "orders", "5 · ORDER BY ORDER — was each order profitable? (all 109 orders; full detail on the Orders tab)",
            "Profit before ads = revenue (already net of refunds: #1056 −$14.90, #1072 −$25.43) − Shopify fee − supplier cost. Net after ads also subtracts that day's Meta spend split across the day's Meta orders (and the Shop Campaigns charge on Shop orders). Free creator samples show their cost. Red supplier status = customer paid but nothing ordered yet.")
OH2 = r
header_row(OH2, ["Order (click)", "Date", "Bucket", "Items sold", "Pairs", "Revenue ex-tax (net of refunds)", "Shopify fee", "Supplier cost", "Cost source", "Profit before ads", "Meta ad cost", "Shop ad cost", "NET AFTER ADS", "Verdict", "Supplier order (click)", "Supplier status"], height=36)
r += 1; OO0 = r
for i, o in enumerate(ORDERS):
    rr = OO0 + i; orow = O0 + i
    put(ws, f"B{rr}", o["name"], b=True, border=BOX, link=o["url"])
    put(ws, f"C{rr}", f"=Orders!B{orow}", fmt="mmm d", h="center", border=BOX, sz=9)
    put(ws, f"D{rr}", f"=Orders!D{orow}", sz=8, border=BOX)
    put(ws, f"E{rr}", f"=Orders!F{orow}", sz=8, border=BOX)
    put(ws, f"F{rr}", f"=Orders!G{orow}", h="center", border=BOX, sz=9)
    put(ws, f"G{rr}", f"=Orders!K{orow}-Orders!M{orow}", fmt=MONEY, border=BOX, sz=9)
    put(ws, f"H{rr}", f"=Orders!N{orow}", fmt=MONEYD, border=BOX, sz=9)
    put(ws, f"I{rr}", f"=Orders!X{orow}", fmt=MONEY, border=BOX, sz=9)
    put(ws, f"J{rr}", f"=Orders!Y{orow}", sz=7, border=BOX)
    put(ws, f"K{rr}", f"=Orders!Z{orow}", fmt=MONEY, border=BOX, b=True, sz=9)
    put(ws, f"L{rr}", f"=Orders!AB{orow}", fmt=MONEYD, border=BOX, sz=9)
    put(ws, f"M{rr}", f"=Orders!AC{orow}", fmt=MONEYD, border=BOX, sz=9)
    put(ws, f"N{rr}", f"=Orders!AD{orow}", fmt=MONEY, border=BOX, b=True, sz=9)
    put(ws, f"O{rr}", f"=Orders!AE{orow}", h="center", border=BOX, b=True, sz=8)
    if o["ali_ids"]: put(ws, f"P{rr}", "Alibaba " + o["ali_ids"][0][:10] + ("…" if len(o["ali_ids"]) > 1 else ""), sz=8, border=BOX, link=f"https://biz.alibaba.com/ta/detail.htm?orderId={o['ali_ids'][0]}")
    elif o["ae_ids"]: put(ws, f"P{rr}", "AliExpress " + o["ae_ids"][0][:10], sz=8, border=BOX, link=f"https://www.aliexpress.us/p/order/detail.html?orderId={o['ae_ids'][0]}")
    else: put(ws, f"P{rr}", "—", h="center", border=BOX, sz=8)
    put(ws, f"Q{rr}", f"=Orders!AF{orow}", sz=7, border=BOX)
OO1 = OO0 + len(ORDERS) - 1
r = OO1 + 1
put(ws, f"B{r}", "TOTAL", b=True, bg=GRAY_L, border=BOX)
for c in "FGHIKLMN": put(ws, f"{c}{r}", f"=SUM({c}{OO0}:{c}{OO1})", fmt=MONEY if c != "F" else "0", b=True, bg=GRAY_L, border=BOX)
put(ws, f"O{r}", f'=COUNTIF(O{OO0}:O{OO1},"PROFIT")&" / "&COUNTIF(O{OO0}:O{OO1},"LOSS")', b=True, bg=GRAY_L, border=BOX, h="center", sz=9)
OOT = r
ws.conditional_formatting.add(f"O{OO0}:O{OO1}", FormulaRule(formula=[f'O{OO0}="PROFIT"'], font=Font(name=F, color=WHITE, bold=True), fill=fill(GRN)))
ws.conditional_formatting.add(f"O{OO0}:O{OO1}", FormulaRule(formula=[f'O{OO0}="LOSS"'], font=Font(name=F, color=WHITE, bold=True), fill=fill(RED)))
ws.conditional_formatting.add(f"J{OO0}:J{OO1}", FormulaRule(formula=[f'LEFT(J{OO0},8)="ESTIMATE"'], fill=fill(AMB_L)))
ws.conditional_formatting.add(f"N{OO0}:N{OO1}", FormulaRule(formula=[f"N{OO0}<0"], font=Font(name=F, color=RED)))
r += 1
put(ws, f"B{r}", f'="Meta spend on days with no Meta-attributed order (not allocated to any order): "&TEXT(-{TOTC}{PL["meta"]}-L{OOT},"$#,##0.00")&"  ·  per-order net + unallocated spend = P&L net → "&IF(ABS(N{OOT}-(-{TOTC}{PL["meta"]}-L{OOT})-{TOTC}{PL["net"]}-(-{TOTC}{PL["shop"]}-M{OOT}))<0.05,"✓ ties","✗ check")', sz=9, it=True, col=MUTED)

# ---- §6 SUPPLIER COSTS
r += 2
r = section(r, "supplier", "6 · SUPPLIER COSTS — where every COGS number comes from (Alibaba Orders + AliExpress Orders tabs)",
            "Alibaba (Yiwu Nessaj) ships DDP straight to the customer with import duty included, no sales tax (exemption). AliExpress was used for the August orders and for non-legging items.")
SH6 = r
header_row(SH6, ["Source", "Supplier orders", "Counted as COGS", "Units", "Cost counted (ex-tax)", "Still unpaid / not shipped", "", "Read"], height=30)
r += 1
put(ws, f"B{r}", "Alibaba — Yiwu Nessaj Clothing", border=BOX, b=True, link="https://biz.alibaba.com/order/list.htm")
put(ws, f"C{r}", f"=COUNTA('Alibaba Orders'!A{AL0}:A{AL1})", fmt="0", h="right", border=BOX); put(ws, f"D{r}", f'=COUNTIF(\'Alibaba Orders\'!U{AL0}:U{AL1},"Yes")', fmt="0", h="right", border=BOX)
put(ws, f"E{r}", f'=SUMIFS(\'Alibaba Orders\'!F{AL0}:F{AL1},\'Alibaba Orders\'!U{AL0}:U{AL1},"Yes")', fmt="0", h="right", border=BOX)
put(ws, f"F{r}", f"='Alibaba Orders'!R{AL1+1}*(1+{INP['AFEE']})", fmt=MONEY, h="right", border=BOX, b=True)
put(ws, f"G{r}", f'=COUNTIF(\'Alibaba Orders\'!C{AL0}:C{AL1},"Waiting for payment")&" waiting for payment"', h="right", border=BOX, sz=9)
area(ws, r, 9, r, LAST, merge=True); put(ws, f"I{r}", "Card fee (input above) added on top of the ex-tax cost. Orders closed by you, your own samples and the $25 China-domestic order are excluded.", sz=8, it=True, col=MUTED)
r += 1
put(ws, f"B{r}", "AliExpress — dropship (Aug orders + non-legging items)", border=BOX, b=True, link="https://www.aliexpress.us/p/order/index.html")
put(ws, f"C{r}", f"=COUNTA('AliExpress Orders'!A{AE0}:A{AE1})", fmt="0", h="right", border=BOX); put(ws, f"D{r}", f'=COUNTIF(\'AliExpress Orders\'!O{AE0}:O{AE1},"Yes")', fmt="0", h="right", border=BOX)
put(ws, f"E{r}", f"='AliExpress Orders'!J{AE1+1}", fmt="0", h="right", border=BOX); put(ws, f"F{r}", f"='AliExpress Orders'!M{AE1+1}", fmt=MONEY, h="right", border=BOX, b=True)
put(ws, f"G{r}", f'=COUNTIF(\'AliExpress Orders\'!B{AE0}:B{AE1},"Expired")&" expired (never paid)"', h="right", border=BOX, sz=9)
area(ws, r, 9, r, LAST, merge=True); put(ws, f"I{r}", "Expired AliExpress orders were re-placed on Alibaba, so they cost $0. Only paid AliExpress orders count.", sz=8, it=True, col=MUTED)
r += 1
put(ws, f"B{r}", "Estimates (orders with no supplier order yet)", border=BOX, b=True)
put(ws, f"C{r}", f'=COUNTIFS({OR("U")},0,{OR("G")},">0")+COUNTIFS({OR("U")},0,{OR("H")},">0")', fmt="0", h="right", border=BOX); put(ws, f"D{r}", "—", h="center", border=BOX)
put(ws, f"E{r}", f"=SUM({OR('V')})", fmt="0", h="right", border=BOX); put(ws, f"F{r}", f"=SUM({OR('W')})", fmt=MONEY, h="right", border=BOX, b=True)
put(ws, f"G{r}", f'=COUNTIFS({OR("Y")},"ESTIMATE — not yet ordered*")&" orders NOT YET ORDERED"', h="right", border=BOX, sz=9, col=RED, b=True)
area(ws, r, 9, r, LAST, merge=True); put(ws, f"I{r}", "Estimated at your actual average Alibaba cost per order size. These customers have not been shipped yet — place the Alibaba orders.", sz=8, it=True, col=RED)
r += 1
put(ws, f"B{r}", "TOTAL supplier cost in the P&L", border=BOX, b=True, bg=GRAY_L)
put(ws, f"F{r}", f"=SUM(F{r-3}:F{r-1})", fmt=MONEY, h="right", border=BOX, b=True, bg=GRAY_L)
put(ws, f"G{r}", f'=IF(ABS(F{r}-Orders!X{O1+1})<0.05,"✓ ties to Orders tab","✗ check")', sz=9, h="right", border=BOX, bg=GRAY_L, col=GRN, b=True)
for c in "CDE": put(ws, f"{c}{r}", None, bg=GRAY_L, border=BOX)
r += 2
put(ws, f"B{r}", "ORDERS WAITING TO BE PLACED WITH THE SUPPLIER (customer paid, order not marked fulfilled in Shopify, no Alibaba / AliExpress order found)", b=True, col=WHITE, bg=RED); area(ws, r, 2, r, LAST, bg=RED); r += 1
header_row(r, ["Order", "Date", "Customer", "Items", "Pairs", "Revenue", "Est. supplier cost", "Days waiting"], height=24); r += 1
NY0 = r
for o in ORDERS:
    if not o["ali_ids"] and not o["ae_ids"] and o["pairs"] + o["other"] > 0 and o["fulfillment"] != "FULFILLED" and o["refunds"] == 0:
        orow = O0 + ORDERS.index(o)
        put(ws, f"B{r}", o["name"], b=True, border=BOX, link=o["url"]); put(ws, f"C{r}", f"=Orders!B{orow}", fmt="mmm d", h="center", border=BOX)
        put(ws, f"D{r}", initials(o["ship_name"]) + f" · {o['ship_city'][:12]}, {o['ship_state']}", sz=8, border=BOX); put(ws, f"E{r}", o["items_text"][:60], sz=8, border=BOX)
        put(ws, f"F{r}", f"=Orders!G{orow}", h="center", border=BOX); put(ws, f"G{r}", f"=Orders!K{orow}", fmt=MONEY, border=BOX); put(ws, f"H{r}", f"=Orders!X{orow}", fmt=MONEY, border=BOX)
        put(ws, f"I{r}", f"=DATE(2026,9,20)-Orders!B{orow}", fmt="0", h="center", border=BOX, col=RED, b=True); r += 1
if r == NY0: put(ws, f"B{r}", "None — every paid order has a supplier order.", it=True, col=GRN); r += 1

# ---- §7 META CREATIVES
r += 1
r = section(r, "ads", "7 · META ADS — what the money bought (Aug 22 – Sep 21; every ad on the Meta Ads tab)",
            "Grouped by creative angle across all ad sets. Verdict uses the plan's target CPA (§8). Purchases and value are Meta-reported (pixel), so they run a little higher than Shopify.")
agg = defaultdict(lambda: [0.0, 0, 0, 0, 0, 0, 0.0])
for a in M.get("ads_window", []):
    k = (a.get("ad_name") or "").replace("UGC - ", "").replace(" via Halara", "").replace(" Via Halara", "").replace(" Angle", "").strip() or "(unnamed)"
    x = agg[k]; x[0] += a.get("spend") or 0; x[1] += a.get("impressions") or 0; x[2] += a.get("link_clicks") or 0
    x[3] += a.get("actions_offsite_conversion_fb_pixel_add_to_cart", a.get("add_to_cart", 0)) or 0; x[4] += a.get("actions_offsite_conversion_fb_pixel_initiate_checkout", a.get("initiate_checkout", 0)) or 0
    x[5] += a.get("actions_offsite_conversion_fb_pixel_purchase", a.get("purchases", 0)) or 0; x[6] += a.get("action_values_offsite_conversion_fb_pixel_purchase", a.get("value", 0)) or 0
CH7 = r
header_row(CH7, ["Creative (angle)", "Spend", "Impressions", "Link clicks", "CPM", "Link CTR", "Pixel add to carts", "Pixel checkouts", "Purchases", "Revenue (Meta)", "Cost per purchase", "ROAS", "Share of spend", "Verdict"], height=32)
r += 1; CR0 = r
order_ = sorted(agg.items(), key=lambda kv: -kv[1][0]); top = order_[:14]; rest = order_[14:]
rest_sum = [sum(v[i] for _, v in rest) for i in range(7)]
rows7 = top + ([(f"All other angles ({len(rest)})", rest_sum)] if rest else [])
for name, v in rows7:
    put(ws, f"B{r}", name[:44], border=BOX, sz=9)
    for c, val, fm in zip("CDE", v[:3], [MONEY, "#,##0", "#,##0"]): put(ws, f"{c}{r}", round(val, 2), fmt=fm, h="right", border=BOX, col=BLUE)
    put(ws, f"F{r}", f"=IF(D{r}>0,C{r}/D{r}*1000,0)", fmt="$0.00", h="right", border=BOX); put(ws, f"G{r}", f"=IF(D{r}>0,E{r}/D{r},0)", fmt="0.00%", h="right", border=BOX)
    for c, val in zip("HIJ", v[3:6]): put(ws, f"{c}{r}", int(val), fmt="#,##0", h="right", border=BOX, col=BLUE)
    put(ws, f"K{r}", round(v[6], 2), fmt=MONEY, h="right", border=BOX, col=BLUE)
    put(ws, f"L{r}", f'=IF(J{r}>0,C{r}/J{r},"—")', fmt="$0.00", h="right", border=BOX, b=True); put(ws, f"M{r}", f"=IF(C{r}>0,K{r}/C{r},0)", fmt='0.00"x"', h="right", border=BOX)
    put(ws, f"N{r}", f"=C{r}/$C${CR0+len(rows7)}", fmt="0%", h="right", border=BOX)
    r += 1
CR1 = r - 1
for txt, fc, bgc in (("SCALE", WHITE, GRN), ("KEEP", GRN, GRN_L), ("OVER BREAK-EVEN", AMB, AMB_L), ("KILL — 0 SALES", WHITE, RED), ("TOO EARLY", MUTED, GRAY_L)):
    ws.conditional_formatting.add(f"O{CR0}:O{CR1}", FormulaRule(formula=[f'O{CR0}="{txt}"'], font=Font(name=F, color=fc, bold=True), fill=fill(bgc)))
put(ws, f"B{r}", "TOTAL", b=True, bg=GRAY_L, border=BOX)
for c in "CDEHIJK": put(ws, f"{c}{r}", f"=SUM({c}{CR0}:{c}{CR1})", fmt=MONEY if c in "CK" else "#,##0", b=True, bg=GRAY_L, border=BOX, h="right")
put(ws, f"F{r}", f"=C{r}/D{r}*1000", fmt="$0.00", b=True, bg=GRAY_L, border=BOX, h="right"); put(ws, f"G{r}", f"=E{r}/D{r}", fmt="0.00%", b=True, bg=GRAY_L, border=BOX, h="right")
put(ws, f"L{r}", f"=C{r}/J{r}", fmt="$0.00", b=True, bg=GRAY_L, border=BOX, h="right"); put(ws, f"M{r}", f"=K{r}/C{r}", fmt='0.00"x"', b=True, bg=GRAY_L, border=BOX, h="right")
CRT = r
r += 2

# ---- §8 ENGINE
r = section(r, "engine", "8 · WORK BACKWARDS — what has to be true every day to net the goal (scenario engine)",
            "'Now' = the BASELINE period in §1 (edit its dates in the control panel). Yellow = a target you choose; grey = same as the column to the left. Column I mirrors the scenario picked in the control panel.")
SCEN = ["Now (baseline)", "A · Fix Checkout Funnel", "B · A + 3-Pack Push", "C · $2K Realistic Plan", "D · Stretch (top 10%)", "Custom (edit me)"]
EH = r
header_row(EH, ["Metric"] + SCEN + ["SELECTED ▸"], height=32)
put(ws, f"I{EH}", "=C7", b=True, col=WHITE, bg=ROSE, h="center", wrap=True, sz=9, border=BOX)
area(ws, EH, 10, EH, LAST, bg=NAVY2, merge=True); put(ws, f"J{EH}", "How to read it / what moves it", b=True, col=WHITE, bg=NAVY2, sz=9)
dv2 = DataValidation(type="list", formula1=f"$C${EH}:$H${EH}", allow_blank=False); ws.add_data_validation(dv2); dv2.add("C7")
r = EH + 1
B = BASEC  # baseline column letter in §1
bcr = lambda cond: f'{OR("D")},"Meta",{OR("G")},"{cond}",{OR("B")},">="&{B}${PR+1},{OR("B")},"<="&{B}${PR+2}'
R = {}
eng = [
    ("group", "META · order-size mix (inputs)"),
    ("mix1", "Share of Meta legging orders with 1 pair", [f"=IFERROR(COUNTIFS({bcr('1')})/COUNTIFS({bcr('>=1')}),0)", "=C{r}", 0.20, 0.20, 0.10, 0.20], "0%", "Excludes Meta orders with no leggings (bikers / shorts). Pre-select the 3-pack as 'Most Popular'; show price per pair."),
    ("mix2", "Share with 2 pairs", [f"=IFERROR(COUNTIFS({bcr('2')})/COUNTIFS({bcr('>=1')}),0)", "=C{r}", 0.45, 0.45, 0.45, 0.45], "0%", ""),
    ("mix3", "Share with 3+ pairs", "=1-{mix1}-{mix2}", "0%", "Calculated."),
    ("aov1", "Revenue per 1-pair order (ex-tax)", [f"=IFERROR(AVERAGEIFS({OR('K')},{bcr('1')}),{TOTC}{PL['aov']})", "=C{r}", "=D{r}", "=E{r}", "=F{r}", 44.34], "$0.00", "Actual averages of your Meta orders in the baseline."),
    ("aov2", "Revenue per 2-pair order", [f"=IFERROR(AVERAGEIFS({OR('K')},{bcr('2')}),{TOTC}{PL['aov']})", "=C{r}", "=D{r}", "=E{r}", "=F{r}", 75.58], "$0.00", ""),
    ("aov3", "Revenue per 3+-pair order", [f"=IFERROR(AVERAGEIFS({OR('K')},{bcr('>=3')}),{TOTC}{PL['aov']})", "=C{r}", "=D{r}", "=E{r}", "=F{r}", 106.76], "$0.00", ""),
    ("cost1", "Supplier cost per 1-pair order (incl. card fee)", [f"=IFERROR(AVERAGEIFS({OR('X')},{bcr('1')}),{INP['C1']}*(1+{INP['AFEE']}))", "=C{r}", "=D{r}", "=E{r}", "=F{r}", 16.92], "$0.00", "Actual average of the baseline Meta orders on the §0 supplier-cost basis (switch §0 to MODELLED and the whole plan — break-even CPA, target CPA, orders and spend — re-solves on the new supplier)."),
    ("cost2", "Supplier cost per 2-pair order", [f"=IFERROR(AVERAGEIFS({OR('X')},{bcr('2')}),{INP['C2']}*(1+{INP['AFEE']}))", "=C{r}", "=D{r}", "=E{r}", "=F{r}", 26.33], "$0.00", ""),
    ("cost3", "Supplier cost per 3+-pair order", [f"=IFERROR(AVERAGEIFS({OR('X')},{bcr('>=3')}),{INP['C3']}*(1+{INP['AFEE']}))", "=C{r}", "=D{r}", "=E{r}", "=F{r}", 41.28], "$0.00", ""),
    ("group", "META · delivery (inputs)"),
    ("cpm", "CPM", [f"={B}{FR['m_cpm']}", "=C{r}", "=D{r}", 40, 35, 40], "$0.00", "Consolidate into 1 broad Sales campaign with 4–6 proven ads."),
    ("ctr", "Link CTR", [f"={B}{FR['m_ctr']}", "=C{r}", "=D{r}", 0.035, 0.04, 0.035], "0.00%", "Plan assumes CTR fades as you scale to broader audiences."),
    ("c2s", "Link click → paid session", [f"={B}{FR['m_c2s']}", "=C{r}", "=D{r}", 0.97, 0.97, 0.97], "0.0%", "Page speed."),
    ("group", "META · site funnel on paid clean sessions (inputs)"),
    ("atcr", "Session → add to cart", [f"={B}{FR['pr_atc']}", 0.13, "=D{r}", 0.13, 0.14, 0.13], "0.0%", "Reviews + UGC above the fold."),
    ("a2c", "Add to cart → reached checkout", [f"={B}{FR['pr_a2c']}", 0.55, "=D{r}", 0.55, 0.58, 0.55], "0.0%", "Cart drawer with one big Checkout button + express wallets."),
    ("c2p", "Reached checkout → order", [f"={B}{FR['pr_c2p']}", 0.60, "=D{r}", 0.60, 0.65, 0.60], "0.0%", "Show shipping early, abandoned-checkout emails."),
    ("group", "SHOP CHANNEL (inputs)"),
    ("shop_o", "Shop orders / day", [f"=IFERROR(COUNTIFS({OR('D')},\"Shop\",{OR('B')},\">=\"&{B}${PR+1},{OR('B')},\"<=\"&{B}${PR+2})/{B}{PL['days']},0)", "=C{r}", "=D{r}", 3, 6, 3], "0.0", "Shop app + Shop Campaigns orders."),
    ("shop_aov", "Shop revenue per order", [f"=IFERROR(AVERAGEIFS({OR('K')},{OR('D')},\"Shop\",{OR('B')},\">=\"&{B}${PR+1},{OR('B')},\"<=\"&{B}${PR+2}),45)", "=C{r}", "=D{r}", "=E{r}", "=F{r}", 45], "$0.00", ""),
    ("shop_cost", "Shop supplier cost per order", [f"=IFERROR(AVERAGEIFS({OR('X')},{OR('D')},\"Shop\",{OR('B')},\">=\"&{B}${PR+1},{OR('B')},\"<=\"&{B}${PR+2}),{INP['NONLEG']})", "=C{r}", "=D{r}", "=E{r}", "=F{r}", 17], "$0.00", "Actual average."),
    ("shop_cpo", "Shop Campaigns cost per order", [f"=IFERROR(-{B}{PL['shop']}/({B}{R.get('shop_o', 0)}*1),{INP['SHOPBID']})"] + [f"={INP['SHOPBID']}"] * 4 + [16.48], "$0.00", "Now = baseline Shop spend ÷ Shop orders."),
    ("group", "UNIT ECONOMICS PER META ORDER (calculated)"),
    ("aov", "Revenue per Meta order (blended)", "={mix1}*{aov1}+{mix2}*{aov2}+{mix3}*{aov3}", "$0.00", "Mix × revenue per order size."),
    ("units", "Pairs per Meta order", "={mix1}+2*{mix2}+3*{mix3}", "0.00", ""),
    ("cogs_o", "Supplier cost per order", "={mix1}*{cost1}+{mix2}*{cost2}+{mix3}*{cost3}", "$0.00", "Mix × actual cost per order size."),
    ("fees_o", "Shopify fee per order", f"={{aov}}*{INP['FEEPCT']}+{INP['FIX']}", "$0.00", ""),
    ("ret_o", "Returns reserve per order", f"={{aov}}*{INP['RET']}", "$0.00", ""),
    ("cm", "Profit before ads per order = break-even CPA", "={aov}-{cogs_o}-{fees_o}-{ret_o}", "$0.00", "The most you can pay Meta for a purchase and break even."),
    ("cmp", "Margin before ads", "={cm}/{aov}", "0.0%", ""),
    ("be_roas", "Break-even Meta ROAS", "={aov}/{cm}", '0.00"x"', ""),
    ("group", "META AD EFFICIENCY (calculated)"),
    ("cpc", "CPC (link)", "={cpm}/(1000*{ctr})", "$0.00", ""),
    ("cvr", "Order conversion on paid sessions", "={atcr}*{a2c}*{c2p}", "0.00%", "The three funnel rates multiplied."),
    ("cpa", "Meta cost per order", "={cpc}/({c2s}*{cvr})", "$0.00", "CPC ÷ (click→session × conversion)."),
    ("roas", "Meta ROAS (Shopify revenue basis)", "={aov}/{cpa}", '0.00"x"', ""),
    ("ppo", "NET PROFIT PER META ORDER (after ads)", "={cm}-{cpa}", "$0.00;[Red]-$0.00", "Must be positive or no amount of spend reaches the goal."),
    ("group", "SHOP CHANNEL (calculated)"),
    ("shop_ppo", "Shop net profit per order", f"={{shop_aov}}-{{shop_cost}}-({{shop_aov}}*{INP['FEEPCT']}+{INP['FIX']})-{{shop_aov}}*{INP['RET']}-{{shop_cpo}}", "$0.00;[Red]-$0.00", ""),
    ("shop_npd", "Shop net profit / day", "={shop_o}*{shop_ppo}", "$#,##0;[Red]-$#,##0", ""),
    ("group", "WORK BACKWARDS → WHAT YOU NEED EVERY DAY"),
    ("need_meta", "Profit Meta must deliver / day", f"={GOAL}+{INP['OVERHEAD']}-{{shop_npd}}", "$#,##0", "Goal + overhead − Shop profit."),
    ("orders", "Meta orders / day", '=IF({ppo}<=0,"Not reachable",MAX(0,{need_meta})/{ppo})', "#,##0.0", ""),
    ("spend", "Meta ad spend / day", '=IF(ISNUMBER({orders}),{orders}*{cpa},"—")', "$#,##0", ""),
    ("rev", "Meta revenue / day", '=IF(ISNUMBER({orders}),{orders}*{aov},"—")', "$#,##0", ""),
    ("clicks", "Link clicks / day", '=IF(ISNUMBER({orders}),{orders}/({c2s}*{cvr}),"—")', "#,##0", ""),
    ("impr", "Impressions / day", '=IF(ISNUMBER({orders}),{clicks}/{ctr},"—")', "#,##0", ""),
    ("sess", "Paid clean sessions / day", '=IF(ISNUMBER({orders}),{clicks}*{c2s},"—")', "#,##0", ""),
    ("atcn", "Add-to-carts / day", '=IF(ISNUMBER({orders}),{sess}*{atcr},"—")', "#,##0", ""),
    ("rcn", "Reached checkouts / day", '=IF(ISNUMBER({orders}),{atcn}*{a2c},"—")', "#,##0", ""),
    ("t_orders", "TOTAL orders / day (Meta + Shop)", '=IF(ISNUMBER({orders}),{orders}+{shop_o},"—")', "#,##0.0", "Orders the supplier must ship every day."),
    ("t_spend", "TOTAL ad spend / day", '=IF(ISNUMBER({orders}),{spend}+{shop_o}*{shop_cpo},"—")', "$#,##0", ""),
    ("t_rev", "TOTAL revenue / day", '=IF(ISNUMBER({orders}),{rev}+{shop_o}*{shop_aov},"—")', "$#,##0", ""),
    ("t_cogs", "TOTAL supplier cost / day (cash to Alibaba)", '=IF(ISNUMBER({orders}),{orders}*{cogs_o}+{shop_o}*{shop_cost},"—")', "$#,##0", ""),
    ("mer", "Blended ROAS (MER)", '=IF(ISNUMBER({orders}),{t_rev}/{t_spend},"—")', '0.00"x"', ""),
    ("pairsd", "Pairs to ship / day", '=IF(ISNUMBER({orders}),{orders}*{units},"—")', "#,##0", ""),
    ("npd", "NET PROFIT / DAY", f"=IF(ISNUMBER({{orders}}),{{orders}}*{{ppo}}+{{shop_npd}}-{INP['OVERHEAD']},{B}{FR['p_ord']}/{B}{PL['days']}*{{ppo}}+{{shop_npd}}-{INP['OVERHEAD']})", "$#,##0;[Red]-$#,##0", "If not reachable, shows the model's profit at baseline volume."),
    ("mult", "Ad spend vs baseline (×)", f"=IF(ISNUMBER({{t_spend}}),{{t_spend}}/IFERROR(-({B}{PL['meta']}+{B}{PL['shop']})/{B}{PL['days']},1),\"—\")", '0.0"×"', ""),
    ("verdict", "VERDICT", '=IF(NOT(ISNUMBER({orders})),"NOT REACHABLE",IF({mult}>10,"NEEDS A RAMP",IF({mult}>3,"STRETCH","REACHABLE")))', None, "Needs a ramp = over 10× today's spend → scale over weeks (§11)."),
]
rr = r
for item in eng:
    if item[0] == "group": rr += 1; continue
    R[item[0]] = rr; rr += 1
# fix shop_cpo Now formula now that R is known
for idx, item in enumerate(eng):
    if item[0] == "shop_cpo":
        eng[idx] = ("shop_cpo", item[1], [f"=IFERROR(-{B}{PL['shop']}/{B}{PL['days']}/C{R['shop_o']},{INP['SHOPBID']})"] + [f"={INP['SHOPBID']}"] * 4 + [16.48], "$0.00", item[4])


def sub(template, col, row):
    def rep(m):
        key = m.group(1)
        return str(row) if key == "r" else f"{col}{R[key]}"
    return re.sub(r"\{(\w+)\}", rep, template)


SC = ["C", "D", "E", "F", "G", "H"]
rr = r
for item in eng:
    if item[0] == "group":
        area(ws, rr, 2, rr, LAST, bg=GRAY_L); put(ws, f"B{rr}", item[1], b=True, col=NAVY, bg=GRAY_L, sz=9); rr += 1; continue
    key, label, vals, fmt, note = item
    strong = key in ("ppo", "npd", "orders", "spend", "t_spend", "cpa", "cm", "verdict", "roas", "aov")
    put(ws, f"B{rr}", label, border=BOX, b=strong)
    for i, col in enumerate(SC):
        if isinstance(vals, list):
            v = vals[i]
            if isinstance(v, str): put(ws, f"{col}{rr}", sub(v, col, rr), fmt=fmt, h="right", border=BOX, bg=BG if i > 0 else None)
            else: inp(ws, f"{col}{rr}", v, fmt)
        else:
            put(ws, f"{col}{rr}", sub(vals, col, rr), fmt=fmt, h="right" if key != "verdict" else "center", border=BOX, b=strong, sz=8 if key == "verdict" else 10)
    put(ws, f"I{rr}", f"=INDEX($C{rr}:$H{rr},MATCH($C$7,$C${EH}:$H${EH},0))", fmt=fmt, h="right" if key != "verdict" else "center", border=BOX, b=True, bg=ROSE_L, sz=8 if key == "verdict" else 10)
    area(ws, rr, 10, rr, LAST, merge=True); put(ws, f"J{rr}", note, sz=8, it=True, col=MUTED)
    rr += 1
ENGINE_END = rr - 1
I = {k: f"$I${v}" for k, v in R.items()}
# --- fill the three plan-dependent rows of §1B now that the engine refs exist
put(ws, f"B{SWAPR['tppo']}", f'="Profit per Meta order at the plan target CPA ("&TEXT({I["cpa"]},"$0.00")&")"', border=BOX)
put(ws, f"B{SWAPR['tord']}", f'="Meta orders / day needed for "&TEXT({GOAL},"$#,##0")&"/day at that CPA"', border=BOX, b=True, bg=GRAY_L)
put(ws, f"B{SWAPR['tspd']}", f'="Meta spend / day needed for "&TEXT({GOAL},"$#,##0")&"/day at that CPA"', border=BOX, b=True, bg=GRAY_L)
for c in ("C", "D"):
    put(ws, f"{c}{SWAPR['tppo']}", f"={c}{SWAPR['cm']}-{I['cpa']}", fmt="$0.00;[Red]-$0.00", h="right", border=BOX)
    put(ws, f"{c}{SWAPR['tord']}", f'=IF({c}{SWAPR["tppo"]}<=0,"Not reachable",{GOAL}/{c}{SWAPR["tppo"]})', fmt="#,##0", h="right", b=True, bg=GRAY_L, border=BOX)
    put(ws, f"{c}{SWAPR['tspd']}", f'=IF(ISNUMBER({c}{SWAPR["tord"]}),{c}{SWAPR["tord"]}*{I["cpa"]},"—")', fmt="$#,##0", h="right", b=True, bg=GRAY_L, border=BOX)
put(ws, f"E{SWAPR['tppo']}", f"=D{SWAPR['tppo']}-C{SWAPR['tppo']}", fmt="$0.00;[Red]-$0.00", h="right", border=BOX, col=MUTED)
for k in ("tord", "tspd"):
    put(ws, f"E{k and SWAPR[k]}", f'=IF(AND(ISNUMBER(C{SWAPR[k]}),ISNUMBER(D{SWAPR[k]})),D{SWAPR[k]}-C{SWAPR[k]},"—")', fmt="#,##0" if k == "tord" else "$#,##0", h="right", border=BOX, col=MUTED)
area(ws, SWAP_VERDICT, 2, SWAP_VERDICT, LAST, merge=True)
put(ws, f"B{SWAP_VERDICT}", f'="Swapping every legging pair to the new AliExpress supplier moves the window from "&TEXT(C{SWAPR["net"]},"$#,##0;-$#,##0")&" to "&TEXT(D{SWAPR["net"]},"$#,##0;-$#,##0")&" net ("&TEXT(C{SWAPR["npd"]},"$#,##0;-$#,##0")&"/day → "&TEXT(D{SWAPR["npd"]},"$#,##0;-$#,##0")&"/day), lifts break-even CPA from "&TEXT(C{SWAPR["cm"]},"$0.00")&" to "&TEXT(D{SWAPR["cm"]},"$0.00")&" and drops break-even ROAS from "&TEXT(C{SWAPR["beroas"]},"0.00")&"x to "&TEXT(D{SWAPR["beroas"]},"0.00")&"x. At today’s "&TEXT(-{TOTC}{PL["meta"]}/{CNT(TOTC, mx)},"$0.00")&" Meta CPA that is "&IF(D{SWAPR["gap"]}>0,"finally profitable per order (+"&TEXT(D{SWAPR["gap"]},"$0.00")&").","still "&TEXT(-D{SWAPR["gap"]},"$0.00")&" short per order — the CPA has to come down too.")', sz=10, b=True, col=NAVY, bg=AMB_L, border=BOX, wrap=True)
ws.row_dimensions[SWAP_VERDICT].height = 30
for rr in range(CR0, CR1 + 1):
    if str(ws[f"B{rr}"].value).startswith("All other"): put(ws, f"O{rr}", "—", h="center", border=BOX, sz=8); continue
    put(ws, f"O{rr}", f'=IF(J{rr}=0,IF(C{rr}>=2*MIN({I["cpa"]},{I["cm"]}),"KILL — 0 SALES","TOO EARLY"),IF(L{rr}<=MIN({I["cpa"]},{I["cm"]}),IF(J{rr}>=3,"SCALE","TOO EARLY"),IF(L{rr}<={I["cm"]},"KEEP","OVER BREAK-EVEN")))', h="center", border=BOX, b=True, sz=8)
for key in ("ppo", "npd", "shop_ppo", "shop_npd"):
    rng = f"C{R[key]}:I{R[key]}"
    ws.conditional_formatting.add(rng, FormulaRule(formula=[f"AND(ISNUMBER(C{R[key]}),C{R[key]}<0)"], font=Font(name=F, color=RED, bold=True), fill=fill(RED_L)))
    ws.conditional_formatting.add(rng, FormulaRule(formula=[f"AND(ISNUMBER(C{R[key]}),C{R[key]}>0)"], font=Font(name=F, color=GRN, bold=True), fill=fill(GRN_L)))
vr = f"C{R['verdict']}:I{R['verdict']}"
for txt, fc, bgc in (("NOT REACHABLE", WHITE, RED), ("NEEDS A RAMP", AMB, AMB_L), ("STRETCH", AMB, AMB_L), ("REACHABLE", WHITE, GRN)):
    ws.conditional_formatting.add(vr, FormulaRule(formula=[f'C{R["verdict"]}="{txt}"'], font=Font(name=F, color=fc, bold=True), fill=fill(bgc)))
ws.conditional_formatting.add(f"C{R['mix3']}:I{R['mix3']}", FormulaRule(formula=[f"C{R['mix3']}<0"], font=Font(name=F, color=WHITE, bold=True), fill=fill(RED)))

# ---- §9 SCORECARD
r = ENGINE_END + 2
r = section(r, "scorecard", "9 · TARGET SCORECARD — the exact numbers to hit (follows the scenario picked in the control panel)",
            "Today = BASELINE period per day. Rates stay the same across windows; counts and dollars multiply by the days.")
SH = r
header_row(SH, ["Metric", "Baseline / day", "Target / day", "Target · 7 days", "Target · 14 days", "Target · 30 days", "Change vs baseline"], height=30)
area(ws, SH, 9, SH, LAST, bg=NAVY2, merge=True); put(ws, f"I{SH}", "What to do to hit it", b=True, col=WHITE, bg=NAVY2, sz=9)
bday = lambda cell: f"={B}{cell}/{B}{PL['days']}"
sc = [
    ("Total ad spend (Meta + Shop)", f"=-({B}{PL['meta']}+{B}{PL['shop']})/{B}{PL['days']}", "t_spend", "n", "$#,##0", "Ramp up, don't jump: +20% every 2–3 days while 3-day CPA is at or under target (§11, §12)."),
    ("   Meta ad spend", bday(PL["meta"]).replace("=", "=-"), "spend", "n", "$#,##0", "1 broad Sales campaign (~80%) + 1 creative-testing campaign (~20%)."),
    ("Impressions", bday(FR["m_imp"]), "impr", "n", "#,##0", ""),
    ("CPM", f"={B}{FR['m_cpm']}", "cpm", "r", "$0.00", "Cut the ad/ad-set sprawl to 4–6 ads in one campaign so Meta can learn."),
    ("Link CTR", f"={B}{FR['m_ctr']}", "ctr", "r", "0.00%", "Refresh hooks weekly on the two proven angles."),
    ("Link clicks", bday(FR["m_clk"]), "clicks", "n", "#,##0", ""),
    ("CPC", f"={B}{FR['m_cpc']}", "cpc", "r", "$0.00", ""),
    ("Paid clean sessions", bday(FR["p_s"]), "sess", "n", "#,##0", "Judge against clean sessions / Meta landing page views, never raw Shopify sessions."),
    ("Add-to-cart rate (paid sessions)", f"={B}{FR['pr_atc']}", "atcr", "r", "0.0%", "Reviews + UGC above the fold; sticky add-to-cart on mobile."),
    ("Add-to-carts", bday(FR["p_atc"]), "atcn", "n", "#,##0", ""),
    ("Cart → checkout (paid)", f"={B}{FR['pr_a2c']}", "a2c", "r", "0.0%", "BIGGEST LEAK: one big Checkout button in the cart drawer + Shop Pay / Apple Pay express."),
    ("Reached checkouts", bday(FR["p_rc"]), "rcn", "n", "#,##0", ""),
    ("Checkout → order (paid)", f"={B}{FR['pr_c2p']}", "c2p", "r", "0.0%", "Show shipping on the PDP; abandoned-checkout emails at 1h + 24h."),
    ("Order conversion (paid sessions)", f"={B}{FR['pr_ord']}", "cvr", "r", "0.00%", ""),
    ("Meta orders", bday(FR["p_ord"]), "orders", "n", "#,##0.0", "Log daily in §12."),
    ("   3+-pair share of Meta orders", f"=C{R['mix3']}", "mix3", "r", "0%", "Pre-select the 3-pack; each 3-pack earns ~2× a single pair before ads."),
    ("   1-pair share", f"=C{R['mix1']}", "mix1", "r", "0%", ""),
    ("Shop orders", f"=C{R['shop_o']}", "shop_o", "n", "#,##0.0", "Feature the leggings in Shop Campaigns; list multi-packs as variants."),
    ("Total orders to ship", f"={B}{PL['orders']}/{B}{PL['days']}", "t_orders", "n", "#,##0.0", "Confirm Yiwu Nessaj can ship this many DDP orders a day — and place the orders the same day."),
    ("Revenue per Meta order", f"=C{R['aov']}", "aov", "r", "$0.00", "Moves with the order-size mix."),
    ("Total revenue", bday(PL["rev"]), "t_rev", "n", "$#,##0", ""),
    ("Supplier cost (cash to Alibaba)", f"=-{B}{PL['cogs_x']}/{B}{PL['days']}-{B}{PL['cogs_e']}/{B}{PL['days']}", "t_cogs", "n", "$#,##0", "Keep a card limit / balance for it."),
    ("Meta ROAS (Shopify revenue basis)", f"=IFERROR({B}{FR['p_ord']}*C{R['aov']}/{B}{FR['m_sp']},0)", "roas", "r", '0.00"x"', ""),
    ("Blended ROAS (MER)", f"={B}{PL['mer']}", "mer", "r", '0.00"x"', "All revenue ÷ all ad spend."),
    ("Meta cost per order", f"={B}{FR['m_cpa']}", "cpa", "r", "$0.00", "Kill any ad at 2× target CPA with 0 purchases; scale ads at or under target."),
    ("Break-even Meta CPA", f"=C{R['cm']}", "cm", "r", "$0.00", "Rises with more multi-pair orders."),
    ("NET PROFIT", f"={B}{PL['npd']}", "npd", "p", "$#,##0;[Red]-$#,##0", "Baseline = actual P&L from §1."),
]
r = SH + 1
for lab, today_f, key, kind, fmt, act in sc:
    put(ws, f"B{r}", lab, border=BOX, b=lab in ("NET PROFIT", "Total ad spend (Meta + Shop)", "Meta cost per order", "Total orders to ship"))
    put(ws, f"C{r}", today_f, fmt=fmt, h="right", border=BOX)
    put(ws, f"D{r}", f"={I[key]}", fmt=fmt, h="right", border=BOX, b=True, bg=ROSE_L)
    for col, n in (("E", 7), ("F", 14), ("G", 30)):
        put(ws, f"{col}{r}", f"=IF(ISNUMBER(D{r}),D{r}*{n},D{r})" if kind in ("n", "p") else f"=D{r}", fmt=fmt, h="right", border=BOX)
    if kind == "p": put(ws, f"H{r}", f'=IF(ISNUMBER(D{r}),D{r}-C{r},"—")', fmt='+$#,##0"/day";-$#,##0"/day"', h="right", border=BOX, b=True)
    elif kind == "n": put(ws, f"H{r}", f'=IF(AND(ISNUMBER(D{r}),C{r}<>0),D{r}/C{r},"—")', fmt='0.0"× today"', h="right", border=BOX)
    else: put(ws, f"H{r}", f'=IF(AND(ISNUMBER(D{r}),C{r}<>0),D{r}/C{r}-1,"—")', fmt="+0%;-0%;0%", h="right", border=BOX)
    area(ws, r, 9, r, LAST, merge=True); put(ws, f"I{r}", act, sz=8, col=RED if act.startswith("BIGGEST") else TXT, b=act.startswith("BIGGEST"), wrap=True)
    r += 1
SC_END = r - 1
ws.conditional_formatting.add(f"C{SC_END}:G{SC_END}", FormulaRule(formula=[f"AND(ISNUMBER(C{SC_END}),C{SC_END}<0)"], font=Font(name=F, color=RED, bold=True)))

# ---- §10 HEATMAP
r = SC_END + 2
r = section(r, "heatmap", "10 · PROFIT HEATMAP — net profit per day at any Meta spend × Meta ROAS (selected scenario's margin)",
            "Green = at or above the daily goal · Amber = profitable but short · Red = losing money. Edit the yellow ROAS / spend values. Shop channel excluded.")
HH = r
put(ws, f"B{HH}", "Meta ROAS ↓   ·   Meta spend / day →", b=True, col=WHITE, bg=NAVY2, h="center", border=BOX)
spends = [250, 500, 1000, 1500, 2000, 3000, 4000, 5000]
for j, s in enumerate(spends): inp(ws, f"{CL(3+j)}{HH}", s, "$#,##0", h="center")
roases = [1.5, 1.75, 2.0, 2.25, 2.5, 2.75, 3.0, 3.25, 3.5, 3.75, 4.0, 4.5, 5.0]
for i, ro in enumerate(roases):
    rr = HH + 1 + i; inp(ws, f"B{rr}", ro, '0.00"x"', h="center")
    for j in range(len(spends)):
        col = CL(3 + j); put(ws, f"{col}{rr}", f"={col}${HH}*($B{rr}*{I['cmp']}-1)-{INP['OVERHEAD']}", fmt="$#,##0;-$#,##0", h="center", border=BOX, sz=9)
HM = f"C{HH+1}:{CL(2+len(spends))}{HH+len(roases)}"
ws.conditional_formatting.add(HM, FormulaRule(formula=[f"C{HH+1}>=$C$5"], fill=fill("7FC8A0"), font=Font(name=F, color="0B3D22", bold=True)))
ws.conditional_formatting.add(HM, FormulaRule(formula=[f"AND(C{HH+1}>=0,C{HH+1}<$C$5)"], fill=fill(AMB_L), font=Font(name=F, color=AMB)))
ws.conditional_formatting.add(HM, FormulaRule(formula=[f"C{HH+1}<0"], fill=fill(RED_L), font=Font(name=F, color=RED)))
cr = HH
area(ws, cr, 12, cr, LAST, bg=ROSE, merge=True); put(ws, f"L{cr}", "QUICK CALCULATOR — pick a spend, get the ROAS you need", b=True, col=WHITE, bg=ROSE, sz=9)
calc = [("Planned Meta spend / day", None, "$#,##0"), ("Meta ROAS needed for the daily goal", f"=(({GOAL}+{INP['OVERHEAD']}-{I['shop_npd']})/P{cr+1}+1)/{I['cmp']}", '0.00"x"'),
        ("Meta CPA needed", f"={I['aov']}/P{cr+2}", "$0.00"), ("Meta orders / day", f"=P{cr+1}/P{cr+3}", "#,##0"), ("Meta revenue / day", f"=P{cr+1}*P{cr+2}", "$#,##0"),
        ("Break-even Meta ROAS (selected)", f"={I['be_roas']}", '0.00"x"'), ("Baseline Meta ROAS", f"=C{SH+23}", '0.00"x"')]
for i, (lab, f, fmt) in enumerate(calc):
    rr = cr + 1 + i; area(ws, rr, 12, rr, 15, border=BOX, merge=True); put(ws, f"L{rr}", lab, border=BOX, b=i in (1, 2))
    if f is None: inp(ws, f"P{rr}", 1500, fmt)
    else: put(ws, f"P{rr}", f, fmt=fmt, h="right", border=BOX, b=i in (1, 2), bg=ROSE_L if i in (1, 2) else None)

# ---- §11 LADDER
r = HH + len(roases) + 2
r = section(r, "ladder", '="11 · SCALING LADDER — a realistic ramp to your first "&TEXT($C$5*7,"$#,##0")&" week"',
            "Meta punishes big budget jumps, so spend grows by the same multiple every week from the baseline Meta spend to the selected scenario's required spend. ROAS and Shop volume ramp with the yellow %.")
LH = r
header_row(LH, ["Week", "Dates", "Meta spend / day", "Ramp (% of target ROAS + Shop volume)", "Meta ROAS", "Revenue / week (Meta)", "Ad spend / week (Meta)", "Net profit / week (incl. Shop)", "Cumulative net profit", '="% of "&TEXT($C$5*7,"$#,##0")&" week goal"'], height=40)
ladder = [("Week 1", "Sep 21 – 27", 0.70), ("Week 2", "Sep 28 – Oct 4", 0.85), ("Week 3", "Oct 5 – 11", 0.95), ("Week 4", "Oct 12 – 18", 1.00), ("Week 5", "Oct 19 – 25", 1.00)]
r = LH + 1; LW1 = r
base_sp = f"(-{B}{PL['meta']}/{B}{PL['days']})"
for w_i, (w, d, ramp) in enumerate(ladder, start=1):
    put(ws, f"B{r}", w, b=True, border=BOX); put(ws, f"C{r}", d, border=BOX, h="center")
    put(ws, f"D{r}", f"=IF(ISNUMBER({I['spend']}),{base_sp}*({I['spend']}/{base_sp})^({w_i}/5),{base_sp})", fmt="$#,##0", h="right", border=BOX, b=(w_i == 5), bg=ROSE_L if w_i == 5 else None)
    inp(ws, f"E{r}", ramp, "0%")
    put(ws, f"F{r}", f"=E{r}*{I['roas']}", fmt='0.00"x"', h="right", border=BOX); put(ws, f"G{r}", f"=D{r}*F{r}*7", fmt="$#,##0", h="right", border=BOX); put(ws, f"H{r}", f"=D{r}*7", fmt="$#,##0", h="right", border=BOX)
    put(ws, f"I{r}", f"=7*(D{r}*(F{r}*{I['cmp']}-1)+E{r}*{I['shop_npd']}-{INP['OVERHEAD']})", fmt="$#,##0;[Red]-$#,##0", h="right", border=BOX, b=True)
    put(ws, f"J{r}", f"=SUM(I${LW1}:I{r})", fmt="$#,##0;[Red]-$#,##0", h="right", border=BOX); put(ws, f"K{r}", f"=I{r}/({GOAL}*7)", fmt="0%;[Red]-0%", h="right", border=BOX)
    r += 1
LADDER_END = r - 1
ws.conditional_formatting.add(f"K{LW1}:K{LADDER_END}", FormulaRule(formula=[f"K{LW1}>=0.995"], fill=fill(GRN), font=Font(name=F, color=WHITE, bold=True)))
area(ws, r, 2, r + 1, LAST, merge=True, bg=AMB_L)
put(ws, f"B{r}", f'="Honest read: spend grows about "&TEXT(IFERROR((D{LW1+1}/D{LW1})-1,0),"0%")&" a week. The first "&TEXT($C$5*7,"$#,##0")&" week lands around Week "&IFERROR(MATCH(TRUE,INDEX(K{LW1}:K{LADDER_END}>=0.995,0),0),"6+")&"; the first 35 days total "&TEXT(J{LADDER_END},"$#,##0;-$#,##0")&". The scorecard shows what a steady "&TEXT($C$5,"$#,##0")&"/day week looks like once you get there."', sz=9, b=True, col=NAVY, wrap=True, bg=AMB_L)
r += 3

# ---- §12 TRACKER
r = section(r, "tracker", "12 · 7-DAY TRACKER — Week 1 (Mon Sep 21 → Sun Sep 27): log actuals every morning",
            "Yellow = yesterday's numbers. H–J are META orders only (they drive CPA + the decision); K–M are the Shop channel. Profit uses the same rules as the actual P&L.")
TH = r
header_row(TH, ["Day", "Date", "Meta spend target", "Meta spend ACTUAL", "Meta orders target", "Meta revenue ACTUAL (ex-tax)", "Meta 1-pair orders", "Meta 2-pair orders", "Meta 3+-pair orders",
                "Shop orders", "Shop revenue (ex-tax)", "Shop Campaigns spend", "Meta CPA", "3-day Meta CPA", "Est. net profit", "Decision"], height=44)
tdays = [("Day 1", "Mon Sep 21"), ("Day 2", "Tue Sep 22"), ("Day 3", "Wed Sep 23"), ("Day 4", "Thu Sep 24"), ("Day 5", "Fri Sep 25"), ("Day 6", "Sat Sep 26"), ("Day 7", "Sun Sep 27")]
r = TH + 1; T1 = r
for di, (dn, dt) in enumerate(tdays, start=1):
    put(ws, f"B{r}", dn, b=True, border=BOX); put(ws, f"C{r}", dt, border=BOX, h="center"); put(ws, f"D{r}", f"=$D${LW1}", fmt="$#,##0", h="right", border=BOX)
    for col, fm in (("E", "$#,##0"), ("G", "$#,##0"), ("H", "0"), ("I", "0"), ("J", "0"), ("K", "0"), ("L", "$#,##0"), ("M", "$#,##0")): inp(ws, f"{col}{r}", None, fm)
    put(ws, f"F{r}", f"=$D${LW1}*$F${LW1}/{I['aov']}", fmt="0.0", h="right", border=BOX)
    purch = f"(N(H{r})+N(I{r})+N(J{r}))"
    put(ws, f"N{r}", f'=IF(AND(ISNUMBER(E{r}),{purch}>0),E{r}/{purch},"")', fmt="$0.00", h="right", border=BOX)
    lo = max(T1, r - 2); p3 = f"SUM(H{lo}:J{r})"
    put(ws, f"O{r}", f'=IF(E{r}="","",IF({p3}=0,"",SUM(E{lo}:E{r})/{p3}))', fmt="$0.00", h="right", border=BOX, b=True)
    put(ws, f"P{r}", f'=IF(E{r}="","",N(G{r})*(1-{INP["FEEPCT"]})-N(H{r})*({I["cost1"]}+{INP["FIX"]})-N(I{r})*({I["cost2"]}+{INP["FIX"]})-N(J{r})*({I["cost3"]}+{INP["FIX"]})-E{r}+N(L{r})*(1-{INP["FEEPCT"]})-N(K{r})*({I["shop_cost"]}+{INP["FIX"]})-N(M{r})-{INP["OVERHEAD"]})', fmt="$#,##0;[Red]-$#,##0", h="right", border=BOX, b=True)
    if di <= 3: dec = f'=IF(E{r}="","",IF(AND({p3}=0,SUM(E{lo}:E{r})>=2*{I["cpa"]}),"CHECK ADS — 0 SALES","HOLD — LEARNING"))'
    else: dec = f'=IF(E{r}="","",IF({p3}=0,IF(SUM(E{lo}:E{r})>=2*{I["cpa"]},"CHECK ADS — 0 SALES","HOLD"),IF(AND(O{r}<=MIN({I["cpa"]},{I["cm"]}),{p3}>=6),"SCALE +20%",IF(O{r}<={I["cm"]},"HOLD","CUT WORST AD"))))'
    put(ws, f"Q{r}", dec, h="center", border=BOX, b=True, sz=9); r += 1
TEND = r - 1
put(ws, f"B{r}", "WEEK TOTAL", b=True, bg=GRAY_L, border=BOX); put(ws, f"C{r}", None, bg=GRAY_L, border=BOX)
for col, fm in (("D", "$#,##0"), ("E", "$#,##0"), ("F", "0.0"), ("G", "$#,##0"), ("H", "0"), ("I", "0"), ("J", "0"), ("K", "0"), ("L", "$#,##0"), ("M", "$#,##0"), ("P", "$#,##0;[Red]-$#,##0")):
    put(ws, f"{col}{r}", f"=SUM({col}{T1}:{col}{TEND})", fmt=fm, h="right", b=True, bg=GRAY_L, border=BOX)
put(ws, f"N{r}", f'=IF(SUM(H{r}:J{r})>0,E{r}/SUM(H{r}:J{r}),"")', fmt="$0.00", h="right", b=True, bg=GRAY_L, border=BOX); put(ws, f"O{r}", None, bg=GRAY_L, border=BOX)
put(ws, f"Q{r}", f'=IF(N(E{r})=0,"Log Day 1 to start",IF(P{r}>=$C$5*7,TEXT($C$5*7,"$#,##0")&" WEEK HIT",TEXT(P{r}/($C$5*7),"0%")&" of "&TEXT($C$5*7,"$#,##0")&" goal"))', h="center", b=True, bg=GRAY_L, border=BOX, sz=9)
TTOT = r
put(ws, f"B{r+1}", "Decision rule: Days 1–3 = learning (no budget changes). From Day 4: SCALE +20% only when 3-day Meta CPA ≤ target AND ≥ 6 Meta orders in those 3 days; then hold 2–3 days before the next step.", sz=8, it=True, col=MUTED)
for txt, fc, bgc in (("SCALE +20%", WHITE, GRN), ("HOLD — LEARNING", AMB, AMB_L), ("HOLD", AMB, AMB_L), ("CUT WORST AD", WHITE, RED), ("CHECK ADS — 0 SALES", WHITE, RED)):
    ws.conditional_formatting.add(f"Q{T1}:Q{TEND}", FormulaRule(formula=[f'Q{T1}="{txt}"'], font=Font(name=F, color=fc, bold=True), fill=fill(bgc)))

# ---- §13 ACTION PLAN
r = TTOT + 3
r = section(r, "actions", "13 · ACTION PLAN — the next 7 days, in order", "Each step names the metric it moves and the target from the selected scenario. Supplier orders and the checkout funnel come first — they fix profit on every order before you spend more.")
AH = r
put(ws, f"B{AH}", "When", b=True, col=WHITE, bg=NAVY2, sz=9, border=BOX)
area(ws, AH, 3, AH, 11, bg=NAVY2, merge=True); put(ws, f"C{AH}", "Action", b=True, col=WHITE, bg=NAVY2, sz=9)
area(ws, AH, 12, AH, 14, bg=NAVY2, merge=True); put(ws, f"L{AH}", "Metric it moves", b=True, col=WHITE, bg=NAVY2, sz=9)
area(ws, AH, 15, AH, LAST, bg=NAVY2, merge=True); put(ws, f"O{AH}", "Target", b=True, col=WHITE, bg=NAVY2, sz=9)
plan = [
    ("TODAY · Tue 9/22", "Place the Alibaba orders for every customer in the §6 'waiting to be placed' list — it still includes five Sep 7–12 orders (#1103, #1123, #1124, #1125, #1126) with no supplier order found, plus everything from Sep 17–21 and the legging half of #1150. Those customers have been waiting up to 15 days; the newest Alibaba order in your account is Sep 16.", "Fulfilment · refunds", '="0 orders waiting"'),
    ("TODAY · Tue 9/22", f'="Meta: Sep 13–21 spent "&TEXT(SUMIFS({DR("B")},{DR("A")},">="&DATE(2026,9,13),{DR("A")},"<="&DATE(2026,9,21)),"$#,##0")&" for "&TEXT(SUMIFS({OR("K")},{OR("B")},">="&DATE(2026,9,13),{OR("B")},"<="&DATE(2026,9,21)),"$#,##0")&" of revenue, vs "&TEXT(SUMIFS({DR("B")},{DR("A")},">="&DATE(2026,9,7),{DR("A")},"<="&DATE(2026,9,12)),"$#,##0")&" for "&TEXT(SUMIFS({OR("K")},{OR("B")},">="&DATE(2026,9,7),{OR("B")},"<="&DATE(2026,9,12)),"$#,##0")&" on Sep 7–12. Cut back to the Week 1 ladder budget and keep only the two best angles (Latina Testimonial ≈ break-even CPA, Brand Switch) while the checkout fixes below land — every other angle is far over break-even (§7)."', "Meta CPA", f'="CPA ≤ "&TEXT({I["cpa"]},"$0.00")&" · $"&TEXT($D${LW1},"#,##0")&"/day"'),
    ("DAY 1 · Wed 9/23", "Bundle selector: pre-select the 3-pack as 'Most Popular', show price per pair, make the single pair look like the worst deal.", "Order-size mix", f'="3+-pair share "&TEXT(C{R["mix3"]},"0%")&" → "&TEXT({I["mix3"]},"0%")'),
    ("DAY 1 · Wed 9/23", "Cart drawer: one full-width CHECKOUT button above any upsell; Shop Pay / Apple Pay / Google Pay express buttons on the PDP and in the drawer.", "Cart → checkout", f'=TEXT(C{R["a2c"]},"0%")&" → "&TEXT({I["a2c"]},"0%")'),
    ("DAY 1 · Wed 9/23", "Show the $4.99 shipping and the free-shipping threshold on the PDP and in the cart so it isn't a surprise at checkout. Don't add new free shipping — the plan assumes today's shipping revenue.", "Checkout → order", f'=TEXT(C{R["c2p"]},"0%")&" → "&TEXT({I["c2p"]},"0%")'),
    ("DAY 1 · Wed 9/23", "Klaviyo abandoned-checkout flow live: email at 1 hour + 24 hours (SMS at 1 hour with consent).", "Checkout → order", '="Recover 5–10% of abandoned checkouts"'),
    ("DAY 1 · Wed 9/23", "Meta: 1 Sales campaign, broad US women, 4 ads (2 proven + 2 new hooks). One testing campaign at ~20% of budget, 3 creatives at a time. Kill anything at 2× target CPA with 0 sales.", "CPM · learning", f'="CPM ≤ "&TEXT({I["cpm"]}*1.1,"$0")&" · ≤ 10 live ads"'),
    ("DAY 1 · Wed 9/23", "Stop testing on the live store from any device (desktop AND phone) — Sep 17 alone had 560 desktop + 328 mobile test sessions with 196 cart adds and 0 orders, and phone tests are the ones the session cleaning can't fully filter. Use theme preview or a password-protected test store.", "Data quality", '="0 self-sessions in reports"'),
    ("DAYS 2–3", "Hands off budgets (learning). Log every day in §12 incl. 1 / 2 / 3-pair order counts. Place Alibaba orders the same day customers pay.", "All funnel rates", f'="CTR ≥ "&TEXT({I["ctr"]},"0.0%")&" · cart→checkout ≥ 45%"'),
    ("DAY 4 · Sat 9/26", "If 3-day Meta CPA ≤ target AND ≥ 6 orders: budget +20%. If 3-day CPA > break-even: replace the worst ad. (§12 decides for you.)", "Spend · CPA", f'="3-day CPA ≤ "&TEXT(MIN({I["cpa"]},{I["cm"]}),"$0.00")&" · break-even "&TEXT({I["cm"]},"$0.00")'),
    ("DAY 4 · Sat 9/26", "Add a 1-click post-purchase upsell: 'add a 3rd pair' priced above your 3-pair supplier cost step.", "Order-size mix", '="10%+ take rate"'),
    ("DAY 5 · Sun 9/27", "Hold budget. Shop Campaigns: feature the leggings, keep cost per customer below Shop profit per order, list 2-/3-packs as variants so Shop app buyers see bundles.", "Shop orders", f'=TEXT({I["shop_o"]},"0")&" Shop orders/day"'),
    ("DAY 6 · Mon 9/28", "Check for bot bursts (like Sep 9's 2,020 sessions) and judge conversion only on clean sessions (§3).", "Clean conversion", f'="Paid CVR ≥ "&TEXT({I["cvr"]},"0.0%")'),
    ("DAY 7 · Tue 9/29", "Weekly review against §9 and the §1 P&L. If §12 says SCALE, take the next +20% step toward the Week 2 ladder budget. Only scale what beat target CPA on a 3-day basis.", "Net profit", '="Week 1 profitable → Week 2"'),
]
r = AH + 1
for when, act, metric, tgt in plan:
    put(ws, f"B{r}", when, b=True, col=ROSE if when.startswith("TODAY") else NAVY, border=BOX, sz=9, va="top")
    area(ws, r, 3, r, 11, merge=True, border=BOX); put(ws, f"C{r}", act, sz=9, wrap=True, va="top")
    area(ws, r, 12, r, 14, merge=True, border=BOX); put(ws, f"L{r}", metric, sz=9, wrap=True, va="top", col=NAVY)
    area(ws, r, 15, r, LAST, merge=True, border=BOX); put(ws, f"O{r}", tgt, sz=9, wrap=True, va="top", b=True, col=GRN)
    ws.row_dimensions[r].height = 32 if len(act) < 170 else 44; r += 1

# ---- §14 SOURCES
r += 1
r = section(r, "sources", "14 · DATA SOURCES, DEFINITIONS & ASSUMPTIONS")
src = [
    f"Shopify: all {len(ORDERS)} orders (#1039–#1152) pulled from the Admin GraphQL API (the Aug 22 – Sep 20 orders were also pulled independently via ShopifyQL and reconciled to the cent); refreshed Sep 22 2026. Revenue = product net (after discounts, incl. shipping protection) + shipping charged, ex sales tax; refunds ($40.33 ex-tax on #1056, #1072) are netted on the order's date. Processing fees = Shopify's actual per-order fees; the {sum(1 for o in ORDERS if o['fee'] is None and o['product_net'] + o['shipping'] > 0)} Shop Pay Installments orders are estimated at 5.9% + $0.30.",
    "Attribution buckets = Shopify customer journey: an order is Meta if its first OR last visit came from facebook / instagram / fb / ig (UTM or referrer) — 59 of 61 converted on a Meta last visit, #1040 and #1091 clicked a Meta ad first and converted later via direct / abandoned-checkout email. Shop = Shop app orders + orders from a Shop Campaigns link; Free creator samples = $0 Trybe UGC orders; Organic & codes = everything else (direct, email, influencer codes).",
    "Alibaba: all 90 orders in your Alibaba account scraped from biz.alibaba.com (Yiwu Nessaj Clothing); re-checked Sep 22 — still no order placed after Sep 16. Each customer order is matched to its Shopify order by ship-to name + zip. Cost = Total − sales tax (resale exemption) + 2.99% card fee. Cost is booked on the Shopify order date.",
    "AliExpress: 16 orders referenced in Shopify's 'AliExpress Order #' notes + 3 found in your AliExpress order list (matched by ship-to name). 'Expired' = never paid ($0). Only paid orders count.",
    "Meta Ads: account act_1197919442286046 via Windsor.ai, Meta's default attribution, account time zone America/Chicago (Shopify store is EDT). Shop Campaigns spend: ShopifyQL shop_campaign_insights (flat charge per acquired customer: $16.48 for new customers, $13.19 on #1062).",
    "Sessions: Shopify sessions grouped by landing page × referrer × device × country. Removed: non-US, desktop (crawlers + your own test visits; 0 orders came from desktop), bot bursts (zero-cart-add pools of 50+ sessions by referrer/device), and owner QA / bot direct pools (a day's direct-mobile pool of 100+ sessions with 0 completed checkouts — Sep 4, 5, 6 and 17). Sep 7–12 reproduces the earlier check exactly.",
    "Assumptions to replace: non-legging item cost $16.43 when no supplier order exists · returns reserve 3% (plan only) · overhead $0/day · scenario targets (CTR 3.5%, CPM $40, cart→checkout 55%, checkout→order 60%, 3+-pair share 35%) are judgment calls — change any yellow cell.",
]
for t in src:
    area(ws, r, 2, r, LAST, merge=True); put(ws, f"B{r}", "•  " + t, sz=9, wrap=True, va="top"); ws.row_dimensions[r].height = 30; r += 1
LASTROW = r

# ---- KPI cards, banners, TOC (rows 5-11)
today_spend = f"(-({B}{PL['meta']}+{B}{PL['shop']})/{B}{PL['days']})"
cards = [
    ("NET PROFIT · AUG 22–SEP 21", f"={TOTC}{PL['net']}", "$#,##0;-$#,##0", f'=TEXT({TOTC}{PL["npd"]},"$#,##0;-$#,##0")&"/day · "&{TOTC}{PL["nprof"]}&" orders profitable, "&{TOTC}{PL["nloss"]}&" at a loss"'),
    ("BASELINE NET / DAY", f"={B}{PL['npd']}", "$#,##0;-$#,##0", f'=TEXT({B}${PR+1},"mmm d")&"–"&TEXT({B}${PR+2},"mmm d")&" · MER "&TEXT({B}{PL["mer"]},"0.00")&"x · Meta CPA "&TEXT({B}{FR["m_cpa"]},"$0")'),
    ("AD SPEND / DAY NEEDED", f"={I['t_spend']}", "$#,##0", f'="Meta "&TEXT({I["spend"]},"$#,##0")&" + Shop "&TEXT({I["shop_o"]}*{I["shop_cpo"]},"$#,##0")&" · baseline "&TEXT({today_spend},"$#,##0")'),
    ("ORDERS / DAY NEEDED", f"={I['t_orders']}", "#,##0", f'="Meta "&TEXT({I["orders"]},"#,##0")&" + Shop "&TEXT({I["shop_o"]},"0.0")&" · baseline "&TEXT({B}{PL["orders"]}/{B}{PL["days"]},"0.0")'),
    ("META CPA NEEDED", f"={I['cpa']}", "$0.00", f'="Break-even "&TEXT({I["cm"]},"$0.00")&" · baseline CPA "&TEXT({B}{FR["m_cpa"]},"$0.00")'),
    ('="PLAN NET · "&$C$6&" DAYS"', f"={I['npd']}*$C$6", "$#,##0;-$#,##0", '="Goal "&TEXT($C$10,"$#,##0")'),
]
for i, (title, val, fmt, subf) in enumerate(cards):
    c1 = 6 + i * 2; a = CL(c1)
    area(ws, 5, c1, 5, c1 + 1, bg=NAVY2, merge=True); put(ws, f"{a}5", title, b=True, sz=8, col=WHITE, bg=NAVY2, h="center")
    area(ws, 6, c1, 7, c1 + 1, bg=WHITE, merge=True); put(ws, f"{a}6", val, b=True, sz=18, col=ROSE, bg=WHITE, fmt=fmt, h="center")
    area(ws, 8, c1, 9, c1 + 1, bg=ROSE_L, merge=True); put(ws, f"{a}8", subf, sz=8, col=NAVY, bg=ROSE_L, h="center", wrap=True)
    for rr_ in (5, 6, 7, 8, 9):
        for cc in (c1, c1 + 1):
            ws.cell(rr_, cc).border = Border(left=thin if cc == c1 else None, right=thin if cc == c1 + 1 else None, top=thin if rr_ == 5 else None, bottom=thin if rr_ == 9 else None)
for rng in ("F6:G7", "H6:I7"):
    ws.conditional_formatting.add(rng, FormulaRule(formula=[f"{rng[:2]}<0"], font=Font(name=F, color=RED, bold=True, size=18)))
    ws.conditional_formatting.add(rng, FormulaRule(formula=[f"{rng[:2]}>0"], font=Font(name=F, color=GRN, bold=True, size=18)))
ws.conditional_formatting.add("P6:Q7", FormulaRule(formula=["AND(ISNUMBER($P$6),$P$6<0)"], font=Font(name=F, color=RED, bold=True, size=18)))
ws.conditional_formatting.add("P6:Q7", FormulaRule(formula=["AND(ISNUMBER($P$6),$P$6>=$C$10)"], font=Font(name=F, color=GRN, bold=True, size=18)))
# banner row 10? use row 11 for verdict banner, row 12 TOC
area(ws, 11, 2, 11, LAST, merge=True)
banner = (f'=IF({I["verdict"]}="NOT REACHABLE","NOT REACHABLE — "&$C$7&": every Meta order loses "&TEXT(-{I["ppo"]},"$0.00")&" after supplier cost, fees, returns reserve & ads (CPA "&TEXT({I["cpa"]},"$0.00")&" vs break-even "&TEXT({I["cm"]},"$0.00")&").",'
          f'{I["verdict"]}&" — "&$C$7&": "&TEXT({I["t_orders"]},"#,##0")&" orders/day ("&TEXT({I["orders"]},"#,##0")&" Meta + "&TEXT({I["shop_o"]},"0.0")&" Shop) at a "&TEXT({I["cpa"]},"$0.00")&" Meta CPA = "&TEXT({I["t_spend"]},"$#,##0")&"/day in ads ("&TEXT({I["mult"]},"0")&"× baseline) → "&TEXT({I["npd"]},"$#,##0")&"/day net profit.")')
put(ws, "B11", banner, b=True, sz=11, h="center", col=NAVY, bg=GRAY_L); ws.row_dimensions[11].height = 26
for rule_txt, fc, bgc in (("NOT REACHABLE", WHITE, RED), ("NEEDS A RAMP", AMB, AMB_L), ("STRETCH", AMB, AMB_L)):
    ws.conditional_formatting.add("B11:Q11", FormulaRule(formula=[f'LEFT($B$11,{len(rule_txt)})="{rule_txt}"'], font=Font(name=F, color=fc, bold=True, size=11), fill=fill(bgc)))
ws.conditional_formatting.add("B11:Q11", FormulaRule(formula=['LEFT($B$11,9)="REACHABLE"'], font=Font(name=F, color=WHITE, bold=True, size=11), fill=fill(GRN)))
# TOC row 12
put(ws, "B12", "JUMP TO:", b=True, sz=9, col=MUTED)
for i, (key, title, row) in enumerate(TOC):
    c = CL(3 + i)
    if c > "Q": break
    short = title.split("·")[0].strip() + " · " + title.split("·")[1].strip().split("—")[0].strip()[:18] if "·" in title else title[:20]
    if title.startswith("="): short = "11 · Scaling ladder"
    put(ws, f"{c}12", short, sz=8, loc=f"'Profit Plan'!B{row}", h="center")
ws.freeze_panes = "A13"
ws.page_setup.orientation = "landscape"; ws.page_setup.fitToWidth = 1; ws.page_setup.fitToHeight = 0; ws.sheet_properties.pageSetUpPr.fitToPage = True

wb.active = 0
wb.save(OUT)
json.dump({"PR": PR, "PL": PL, "CHR": CHR, "DY0": DY0, "DY1": DY1, "DYT": DYT, "FR": FR, "R": R, "EH": EH, "SH": SH, "HH": HH, "LW1": LW1, "T1": T1, "O0": O0, "O1": O1, "OO0": OO0, "OO1": OO1, "OOT": OOT, "TOTC": TOTC, "BASEC": BASEC, "PC": PC, "TH": TH_, "CR0": CR0, "CRT": CRT, "LASTROW": LASTROW, "INP": INP},
          open(os.path.join(os.path.dirname(OUT), "refs4.json"), "w"), indent=1)
print("saved", OUT, "| orders", len(ORDERS), "| PL rows", PR, "-", PL_END, "| daily", DY0, "-", DYT, "| engine", EH, "-", ENGINE_END, "| last", LASTROW)
