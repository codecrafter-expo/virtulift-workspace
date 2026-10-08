# Add a supplier-cost-basis switch (actual vs the new AliExpress supplier) + §1B comparison.
s = open('build4.py', encoding='utf-8').read()


def rep(a, b, n=1):
    global s
    assert a in s, "MISSING: " + a[:110]
    assert s.count(a) == n, f"COUNT {s.count(a)} != {n}: " + a[:60]
    s = s.replace(a, b)


# ---------------------------------------------------------------- 1. §0 inputs
rep('''          ("SHOPBID", "Shop Campaigns cost per new customer (plan)", 16.48, "$0.00", "Shopify's Shop Campaigns charge per acquired customer: 9 of the 10 billed Shop orders were charged $16.48 (new customers); #1062 was charged $13.19. The plan uses the new-customer rate.")]''',
    '''          ("SHOPBID", "Shop Campaigns cost per new customer (plan)", 16.48, "$0.00", "Shopify's Shop Campaigns charge per acquired customer: 9 of the 10 billed Shop orders were charged $16.48 (new customers); #1062 was charged $13.19. The plan uses the new-customer rate."),
          ("BASIS", "SUPPLIER COST BASIS for leggings  ←  switch the whole workbook", "MODELLED (new supplier)", None, "ACTUAL (as ordered) = what you really paid Alibaba / AliExpress, order by order. MODELLED (new supplier) = every legging pair re-priced at the AliExpress listing below; non-legging items keep their real cost. §1B always shows both side by side."),
          ("NP1", "New supplier — price per pair on a 1-pair order", 6.49, "$0.00", "aliexpress.us/item/3256807117586077 (S-3XL Y2K Seamless Gym Leggings), page price read Sep 22 2026. The same page shows a DSers API price of $7.63/pair — set this to 7.63 to see the stable-price case."),
          ("NP2", "New supplier — price per pair from 2 pairs up", 6.17, "$0.00", "The listing's own quantity break: \u201c$6.17 \u2265 2 pieces\u201d."),
          ("NSHIP", "New supplier — shipping per supplier order", 1.99, "$0.00", "AliExpress Selection Standard, charged only below the free-shipping threshold (verified on the listing: at 2 units the shipping line flips to Free shipping)."),
          ("NTHR", "New supplier — free-shipping threshold", 10.00, "$0.00", "Free shipping over $10.00 of Choice items, so any 2+ pair order ships free."),
          ("NTAX", "New supplier — sales tax charged by AliExpress (%)", 0.06, "0.0%", "Your two most recent AliExpress orders were charged 5.97% and 6.04% on item + shipping. Your resale exemption is applied on Alibaba but has not been applied on AliExpress \u2014 set this to 0% if you register it there.")]''')

rep('''dv1 = DataValidation(type="list", formula1='"7,14,30"', allow_blank=False); ws.add_data_validation(dv1); dv1.add("C6")''',
    '''dv1 = DataValidation(type="list", formula1='"7,14,30"', allow_blank=False); ws.add_data_validation(dv1); dv1.add("C6")
BASIS_OPTS = '"ACTUAL (as ordered),MODELLED (new supplier)"\'''')

rep('''INP_END = r''',
    '''INP_END = r
BASIS_ROW = int(INP["BASIS"].split("$")[-1])
dvb = DataValidation(type="list", formula1=BASIS_OPTS, allow_blank=False); ws.add_data_validation(dvb); dvb.add(f"C{BASIS_ROW}")
ws[f"C{BASIS_ROW}"].font = Font(name=F, color=ROSE, bold=True, size=10)
MODELLED = f'LEFT({INP["BASIS"]},8)="MODELLED"\'''')

# ---------------------------------------------------------------- 2. Orders sheet columns
rep('''      "NET PROFIT after ads", "Verdict", "Supplier status", "Traffic source", "Discount codes", "Payment type", "Shopify fulfilment"]''',
    '''      "NET PROFIT after ads", "Verdict", "Supplier status", "Traffic source", "Discount codes", "Payment type", "Shopify fulfilment",
      "Supplier cost — ACTUAL (as ordered)", "Supplier cost — MODELLED (new supplier)"]''')

