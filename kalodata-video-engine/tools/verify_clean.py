"""Prove a cleaned file is clean, by looking at the file itself on all three surfaces."""
import os, sys, json, argparse
ENGINE = r'C:\Users\keita\OneDrive\Desktop\.claude\worktrees\elated-ptolemy-8e22a8\kalodata-video-engine\tools'
sys.path.insert(0, ENGINE)
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
BRAND = {'wordmark', 'wordmark_fuzzy', 'wordmark_mangled', 'wordmark_ocr',
         'product_line', 'handle'}


def one(path, glyph_threshold):
    import rules as R
    import glyph_track as GT
    from faster_whisper import WhisperModel
    from rapidocr_onnxruntime import RapidOCR
    import cv2
    ctx = R.build()
    vid = os.path.splitext(os.path.basename(path))[0]
    out = {'video_id': vid}

    m = globals().get('_m')
    if m is None:
        m = WhisperModel('small', device='cpu', compute_type='int8', num_workers=1)
        globals()['_m'] = m
    segs, _ = m.transcribe(path, language='en', beam_size=1, vad_filter=True)
    tx = ' '.join(s.text for s in segs).strip()
    ex = R.scan(tx, ctx)
    fz = R.scan_fuzzy_brands(tx, ctx, exclude_spans=[h['span'] for h in ex])
    mg = R.scan_mangled(tx, ctx, exclude_spans=[h['span'] for h in ex + fz])
    out['speech'] = [h.get('text') for h in ex + fz + mg
                     if h['kind'] in BRAND and h.get('label') == 'halara']

    ocr = globals().get('_o')
    if ocr is None:
        ocr = RapidOCR(); globals()['_o'] = ocr
    cap = cv2.VideoCapture(path)
    fps = cap.get(cv2.CAP_PROP_FPS) or 30.0
    total = int(cap.get(cv2.CAP_PROP_FRAME_COUNT) or 0)
    step = max(1, int(round(fps / 4.0)))          # 4 fps, denser than detection
    hits, idx, n = [], 0, 0
    while idx < total and n < 400:
        cap.set(cv2.CAP_PROP_POS_FRAMES, idx)
        ok, img = cap.read()
        if not ok:
            break
        h, w = img.shape[:2]
        sc = 720.0 / max(w, 1)
        if sc < 1.0:
            img = cv2.resize(img, (720, int(h * sc)))
        res, _ = ocr(img)
        for r in (res or []):
            t = r[1]
            bh = [x for x in (R.scan(t, ctx) + R.scan_ocr(t, ctx))
                  if x['kind'] in BRAND and x.get('label') == 'halara']
            if bh:
                hits.append({'frame': idx, 'text': t})
        idx += step; n += 1
    cap.release()
    out['text'] = hits
    out['ocr_frames'] = n

    g = GT.scan_one(path, 5, 160, None)
    gb = (g.get('best') or {})
    out['glyph_score'] = gb.get('score', 0.0)
    out['glyph'] = out['glyph_score'] >= glyph_threshold
    out['clean'] = not out['speech'] and not out['text'] and not out['glyph']
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--dir', default='clean')
    ap.add_argument('--ids', nargs='+', required=True)
    ap.add_argument('--glyph-threshold', type=float, required=True)
    ap.add_argument('--out', default='verify_clean.json')
    a = ap.parse_args()
    res = []
    for vid in a.ids:
        p = os.path.join(a.dir, vid + '.mp4')
        if not os.path.exists(p):
            res.append({'video_id': vid, 'error': 'missing'}); continue
        r = one(p, a.glyph_threshold)
        res.append(r)
        print('  %-22s %s speech=%s text=%d glyph=%.3f%s' % (
            r['video_id'], 'CLEAN  ' if r['clean'] else 'DIRTY  ',
            r['speech'] or '-', len(r['text']), r['glyph_score'],
            '  <-- GLYPH' if r['glyph'] else ''), flush=True)
    json.dump(res, open(a.out, 'w'), indent=1)
    bad = [r for r in res if not r.get('clean')]
    print('\nverified: %d   clean: %d   needs work: %d' % (len(res), len(res) - len(bad), len(bad)))
    for b in bad:
        print('   ', b['video_id'], b.get('speech'), len(b.get('text') or []), b.get('glyph_score'))


if __name__ == '__main__':
    main()
