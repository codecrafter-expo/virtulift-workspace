"""List every corpus video whose STORED transcript holds a brand mangling that the
old matcher missed, and say whether the editor already muted that position.

Working from the stored transcript costs nothing and is exact for text. What it
cannot give is a word timing -- the detections hold no 'words' key -- so the videos
this flags have to be re-ASR'd before they can be muted.
"""
import json, os, re, sys, glob

ENGINE_DIR = r'C:\Users\keita\OneDrive\Desktop\.claude\worktrees\elated-ptolemy-8e22a8\kalodata-video-engine\tools'
sys.path.insert(0, ENGINE_DIR)
import rules as R

DET = 'detections'
diff = {r['video_id']: r for r in json.load(open('difficulty.json', encoding='utf-8'))['ranked']}

out = []
for p in sorted(glob.glob(os.path.join(DET, '*.json'))):
    d = json.load(open(p, encoding='utf-8'))
    vid = d.get('video_id') or os.path.basename(p)[:-5]
    tx = d.get('transcript') or ''
    if not tx:
        continue
    ctx = R.build()
    exact = R.scan(tx, ctx)
    fuzzy = R.scan_fuzzy_brands(tx, ctx, exclude_spans=[h['span'] for h in exact])
    mang = R.scan_mangled(tx, ctx, exclude_spans=[h['span'] for h in exact + fuzzy])
    if not mang:
        continue
    mutes = d.get('mutes') or []
    row = diff.get(vid, {})
    hits = []
    for h in mang:
        a, b = h['span']
        lo, hi = max(0, a - 55), min(len(tx), b + 55)
        hits.append({'text': h['text'], 'label': h['label'], 'span': [a, b],
                     'context': tx[lo:hi].replace('\n', ' ')})
    out.append({'video_id': vid, 'tier': row.get('tier'), 'label': row.get('label'),
                'duration': d.get('duration'), 'n_mutes_now': len(mutes),
                'mutes_now': [{'s': m.get('s'), 'e': m.get('e'), 'text': m.get('text')} for m in mutes],
                'new_hits': hits})

out.sort(key=lambda r: (r['tier'] if r['tier'] is not None else 9, r['video_id']))
json.dump(out, open('mangled_flags.json', 'w', encoding='utf-8'), indent=1)

by_tier = {}
for r in out:
    by_tier.setdefault(r['tier'], []).append(r)
print('videos needing a new mute: %d' % len(out))
for t in sorted(by_tier):
    print('  tier %s: %d' % (t, len(by_tier[t])))
print()
for r in out:
    print('%s  t%s  %ss  mutes_now=%d' % (r['video_id'], r['tier'], r['duration'], r['n_mutes_now']))
    for h in r['new_hits']:
        print('     [%s -> %s]  ...%s...' % (h['text'], h['label'], h['context']))