rep('''        put(wo, f"X{r}", f"=Q{r}+R{r}+T{r}+W{r}", fmt=MONEY, border=BOX, b=True)''',
    '''        put(wo, f"AK{r}", f"=Q{r}+R{r}+T{r}+W{r}", fmt=MONEYD, border=BOX)
        lg = f"IF(G{r}=1,{INP['NP1']},G{r}*{INP['NP2']})"
        put(wo, f"AL{r}", f"=IF(G{r}=0,AK{r},({lg}+IF({lg}>={INP['NTHR']},0,{INP['NSHIP']}))*(1+{INP['NTAX']})+IF(H{r}=0,0,IF(T{r}>0,T{r},H{r}*{INP['NONLEG']}*(1+{INP['AFEE']}))))", fmt=MONEYD, border=BOX)
        put(wo, f"X{r}", f"=IF({MODELLED},AL{r},AK{r})", fmt=MONEY, border=BOX, b=True)''')

rep('''        put(wo, f"Y{r}", src, sz=8, border=BOX)''',
    '''        put(wo, f"Y{r}", f'=IF({MODELLED},"MODELLED \u2014 new AliExpress supplier",' + src[1:] + ')', sz=8, border=BOX)''')

rep('''    for c in ["G", "H", "I", "J", "K", "L", "M", "N", "Q", "R", "T", "U", "V", "W", "X", "Z", "AB", "AC", "AD"]:''',
    '''    for c in ["G", "H", "I", "J", "K", "L", "M", "N", "Q", "R", "T", "U", "V", "W", "X", "Z", "AB", "AC", "AD", "AK", "AL"]:''')

rep('''    for c, w in zip([CL(i) for i in range(1, 37)], [10, 11, 11, 13, 22, 34, 8, 8, 11, 10, 11, 9, 9, 10, 20, 20, 11, 9, 20, 11, 9, 9, 11, 12, 30, 12, 9, 12, 11, 12, 11, 24, 16, 26, 22, 18]):''',
    '''    for c, w in zip([CL(i) for i in range(1, 39)], [10, 11, 11, 13, 22, 34, 8, 8, 11, 10, 11, 9, 9, 10, 20, 20, 11, 9, 20, 11, 9, 9, 11, 12, 30, 12, 9, 12, 11, 12, 11, 24, 16, 26, 22, 18, 13, 13]):''')

rep('''put(wo, "A1", "ORDERS \u2014 every Shopify order Aug 22 \u2013 Sep 21 2026, with exact supplier cost and profit per order", b=True, sz=14, col=WHITE, bg=NAVY)
wo.merge_cells("A1:AH1")''',
    '''put(wo, "A1", "ORDERS \u2014 every Shopify order Aug 22 \u2013 Sep 21 2026, with exact supplier cost and profit per order", b=True, sz=14, col=WHITE, bg=NAVY)
wo.merge_cells("A1:AL1")''')

rep('''wo.merge_cells("A2:AH2")''', '''wo.merge_cells("A2:AL2")''')

# ---------------------------------------------------------------- 3. §1 title shows the basis
rep('''r = section(r, "pnl", "1 \u00b7 ACTUAL P&L \u2014 Aug 22 to Sep 21 2026, every order, every channel (edit the yellow dates for any range)",''',
    '''PNL_TITLE_ROW = r
r = section(r, "pnl", "1 \u00b7 ACTUAL P&L \u2014 Aug 22 to Sep 21 2026, every order, every channel (edit the yellow dates for any range)",''')

rep('''TOTC = PC[-1]; BASEC = PC[5]''',
    '''TOTC = PC[-1]; BASEC = PC[5]
ws[f"B{PNL_TITLE_ROW}"] = f'="1 \u00b7 P&L \u2014 Aug 22 to Sep 21 2026, every order, every channel  \u00b7  supplier cost basis: "&{INP["BASIS"]}\'''')

