"""audit.py - read one video and write down everything the edit has to know about it.

Three questions, three passes, one JSON per clip in data/audit/<id>.json:

  SPEECH   does anyone say "Halara" (or a name that is really Halara mis-heard)?
           faster-whisper with word timestamps and a decoder bias toward the brand
           names in question - without the bias "Halara" comes back as "Hilara",
           "Hallara", "the lara", and a fuzzy pass alone cannot tell those from
           ordinary words. We need the exact word span, not the sentence: muting a
           sentence to kill one word destroys the creator's hook.

  PIXELS   is "Halara" written anywhere on screen - a burned-in caption, the creator's
           handle, a TikTok watermark, or the wordmark woven into the waistband?
           OCR runs at 2x upscale because the garment logo is ~12px tall in a 540px
           frame and is invisible to a detector fed the frame at native size.

  SPACE    where is the frame already busy? Every text box found, whether or not it
           names a brand, becomes an occupancy record. The overlays we add later have
           to go somewhere that covers neither the creator's own captions nor the
           product, and that decision needs a map, not a guess.

Frames are sampled at SAMPLE_FPS and deduped by difference hash before OCR, because
burned-in captions sit still for seconds and OCR-ing every frame buys nothing.

  python tools/audit.py --ids data/ids.txt --src <dir> [--workers 4] [--only <id>]
"""
import argparse
import json
import os
import re
import subprocess
import sys
import unicodedata
from concurrent.futures import ProcessPoolExecutor, as_completed

import cv2
import numpy as np

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

SAMPLE_FPS = 2.0      # captions persist for seconds; faster sampling is wasted OCR
PHASH_DIST = 8        # dHash hamming distance above which a sampled frame is "new"
OCR_WIDTH = 1080      # OCR input width. 2x the source: a waistband wordmark is ~12px
                      # tall at 540 and the detector simply does not see it.
MAX_OCR_FRAMES = 160  # hard cap so a 130s clip cannot dominate the run
ASR_MODEL = 'small'
ASR_BIAS = ('Halara, lululemon, Gymshark, Alo Yoga, Vuori, CRZ Yoga, Comfrt, Shein, '
            'Temu, leggings, tummy control, scrunch, squat proof, link in bio, '
            'TikTok Shop, Celeste L\'Amour.')

# Spelled exactly, and the ways speech-to-text actually renders it. Each of these was
# observed in the kalodata engine's own QC logs as a real "Halara" that the first pass
# transcribed differently - they are not speculative.
HALARA_EXACT = re.compile(r'\bhalara\b', re.I)
HALARA_FUZZY = re.compile(
    r'\b(?:h[ae]l+[ae]r+[ae]|h[ae]l+ar|hilara|holara|halaura|halora|hallara|halara\w{0,2}|'
    r'ha\s?lara|the\s?lara|ah\s?lara|halar)\b', re.I)
# Other brands still have to go - the brief is Celeste-only creative - but they are
# reported separately so a Halara miss is never hidden inside a pile of lululemons.
OTHER_BRANDS = re.compile(
    r'\b(?:lulu\s?lemon|lulu|gym\s?shark|alo\s?yoga|vuori|crz\s?yoga|crzyoga|comfrt|'
    r'shein|temu|aerie|fabletics|athleta|skims|spanx|nvgtn|oner\s?active|echt|yitty|'
    r'popflex|buff\s?bunny|chic\s?curve|hug\s?curve|so\s?cinched|ultra\s?sculpt|'
    r'cloudful|softlyzero|breezeful)\b', re.I)
# TikTok-native furniture that has no place in a Meta ad.
TIKTOK_FURNITURE = re.compile(r'(?:tiktok|抖音|link\s?in\s?bio|@[A-Za-z0-9_.]{2,30})', re.I)

_ocr = None


def ocr_engine():
    global _ocr
    if _ocr is None:
        from rapidocr_onnxruntime import RapidOCR
        _ocr = RapidOCR()
    return _ocr


def norm(s):
    """Fold accents and collapse whitespace so OCR's 'HALÁRA' matches 'halara'."""
    s = unicodedata.normalize('NFKD', s or '')
    s = ''.join(c for c in s if not unicodedata.combining(c))
    return re.sub(r'\s+', ' ', s).strip()


