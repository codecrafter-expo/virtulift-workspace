# §1's supplier-cost split must follow the §0 basis switch; clarify the §1B break-even labels.
s = open('build4.py', encoding='utf-8').read()


def rep(a, b):
    global s
    assert a in s, "MISSING: " + a[:110]
    s = s.replace(a, b, 1)


rep('''    ("cogs_x", "− Supplier cost — exact (Alibaba / AliExpress)", lambda c: f"=-SUMIFS({W(c,'Q')})-SUMIFS({W(c,'R')})-SUMIFS({W(c,'T')})", MONEY),
    ("cogs_e", "− Supplier cost — estimated (no supplier order yet)", lambda c: f"=-SUMIFS({W(c,'W')})", MONEYD),''',
    '''    ("cogs_x", "− Supplier cost — orders already placed with a supplier", lambda c: f"=-SUMIFS({W(c,'X', ',' + OR('U') + ',chr(34)+chr(62)+chr(48)+chr(34))})", MONEY),
    ("cogs_e", "− Supplier cost — orders not yet placed (estimated)", lambda c: f"=-SUMIFS({W(c,'X', ',' + OR('U') + ',0')})", MONEYD),''')

# the chr() trick above is only to dodge quote nesting in this patch - write the real criterion
s = s.replace("',' + OR('U') + ',chr(34)+chr(62)+chr(48)+chr(34)'", '\',\' + OR(\'U\') + \',">0"\'')

rep('''            "Revenue is ex-tax (sales tax is pass-through). Supplier cost = exact Alibaba / AliExpress cost per order (card fee included); orders not yet placed with the supplier use the estimate inputs above.''',
    '''            "Revenue is ex-tax (sales tax is pass-through). Supplier cost follows the basis switch in §0 — on ACTUAL it is the exact Alibaba / AliExpress cost per order (card fee included), on MODELLED every legging pair is re-priced at the new AliExpress supplier (§1B shows both). Orders not yet placed with a supplier use the §0 estimates.''')

rep('''("cm", "BREAK-EVEN Meta CPA (profit before ads / order)"''',
    '''("cm", "BREAK-EVEN Meta CPA at today's order mix"''')
rep('''"The most you can pay Meta for one purchase and still break even, after supplier cost, Shopify fees and the returns reserve."''',
    '''"The most you can pay Meta for one purchase and still break even, after supplier cost, Shopify fees and the returns reserve, at the order mix you actually sold in this window. §8 and §9 show a higher figure because the plan assumes a richer 1 / 2 / 3-pair mix."''')
rep('''("beroas", "BREAK-EVEN Meta ROAS"''', '''("beroas", "BREAK-EVEN Meta ROAS at today's order mix"''')

open('build4.py', 'w', encoding='utf-8').write(s)
print("patch10 applied")
