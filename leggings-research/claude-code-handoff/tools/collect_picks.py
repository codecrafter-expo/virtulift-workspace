#!/usr/bin/env python
"""Read the curation workflow's journal and write work/site/top10-picks.json."""
import json, os, sys, glob
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
base=os.path.expanduser(r'~\.claude\projects\C--Users-keita-OneDrive-Desktop--claude-worktrees-leggings-research-30-brands-a2857e\f437a7e8-aece-4e1b-aab1-b9ff414013b3\subagents\workflows')
runs=sorted(glob.glob(os.path.join(base,'wf_*')), key=os.path.getmtime, reverse=True)
picks={}
for r in runs:
    j=os.path.join(r,'journal.jsonl')
    if not os.path.exists(j): continue
    for line in open(j,encoding='utf-8',errors='replace'):
        try: rec=json.loads(line)
        except Exception: continue
        if rec.get('type')!='result': continue
        v=rec.get('result') or rec.get('value') or rec.get('output')
        if isinstance(v,str):
            try: v=json.loads(v)
            except Exception: continue
        if isinstance(v,dict) and 'picks' in v and 'format' in v:
            f=str(v['format']).zfill(2)
            if f not in picks or len(v.get('picks') or [])>len(picks[f].get('picks') or []):
                picks[f]=v
    if picks: break
os.makedirs(os.path.join(ROOT,'work','site'),exist_ok=True)
json.dump(picks,open(os.path.join(ROOT,'work','site','top10-picks.json'),'w',encoding='utf-8'),indent=1,ensure_ascii=False)
tot=sum(len(v.get('picks') or []) for v in picks.values())
print('formats with picks:',len(picks),'| total picks:',tot)
for f in sorted(picks): print(f"  {f} {len(picks[f].get('picks') or []):>3} picks")
