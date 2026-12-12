"""Check the DELIVERED files on the two surfaces that carry words.

Run against clean/, never against the detections that drove the edit: the only thing
that proves a file is clean is the file.
"""
import os, sys, json, cv2
ENGINE = r'C:\Users\keita\OneDrive\Desktop\.claude\worktrees\elated-ptolemy-8e22a8\kalodata-video-engine\tools'
sys.path.insert(0, ENGINE)
import rules as R
from faster_whisper import WhisperModel
from rapidocr_onnxruntime import RapidOCR

BRAND = {'wordmark', 'wordmark_fuzzy', 'wordmark_mangled', 'wordmark_ocr',
         'product_line', 'handle'}
ids = json.load(open(sys.argv[1]))
ctx = R.build()
m = WhisperModel('small', device='cpu', compute_type='int8', num_workers=1)
ocr = RapidOCR()
out = []
for vid in ids:
    p = 'clean/%s.mp4' % vid
    r = {'video_id': vid}
    segs, _ = m.transcribe(p, language='en', beam_size=1, vad_filter=True)
    tx = ' '.join(s.text for s in segs).strip()
    ex = R.scan(tx, ctx)
    fz = R.scan_fuzzy_brands(tx, ctx, exclude_spans=[h['span'] for h in ex])
    mg = R.scan_mangled(tx, ctx, exclude_spans=[h['span'] for h in ex + fz])
    r['speech'] = [h.get('text') for h in ex + fz + mg
                   if h['kind'] in BRAND and h.get('label') == 'halara']
    cap = cv2.VideoCapture(p)
    fps = cap.get(cv2.CAP_PROP_FPS) or 30.0
    tot = int(cap.get(cv2.CAP_PROP_FRAME_COUNT) or 0)
    step = max(1, int(round(fps / 4.0)))          # 4 fps: twice the detection rate
    hits, i, n = [], 0, 0
    while i < tot and n < 500:
        cap.set(cv2.CAP_PROP_POS_FRAMES, i)
        ok, img = cap.read()
        if not ok:
            break
        h, w = img.shape[:2]
        if w > 720:
            img = cv2.resize(img, (720, int(h * 720.0 / w)))
        res, _ = ocr(img)
        for z in (res or []):
            t = z[1]
            bh = [x for x in (R.scan(t, ctx) + R.scan_ocr(t, ctx))
                  if x['kind'] in BRAND and x.get('label') == 'halara']
            if bh:
                hits.append({'frame': i, 'text': t})
        i += step; n += 1
    cap.release()
    r['text'] = hits
    r['ocr_frames'] = n
    r['clean'] = not r['speech'] and not r['text']
    out.append(r)
    print('%-22s %s  speech=%-18s text=%-2d  ocr_frames=%d' % (
        vid, 'CLEAN' if r['clean'] else 'DIRTY', r['speech'] or '-', len(hits), n), flush=True)
json.dump(out, open('verify20.json', 'w'), indent=1)
bad = [x for x in out if not x['clean']]
print('\nchecked %d   clean %d   dirty %d' % (len(out), len(out) - len(bad), len(bad)))
for x in bad:
    print('   ', x['video_id'], x['speech'], [h['text'] for h in x['text']][:4])
