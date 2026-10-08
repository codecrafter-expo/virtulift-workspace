import openpyxl, json, sys
f = sys.argv[1] if len(sys.argv) > 1 else 'pp4c.xlsx'
R = json.load(open('refs4.json'))
wb = openpyxl.load_workbook(f, data_only=True); ws = wb['Profit Plan']
v = lambda a: (round(ws[a].value, 2) if isinstance(ws[a].value, float) else ws[a].value)
print("B11:", ws['B11'].value)
for c in "FHJLNP": print(ws[c + '5'].value, '|', v(c + '6'), '|', ws[c + '8'].value)
PL = R['PL']; PC = R['PC']
for k in ('days', 'orders', 'paid', 'pairs', 'rev', 'refund', 'cogs_x', 'cogs_e', 'fees', 'gp', 'meta', 'shop', 'net', 'npd', 'mer', 'aov', 'cpo', 'nprof', 'nloss', 'exact'):
    print(f"{k:8s}", [v(f'{c}{PL[k]}') for c in PC])
FR = R['FR']
for k in ('s_raw', 's_removed', 's_clean', 's_atc', 's_rc', 's_cc', 's_ord', 'r_atc', 'r_rc', 'r_cc', 'r_ord', 'r_a2c', 'r_c2p', 'p_s', 'p_atc', 'p_rc', 'p_cc', 'p_ord', 'pr_atc', 'pr_rc', 'pr_ord', 'pr_a2c', 'pr_c2p', 'm_cpm', 'm_ctr', 'm_c2s', 'm_cpa'):
    print(f"{k:8s}", [v(f'{c}{FR[k]}') for c in PC])
print("engine now / C:", {k: (v(f'C{r}'), v(f'F{r}'), v(f'I{r}')) for k, r in R['R'].items() if k in ('mix1', 'mix2', 'mix3', 'aov', 'cogs_o', 'atcr', 'a2c', 'c2p', 'cvr', 'cpa', 'cm', 'ppo', 'orders', 'spend', 't_spend', 't_orders', 'npd', 'mult', 'verdict')})
wd = wb['Daily Data']
for r in range(6, 36):
    if wd[f'AA{r}'].value: print('QA day', wd[f'A{r}'].value.date(), 'qa', wd[f'AA{r}'].value, 'clean', wd[f'O{r}'].value)
CHR = R['CHR']
for k, r in CHR.items(): print(k[:30].ljust(30), [v(f'{c}{r}') for c in "CDEFG"])
print("checks:", ws[f"B{CHR['Orders profitable / at a loss (after ads)'] + 1}"].value, "|", ws[f"B{R['DYT'] + 1}"].value[:60], "|", ws[f"B{R['OOT'] + 1}"].value)
print("order-size", [[v(f'{c}{R["TH"] + i}') for c in "BCDEFGHIJKL"] for i in range(1, 4)])