# ---------------------------------------------------------------- 4. §1B supplier-swap section
rep('''# ---- \u00a72 DAILY
r += 1''',
    '''# ---- \u00a71B SUPPLIER SWAP
r += 1
r = section(r, "swap", "1B \u00b7 SUPPLIER SWAP \u2014 every legging pair bought from the new AliExpress supplier instead",
            "Both columns are always shown, whatever \u00a70's basis switch says. ACTUAL = what you really paid Alibaba / AliExpress, order by order. MODELLED = every legging pair re-priced at aliexpress.us/item/3256807117586077 ($6.49 for a single pair, $6.17/pair from two up, $1.99 shipping waived once the supplier order clears $10, plus the sales tax AliExpress charges you). Non-legging items keep their real cost. Break-even CPA and break-even ROAS are on Meta orders only, after supplier cost, Shopify fees and the returns reserve.")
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
ordcost = lambda n: (f"AVERAGEIFS({OR('AK')},{OR('B')},\\">=\\"&{TOTC}${PR+1},{OR('B')},\\"<=\\"&{TOTC}${PR+2},{OR('G')},{n},{OR('H')},0)",
                     f"({n}*{INP['NP2'] if n > 1 else INP['NP1']}+IF({n}*{INP['NP2'] if n > 1 else INP['NP1']}>={INP['NTHR']},0,{INP['NSHIP']}))*(1+{INP['NTAX']})")
net = lambda c: f"{_rev}+{_ref}+{_fee}+{_meta}+{_shop}-{cost[c]}"
cm = lambda c: f"({mrev}-{mcost[c]}-{mfee}-{mrev}*{INP['RET']})/{mord}"
swap_rows = [
    ("pairs", "Legging pairs bought for customers", lambda c: f"={_pairs}", "#,##0", "Same either way \u2014 only the price per pair changes."),
    ("cost", "Supplier cost \u2014 whole window", lambda c: f"={cost[c]}", MONEY, "Includes the Alibaba card fee on the actual side and AliExpress shipping + tax on the modelled side."),
    ("perpair", "   \u2026 average cost per legging pair", lambda c: f"=IFERROR({cost[c]}/{_pairs},0)", "$0.00", ""),
    ("o1", "Cost of a 1-pair order", lambda c: "=" + ordcost(1)[0 if c == "C" else 1], "$0.00", "Modelled: $6.49 + $1.99 shipping, +tax \u2014 a single pair does not clear the $10 free-shipping threshold."),
    ("o2", "Cost of a 2-pair order", lambda c: "=" + ordcost(2)[0 if c == "C" else 1], "$0.00", "Modelled: 2 \u00d7 $6.17 = $12.34, ships free, +tax."),
    ("o3", "Cost of a 3-pair order", lambda c: "=" + ordcost(3)[0 if c == "C" else 1], "$0.00", "Modelled: 3 \u00d7 $6.17 = $18.51, ships free, +tax."),
    ("net", "NET PROFIT \u2014 whole window", lambda c: f"={net(c)}", MONEY, "Same revenue, same fees, same ad spend \u2014 only supplier cost moves."),
    ("npd", "NET PROFIT / DAY", lambda c: f"=({net(c)})/{_days}", "$#,##0.00;[Red]-$#,##0.00", "This is the number you asked for."),
    ("ppo", "Net profit per order (all channels)", lambda c: f"=IFERROR(({net(c)})/{_ords},0)", "$0.00;[Red]-$0.00", ""),
    ("aov", "Meta AOV (revenue per Meta order)", lambda c: f"=IFERROR({mrev}/{mord},0)", "$0.00", "Same either way."),
    ("cm", "BREAK-EVEN Meta CPA (profit before ads / order)", lambda c: f"=IFERROR({cm(c)},0)", "$0.00", "The most you can pay Meta for one purchase and still break even, after supplier cost, Shopify fees and the returns reserve."),
    ("beroas", "BREAK-EVEN Meta ROAS", lambda c: f"=IFERROR(({mrev}/{mord})/({cm(c)}),0)", '0.00"x"', "AOV \u00f7 break-even CPA. Below this ROAS a Meta order loses money."),
    ("cpa", "Your actual Meta CPA in this window", lambda c: f"=IFERROR(-{_meta}/{mord},0)", "$0.00", "Same either way \u2014 the supplier does not change what Meta charges."),
    ("gap", "Head-room per Meta order (break-even CPA \u2212 actual CPA)", lambda c: f"=IFERROR({cm(c)}+{_meta}/{mord},0)", "$0.00;[Red]-$0.00", "Negative means every Meta order loses money at today's CPA."),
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

# ---- \u00a72 DAILY''')