def probe(path):
    r = subprocess.run(
        ['ffprobe', '-v', 'error', '-show_entries',
         'format=duration:stream=width,height,codec_type,r_frame_rate',
         '-of', 'json', path], capture_output=True, text=True, timeout=180)
    j = json.loads(r.stdout or '{}')
    dur = float(j.get('format', {}).get('duration') or 0)
    w = h = 0
    fps = 30.0
    has_audio = False
    for s in j.get('streams', []):
        if s.get('codec_type') == 'video' and not w:
            w, h = int(s.get('width') or 0), int(s.get('height') or 0)
            rf = s.get('r_frame_rate') or '30/1'
            try:
                a, b = rf.split('/')
                fps = float(a) / float(b or 1)
            except Exception:
                pass
        if s.get('codec_type') == 'audio':
            has_audio = True
    return dur, w, h, fps, has_audio


def dhash(gray, size=8):
    g = cv2.resize(gray, (size + 1, size))
    return (g[:, 1:] > g[:, :-1]).flatten()


def classify(text):
    """What is this piece of on-screen text, as far as the edit is concerned."""
    t = norm(text)
    kinds = []
    if HALARA_EXACT.search(t):
        kinds.append('halara')
    elif HALARA_FUZZY.search(t):
        kinds.append('halara_fuzzy')
    if OTHER_BRANDS.search(t):
        kinds.append('other_brand')
    if TIKTOK_FURNITURE.search(t):
        kinds.append('tiktok')
    return kinds


def visual_pass(path, dur, W, H, src_fps):
    """OCR the frames that changed. Returns every text box, branded or not."""
    cap = cv2.VideoCapture(path)
    step = max(1, int(round((src_fps or 30.0) / SAMPLE_FPS)))
    engine = ocr_engine()

    keyframes, idx, prev = [], 0, None
    while True:
        if not cap.grab():
            break
        if idx % step == 0:
            ok, frame = cap.retrieve()
            if ok and frame is not None:
                g = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
                hsh = dhash(g)
                if prev is None or np.count_nonzero(hsh != prev) >= PHASH_DIST:
                    keyframes.append((idx / (src_fps or 30.0), frame))
                    prev = hsh
                    if len(keyframes) >= MAX_OCR_FRAMES:
                        break
        idx += 1
    cap.release()

    scale = OCR_WIDTH / float(W or 1)
    boxes = []
    for i, (t, frame) in enumerate(keyframes):
        t_end = keyframes[i + 1][0] if i + 1 < len(keyframes) else dur
        big = cv2.resize(frame, (int(W * scale), int(H * scale)),
                         interpolation=cv2.INTER_CUBIC)
        try:
            res, _ = engine(big)
        except Exception:
            res = None
        for item in (res or []):
            quad, text, conf = item[0], item[1], (item[2] if len(item) > 2 else 0.0)
            xs = [p[0] / scale for p in quad]
            ys = [p[1] / scale for p in quad]
            x0, x1 = max(0, min(xs)), min(W, max(xs))
            y0, y1 = max(0, min(ys)), min(H, max(ys))
            if x1 - x0 < 3 or y1 - y0 < 3:
                continue
            boxes.append({
                'text': norm(text), 'conf': round(float(conf or 0), 3),
                'x': round(x0, 1), 'y': round(y0, 1),
                'w': round(x1 - x0, 1), 'h': round(y1 - y0, 1),
                # fractions of the frame - the renderer works resolution-independently
                'fx': round(x0 / W, 4), 'fy': round(y0 / H, 4),
                'fw': round((x1 - x0) / W, 4), 'fh': round((y1 - y0) / H, 4),
                't0': round(t, 2), 't1': round(t_end, 2),
                'kinds': classify(text),
            })
    return boxes, len(keyframes)


def audio_pass(path, has_audio, model_name=None):
    """Word-level transcript plus the exact spans that name a brand.

    `model_name` exists so verification can re-read the finished file with a BIGGER
    model than the one that decided the edit. Checking the output with the same model
    that made the cut only proves the cut matched its own transcript; a model that
    hears more is what turns that into evidence.
    """
    if not has_audio:
        return {'text': '', 'words': [], 'spans': [], 'model': None}
    from faster_whisper import WhisperModel
    name = model_name or ASR_MODEL
    model = WhisperModel(name, device='cpu', compute_type='int8',
                         cpu_threads=2, num_workers=1)
    segs, _info = model.transcribe(path, language='en', word_timestamps=True,
                                   initial_prompt=ASR_BIAS, vad_filter=True,
                                   beam_size=5)
    words, parts = [], []
    for s in segs:
        parts.append(s.text)
        for w in (s.words or []):
            words.append({'w': w.word.strip(), 's': round(w.start, 2),
                          'e': round(w.end, 2), 'p': round(getattr(w, 'probability', 0) or 0, 3)})

    spans = spans_from(words)
    return {'text': norm(''.join(parts)), 'words': words, 'spans': spans,
            'model': name}


