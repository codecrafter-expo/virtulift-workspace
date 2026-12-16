"""Repaint every carrier from the ORIGINAL, driven by the groups a person accepted.

Why from the original and not from what is already in clean/: the positions in the sweep
were measured on the original. Painting a second time over an earlier render would stack
one patch on another and, worse, would keep the three over-erasures the earlier pass made
-- a lens bloom, a dresser, a hoodie drawstring, all of them clean pixels that a detector
called a mark. Every delivered file is rebuilt from source, so what survives is exactly
what this review accepted and nothing else.

A video with no accepted group is COPIED byte for byte. Re-encoding a file that needs no
edit costs quality for nothing, and it also destroys the one cheap check that says a file
was left alone: its hash.

    python paint_batch.py <accept.json> <groups.json> <sweep_dir> [workers]
"""
import json, os, shutil, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
from srcvid import video_path

ACC, GRP, SWEEP = sys.argv[1], sys.argv[2], sys.argv[3]
W = int(sys.argv[4]) if len(sys.argv) > 4 else 3
SRC, OUT = '../videos', 'clean'
acc = json.load(open(ACC))
grp = json.load(open(GRP))
os.makedirs(OUT, exist_ok=True)


REJECT = {}
if os.path.exists('reject.json'):
    REJECT = {k: set(v) for k, v in json.load(open('reject.json')).items()}
    # Chains struck out by name, because a GROUP is the wrong unit to accept or refuse.
    # Grouping partitions by space-time continuity, so one group can hold a chain on the
    # mark and a chain on a bracelet in the same hand -- accepting the group accepted
    # both, and the painter smeared the jewellery in every frame it appeared. Judging a
    # group from a tile sheet was never the same as judging what each chain is ON.


def _check_pairing():
    """Refuse to paint if the accept file and the sweep are not talking about the same
    chains.

    Three files have to agree: the accept names GROUP indices, the groups file turns one
    into CHAIN indices, and the sweep turns a chain index into frames and positions. Hand
    the painter another batch's groups and nothing raises -- the indices exist there too,
    they just mean different chains -- and it erases whatever they happen to hit. That is
    not hypothetical: accept_g was once run against groups_r60 + sweep_r60, which cover
    the same 24 carriers with no index out of range, and 24 delivered files were rebuilt
    from chains nobody had ever looked at.

    A group was accepted because a person saw a mark in it, and a mark correlates. So the
    peak ncc over an accepted group's chains is high by construction -- 0.87 median on the
    pairing that was reviewed. Chains picked out by indices that mean something else sit
    near the sweep's floor instead. One number separates them.
    """
    peaks = []
    for v, gs in acc.items():
        if not gs:
            continue
        try:
            t = json.load(open(os.path.join(SWEEP, v + '.json')))['tracks']
            gg = grp[v]
        except (KeyError, IOError):
            continue
        best = 0.0
        for gi in gs:
            ids = gg[gi] if isinstance(gg, list) else gg.get(str(gi), [])
            for c in ids:
                c = int(c)
                if c < len(t):
                    best = max(best, float(t[c]['ncc_max']))
        peaks.append(best)
    if not peaks:
        return
    peaks.sort()
    med = peaks[len(peaks) // 2]
    if med < 0.78:
        sys.exit('REFUSING: %s + %s + %s do not pair up -- median peak ncc over the '
                 'accepted chains is %.3f, which is the sweep floor, not a mark. See '
                 'PAIRINGS.md.' % (ACC, GRP, SWEEP, med))
    print('pairing ok: median peak ncc %.3f over %d carriers' % (med, len(peaks)),
          flush=True)


_check_pairing()


def groups_for(vid):
    """Accepted group ids -> a list per group of the chain indices it is made of.

    The grouping is passed through rather than flattened. A group is one mark, so the
    painter may bridge the frames between two of its chains; flatten it and that fact is
    gone, which is how ten frames of glyph survived between two painted chains.
    """
    g = grp[vid]
    out = []
    for gi in acc[vid]:
        ids = g[gi] if isinstance(g, list) else g[str(gi)]
        ids = sorted(set(int(c) for c in ids) - REJECT.get(vid, set()))
        if ids:
            out.append(ids)
    return out


def one(vid):
    src = video_path(vid)
    dst = os.path.join(OUT, vid + '.mp4')
    gs = groups_for(vid) if acc[vid] else []
    idx = sorted({c for g in gs for c in g})
    if not idx:
        shutil.copyfile(src, dst)
        return {'video_id': vid, 'copied': True}
    cmd = [sys.executable, 'glyph_paint.py', '--video', src, '--out', dst,
           '--sweep', os.path.join(SWEEP, vid + '.json'),
           '--accept', ','.join(map(str, idx)),
           '--groups', '|'.join(','.join(map(str, g)) for g in gs),
           '--spots-out', os.path.join('spots', vid + '.json')]
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode != 0:
        return {'video_id': vid, 'error': r.stderr.strip()[-400:]}
    return json.loads(r.stdout.strip().splitlines()[-1])


ids = sorted(acc)
print('painting', sum(1 for v in ids if acc[v]), 'carriers, copying', sum(1 for v in ids if not acc[v]), flush=True)
with ThreadPoolExecutor(max_workers=W) as ex:
    for r in ex.map(one, ids):
        print(json.dumps(r), flush=True)
print('PAINTDONE')
