"""Partition a video's chains into things, so a person judges each thing once.

The sweep reports chains, not objects. One espresso machine on a counter produced 13
chains; one table edge produced 9; one waistband sparkle produced 10. Reviewing chains
means judging the espresso machine thirteen times and still having to notice that the
ten sparkle fragments are one mark.

Two chains belong to the same thing when they are CONTINUOUS: one has a point within
`rad` px of where the other's trajectory puts it on that frame, interpolating across at
most `gap` frames. Union those relations and each group is an object with a life of its
own. The review then shows one tile per group -- its crispest member -- and a judgement
on that tile applies to every chain in the group, so nothing is discarded to save effort.

A group is a grouping, never a filter: every chain lands in exactly one.
"""
import json, os, sys

def drift(ch):
    xs=[p['x'] for p in ch['pts']]; ys=[p['y'] for p in ch['pts']]
    return max(max(xs)-min(xs), max(ys)-min(ys))

def partition(tracks, keep, gap=12, rad=36):
    """Union-find over continuity. `keep` is the set of chain indices in play."""
    pts = {j: sorted((p['f'], p['x'], p['y']) for p in tracks[j]['pts']) for j in keep}
    par = {j: j for j in keep}
    def find(a):
        while par[a] != a:
            par[a] = par[par[a]]; a = par[a]
        return a
    def uni(a, b):
        ra, rb = find(a), find(b)
        if ra != rb: par[rb] = ra
    # index points by frame so the comparison is local, not quadratic over everything
    byf = {}
    for j, ps in pts.items():
        for f, x, y in ps:
            byf.setdefault(f, []).append((j, x, y))
    for j, ps in pts.items():
        for f, x, y in ps:
            for df in range(-gap, gap + 1):
                for k, x2, y2 in byf.get(f + df, ()):
                    if k != j and find(k) != find(j):
                        if ((x-x2)**2 + (y-y2)**2) ** 0.5 <= rad + 2.0 * abs(df):
                            uni(j, k)
    # Second relation: a thing bolted to the scene. Two tight chains sitting at the same
    # screen position are the same object however far apart in time -- a counter, a window,
    # a locker, a caption bar. Continuity alone will not join them, because the object goes
    # undetected for hundreds of frames between sightings and no honest gap bridges that.
    # Position does the joining instead, and only for chains that barely moved, so a mark
    # travelling across the garment is never swallowed by a lamp it happens to pass.
    tight = [j for j in keep if drift(tracks[j]) < 8]
    cen = {j: (sum(p[1] for p in pts[j]) / len(pts[j]),
               sum(p[2] for p in pts[j]) / len(pts[j])) for j in tight}
    for a in range(len(tight)):
        for b in range(a + 1, len(tight)):
            j, k = tight[a], tight[b]
            if find(j) == find(k):
                continue
            (x1, y1), (x2, y2) = cen[j], cen[k]
            if ((x1-x2)**2 + (y1-y2)**2) ** 0.5 <= 20.0:
                uni(j, k)
    out = {}
    for j in keep:
        out.setdefault(find(j), []).append(j)
    return [sorted(v) for v in out.values()]

if __name__ == '__main__':
    cut = float(sys.argv[1]) if len(sys.argv) > 1 else 0.66
    mf = json.load(open('mf2.json'))
    lab = json.load(open('labels_pos2.json'))
    allg, kept, ngrp, miss = {}, 0, 0, []
    for f in sorted(os.listdir('sweep2')):
        vid = f[:-5]
        tr = json.load(open(os.path.join('sweep2', f)))['tracks']
        keep = {j for j, ch in enumerate(tr) if max(p['ncc'] for p in ch['pts']) >= cut}
        gs = partition(tr, keep)
        # order each group's members crispest-first, and the groups the same way
        sc = lambda j: mf.get(vid, {}).get(str(j), 0.0)
        gs = [sorted(g, key=lambda j: -sc(j)) for g in gs]
        gs.sort(key=lambda g: -sc(g[0]))
        allg[vid] = gs
        kept += len(keep); ngrp += len(gs)
        for j in lab.get(vid, []):
            if j not in keep:
                miss.append('%s#%d' % (vid[-4:], j))
    json.dump(allg, open('groups_%.2f.json' % cut, 'w'))
    print('cut ncc>=%.2f' % cut)
    print('chains in play %d   groups %d   per video %.0f   sheets@48 %.0f'
          % (kept, ngrp, ngrp / 60.0, ngrp / 48.0))
    print('confirmed marks outside the set:', ','.join(miss) if miss else 'none')
