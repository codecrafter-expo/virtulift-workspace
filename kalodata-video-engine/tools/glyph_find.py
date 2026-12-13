"""Find the garment glyph with RECALL as the priority, and judge the result by eye.

Everything before this ranked bright specks and then filtered them. That architecture
lost the mark twice over: once because the glyph was not among the brightest peaks that
got scored, and once because a 'fabric' gate -- tuned on four examples where the mark sat
mid-seat -- threw out a perfectly matching glyph (ncc 0.784) for sitting at the WAISTBAND,
where the window around it holds a seam, a top and skin instead of one flat surface.

So there is no gate here. Dense multi-scale template matching runs over the whole frame
and every strong local maximum is kept. A false positive costs a glance; a false negative
ships the logo. The output is a survey sheet for a human, not a verdict.
"""
import cv2, numpy as np, os, sys, json, argparse

HERE = os.path.dirname(os.path.abspath(__file__))
TPL = np.load(os.path.join(HERE, 'sparkle_template.npy'))
TG = cv2.cvtColor(TPL, cv2.COLOR_BGR2GRAY).astype(np.float32)
SCALES = (0.5, 0.62, 0.78, 0.95, 1.15, 1.4, 1.7, 2.0)
THRESH = 0.42
TOPN = 14
LINK = 70.0        # px between frames to count as the same mark
MIN_LEN = 3


def dense(img, thresh=THRESH, topn=TOPN):
    """Every strong template response in the frame, best-over-scale. No gating."""
    g = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY).astype(np.float32)
    H, W = g.shape
    acc = np.full((H, W), -1.0, np.float32)
    sc = np.zeros((H, W), np.float32)
    for s in SCALES:
        kk = int(TG.shape[0] * s)
        if kk < 7 or kk >= min(H, W):
            continue
        r = cv2.matchTemplate(g, cv2.resize(TG, (kk, kk)), cv2.TM_CCOEFF_NORMED)
        o = kk // 2
        sub = acc[o:o + r.shape[0], o:o + r.shape[1]]
        better = r > sub
        sub[better] = r[better]
        sc[o:o + r.shape[0], o:o + r.shape[1]][better] = s
    mx = cv2.dilate(acc, np.ones((15, 15), np.uint8))
    ys, xs = np.where((acc >= mx - 1e-6) & (acc >= thresh))
    if len(ys) == 0:
        return []
    v = acc[ys, xs]
    order = np.argsort(-v)[:topn]
    return [{'x': int(xs[i]), 'y': int(ys[i]), 'ncc': float(v[i]),
             'scale': float(sc[ys[i], xs[i]])} for i in order]


def scan(path, step, max_frames, thresh=THRESH, topn=TOPN):
    cap = cv2.VideoCapture(path)
    if not cap.isOpened():
        return [], 0
    tot = int(cap.get(cv2.CAP_PROP_FRAME_COUNT) or 0)
    # DECODE SEQUENTIALLY. cap.set(POS_FRAMES) does not reliably land on the frame you
    # ask for in H.264 -- on 7700669894278352142 it is a different picture at f300 and
    # f430 -- while glyph_erase counts frames as it decodes. The two then disagree about
    # which frame is which, so an anchor measured here is applied 80 px away there and
    # the mark stays on screen. Decoding every frame costs time and buys correctness;
    # the matching, not the decode, is what is slow.
    hits, n, fi = [], 0, 0
    while n < max_frames:
        ok, img = cap.read()
        if not ok:
            break
        if fi % step == 0:
            for c in dense(img, thresh, topn):
                c['f'] = fi
                hits.append(c)
            n += 1
        fi += 1
    cap.release()
    return hits, tot


def tracks(hits, link=LINK, min_len=MIN_LEN):
    """Group detections that stay in roughly one place across consecutive samples."""
    by_f = {}
    for h in hits:
        by_f.setdefault(h['f'], []).append(h)
    frames = sorted(by_f)
    live, done = [], []
    for fi in frames:
        for t in live:
            t['age'] += 1
        for c in sorted(by_f[fi], key=lambda z: -z['ncc']):
            best, bd = None, 1e9
            for t in live:
                if t.get('used') == fi:
                    continue
                d = np.hypot(c['x'] - t['x'], c['y'] - t['y'])
                if d < bd:
                    best, bd = t, d
            if best is not None and bd <= link:
                best.update(x=c['x'], y=c['y'], used=fi, age=0)
                best['pts'].append(c)
            else:
                live.append({'x': c['x'], 'y': c['y'], 'used': fi, 'age': 0,
                             'pts': [c]})
        keep = []
        for t in live:
            (done if t['age'] > 2 else keep).append(t)
        live = keep
    done += live
    out = []
    for t in done:
        p = t['pts']
        if len(p) < min_len:
            continue
        xs = [z['x'] for z in p]; ys = [z['y'] for z in p]
        out.append({'n': len(p), 'f0': p[0]['f'], 'f1': p[-1]['f'],
                    'ncc_max': round(max(z['ncc'] for z in p), 3),
                    'ncc_med': round(float(np.median([z['ncc'] for z in p])), 3),
                    'x': int(np.median(xs)), 'y': int(np.median(ys)),
                    'move': round(float(np.hypot(np.std(xs), np.std(ys))), 1),
                    'pts': p})
    # Sort by MATCH, never by how long the track lives. Length favours whatever is
    # bolted to the wall: a coffee machine persists through every frame while the mark
    # comes and goes as the body turns, so length-first ranking buried the real glyph
    # below ten pieces of furniture. On frames where the mark is visible it ranks #0 or
    # #1 of 60 by match quality.
    out.sort(key=lambda t: (-t['ncc_max'], -t['n']))
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--video', required=True)
    ap.add_argument('--step', type=int, default=6)
    ap.add_argument('--max-frames', type=int, default=120)
    ap.add_argument('--thresh', type=float, default=THRESH)
    ap.add_argument('--sheet')
    ap.add_argument('--out')
    ap.add_argument('--max-tracks', type=int, default=10)
    a = ap.parse_args()
    vid = os.path.splitext(os.path.basename(a.video))[0]
    hits, tot = scan(a.video, a.step, a.max_frames, a.thresh)
    tr = tracks(hits)[:a.max_tracks]
    if a.sheet and tr:
        cap = cv2.VideoCapture(a.video)
        tiles = []
        for i, t in enumerate(tr):
            p = t['pts'][len(t['pts']) // 2]
            cap.set(cv2.CAP_PROP_POS_FRAMES, p['f'])
            ok, img = cap.read()
            if not ok:
                continue
            R = 44
            c = img[max(0, p['y'] - R):p['y'] + R, max(0, p['x'] - R):p['x'] + R]
            if c.size == 0:
                continue
            c = cv2.resize(c, (150, 150), interpolation=cv2.INTER_NEAREST)
            cv2.putText(c, '#%d n=%d' % (i, t['n']), (3, 13),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.4, (0, 255, 255), 1)
            cv2.putText(c, '%.2f mv%.0f' % (t['ncc_max'], t['move']), (3, 145),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.38, (0, 255, 255), 1)
            tiles.append(c)
        cap.release()
        if tiles:
            cv2.imwrite(a.sheet, np.hstack(tiles))
    slim = [{k: v for k, v in t.items() if k != 'pts'} for t in tr]
    if a.out:
        json.dump({'video_id': vid, 'frames': tot, 'tracks':
                   [dict(t, pts=t['pts']) for t in tr]}, open(a.out, 'w'))
    print(json.dumps({'video_id': vid, 'n_tracks': len(tr), 'tracks': slim}))


if __name__ == '__main__':
    main()
