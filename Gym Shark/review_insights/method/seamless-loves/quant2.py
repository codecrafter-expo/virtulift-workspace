import sys, json, collections, statistics, re
sys.stdout.reconfigure(encoding='utf-8')
sys.path.insert(0, r'C:\Users\keita\OneDrive\Desktop\Gym Shark\_agent_scratch\seamless-loves')
import final as F
BASE = F.BASE
rows = F.rows
M = json.load(open(BASE + r'\_agent_scratch\seamless-loves\final_matches.json'))
S = {k: set(v) for k, v in M.items()}

ex = {
 'T_comfort_soft': ['1178498111', '1204898715', '1179610678', '1184876792'],
 'T_fit_tts': ['1122828011', '1167500909', '1185503788', '1136608079'],
 'T_quality': ['1217687613', '1144030780', '1118967625', '1116797458'],
 'T_flatter': ['1229036988', '1172250301', '1182762860', '1180232150'],
 'T_superlative': ['1144599175', '1178406806', '1136520340', '1185339549'],
 'T_repeat': ['1215528625', '1118706108', '1126886252', '1223111204'],
 'T_opacity': ['1129841324', '1144004233', '1180388467', '1137761915'],
 'T_stretch': ['1102879371', '1217741260', '1106412389', '1113097535'],
 'T_stayput_waist': ['1126112602', '1161660259', '1205889561', '1225038564'],
 'T_colour': ['1119860236', '1116110901', '1157624107', '1129782941'],
 'T_support': ['1142916488', '1115958084', '1144030780', '1182694858'],
 'T_versatile': ['1182337564', '1202761322', '1180609513', '1227311213'],
}
for k, ids in ex.items():
    print(k, [(i, i in S[k]) for i in ids])

def avg(vals):
    v = [float(x) for x in vals if x not in ('', None)]
    return (round(statistics.mean(v), 2), len(v)) if v else (None, 0)

print('\nIn-file rating averages (4-5 star seamless)')
styles = ['ALL', 'Vital Regular Leggings', 'Everyday Seamless Leggings', 'Adapt Fleck Seamless Leggings', 'Flex High Waisted Leggings', 'Lift Seamless High-Rise Leggings', 'Soft Sculpt Leggings']
fields = ['squat_proof_1to5', 'comfort_1to5', 'value_1to5', 'quality_1to5', 'confidence_1to5', 'range_of_movement_1to5']
for s in styles:
    sub = rows if s == 'ALL' else [r for r in rows if r['style_name'] == s]
    out = [s[:14], len(sub)]
    for f in fields:
        out.append((f.split('_')[0], avg(r[f] for r in sub)))
    sz = [r['sizing_1tight_2tts_3loose'] for r in sub if r['sizing_1tight_2tts_3loose']]
    ln = [r['length_1short_2spot_3long'] for r in sub if r['length_1short_2spot_3long']]
    out.append(('tts%', round(100 * sz.count('2') / len(sz), 1) if sz else None, 'tight%', round(100 * sz.count('1') / len(sz), 1) if sz else None, len(sz)))
    out.append(('len_spot%', round(100 * ln.count('2') / len(ln), 1) if ln else None, len(ln)))
    print(out)

# squat-proof rating distribution
sp = [int(r['squat_proof_1to5']) for r in rows if r['squat_proof_1to5']]
print('\nsquat_proof rating dist (n=%d):' % len(sp), {k: round(100*v/len(sp),1) for k, v in sorted(collections.Counter(sp).items())})
for s in styles[1:]:
    v = [int(r['squat_proof_1to5']) for r in rows if r['style_name'] == s and r['squat_proof_1to5']]
    print(s[:14], 'n', len(v), 'pct<=2', round(100*sum(1 for x in v if x <= 2)/len(v), 1), 'pct>=4', round(100*sum(1 for x in v if x >= 4)/len(v), 1))

# co-occurrence
both = S['T_comfort_soft'] & S['T_flatter']
print('\ncomfort AND flatter', len(both), round(100*len(both)/F.N, 1))
print('flatter reviews that also mention comfort', round(100*len(both)/len(S['T_flatter']), 1))
any12 = set().union(*[S[k] for k in ex])
print('any of 12 themes', len(any12), round(100*len(any12)/F.N, 1))

# review length
lens = [len(r['text']) for r in rows]
print('\nmedian text chars', statistics.median(lens), 'pct <100 chars', round(100*sum(1 for l in lens if l < 100)/len(lens), 1))

# stars
print('stars', collections.Counter(r['stars'] for r in rows))
print('recommends filled', sum(1 for r in rows if r['recommends']), collections.Counter(r['recommends'] for r in rows).most_common(4))

# activity / body type among those that filled
act = collections.Counter(r['activity'] for r in rows if r['activity'])
tot = sum(act.values())
print('\nactivity n', tot, [(k[:30], round(100*v/tot, 1)) for k, v in act.most_common(6)])
bt = collections.Counter(r['body_type'] for r in rows if r['body_type'])
tot = sum(bt.values())
print('body n', tot, [(k[:30], round(100*v/tot, 1)) for k, v in bt.most_common(8)])

# scrunch
for s in styles[1:]:
    sub = [r for r in rows if r['style_name'] == s]
    c = sum(1 for r in sub if 'scrunch' in F.T(r))
    print('scrunch mention', s[:14], c, round(100*c/len(sub), 1))
print('no_scrunch_pref ids', M['no_scrunch_pref'])
print('scrunch total', sum(1 for r in rows if 'scrunch' in F.T(r)))

# opacity totals by style count
for s in styles[1:]:
    sub = [r['review_id'] for r in rows if r['style_name'] == s]
    a = sum(1 for i in sub if i in S['opacity_affirm']); c = sum(1 for i in sub if i in S['opacity_caveat'])
    print('opacity', s[:14], 'aff', a, 'cav', c, 'n', len(sub))

# per style counts for the 12 themes (numerators)
print()
for k in ex:
    line = k.ljust(18) + f"ALL {len(S[k])} "
    for s in styles[1:]:
        sub = [r['review_id'] for r in rows if r['style_name'] == s]
        c = sum(1 for i in sub if i in S[k])
        line += f"| {s[:10]} {c}/{len(sub)}={100*c/len(sub):.1f}% "
    print(line)
for k in ['comfort', 'soft', 'fit', 'tts', 'quality', 'thick', 'flatter', 'butt', 'repeat_owned', 'repeat_intent', 'stay_put', 'waist_pos', 'breathe', 'length', 'value', 'compliments_conf', 'other_brand', 'gift']:
    print(k, len(S[k]), round(100*len(S[k])/F.N, 1))
