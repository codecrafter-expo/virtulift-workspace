import json, csv
A=json.load(open('data/assets.json'))
rows=sorted(A.values(),key=lambda e:-e['spend'])
cols=['asset','kind','format','stage','spend','imp','ctr','cpm','clicks','lpv','atc','ic','purch','rev','roas','cpa','atc_per_lpv','ic_per_atc','dur_s','res','matched','campaigns','cta','link','ad_names','headline','primary_text']
with open('CREATIVE_INVENTORY.csv','w',newline='',encoding='utf-8-sig') as f:
    w=csv.writer(f); w.writerow(cols)
    for i,e in enumerate(rows):
        imp=e['imp'] or 1
        w.writerow([
            f"{e['kind']}{e['rank']:03d}", 'video' if e['kind']=='V' else 'image',
            e['format'], e['stage'], round(e['spend'],2), e['imp'],
            round(100*e['clicks']/imp,2), round(1000*e['spend']/imp,2), e['clicks'],
            e['lpv'], e['atc'], e['ic'], e['purch'], round(e['rev'],2),
            round(e['rev']/e['spend'],3) if e['spend'] else 0,
            round(e['spend']/e['purch'],2) if e['purch'] else '',
            round(100*e['atc']/e['lpv'],1) if e['lpv'] else '',
            round(100*e['ic']/e['atc'],1) if e['atc'] else '',
            e.get('dur') or '', e.get('res') or '', e.get('matched',''),
            ' ; '.join(e['camps'])[:120], ' ; '.join(e['ctas']),
            ' ; '.join(e['links'])[:140], ' ; '.join(e['names'])[:160],
            ' ; '.join(t for t in e['titles'] if t)[:120],
            ' | '.join(b for b in e['bodies'] if b).replace('\n',' ')[:300],
        ])
print(f"wrote CREATIVE_INVENTORY.csv  ({len(rows)} assets)")