# ---------------------------------------------------------------- 5. plan-dependent rows, after I exists
rep('''I = {k: f"$I${v}" for k, v in R.items()}''',
    '''I = {k: f"$I${v}" for k, v in R.items()}
# --- fill the three plan-dependent rows of \u00a71B now that the engine refs exist
put(ws, f"B{SWAPR['tppo']}", f'="Profit per Meta order at the plan target CPA ("&TEXT({I["cpa"]},"$0.00")&")"', border=BOX)
put(ws, f"B{SWAPR['tord']}", f'="Meta orders / day needed for "&TEXT({GOAL},"$#,##0")&"/day at that CPA"', border=BOX, b=True, bg=GRAY_L)
put(ws, f"B{SWAPR['tspd']}", f'="Meta spend / day needed for "&TEXT({GOAL},"$#,##0")&"/day at that CPA"', border=BOX, b=True, bg=GRAY_L)
for c in ("C", "D"):
    put(ws, f"{c}{SWAPR['tppo']}", f"={c}{SWAPR['cm']}-{I['cpa']}", fmt="$0.00;[Red]-$0.00", h="right", border=BOX)
    put(ws, f"{c}{SWAPR['tord']}", f'=IF({c}{SWAPR["tppo"]}<=0,"Not reachable",{GOAL}/{c}{SWAPR["tppo"]})', fmt="#,##0", h="right", b=True, bg=GRAY_L, border=BOX)
    put(ws, f"{c}{SWAPR['tspd']}", f'=IF(ISNUMBER({c}{SWAPR["tord"]}),{c}{SWAPR["tord"]}*{I["cpa"]},"\u2014")', fmt="$#,##0", h="right", b=True, bg=GRAY_L, border=BOX)
put(ws, f"E{SWAPR['tppo']}", f"=D{SWAPR['tppo']}-C{SWAPR['tppo']}", fmt="$0.00;[Red]-$0.00", h="right", border=BOX, col=MUTED)
for k in ("tord", "tspd"):
    put(ws, f"E{k and SWAPR[k]}", f'=IF(AND(ISNUMBER(C{SWAPR[k]}),ISNUMBER(D{SWAPR[k]})),D{SWAPR[k]}-C{SWAPR[k]},"\u2014")', fmt="#,##0" if k == "tord" else "$#,##0", h="right", border=BOX, col=MUTED)
area(ws, SWAP_VERDICT, 2, SWAP_VERDICT, LAST, merge=True)
put(ws, f"B{SWAP_VERDICT}", f'="Swapping every legging pair to the new AliExpress supplier moves the window from "&TEXT(C{SWAPR["net"]},"$#,##0;-$#,##0")&" to "&TEXT(D{SWAPR["net"]},"$#,##0;-$#,##0")&" net ("&TEXT(C{SWAPR["npd"]},"$#,##0;-$#,##0")&"/day \u2192 "&TEXT(D{SWAPR["npd"]},"$#,##0;-$#,##0")&"/day), lifts break-even CPA from "&TEXT(C{SWAPR["cm"]},"$0.00")&" to "&TEXT(D{SWAPR["cm"]},"$0.00")&" and drops break-even ROAS from "&TEXT(C{SWAPR["beroas"]},"0.00")&"x to "&TEXT(D{SWAPR["beroas"]},"0.00")&"x. At today\u2019s "&TEXT(-{TOTC}{PL["meta"]}/{CNT(TOTC, mx)},"$0.00")&" Meta CPA that is "&IF(D{SWAPR["gap"]}>0,"finally profitable per order (+"&TEXT(D{SWAPR["gap"]},"$0.00")&").","still "&TEXT(-D{SWAPR["gap"]},"$0.00")&" short per order \u2014 the CPA has to come down too.")', sz=10, b=True, col=NAVY, bg=AMB_L, border=BOX, wrap=True)
ws.row_dimensions[SWAP_VERDICT].height = 30''')

# ---------------------------------------------------------------- 6. engine note mentions the switch
rep('''"Actual average of the baseline Meta orders (exact Alibaba / AliExpress costs; orders not yet placed with the supplier carry the \u00a70 estimates)."''',
    '''"Actual average of the baseline Meta orders on the \u00a70 supplier-cost basis (switch \u00a70 to MODELLED and the whole plan \u2014 break-even CPA, target CPA, orders and spend \u2014 re-solves on the new supplier)."''')

open('build4.py', 'w', encoding='utf-8').write(s)
print("patch9 applied")
