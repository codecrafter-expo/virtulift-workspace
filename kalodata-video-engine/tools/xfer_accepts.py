"""Move accept lists that index sweep/ onto the chain numbering of sweep2/.

Every accept file written before the cap came off names chains by their position in the
CAPPED sweep. Those positions are meaningless in sweep2, which keeps 37,161 chains where
sweep kept 3,545 -- chain 53 of one is not chain 53 of the other. The judgement itself is
still good, so carry it across by position on the chain's peak frame, the same way the
earlier labels moved: a confirmed chain and its counterpart sit at distance 0 there.

Anything that does not find a counterpart is printed, not dropped silently. A confirmed
mark that cannot be located in the new sweep is a fact about the new sweep.
"""
import json, os, sys

def peak(ch):
    return max(ch['pts'], key=lambda p: p['ncc'])

def run(files, out_path):
    out = json.load(open(out_path)) if os.path.exists(out_path) else {}
    out = {k: set(v) for k, v in out.items()}
    miss = 0
    for af in files:
        if not os.path.exists(af):
            continue
        raw = json.load(open(af))
        for vid, val in raw.items():
            idx = val[1] if isinstance(val, list) and val and isinstance(val[0], str) else val
            so = os.path.join('sweep', vid + '.json')
            sn = os.path.join('sweep2', vid + '.json')
            if not (os.path.exists(so) and os.path.exists(sn)):
                continue
            old = json.load(open(so))['tracks']
            new = json.load(open(sn))['tracks']
            for i in idx:
                if i >= len(old):
                    print('OUTOFRANGE', af, vid, i); miss += 1; continue
                pk = peak(old[i])
                best, bd = None, 1e9
                for j, ch in enumerate(new):
                    for p in ch['pts']:
                        if p['f'] == pk['f']:
                            d = ((p['x']-pk['x'])**2 + (p['y']-pk['y'])**2) ** 0.5
                            if d < bd:
                                best, bd = j, d
                if best is not None and bd <= 30:
                    out.setdefault(vid, set()).add(best)
                else:
                    print('NOMATCH', af, vid, 'chain', i, 'f', pk['f'], 'dist', round(bd, 1))
                    miss += 1
    json.dump({k: sorted(v) for k, v in sorted(out.items())}, open(out_path, 'w'), indent=1)
    print('videos', len(out), 'positives', sum(len(v) for v in out.values()), 'unmatched', miss)

run(sys.argv[1:-1], sys.argv[-1])
