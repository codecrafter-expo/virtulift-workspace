import json, re
A=json.load(open('data/assets.json'))
rows=list(A.values())
pat=re.compile(r'(\d+)\s*for\s*\$\s*([\d.]+)\s*(each)?', re.I)
def promise(e):
    m=pat.search(' '.join(e['bodies']))
    if not m: return 'none'
    return f"{m.group(1)} for ${float(m.group(2)):g}{' ea' if m.group(3) else ''}"
print("=== IS THE 'BEST COPY' JUST THE BEST VIDEO? copy x format crosstab (spend) ===")
cells={}
for e in rows:
    cells.setdefault((promise(e),e['format']),dict(spend=0,atc=0,ic=0,p=0,rev=0,n=0))
    c=cells[(promise(e),e['format'])]
    c['spend']+=e['spend']; c['atc']+=e['atc']; c['ic']+=e['ic']; c['p']+=e['purch']; c['rev']+=e['rev']; c['n']+=1
for k,c in sorted(cells.items(),key=lambda x:-x[1]['spend'])[:14]:
    print(f"  {k[0]:16s} x {k[1]:36s} n={c['n']:3d} ${c['spend']:7,.0f} atc={c['atc']:4d} ic={c['ic']:3d} p={c['p']:3d} roas={(c['rev']/c['spend'] if c['spend'] else 0):5.2f}x ic/atc={100*c['ic']/c['atc'] if c['atc'] else 0:5.1f}%")

print()
print("=== CONTROLLED TEST: within the SAME winning video, does the copy change anything? ===")
w=[e for e in rows if e['format']=='Reply-to-comment UGC testimonial']
byp={}
for e in w:
    byp.setdefault(promise(e),dict(spend=0,imp=0,lpv=0,atc=0,ic=0,p=0,rev=0,n=0))
    c=byp[promise(e)]
    for f,k in (('spend','spend'),('imp','imp'),('lpv','lpv'),('atc','atc'),('ic','ic'),('purch','p'),('rev','rev')): c[k]+=e[f]
    c['n']+=1
for k,c in sorted(byp.items(),key=lambda x:-x[1]['spend']):
    print(f"  {k:16s} n={c['n']:2d} ${c['spend']:7,.0f} imp={c['imp']:6,d} lpv={c['lpv']:4d} atc={c['atc']:4d} ic={c['ic']:3d} p={c['p']:3d} roas={(c['rev']/c['spend'] if c['spend'] else 0):5.2f}x  atc/lpv={100*c['atc']/c['lpv'] if c['lpv'] else 0:5.1f}%  ic/atc={100*c['ic']/c['atc'] if c['atc'] else 0:5.1f}%")

print()
print("=== CONTROLLED TEST 2: same copy ('5 for $16 each'), different creative ===")
f16=[e for e in rows if promise(e)=='5 for $16 ea']
byf={}
for e in f16:
    byf.setdefault(e['format'],dict(spend=0,imp=0,lpv=0,atc=0,ic=0,p=0,rev=0,n=0))
    c=byf[e['format']]
    for f,k in (('spend','spend'),('imp','imp'),('lpv','lpv'),('atc','atc'),('ic','ic'),('purch','p'),('rev','rev')): c[k]+=e[f]
    c['n']+=1
for k,c in sorted(byf.items(),key=lambda x:-x[1]['spend']):
    print(f"  {k:36s} n={c['n']:2d} ${c['spend']:7,.0f} lpv={c['lpv']:4d} atc={c['atc']:4d} ic={c['ic']:3d} p={c['p']:3d} roas={(c['rev']/c['spend'] if c['spend'] else 0):5.2f}x  ic/atc={100*c['ic']/c['atc'] if c['atc'] else 0:5.1f}%")
