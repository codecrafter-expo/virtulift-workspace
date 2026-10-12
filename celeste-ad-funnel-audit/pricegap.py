import json, re
A=json.load(open('data/assets.json'))
rows=list(A.values())
SITE={'lamour-ultrasculpt':39.95,'ultrasculpt-everyday-legging-b2g1f':49.95}
pat=re.compile(r'(\d+)\s*for\s*\$\s*([\d.]+)\s*(each)?', re.I)
groups={}
for e in rows:
    body=' '.join(e['bodies'])
    m=pat.search(body)
    if m:
        qty=int(m.group(1)); amt=float(m.group(2)); each=bool(m.group(3))
        unit=amt if each else amt/qty
        key=f"{qty} for ${amt:g}{' each' if each else ''}"
    else:
        unit=None
        key='(no multi-buy price promised)' if body.strip() else '(empty copy)'
    g=groups.setdefault(key,dict(unit=unit,spend=0,imp=0,lpv=0,atc=0,ic=0,p=0,rev=0,n=0))
    for f,k in (('spend','spend'),('imp','imp'),('lpv','lpv'),('atc','atc'),('ic','ic'),('purch','p'),('rev','rev')):
        g[k]+=e[f]
    g['n']+=1
print("="*118)
print("WHAT THE AD PROMISES PER UNIT  vs  $39.95 (main PDP) / $49.95 (B2G1F PDP, now sold out)")
print("="*118)
print(f"  {'promise in ad copy':32s} {'n':>3} {'spend':>8} {'imp':>7} {'lpv':>5} {'atc':>4} {'ic':>3} {'p':>3} {'roas':>6} {'ic/atc':>7}  implied unit price")
for k,g in sorted(groups.items(),key=lambda x:-x[1]['spend']):
    imp=f"${g['unit']:.2f}/unit  vs $39.95 site  = {100*(39.95-g['unit'])/g['unit']:+.0f}% more at checkout" if g['unit'] else ""
    print(f"  {k:32s} {g['n']:3d} ${g['spend']:7,.0f} {g['imp']:7,d} {g['lpv']:5d} {g['atc']:4d} {g['ic']:3d} {g['p']:3d} {(g['rev']/g['spend'] if g['spend'] else 0):5.2f}x {100*g['ic']/g['atc'] if g['atc'] else 0:6.1f}%  {imp}")
mis=[g for k,g in groups.items() if g['unit'] and g['unit']<39.95]
print()
print(f"  TOTAL spend behind a per-unit price the site does not honour: ${sum(g['spend'] for g in mis):,.2f}")
print(f"  carts created by it: {sum(g['atc'] for g in mis)}   checkouts: {sum(g['ic'] for g in mis)}   purchases: {sum(g['p'] for g in mis)}")
