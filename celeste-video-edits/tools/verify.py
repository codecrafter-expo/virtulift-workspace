"""verify.py - check the rendered file, not the intention that produced it.

Every claim this job makes is re-tested against the OUTPUT, with the same detectors
that read the input, because the only evidence that a mute landed is that the word is
no longer in the rendered audio:

  no halara spoken   re-transcribe the output and scan it again.
  no halara on screen re-OCR the output and scan it again.
  wordmark present    OCR has to be able to READ "CELESTE L'AMOUR" off the frame. A
                      plate that was composited into a white wall at 20% contrast
                      technically exists and fails the brief.
  offer present       and all four of its lines, likewise read back off the frame.
  nothing covered     the plate's ink is compared against the creator's own caption
                      boxes from the input audit. Overlap is reported in pixels, so
                      "it looked fine" is never the standard.
  shape               1080x1920, duration within a frame of the source, audio kept.

Failures are listed per clip with what was found, so a re-run can target them.

  python tools/verify.py --ids data/ids.txt --src <dir> [--workers 4]
"""
import argparse
import json
import os
import subprocess
import sys
from concurrent.futures import ProcessPoolExecutor, as_completed

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import audit as A

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

WANT_LINES = ["CELESTE L'AMOUR", 'BUY 1', 'GET 1 FREE', '2 PAIRS FOR $49.95', 'SHOP NOW']
# OCR on video frames drops apostrophes, reads 1 as I, and splits a letterspaced
# wordmark. Matching is therefore on squeezed alphanumerics with a couple of known
# confusions folded in, not on the literal string.
TRANS = str.maketrans({'I': '1', 'l': '1', 'O': '0', 'S': '5'})


def load_audit(audit_dir, vid):
    p = os.path.join(audit_dir, vid + '.json')
    if not os.path.exists(p):
        return {}
    try:
        return json.load(open(p, encoding='utf-8'))
    except Exception:
        return {}


def squeeze(s):
    return ''.join(ch for ch in (s or '').upper() if ch.isalnum())


def loose(s):
    return squeeze(s).translate(TRANS)


def found_line(want, texts):
    w, wl = squeeze(want), loose(want)
    for t in texts:
        s, sl = squeeze(t), loose(t)
        if w and (w in s or s in w and len(s) > len(w) * 0.8):
            return True
        if wl and (wl in sl or (sl in wl and len(sl) > len(wl) * 0.8)):
            return True
    return False


def overlap_px(plate_meta, audit_in, W, H):
    """How many pixels of creator caption the plate's two blocks sit on.

    Both are expressed as fractions of the frame, so the comparison is independent of
    the output being twice the size of the source.
    """
    blocks = []
    wm = plate_meta.get('wordmark_ink')
    of = plate_meta.get('offer_ink')
    if wm:
        blocks.append(('wordmark',) + tuple(wm))
    if of:
        blocks.append(('offer',) + tuple(of))
    if not blocks:                                    # plate built before ink bboxes
        blocks = [('wordmark', 0.0, plate_meta['wordmark_top'],
                   1.0, plate_meta['wordmark_top'] + 0.030),
                  ('offer', 0.0, plate_meta['offer_top'],
                   0.70, plate_meta['offer_bottom'])]

    # Only real captions count. OCR reports every scrap of text it thinks it sees,
    # and on fabric and furniture that includes things like 'E300', 'OOFE' and 'AWH'
    # at 0.5 confidence for half a frame. Three clips were reported as covering the
    # creator's caption on the strength of exactly that noise. These are the same
    # thresholds the placer uses to decide what is worth avoiding, so the check and
    # the placement now agree about what a caption is.
    # Confidence and size alone were not enough. OCR also hallucinates short strings
    # out of body and background shapes - 'AWH', 'RIE', 'Eser' - at 0.6 confidence
    # in boxes 14-18% of frame HIGH, which sail past a size floor. What separates
    # them from a caption is that a caption RECURS: the one real collision in the
    # set, "ON SALE FOR $25 for 3 more days", was read 25 times in the same place,
    # while every hallucination was read exactly once.
    cands = [b for b in audit_in.get('boxes', [])
             if b.get('conf', 0) >= 0.55 and b['fh'] >= 0.010
             and (b['t1'] - b['t0']) >= 0.40]
    strong = []
    for b in cands:
        near = sum(1 for o in cands
                   if abs(o['fy'] - b['fy']) < 0.02 and abs(o['fx'] - b['fx']) < 0.04)
        if near >= 3:
            strong.append(b)

    worst = []
    for name, bx0, by0, bx1, by1 in blocks:
        px = 0.0
        for b in strong:
            ix0, iy0 = max(bx0, b['fx']), max(by0, b['fy'])
            ix1, iy1 = min(bx1, b['fx'] + b['fw']), min(by1, b['fy'] + b['fh'])
            if ix1 > ix0 and iy1 > iy0:
                px = max(px, (ix1 - ix0) * (iy1 - iy0))
        worst.append({'block': name, 'worst_overlap_frac': round(px, 5),
                      'worst_overlap_px': int(px * W * H)})
    return worst


