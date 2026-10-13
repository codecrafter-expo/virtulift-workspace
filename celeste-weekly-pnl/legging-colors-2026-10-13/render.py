"""Render a shareable chart and color-level CSV from sanitized export lines."""
import csv, json
from pathlib import Path
from collections import Counter
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.ticker import MaxNLocator

p=Path(__file__).parent
lines=json.loads((p/'sanitized_lines.json').read_text(encoding='utf8'))
data=[r for r in lines if r['reason']=='included']
counts=Counter(); samples=Counter(); orders={}
for r in data:
    counts[r['color']]+=r['quantity']
    if r['creator_sample']: samples[r['color']]+=r['quantity']
    orders.setdefault(r['color'],set()).add(r['order'])
ranked=sorted(counts.items(),key=lambda x:(-x[1],x[0]))
total=sum(counts.values())
with (p/'colors.csv').open('w',encoding='utf-8-sig',newline='') as f:
    w=csv.writer(f); w.writerow(['Color','Units ordered','Share of legging units','Distinct orders','Creator sample units','Units excluding creator samples'])
    for color,n in ranked: w.writerow([color,n,round(n/total*100,2),len(orders[color]),samples[color],n-samples[color]])
assert len({r['order'] for r in lines})==209
assert total==252 and counts['Black']==165 and counts['Carbon']==13
assert len(ranked)==25
top=ranked[:7]
fig,ax=plt.subplots(figsize=(12,7.4),dpi=180)
fig.patch.set_facecolor('#f8f6f2'); ax.set_facecolor('#f8f6f2')
colors={'Black':'#262626','Carbon':'#4d5058','Hot Fudge':'#655044','Mood Indigo':'#464e77','Volcanic Ash':'#8a8583','Aura Orange':'#db8c5e','Deep Woodland Green':'#425f50'}
ax.barh([x[0] for x in top],[x[1] for x in top],color=[colors[x[0]] for x in top],height=.60)
ax.invert_yaxis(); ax.set_xlim(0,190)
for i,(color,n) in enumerate(top): ax.text(n+2,i,f'{n}  |  {n/total:.1%}',va='center',fontsize=12,color='#292622')
ax.set_xlabel('Legging units ordered',fontsize=11,labelpad=12)
ax.xaxis.set_major_locator(MaxNLocator(integer=True,nbins=8)); ax.set_axisbelow(True); ax.grid(axis='x',alpha=.16)
ax.tick_params(axis='y',labelsize=12,length=0,pad=10)
for spine in ax.spines.values(): spine.set_visible(False)
fig.text(.05,.95,"CELESTE L’AMOUR",fontsize=11,color='#746c63',weight='bold')
fig.text(.05,.905,'Top 7 most ordered legging colors',fontsize=23,weight='bold',color='#26221e')
fig.text(.05,.862,f'All-time order export • Nov 2, 2025–Oct 13, 2026 • {total} units across {len({r["order"] for r in data})} orders',fontsize=11,color='#655e57')
fig.text(.05,.074,'Excludes cancelled orders and identified test/owner orders. Includes 54 creator-sample units and free bundle items.',fontsize=9,color='#655e57')
fig.text(.05,.047,'Counts quantities, not revenue; refunds on non-cancelled orders are not subtracted. Distinct shades stay separate.',fontsize=9,color='#655e57')
fig.subplots_adjust(left=.225,right=.96,top=.80,bottom=.19)
fig.savefig(p/'top-7-legging-colors.png',facecolor=fig.get_facecolor())
fig.savefig(p/'top-7-legging-colors.svg',facecolor=fig.get_facecolor())
print(json.dumps(dict(top7=top,total=total,sample_units=sum(samples.values()),customer_only_top7=sorted(((c,n-samples[c]) for c,n in counts.items()),key=lambda x:-x[1])[:7]),indent=2))
