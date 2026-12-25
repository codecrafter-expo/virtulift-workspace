import json, io, sys, os
from collections import Counter, defaultdict
J, MAN, OUT = sys.argv[1], sys.argv[2], sys.argv[3]
man = {x['filename']: x for x in json.load(io.open(MAN, encoding='utf-8'))}

cls, ver = {}, {}
for line in io.open(J, encoding='utf-8'):
    line = line.strip()
    if not line: continue
    try: rec = json.loads(line)
    except Exception: continue
    if rec.get('type') != 'result': continue
    val = rec.get('result')
    if isinstance(val, str):
        try: val = json.loads(val)
        except Exception: continue
    if not isinstance(val, dict): continue
    if 'results' in val:
        for r in val['results']:
            if r.get('file'): cls.setdefault(r['file'], r)
    if 'verdicts' in val:
        for r in val['verdicts']:
            if r.get('file'): ver.setdefault(r['file'], r)

print('classified:', len(cls), ' verified:', len(ver), ' manifest:', len(man))
missing_c = sorted(set(man) - set(cls)); missing_v = sorted(set(man) - set(ver))
print('no classify verdict:', len(missing_c), missing_c[:5])
print('no verify verdict:', len(missing_v), missing_v[:5])

final, overturned, unverified = {}, [], []
for f in man:
    c, v = cls.get(f), ver.get(f)
    if v:
        final[f] = v['final_verdict']
        if not v.get('agree') or (c and c['verdict'] != v['final_verdict']):
            overturned.append({'file': f, 'brand': man[f].get('brand'),
                               'from': (c or {}).get('verdict'), 'to': v['final_verdict'],
                               'product': v.get('product_seen'), 'reason': (v.get('reason') or '')[:260]})
    elif c:
        final[f] = c['verdict']; unverified.append(f)
    else:
        final[f] = 'unreviewed'; unverified.append(f)

print()
print('FINAL:', dict(Counter(final.values())))
print('overturned by the verify pass:', len(overturned))
print('  direction:', dict(Counter(f"{o['from']} -> {o['to']}" for o in overturned)))
print('unverified (classify only / none):', len(unverified))

elig = [f for f, v in final.items() if v == 'legging']
rej  = [f for f, v in final.items() if v == 'not_legging']
unc  = [f for f, v in final.items() if v == 'uncertain']
print()
print(f'ELIGIBLE {len(elig)}  REJECTED {len(rej)}  UNCERTAIN {len(unc)}')
print('eligible brands:', len({man[f]['brand'] for f in elig}))
print('rejected brands:', len({man[f]['brand'] for f in rej}))

print()
print('=== what the rejects actually are (by product, top 25) ===')
for p, n in Counter((ver.get(f) or cls.get(f) or {}).get('product_seen', '?')[:70] for f in rej).most_common(25):
    print(f'  {n:3}  {p}')

print()
print('=== rejected brands (top 20 by file count) ===')
for b, n in Counter(man[f]['brand'] for f in rej).most_common(20): print(f'  {n:3}  {b}')

print()
print('=== overturns (all) ===')
for o in overturned: print(f"  {o['from']} -> {o['to']}  {o['file']} [{o['brand']}]\n        {o['product']}")

recs = []
for f in man:
    m = dict(man[f]); c = cls.get(f, {}); v = ver.get(f, {})
    m['eligibility'] = final[f]
    m['product_seen'] = v.get('product_seen') or c.get('product_seen')
    m['classify_verdict'] = c.get('verdict'); m['classify_confidence'] = c.get('confidence')
    m['classify_evidence'] = c.get('evidence')
    m['verify_agree'] = v.get('agree'); m['verify_reason'] = v.get('reason')
    m['verified'] = bool(v)
    recs.append(m)
recs.sort(key=lambda r: (r['eligibility'] != 'legging', -(r.get('days_active') or 0)))
json.dump(recs, io.open(OUT, 'w', encoding='utf-8'), indent=1, ensure_ascii=False)
print('\nwrote', OUT)
