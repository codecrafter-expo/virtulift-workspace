import json, os, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
ids = json.load(open('all20.json'))
def one(v):
    r = subprocess.run([sys.executable, 'glyph_find.py', '--video', '../videos/%s.mp4' % v,
                        '--step', '5', '--max-frames', '110',
                        '--sheet', 'find/%s.png' % v, '--out', 'find/%s.json' % v],
                       capture_output=True, text=True)
    try:
        return json.loads(r.stdout.strip().splitlines()[-1])
    except Exception:
        return {'video_id': v, 'error': (r.stderr or '')[-200:]}
with ThreadPoolExecutor(max_workers=5) as ex:
    res = list(ex.map(one, ids))
json.dump(res, open('find_all.json', 'w'), indent=1)
print('%-22s %6s  %s' % ('video', 'tracks', 'moving tracks (move>=5) -- glyph candidates'))
for r in res:
    if 'error' in r:
        print('%-22s ERROR %s' % (r['video_id'], r['error'][:60])); continue
    mv = [t for t in r['tracks'] if t['move'] >= 5.0]
    print('%-22s %6d  %s' % (r['video_id'], r['n_tracks'],
          ', '.join('#%d n=%d ncc=%.2f mv=%.0f' % (r['tracks'].index(t), t['n'], t['ncc_max'], t['move']) for t in mv) or '-- none moving --'))
