"""Fill the gaps BETWEEN confirmed fragments of the same mark, and emit a paint plan.

What the renders proved: painting the chains is not enough. On 7596863653081550093 the
mark is on screen continuously from f42 to f153, but the sweep chained f42-75 and
f116-153 and left f76-115 to no chain at all. The painter covered the two fragments and
twelve frames of coast either side; the forty frames in the middle shipped with the logo
on them. Re-sweeping the render found it immediately, at the top of the sheet.

A gap between two fragments a person has confirmed is the one place where following the
mark is safe, because the walk is ANCHORED AT BOTH ENDS. Free-running tracking was tried
and is not safe: given only a start, it left the sparkle within a few frames and spent
700 frames following the hem of a white top across dark leggings, and the summary line
looked the same as success. Here the answer is known at both ends, so a walk forward from
A and a walk backward from B either meet, which corroborates both, or disagree, which is
how drift announces itself.

Rules, in order:
  * both walks present and agreeing within --agree px  -> their mean, 'both'
  * one walk only                                      -> that one, 'single'
  * neither                                            -> a straight line, but only
                                                          across a short gap, because a
                                                          straight line is what put a
                                                          patch 187 px from the mark
Beyond the first and last fragment there is no anchor, so the outward coast stays short.
"""
import argparse
import json
from collections import deque

import cv2
import numpy as np

