"""
detect.py - find every brand name and off-page offer in a video, in pixels and in speech.

Two independent passes, because a brand shows up in both places and removing one is useless:

  VISUAL  sample 1 fps -> perceptual-hash dedupe -> OCR only the frames that actually changed
          -> rules.scan each text box -> emit boxes with [t_start, t_end] time ranges.
          TikTok burns captions that persist for seconds; OCR-ing every frame would be ~40x
          more work for the same answer.

  AUDIO   faster-whisper with word timestamps -> rules.scan the transcript -> emit the exact
          word spans to silence. Word-level, not segment-level: muting a whole sentence to
          kill one brand word destroys the hook.

HOOK      the opening attention device, which must survive editing. Defined as the first
          spoken sentence, clamped to [1.2s, 4.0s]; 3.0s if the clip has no speech.
          Detections inside the hook are flagged so the editor treats them surgically.

  python tools/detect.py --limit 250 --workers 4
"""
import argparse
import json
import os
import subprocess
import sys
import tempfile

import cv2
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rules as R

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OCR_MAX_W = 720          # OCR input width; boxes are scaled back to source pixels
PHASH_DIST = 10          # dHash hamming distance above which a frame counts as "changed"
OCR_FPS = 0.5            # burned-in captions persist for seconds; 2 fps is wasted work
OCR_MAX_FRAMES = 30      # hard cap so a 3-minute clip cannot dominate the run
HOOK_MIN, HOOK_MAX, HOOK_DEFAULT = 1.2, 4.0, 3.0

ASR_MODEL = 'small'
# Biasing the decoder toward names it has never seen is what makes "Halara" transcribe as
# "Halara" instead of "Hilara". Keep this list to brands + product nouns only.
ASR_BIAS = ('Halara, lululemon, Gymshark, Alo Yoga, Vuori, CRZ Yoga, Comfrt, Shein, Temu, '
            'leggings, tummy control, scrunch, squat proof, link in bio, TikTok Shop.')

_ocr = None


def ocr_engine():
    global _ocr
    if _ocr is None:
        from rapidocr_onnxruntime import RapidOCR
        _ocr = RapidOCR()
    return _ocr


def probe(path):
    r = subprocess.run(['ffprobe', '-v', 'error', '-show_entries',
                        'format=duration:stream=width,height,codec_type',
                        '-of', 'json', path], capture_output=True, text=True, timeout=120)
    j = json.loads(r.stdout or '{}')
    dur = float(j.get('format', {}).get('duration') or 0)
    w = h = 0
    has_audio = False
    for s in j.get('streams', []):
        if s.get('codec_type') == 'video' and not w:
            w, h = int(s.get('width') or 0), int(s.get('height') or 0)
        if s.get('codec_type') == 'audio':
            has_audio = True
    return dur, w, h, has_audio


def dhash(gray, size=8):
    g = cv2.resize(gray, (size + 1, size))
    return (g[:, 1:] > g[:, :-1]).flatten()


