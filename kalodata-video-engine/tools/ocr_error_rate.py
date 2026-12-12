"""Measure how often RapidOCR renders the brand as something exact matching cannot see.

visual_pass matches OCR text with R.scan -- exact only. So the question that decides
whether a 'no text found' verdict is trustworthy is: when the brand IS on screen, how
often does OCR spell it in a way R.scan misses?

Tier 2 and 3 videos are the place to ask, because their captions are known to carry the
brand -- that is why they are in those tiers. Keep EVERY text fragment, then sort the
fragments into: exact match, brand-shaped but not exact, and everything else.
"""
import argparse, json, os, re, sys, time
import cv2

ENGINE_DIR = r'C:\Users\keita\OneDrive\Desktop\.claude\worktrees\elated-ptolemy-8e22a8\kalodata-video-engine\tools'
sys.path.insert(0, ENGINE_DIR)
import detect as DT
import rules as R

_CTX = {}
def ctx():
    if 'v' not in _CTX:
        _CTX['v'] = R.build()
    return _CTX['v']

def skel(w):
    return re.sub(r'[^bcdfghjklmnpqrstvwxyz]', '', w.lower())

SHAPED = re.compile(r'hal|lar|ala|hla|hai|ulira|ultra|sculp|scuip', re.I)

def brand_shaped(text):
    """Deliberately loose. Catching a false positive here costs a line of output;
    missing one hides the whole failure mode."""
    t = text.lower()
    if SHAPED.search(t):
        return True
    for w in re.findall(r"[a-z]{3,}", t):
        if skel(w).startswith('hl') or skel(w).startswith('lr'):
            return True
    return False

def scan_one(args):
    vid, vpath, fps, max_frames = args
    try:
        cap = cv2.VideoCapture(vpath)
        if not cap.isOpened():
            return {'video_id': vid, 'error': 'unreadable'}
        src_fps = cap.get(cv2.CAP_PROP_FPS) or 30.0
        step = max(1, int(round(src_fps / float(fps))))
        engine = DT.ocr_engine()
        exact, shaped, other, read, idx = [], [], 0, 0, 0
        while read < max_frames:
            if not cap.grab():
                break
            if idx % step == 0:
                ok, frame = cap.retrieve()
                if ok and frame is not None:
                    read += 1
                    H, W = frame.shape[:2]
                    sc = min(1.0, DT.OCR_MAX_W / float(W or 1))
                    small = cv2.resize(frame, (int(W*sc), int(H*sc))) if sc < 1.0 else frame
                    try:
                        res, _ = engine(small)
                    except Exception:
                        res = None
                    for item in (res or []):
                        text = item[1]
                        if R.scan(text, ctx()):
                            exact.append({'t': round(idx/src_fps, 2), 'text': text})
                        elif brand_shaped(text):
                            shaped.append({'t': round(idx/src_fps, 2), 'text': text})
                        else:
                            other += 1
            idx += 1
        cap.release()
        return {'video_id': vid, 'frames_read': read, 'n_exact': len(exact),
                'n_shaped': len(shaped), 'n_other': other,
                'exact': exact[:25], 'shaped': shaped[:40]}
    except Exception as e:
        return {'video_id': vid, 'error': '%s: %s' % (type(e).__name__, e)}

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--shortlist', action='append', required=True)
    ap.add_argument('--videos', default=os.path.join(
        os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'videos'))
    ap.add_argument('--sample', type=int, default=24)
    ap.add_argument('--fps', type=float, default=2.0)
    ap.add_argument('--max-frames', type=int, default=90)
    ap.add_argument('--workers', type=int, default=2)
    ap.add_argument('--out', default='ocr_error_rate.json')
    a = ap.parse_args()

    ids = []
    for sl in a.shortlist:
        ids += [r['video_id'] for r in json.load(open(sl, encoding='utf-8'))]
    seen, tasks = set(), []
    for v in ids:
        if v in seen:
            continue
        seen.add(v)
        p = os.path.join(a.videos, v + '.mp4')
        if os.path.exists(p):
            tasks.append((v, p, a.fps, a.max_frames))
    # spread the sample across the list rather than taking the head: the shortlists are
    # ordered, so the first N share whatever property put them there.
    if a.sample and len(tasks) > a.sample:
        stride = len(tasks) / float(a.sample)
        tasks = [tasks[int(i*stride)] for i in range(a.sample)]
    print('OCR error-rate probe: %d videos, %.1f fps, %d workers' % (len(tasks), a.fps, a.workers), flush=True)

    import multiprocessing as mp
    t0 = time.time()
    rows = []
    with mp.Pool(a.workers) as pool:
        for i, r in enumerate(pool.imap_unordered(scan_one, tasks), 1):
            rows.append(r)
            el = time.time() - t0
            print('[%d/%d] %s exact=%s shaped=%s %.0fs' % (i, len(tasks), r['video_id'],
                  r.get('n_exact'), r.get('n_shaped'), el), flush=True)
    json.dump(rows, open(a.out, 'w', encoding='utf-8'), indent=1)

    ex = sum(r.get('n_exact', 0) for r in rows)
    sh = sum(r.get('n_shaped', 0) for r in rows)
    ot = sum(r.get('n_other', 0) for r in rows)
    print('\nfragments: exact=%d  brand-shaped-not-exact=%d  other=%d' % (ex, sh, ot))
    print('videos with shaped-but-no-exact (these would read as CLEAN): %d'
          % sum(1 for r in rows if r.get('n_shaped') and not r.get('n_exact')))
    print('\n--- brand-shaped fragments exact matching did not see ---')
    for r in rows:
        for s in r.get('shaped', [])[:6]:
            print('  %s t=%5.2f  %r' % (r['video_id'], s['t'], s['text'][:60]))

if __name__ == '__main__':
    main()