def one(args):
    vid, src, out_dir, audit_dir, plate_index, report_dir, asr_model = args
    out = os.path.join(out_dir, vid + '.mp4')
    try:
        if not os.path.exists(out):
            return vid, ['missing output'], {}
        fails = []
        dur, W, H, fps, has_audio = A.probe(out)
        sdur, sW, sH, sfps, shas = A.probe(os.path.join(src, vid + '.mp4'))
        if (W, H) != (1080, 1920):
            fails.append('size %dx%d' % (W, H))
        if abs(dur - sdur) > 0.25:
            fails.append('duration %.2f vs source %.2f' % (dur, sdur))
        if shas and not has_audio:
            fails.append('audio lost')

        boxes, _ = A.visual_pass(out, dur, W, H, fps)
        texts = [b['text'] for b in boxes]
        halara_vis = [b for b in boxes
                      if 'halara' in b['kinds'] or 'halara_fuzzy' in b['kinds']]
        if halara_vis:
            fails.append('halara on screen: %s'
                         % [(b['text'][:30], b['t0']) for b in halara_vis[:3]])

        aud = A.audio_pass(out, has_audio, asr_model)
        halara_spoken = [s for s in aud['spans']
                         if 'halara' in s['kinds'] or 'halara_fuzzy' in s['kinds']]
        if halara_spoken:
            fails.append('halara spoken: %s'
                         % [(s['text'], s['s']) for s in halara_spoken[:3]])

        # "No brand was heard" is also what a destroyed audio track looks like, and
        # that is exactly what the first version of the muting produced: a chain of
        # afades that silenced the whole clip and passed every check above it. The
        # creator's voice is the asset; if most of it has gone, say so.
        # ...but only where something was actually muted. Where no span was cut the
        # audio is a straight copy, so a short transcript is the two models hearing
        # the same track differently, not lost speech - and reporting that buries
        # the real case in noise.
        src_audit = load_audit(audit_dir, vid)
        muted_any = bool(src_audit.get('halara_spoken'))
        said_before = len((src_audit.get('audio', {}) or {}).get('text', '') or '')
        said_after = len(aud.get('text', '') or '')
        if muted_any and said_before > 80 and said_after < said_before * 0.55:
            fails.append('speech lost: %d chars transcribed, source had %d'
                         % (said_after, said_before))

        missing = [w for w in WANT_LINES if not found_line(w, texts)]
        if missing:
            fails.append('unreadable overlay lines: %s' % missing)

        ov = []
        meta = plate_index.get(vid)
        if meta:
            ain = json.load(open(os.path.join(audit_dir, vid + '.json'), encoding='utf-8'))
            ov = overlap_px(meta, ain, W, H)
            for o in ov:
                if o['worst_overlap_frac'] > 0.004:
                    fails.append('%s covers creator text (%d px)'
                                 % (o['block'], o['worst_overlap_px']))

        rec = {'id': vid, 'ok': not fails, 'fails': fails, 'asr_model': asr_model,
               'duration': round(dur, 3), 'size': [W, H], 'has_audio': has_audio,
               'overlay_lines_found': [w for w in WANT_LINES if w not in missing],
               'overlap': ov, 'ocr_texts': texts[:40],
               'transcript': aud['text'][:600]}
        with open(os.path.join(report_dir, vid + '.json'), 'w', encoding='utf-8') as f:
            json.dump(rec, f, ensure_ascii=False, indent=1)
        return vid, fails, rec
    except Exception as e:
        return vid, ['%s: %s' % (type(e).__name__, e)], {}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--ids', default=os.path.join(HERE, 'data', 'ids.txt'))
    ap.add_argument('--src', required=True)
    ap.add_argument('--out', default=os.path.join(HERE, 'out'))
    ap.add_argument('--audit', default=os.path.join(HERE, 'data', 'audit'))
    ap.add_argument('--plates', default=os.path.join(HERE, 'data', 'plates'))
    ap.add_argument('--report', default=os.path.join(HERE, 'qc'))
    ap.add_argument('--workers', type=int, default=4)
    # Deliberately bigger than the model the edit was decided with. See
    # audit.audio_pass: a check that uses the same ears as the cut is not a check.
    ap.add_argument('--asr-model', default='medium')
    ap.add_argument('--only', default=None)
    ap.add_argument('--force', action='store_true')
    a = ap.parse_args()

    ids = [x.strip() for x in open(a.ids, encoding='utf-8') if x.strip()]
    if a.only:
        ids = [x for x in ids if x in set(a.only.split(','))]
    os.makedirs(a.report, exist_ok=True)
    pindex = json.load(open(os.path.join(a.plates, 'index.json'), encoding='utf-8'))
    todo = [i for i in ids
            if a.force or not os.path.exists(os.path.join(a.report, i + '.json'))]
    print('verifying %d of %d' % (len(todo), len(ids)), flush=True)

    bad, done = [], 0
    with ProcessPoolExecutor(max_workers=a.workers) as ex:
        futs = [ex.submit(one, (i, a.src, a.out, a.audit, pindex, a.report,
                                a.asr_model))
                for i in todo]
        for f in as_completed(futs):
            vid, fails, _ = f.result()
            done += 1
            if fails:
                bad.append((vid, fails))
            print('[%3d/%3d] %s %s  %s' % (done, len(todo), 'OK ' if not fails else 'FAIL',
                                           vid, '; '.join(map(str, fails))[:160]),
                  flush=True)
    print('\n%d clean, %d with findings' % (done - len(bad), len(bad)))
    for vid, fails in bad:
        print('  %s: %s' % (vid, '; '.join(map(str, fails))[:200]))


if __name__ == '__main__':
    main()