def visual_pass(path, ctx, dur, fps=OCR_FPS):
    """OCR the frames that changed, return text boxes carrying time ranges."""
    cap = cv2.VideoCapture(path)
    src_fps = cap.get(cv2.CAP_PROP_FPS) or 30.0
    step = max(1, int(round(src_fps / fps)))
    engine = ocr_engine()

    keyframes = []      # (t, frame)
    idx, prev = 0, None
    while True:
        ok = cap.grab()
        if not ok:
            break
        if idx % step == 0:
            ok, frame = cap.retrieve()
            if ok and frame is not None:
                g = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
                h = dhash(g)
                if prev is None or np.count_nonzero(h != prev) >= PHASH_DIST:
                    keyframes.append((idx / src_fps, frame))
                    prev = h
                    if len(keyframes) >= OCR_MAX_FRAMES:
                        break
        idx += 1
    cap.release()

    boxes = []
    for i, (t, frame) in enumerate(keyframes):
        t_end = keyframes[i + 1][0] if i + 1 < len(keyframes) else dur
        H, W = frame.shape[:2]
        scale = min(1.0, OCR_MAX_W / float(W or 1))
        small = cv2.resize(frame, (int(W * scale), int(H * scale))) if scale < 1.0 else frame
        try:
            res, _ = engine(small)
        except Exception:
            res = None
        for item in (res or []):
            quad, text, conf = item[0], item[1], (item[2] if len(item) > 2 else 0.0)
            # exact only used to be the whole of it, so a caption OCR'd as
            # "HALARASULTRASCULPT" or "Jalara" was invisible to the picture pass.
            hits = R.scan(text, ctx)
            hits += R.scan_ocr(text, ctx)
            if not hits:
                continue
            xs = [p[0] / scale for p in quad]
            ys = [p[1] / scale for p in quad]
            boxes.append({
                't0': round(max(0.0, t - 0.15), 2), 't1': round(min(dur, t_end + 0.15), 2),
                'x': int(max(0, min(xs))), 'y': int(max(0, min(ys))),
                'w': int(min(W, max(xs)) - max(0, min(xs))),
                'h': int(min(H, max(ys)) - max(0, min(ys))),
                'text': text, 'conf': round(float(conf), 3),
                'kinds': sorted({h['kind'] for h in hits}),
                'labels': sorted({h['label'] for h in hits}),
            })
    return boxes, len(keyframes)


def audio_pass(path, ctx):
    """Word-level transcript + the exact spans to silence."""
    from faster_whisper import WhisperModel
    model = globals().get('_wh')
    if model is None:
        # 'small', not 'base': with brand biasing, base HALLUCINATES brands onto innocent
        # words (it turned "Booty" into "Vuori"), which would mute good audio. 'small' is
        # ~17x slower but does not do this, so correctness wins and we parallelise instead.
        model = WhisperModel(ASR_MODEL, device='cpu', compute_type='int8', num_workers=1)
        globals()['_wh'] = model

    segments, _info = model.transcribe(path, word_timestamps=True, vad_filter=True,
                                       language='en', beam_size=1,
                                       initial_prompt=ASR_BIAS)
    words, text_parts = [], []
    for seg in segments:
        for w in (seg.words or []):
            words.append({'w': w.word.strip(), 's': round(w.start, 2), 'e': round(w.end, 2)})
            text_parts.append(w.word)
    transcript = ''.join(text_parts).strip()

    # Map rule hits on the joined transcript back onto word timings.
    mutes = []
    cursor, offsets = 0, []
    for w in words:
        tok = w['w']
        i = transcript.lower().find(tok.lower(), cursor)
        if i < 0:
            i = cursor
        offsets.append((i, i + len(tok), w))
        cursor = i + len(tok)

    exact = R.scan(transcript, ctx)
    fuzzy = R.scan_fuzzy_brands(transcript, ctx, exclude_spans=[h['span'] for h in exact])
    mang = R.scan_mangled(transcript, ctx,
                          exclude_spans=[h['span'] for h in exact + fuzzy])
    for hit in exact + fuzzy + mang:
        a, b = hit['span']
        hit_words = [w for (s, e, w) in offsets if not (e <= a or s >= b)]
        if not hit_words:
            continue
        mutes.append({'s': round(min(w['s'] for w in hit_words) - 0.06, 2),
                      'e': round(max(w['e'] for w in hit_words) + 0.06, 2),
                      'kind': hit['kind'], 'label': hit['label'], 'text': hit['text']})
    mutes.sort(key=lambda m: m['s'])
    merged = []
    for m in mutes:
        if merged and m['s'] <= merged[-1]['e'] + 0.08:
            merged[-1]['e'] = max(merged[-1]['e'], m['e'])
            merged[-1]['label'] += '+' + m['label']
        else:
            merged.append(dict(m))
    return transcript, words, merged