def spans_from(words):
    """The exact word spans to silence - and no more than that.

    Speech-to-text sometimes splits a brand across two tokens ("ha lara"), so pairs
    have to be checked. But the pair test has to join them WITHOUT a space: joined
    with one, "these Halara" matches, and the span then swallows "these" as well.
    That is how a 0.2s mute became a 0.5s one, and with two overlapping spans around
    the same word it is also how a mute starts eating the sentence it was supposed
    to leave alone. A word that matches on its own is caught on its own iteration,
    so a pair only counts when the second word does not match by itself.
    """
    spans = []
    for i, w in enumerate(words):
        kinds = classify(w['w'])
        if kinds:
            spans.append({'s': w['s'], 'e': w['e'], 'text': w['w'], 'kinds': kinds})
            continue
        if i + 1 < len(words) and not classify(words[i + 1]['w']):
            joined = classify(w['w'] + words[i + 1]['w'])
            if joined:
                spans.append({'s': w['s'], 'e': words[i + 1]['e'],
                              'text': w['w'] + ' ' + words[i + 1]['w'],
                              'kinds': joined})
    return spans


def occupancy(boxes, dur, H, bands=24):
    """How often each horizontal band of the frame already carries text.

    One row per band, value = fraction of the clip's duration during which some text
    box overlaps that band. The placer reads this to find a lane that is free for the
    whole clip rather than free in the frame it happened to look at.
    """
    if dur <= 0:
        return [0.0] * bands
    cover = [0.0] * bands
    for b in boxes:
        y0 = b['fy'] * bands
        y1 = (b['fy'] + b['fh']) * bands
        span = max(0.0, b['t1'] - b['t0'])
        for k in range(bands):
            if y1 > k and y0 < k + 1:
                cover[k] += span
    return [round(min(1.0, c / dur), 3) for c in cover]


def audit_one(args):
    vid, src_dir, out_dir = args
    path = os.path.join(src_dir, vid + '.mp4')
    out = os.path.join(out_dir, vid + '.json')
    try:
        dur, W, H, fps, has_audio = probe(path)
        boxes, nkf = visual_pass(path, dur, W, H, fps)
        audio = audio_pass(path, has_audio)
        rec = {
            'id': vid, 'duration': round(dur, 3), 'width': W, 'height': H,
            'fps': round(fps, 3), 'has_audio': has_audio,
            'keyframes_ocred': nkf, 'boxes': boxes, 'audio': audio,
            'occupancy': occupancy(boxes, dur, H),
            'halara_visual': [b for b in boxes if 'halara' in b['kinds'] or 'halara_fuzzy' in b['kinds']],
            'halara_spoken': [s for s in audio['spans']
                              if 'halara' in s['kinds'] or 'halara_fuzzy' in s['kinds']],
        }
        with open(out, 'w', encoding='utf-8') as f:
            json.dump(rec, f, ensure_ascii=False, indent=1)
        return vid, True, '%d boxes, %d halara-visual, %d halara-spoken' % (
            len(boxes), len(rec['halara_visual']), len(rec['halara_spoken']))
    except Exception as e:
        return vid, False, '%s: %s' % (type(e).__name__, e)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--ids', default=os.path.join(HERE, 'data', 'ids.txt'))
    ap.add_argument('--src', required=True)
    ap.add_argument('--out', default=os.path.join(HERE, 'data', 'audit'))
    ap.add_argument('--workers', type=int, default=4)
    ap.add_argument('--only', default=None)
    ap.add_argument('--force', action='store_true')
    a = ap.parse_args()

    ids = [x.strip() for x in open(a.ids, encoding='utf-8') if x.strip()]
    if a.only:
        ids = [x for x in ids if x in set(a.only.split(','))]
    os.makedirs(a.out, exist_ok=True)
    todo = [i for i in ids
            if a.force or not os.path.exists(os.path.join(a.out, i + '.json'))]
    print('auditing %d of %d (workers=%d)' % (len(todo), len(ids), a.workers), flush=True)

    jobs = [(i, a.src, a.out) for i in todo]
    done = 0
    with ProcessPoolExecutor(max_workers=a.workers) as ex:
        futs = [ex.submit(audit_one, j) for j in jobs]
        for f in as_completed(futs):
            vid, ok, msg = f.result()
            done += 1
            print('[%3d/%3d] %s %s  %s' % (done, len(jobs), 'ok ' if ok else 'ERR',
                                           vid, msg), flush=True)


if __name__ == '__main__':
    main()
