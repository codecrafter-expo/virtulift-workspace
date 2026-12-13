"""Find the mark on EVERY frame. No sampling, no interpolation.

Why this replaces the track-based finder:

The old finder sampled every 5th frame and drew a straight line between samples. On
7600168647008587038 the woman walks across frame at roughly 10 px per frame, so between
two samples the mark travels ~50 px and the straight line is nowhere near the curve her
hip actually follows. At f895 the patch landed 187 px from the mark. The mark was covered
on the frames that were measured and bare on the four frames between each pair -- which
on screen is a logo that flashes. Gates, rank cutoffs and frame windows were all real
bugs, but this one survives fixing all of them, because it is in the sampling itself.

So: decode every frame, match on every frame, and let every frame carry its own measured
position. A chain here is only a grouping for review -- the erase never invents a position
between two measurements, because there is nothing between them.

On topn: it defaults to 22, not a handful. Plain magenta fabric on 7600168647008587038
scores 0.78 on this template, so with topn=8 the fabric crowded a REAL glyph scoring 0.69
out of the candidate list for five frames and it shipped visible. The cap is a budget for
how much noise the review has to look at, never a judgement about what is a mark.
"""
import argparse, json, cv2, sys
sys.path.insert(0, '.')
import glyph_find as GF


def sweep(path, thresh, topn, link, max_gap):
    cap = cv2.VideoCapture(path)
    chains = []          # each: {'pts': [...], 'last_f': int, 'last_xy': (x, y)}
    fi = 0
    while True:
        ok, img = cap.read()
        if not ok:
            break
        cands = GF.dense(img, thresh, topn)
        # Greedy nearest-neighbour association. A candidate joins the closest live chain
        # within `link` px; otherwise it starts one. Chains are for REVIEW only, so a
        # wrong association costs a confusing tile, never a misplaced patch.
        live = [c for c in chains if fi - c['last_f'] <= max_gap]
        taken = set()
        for cd in sorted(cands, key=lambda z: -z['ncc']):
            best, bd = None, 1e9
            for ch in live:
                if id(ch) in taken:
                    continue
                d = ((ch['last_xy'][0] - cd['x']) ** 2 + (ch['last_xy'][1] - cd['y']) ** 2) ** 0.5
                if d < bd:
                    best, bd = ch, d
            if best is not None and bd <= link:
                best['pts'].append({'f': fi, 'x': cd['x'], 'y': cd['y'],
                                    'ncc': cd['ncc'], 'scale': cd.get('scale', 1.0)})
                best['last_f'] = fi
                best['last_xy'] = (cd['x'], cd['y'])
                taken.add(id(best))
            else:
                chains.append({'pts': [{'f': fi, 'x': cd['x'], 'y': cd['y'],
                                        'ncc': cd['ncc'], 'scale': cd.get('scale', 1.0)}],
                               'last_f': fi, 'last_xy': (cd['x'], cd['y'])})
        fi += 1
    cap.release()
    return chains, fi


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--video', required=True)
    ap.add_argument('--out', required=True)
    ap.add_argument('--thresh', type=float, default=0.60)
    ap.add_argument('--topn', type=int, default=22)
    ap.add_argument('--link', type=float, default=40.0)
    ap.add_argument('--max-gap', type=int, default=3)
    ap.add_argument('--min-len', type=int, default=1,
                    help='a mark seen on ONE frame is still a frame that flashes')
    ap.add_argument('--max-chains', type=int, default=0, help='0 = keep every chain')
    a = ap.parse_args()

    chains, nframes = sweep(a.video, a.thresh, a.topn, a.link, a.max_gap)
    out = []
    for ch in chains:
        if len(ch['pts']) < a.min_len:
            continue
        pts = sorted(ch['pts'], key=lambda z: z['f'])
        out.append({'f0': pts[0]['f'], 'f1': pts[-1]['f'], 'n': len(pts),
                    'ncc_max': max(p['ncc'] for p in pts),
                    'span': max(max(p['x'] for p in pts) - min(p['x'] for p in pts),
                                max(p['y'] for p in pts) - min(p['y'] for p in pts)),
                    'pts': pts})
    # Rank by peak match, then by how many frames it was seen on. ORDERING ONLY.
    #
    # This used to end `out = out[:60]`, directly under a comment promising that nothing
    # was discarded. It was the same defect as every other miss in this project, and it
    # shipped the logo again: on 7596863653081550093 the mark is plainly on screen from
    # f76 to f115 and the detector DOES find it -- dense() returns it on f82 at 0.70,
    # second of nine candidates -- but the chain it formed ranked below sixtieth and was
    # cut from the file before any review could see it. Re-sweeping the RENDER found it
    # at once, because dropping the painted chains moved it up the ranking.
    #
    # Keep everything. A cap on how much a person has to look at belongs in the review
    # sheet, where it is a cap on attention and can be lifted; here it is a cap on
    # evidence, and the evidence does not come back.
    out.sort(key=lambda t: (-t['ncc_max'], -t['n']))
    if a.max_chains > 0:
        out = out[:a.max_chains]
    json.dump({'video': a.video, 'frames': nframes, 'tracks': out},
              open(a.out, 'w'))
    print(json.dumps({'video_id': a.video.split('/')[-1][:-4], 'frames': nframes,
                      'tracks': [{'n': t['n'], 'f0': t['f0'], 'f1': t['f1'],
                                  'ncc_max': round(t['ncc_max'], 3)} for t in out]}))


if __name__ == '__main__':
    main()