def hook_window(words, dur):
    """First spoken sentence, clamped. This is the part the edit must not damage."""
    if not words:
        return [0.0, min(HOOK_DEFAULT, dur)]
    end = None
    for w in words:
        if w['w'].endswith(('.', '!', '?')) and w['e'] >= HOOK_MIN:
            end = w['e']
            break
    if end is None:
        end = words[min(len(words) - 1, 11)]['e']
    return [0.0, round(max(HOOK_MIN, min(HOOK_MAX, end, dur)), 2)]


def analyse(path, ctx):
    dur, W, H, has_audio = probe(path)
    boxes, nkeys = visual_pass(path, ctx, dur)
    if has_audio:
        transcript, words, mutes = audio_pass(path, ctx)
    else:
        transcript, words, mutes = '', [], []
    hook = hook_window(words, dur)
    for b in boxes:
        b['in_hook'] = b['t0'] < hook[1]
    for m in mutes:
        m['in_hook'] = m['s'] < hook[1]
    return {
        'duration': round(dur, 2), 'width': W, 'height': H, 'has_audio': has_audio,
        'keyframes_ocrd': nkeys, 'hook': hook,
        'transcript': transcript, 'boxes': boxes, 'mutes': mutes,
        'n_box_hits': len(boxes), 'n_mute_hits': len(mutes),
        'kinds': sorted({k for b in boxes for k in b['kinds']} | {m['kind'] for m in mutes}),
    }


def _jsonable(o):
    """numpy scalars leak in from the OCR/hash paths and are not JSON serializable."""
    if isinstance(o, (np.bool_,)):
        return bool(o)
    if isinstance(o, (np.integer,)):
        return int(o)
    if isinstance(o, (np.floating,)):
        return float(o)
    if isinstance(o, np.ndarray):
        return o.tolist()
    raise TypeError('not serializable: %r' % type(o))


def _job(task):
    vid, src, dst, handle, gmv = task
    try:
        d = analyse(src, R.build())
    except Exception as e:
        d = {'error': '%s: %s' % (type(e).__name__, e)}
    d['video_id'] = vid
    d['creator_handle'] = handle
    d['gmv_365d'] = gmv
    json.dump(d, open(dst, 'w', encoding='utf-8'), indent=1, default=_jsonable)
    return vid, d.get('n_box_hits'), d.get('n_mute_hits'), d.get('hook'), d.get('error')


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--shortlist', default=os.path.join(HERE, 'data', 'shortlist.json'))
    ap.add_argument('--videos', default=os.path.join(HERE, 'videos'))
    ap.add_argument('--out', default=os.path.join(HERE, 'data', 'detections'))
    ap.add_argument('--limit', type=int, default=250)
    ap.add_argument('--workers', type=int, default=5)
    ap.add_argument('--only', default=None, help='single video id')
    a = ap.parse_args()

    os.makedirs(a.out, exist_ok=True)
    rows = json.load(open(a.shortlist, encoding='utf-8'))[:a.limit]
    if a.only:
        rows = [r for r in rows if r['video_id'] == a.only]

    tasks = []
    for r in rows:
        vid = r['video_id']
        src = os.path.join(a.videos, vid + '.mp4')
        dst = os.path.join(a.out, vid + '.json')
        if os.path.exists(src) and not os.path.exists(dst):
            tasks.append((vid, src, dst, r.get('creator_handle'), r.get('gmv_365d')))

    print('to analyse: %d (workers=%d, asr=%s)' % (len(tasks), a.workers, ASR_MODEL), flush=True)
    if not tasks:
        return

    if a.workers <= 1:
        results = [_job(t) for t in tasks]
    else:
        import multiprocessing as mp
        with mp.Pool(a.workers) as pool:
            results = []
            for i, res in enumerate(pool.imap_unordered(_job, tasks), 1):
                results.append(res)
                print('[%d/%d] %s boxes=%s mutes=%s hook=%s %s'
                      % (i, len(tasks), res[0], res[1], res[2], res[3], res[4] or ''), flush=True)
    print('detections written:', len(results))


if __name__ == '__main__':
    main()
