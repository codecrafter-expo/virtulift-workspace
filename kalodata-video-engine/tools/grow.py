"""Grow an accepted set outward through chains that are CONTINUOUS with it.

A mark does not teleport. If frame 300 has it at (360,556) and frame 312 has it at
(366,560), the frames between hold it somewhere on that line, and any chain with a point
near that line at those frames is the same mark. This is the fix for the one real gap the
matched filter cannot close: a mark that is faint or motion-blurred for a few frames forms
a short chain with almost no band-pass energy, so it scores like fabric (confirmed chains
of length 2-6 score 4-18 where crisp ones score 180-1100) and sinks to the bottom of any
ranking. Those fragments are exactly the flashes being complained about.

This is NOT the tracker that failed twice. The tracker invented positions and followed
whatever looked best, which on one video was the hem of a white top for 700 frames. Here
every point is a position the DETECTOR found; interpolation only decides which of those
found points belong to the mark already confirmed. Nothing is painted anywhere the
detector saw nothing.

Two limits keep it honest: a gap it will interpolate across (frames) and a radius (px).
Beyond those it refuses to join, because a long gap plus a wide radius is how a seat mark
and a background lamp end up in the same group.
"""
import json, os, sys

def pos_at(anchor, f, max_gap):
    """Where the accepted set says the mark is on frame f, or None."""
    before = [p for p in anchor if p[0] <= f]
    after = [p for p in anchor if p[0] >= f]
    if not before or not after:
        return None
    b = max(before); a = min(after)
    if f - b[0] > max_gap or a[0] - f > max_gap:
        return None
    if a[0] == b[0]:
        return b[1], b[2]
    t = (f - b[0]) / float(a[0] - b[0])
    return b[1] + t * (a[1] - b[1]), b[2] + t * (a[2] - b[2])

def grow(tracks, seed, max_gap=30, rad=40, rounds=12):
    acc = set(seed)
    for _ in range(rounds):
        anchor = sorted((p['f'], p['x'], p['y']) for j in acc for p in tracks[j]['pts'])
        added = False
        for j, ch in enumerate(tracks):
            if j in acc:
                continue
            for p in ch['pts']:
                q = pos_at(anchor, p['f'], max_gap)
                if q and ((p['x']-q[0])**2 + (p['y']-q[1])**2) ** 0.5 <= rad:
                    acc.add(j); added = True; break
        if not added:
            break
    return sorted(acc)

if __name__ == '__main__':
    lab = json.load(open('labels_pos2.json'))
    mf = json.load(open('mf2.json'))
    gap = int(sys.argv[1]) if len(sys.argv) > 1 else 30
    rad = int(sys.argv[2]) if len(sys.argv) > 2 else 40
    cut = float(sys.argv[3]) if len(sys.argv) > 3 else 100.0
    tot_seed = tot_rec = tot_miss = tot_grown = 0
    for vid, idx in sorted(lab.items()):
        tr = json.load(open(os.path.join('sweep2', vid + '.json')))['tracks']
        seed = [j for j in idx if mf[vid].get(str(j), 0) >= cut]
        weak = [j for j in idx if j not in seed]
        if not seed:
            print('%s  NO SEED above %.0f (%d confirmed)' % (vid, cut, len(idx)))
            tot_miss += len(weak); continue
        g = grow(tr, seed, gap, rad)
        rec = [j for j in weak if j in g]
        miss = [j for j in weak if j not in g]
        tot_seed += len(seed); tot_rec += len(rec); tot_miss += len(miss)
        tot_grown += len(g) - len(seed)
        if weak:
            print('%s  seed %d  weak %d  recovered %d  missed %s  total grown to %d of %d'
                  % (vid, len(seed), len(weak), len(rec), miss or '-', len(g), len(tr)))
    print()
    print('gap %d  rad %d  mf cut %.0f' % (gap, rad, cut))
    print('seeds %d   weak confirmed recovered %d   still missed %d' % (tot_seed, tot_rec, tot_miss))
    print('extra chains pulled in overall: %d' % tot_grown)
