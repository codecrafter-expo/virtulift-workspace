"""Carry the confirmed-by-eye labels from the old track files onto the new sweep chains.

The accept files name tracks in findseq/ and find3/ -- outputs of the sampling finder.
Those tracks were each looked at by eye and judged a real mark. The new sweep measures
the same videos frame by frame, so a confirmed old track and the new chain covering the
same mark overlap in frames AND sit within a few pixels of each other. Matching on that
overlap moves a human judgement onto the new data without re-reviewing it.

The point is not to build a gate. It is to have labelled positives and negatives so any
feature proposed for ORDERING the review can be checked against them first.
"""
import json
import os
import sys

SWEEP = sys.argv[1] if len(sys.argv) > 1 else 'sweep'
OUT = sys.argv[2] if len(sys.argv) > 2 else 'labels_pos.json'


def pts_of(track):
    return {p['f']: (p['x'], p['y']) for p in track['pts']}


def overlap(a, b, tol=30):
    """Fraction of a's frames where b sits within tol px."""
    hit = tot = 0
    for f, (x, y) in a.items():
        if f in b:
            tot += 1
            u, v = b[f]
            if (x - u) ** 2 + (y - v) ** 2 <= tol * tol:
                hit += 1
    return (hit / tot) if tot else 0.0, tot


def main():
    out = {}
    for af in ('accept_seq.json', 'accept3.json'):
        if not os.path.exists(af):
            continue
        for vid, (src, idxs) in json.load(open(af)).items():
            op = os.path.join(src, vid + '.json')
            sp = os.path.join(SWEEP, vid + '.json')
            if not (os.path.exists(op) and os.path.exists(sp)):
                print('MISSING', vid, op, sp)
                continue
            old = json.load(open(op))['tracks']
            new = json.load(open(sp))['tracks']
            pos = set()
            for i in idxs:
                if i >= len(old):
                    print('OUTOFRANGE', vid, i, len(old))
                    continue
                # Key on the old track's PEAK frame. The sheet that was reviewed showed
                # that frame, so that is the position a person actually judged. Keying on
                # overlap instead lost four confirmed marks whose old tracks were jittery
                # 3-11 point hops -- in each the sweep sat at distance 0 on the peak frame.
                pk = max(old[i]['pts'], key=lambda p: p['ncc'])
                best, bd = None, 1e9
                for j, ch in enumerate(new):
                    for p in ch['pts']:
                        if p['f'] == pk['f']:
                            d = ((p['x'] - pk['x']) ** 2 + (p['y'] - pk['y']) ** 2) ** 0.5
                            if d < bd:
                                best, bd = j, d
                if best is not None and bd <= 30:
                    pos.add(best)
                else:
                    print('NOMATCH', vid, 'oldtrack', i, 'peak f', pk['f'], 'dist', round(bd, 1))
            out[vid] = sorted(pos)
    json.dump(out, open(OUT, 'w'), indent=1)
    print()
    print('videos labelled:', len(out))
    print('positive chains:', sum(len(v) for v in out.values()))


main()