import importlib.util as _il
_src = open('track_mark.py').read().split('def main()')[0]
_ns = {}
exec(compile(_src, 'track_mark', 'exec'), _ns)
Track = _ns['Track']


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--video', required=True)
    ap.add_argument('--sweep', required=True)
    ap.add_argument('--accept', required=True)
    ap.add_argument('--out', required=True)
    ap.add_argument('--max-bridge', type=int, default=150)
    ap.add_argument('--jump', type=float, default=260.0,
                    help='max px between fragment ends for them to be the same mark')
    ap.add_argument('--agree', type=float, default=30.0)
    ap.add_argument('--win', type=int, default=26)
    ap.add_argument('--frac', type=float, default=0.45)
    ap.add_argument('--patience', type=int, default=8)
    ap.add_argument('--coast', type=int, default=12)
    ap.add_argument('--line-gap', type=int, default=6)
    a = ap.parse_args()

    sw = json.load(open(a.sweep))
    ids = [int(i) for i in a.accept.split(',') if i.strip() != '']
    frag = []
    for j in ids:
        t = sw['tracks'][j]
        pts = {p['f']: (p['x'], p['y']) for p in t['pts']}
        sc = float(np.median([p['scale'] for p in t['pts']]))
        frag.append({'id': j, 'f0': t['f0'], 'f1': t['f1'], 'pts': pts, 'scale': sc})
    frag.sort(key=lambda c: c['f0'])

    spots, how = {}, {}
    for c in frag:
        for f, (x, y) in c['pts'].items():
            spots.setdefault(f, []).append([x, y, c['scale']])
            how[f] = 'measured'

    # Which gaps are worth bridging: same mark, close enough in time and space.
    bridges = []
    for A, B in zip(frag, frag[1:]):
        gap = B['f0'] - A['f1']
        if not (1 < gap <= a.max_bridge):
            continue
        ax, ay = A['pts'][A['f1']]
        bx, by = B['pts'][B['f0']]
        if ((ax - bx) ** 2 + (ay - by) ** 2) ** 0.5 > a.jump:
            continue
        bridges.append({'a': A, 'b': B, 'gap': gap, 'fwd': {}, 'back': {}})

    buf = deque(maxlen=a.max_bridge + 4)
    cap = cv2.VideoCapture(a.video)
    fwd_live, fi = [], 0
    ends = {'first': frag[0], 'last': frag[-1]}
    coast_fwd, coast_back = {}, {}
    tail = None
    while True:
        ok, img = cap.read()
        if not ok:
            break
        g = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
        half = cv2.resize(g, (g.shape[1] // 2, g.shape[0] // 2))
        buf.append(half)

        for br in bridges:
            if fi == br['a']['f1']:
                p = br['a']['pts'][fi]
                fwd_live.append((Track(half, (p[0] // 2, p[1] // 2), br['a']['scale'],
                                       a.win, a.frac, a.patience), br))
            if fi == br['b']['f0']:
                p = br['b']['pts'][fi]
                tr = Track(half, (p[0] // 2, p[1] // 2), br['b']['scale'],
                           a.win, a.frac, a.patience)
                pf = fi - 1
                for k in range(len(buf) - 2, -1, -1):
                    if pf <= br['a']['f1'] or tr.dead:
                        break
                    got = tr.step(buf[k])
                    if got is not None:
                        br['back'][pf] = (got[0] * 2, got[1] * 2)
                    pf -= 1
        for tr, br in list(fwd_live):
            if fi <= br['a']['f1']:
                continue
            if fi >= br['b']['f0'] or tr.dead:
                fwd_live.remove((tr, br)); continue
            got = tr.step(half)
            if got is not None:
                br['fwd'][fi] = (got[0] * 2, got[1] * 2)

        # Outward coast past the last fragment, short, with no anchor ahead.
        last = ends['last']
        if fi == last['f1']:
            p = last['pts'][fi]
            tail = Track(half, (p[0] // 2, p[1] // 2), last['scale'], a.win, a.frac,
                         a.patience)
        elif tail is not None and last['f1'] < fi <= last['f1'] + a.coast and not tail.dead:
            got = tail.step(half)
            if got is not None:
                coast_fwd[fi] = (got[0] * 2, got[1] * 2, last['scale'])
        # Outward coast before the first fragment.
        first = ends['first']
        if fi == first['f0']:
            p = first['pts'][fi]
            tr = Track(half, (p[0] // 2, p[1] // 2), first['scale'], a.win, a.frac,
                       a.patience)
            pf = fi - 1
            for k in range(len(buf) - 2, -1, -1):
                if pf < first['f0'] - a.coast or tr.dead:
                    break
                got = tr.step(buf[k])
                if got is not None:
                    coast_back[pf] = (got[0] * 2, got[1] * 2, first['scale'])
                pf -= 1
        fi += 1
    cap.release()

    stat = {'measured': sum(len(v) for v in
                            [[1] * len(c['pts']) for c in frag]),
            'both': 0, 'single': 0, 'line': 0, 'unfilled': 0, 'coast': 0}
    report = []
    for br in bridges:
        A, B = br['a'], br['b']
        filled = 0
        for f in range(A['f1'] + 1, B['f0']):
            fw, bk = br['fwd'].get(f), br['back'].get(f)
            if fw and bk:
                d = ((fw[0] - bk[0]) ** 2 + (fw[1] - bk[1]) ** 2) ** 0.5
                if d <= a.agree:
                    spots.setdefault(f, []).append(
                        [(fw[0] + bk[0]) // 2, (fw[1] + bk[1]) // 2, A['scale']])
                    how[f] = 'both'; stat['both'] += 1; filled += 1
                    continue
                pt = fw
            else:
                pt = fw or bk
            if pt:
                spots.setdefault(f, []).append([pt[0], pt[1], A['scale']])
                how[f] = 'single'; stat['single'] += 1; filled += 1
            elif br['gap'] - 1 <= a.line_gap:
                w = (f - A['f1']) / float(B['f0'] - A['f1'])
                ax, ay = A['pts'][A['f1']]; bx, by = B['pts'][B['f0']]
                spots.setdefault(f, []).append(
                    [int(ax + w * (bx - ax)), int(ay + w * (by - ay)), A['scale']])
                how[f] = 'line'; stat['line'] += 1; filled += 1
            else:
                stat['unfilled'] += 1
        report.append({'from': A['id'], 'to': B['id'], 'gap': br['gap'], 'filled': filled})
    for f, (x, y, sc) in list(coast_fwd.items()) + list(coast_back.items()):
        if f not in spots:
            spots.setdefault(f, []).append([x, y, sc]); how[f] = 'coast'; stat['coast'] += 1

    json.dump({'video': a.video, 'accept': ids, 'frames': fi,
               'spots': {str(k): v for k, v in sorted(spots.items())},
               'how': {str(k): v for k, v in sorted(how.items())},
               'bridges': report, 'stats': stat}, open(a.out, 'w'))
    print(json.dumps({'painted_frames': len(spots), **stat, 'bridges': report}))


main()
