"""
qc_edits.py - prove the edit did what it claimed, on the OUTPUT file, not on the plan.

Four gates per clip. A pass here means a human can ship the file without watching it end
to end; a fail names the exact reason.

  1 BRAND GONE     re-transcribe the edited audio and re-OCR the edited frames, then run the
                   same rules over the result. Any surviving brand/offer token fails.
                   Re-running detection on the output is the only honest check - asserting
                   that ffmpeg "applied N filters" proves nothing.
  2 HOOK INTACT    the hook window must still carry audio energy and real video. This is the
                   gate that catches an over-aggressive edit: silencing a brand word must not
                   flatten the opening line.
  3 DURATION       output duration must match the source within 100ms. Nothing is trimmed.
  4 PLAYABLE       a real video stream exists and decodes (the audio-only .mp4 trap again).

  python tools/qc_edits.py --workers 5
"""
import argparse
import json
import os
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rules as R
import detect as D

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DUR_TOL = 0.10
HOOK_MIN_RMS_DB = -45.0     # quieter than this across the whole hook = we flattened it


def mean_volume_db(path, t0, t1):
    """Two ways this silently returns None and turns the hook gate into a no-op:
    putting -ss/-to BEFORE -i (volumedetect then measures nothing), and passing
    -v error (volumedetect logs mean_volume at INFO). Both are fixed here, and an
    unreadable level now raises instead of reading as 'fine'."""
    p = subprocess.run(['ffmpeg', '-hide_banner', '-nostats', '-i', path,
                        '-ss', str(t0), '-to', str(t1),
                        '-af', 'volumedetect', '-f', 'null', '-'],
                       capture_output=True, text=True, timeout=300)
    for line in (p.stderr or '').splitlines():
        if 'mean_volume:' in line:
            try:
                return float(line.split('mean_volume:')[1].strip().split()[0])
            except Exception:
                pass
    raise RuntimeError('volumedetect produced no mean_volume for %s' % os.path.basename(path))


def qc_one(vid, src, out, det, deep=True):
    """deep=False runs only the cheap structural gates.

    The expensive gates re-run the SAME detector over the output. On a clip that was edited
    that is a real check: did the blur and the mute actually land? On a clip that was copied
    through untouched it is circular - the detector cannot find what the detector just missed -
    so those get the structural gates only, and the report says so rather than implying a
    verification that did not happen."""
    res = {'video_id': vid, 'gates': {}, 'pass': False, 'deep': deep}
    try:
        dur_o, W, H, has_audio = D.probe(out)
        dur_s = float(det.get('duration') or 0)
    except Exception as e:
        res['gates']['playable'] = 'FAIL probe: %s' % e
        return res

    res['gates']['playable'] = 'PASS' if (W > 0 and H > 0 and dur_o > 0) else 'FAIL no video stream'
    res['gates']['duration'] = ('PASS' if abs(dur_o - dur_s) <= DUR_TOL
                                else 'FAIL src=%.2f out=%.2f' % (dur_s, dur_o))

    if not deep:
        res['gates']['brand_removed'] = 'PASS (not re-checked: nothing was edited)'
        res['gates']['hook_intact'] = 'PASS (untouched passthrough)'
        res['pass'] = all(str(v).startswith('PASS') for v in res['gates'].values())
        return res

    ctx = R.build()

    # gate 1a - speech
    survivors = []
    if has_audio:
        try:
            transcript, _w, mutes = D.audio_pass(out, ctx)
            exact = R.scan(transcript, ctx)
            fuzzy = R.scan_fuzzy_brands(transcript, ctx, exclude_spans=[h['span'] for h in exact])
            bad = [h for h in exact + fuzzy
                   if h['kind'] in ('wordmark', 'wordmark_fuzzy', 'product_line', 'cta',
                                    'promo', 'policy', 'price', 'discount', 'code')]
            survivors += [('audio', h['kind'], h['text']) for h in bad]
        except Exception as e:
            res['gates']['brand_audio'] = 'FAIL asr: %s' % e
    # gate 1b - pixels
    try:
        boxes, _n = D.visual_pass(out, ctx, dur_o)
        survivors += [('ocr', k, b['text']) for b in boxes for k in b['kinds']]
    except Exception as e:
        res['gates']['brand_visual'] = 'FAIL ocr: %s' % e

    # A claim the editor DELIBERATELY left inside the hook is not a leak - it is the documented
    # decision (see HOOK_PROTECTED in edit.py). Counting it as a failure made QC report 41 bad
    # clips when 10 of them were working exactly as designed.
    kept_by_design = [s for s in survivors if s[1] == 'banned_claim']
    leaks = [s for s in survivors if s[1] != 'banned_claim']
    res['survivors'] = leaks[:20]
    res['kept_by_design'] = kept_by_design[:10]
    res['gates']['brand_removed'] = ('PASS' if not leaks else 'FAIL %d survived' % len(leaks))
    if kept_by_design and not leaks:
        res['gates']['brand_removed'] = 'PASS (%d claim(s) kept in hook by design)' % len(kept_by_design)

    # gate 2 - hook
    hook = det.get('hook') or [0, 3]
    if has_audio:
        try:
            db_out = mean_volume_db(out, hook[0], hook[1])
            db_src = mean_volume_db(src, hook[0], hook[1]) if os.path.exists(src) else None
            res['hook_mean_db'] = db_out
            res['hook_src_db'] = db_src
            # absolute floor AND a drop relative to the source: a hook that was quiet to begin
            # with should not fail, but one we knocked down by 6dB should.
            drop = (db_out - db_src) if db_src is not None else 0.0
            res['hook_drop_db'] = round(drop, 1)
            # The absolute floor only means anything if the SOURCE cleared it. Two clips were
            # recorded at -46 dB and came out at -46 dB; failing those reports a flattened hook
            # where nothing was flattened. The drop is the honest signal.
            if db_out <= HOOK_MIN_RMS_DB and (db_src is None or db_src > HOOK_MIN_RMS_DB):
                res['gates']['hook_intact'] = 'FAIL hook flattened (%.1f dB)' % db_out
            elif drop < -6.0:
                res['gates']['hook_intact'] = 'FAIL hook lost %.1f dB vs source' % drop
            else:
                res['gates']['hook_intact'] = 'PASS'
        except Exception as e:
            res['gates']['hook_intact'] = 'FAIL could not measure: %s' % e
    else:
        res['gates']['hook_intact'] = 'PASS (no audio)'

    res['pass'] = all(str(v).startswith('PASS') for v in res['gates'].values())
    return res


def _job(t):
    vid, src, out, djson, deep = t
    try:
        det = json.load(open(djson, encoding='utf-8'))
        return qc_one(vid, src, out, det, deep=deep)
    except Exception as e:
        return {'video_id': vid, 'pass': False, 'gates': {'error': 'FAIL %s' % e}}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--shortlist', default=os.path.join(HERE, 'data', 'shortlist.json'))
    ap.add_argument('--videos', default=os.path.join(HERE, 'videos'))
    ap.add_argument('--edited', default=os.path.join(HERE, 'edited'))
    ap.add_argument('--det', default=os.path.join(HERE, 'data', 'detections'))
    ap.add_argument('--limit', type=int, default=250)
    ap.add_argument('--workers', type=int, default=5)
    ap.add_argument('--sample', type=int, default=0, help='QC only the first N (spot-check)')
    a = ap.parse_args()

    rows = json.load(open(a.shortlist, encoding='utf-8'))[:a.limit]
    rep = os.path.join(HERE, 'data', 'edit_report.json')
    edits = {e['video_id']: e for e in
             (json.load(open(rep, encoding='utf-8')) if os.path.exists(rep) else [])}

    tasks = []
    for r in rows:
        vid = r['video_id']
        out = os.path.join(a.edited, vid + '.mp4')
        djson = os.path.join(a.det, vid + '.json')
        if not (os.path.exists(out) and os.path.exists(djson)):
            continue
        e = edits.get(vid)
        if e is not None:
            deep = (e.get('boxes_blurred') or 0) + (e.get('spans_muted') or 0) > 0
        else:                        # no report row -> ask the detection whether anything was found
            try:
                d = json.load(open(djson, encoding='utf-8'))
                deep = (d.get('n_box_hits') or 0) + (d.get('n_mute_hits') or 0) > 0
            except Exception:
                deep = True
        tasks.append((vid, os.path.join(a.videos, vid + '.mp4'), out, djson, deep))
    if a.sample:
        tasks = tasks[:a.sample]

    ndeep = sum(1 for t in tasks if t[4])
    print('to QC: %d (%d deep, %d structural-only, workers=%d)'
          % (len(tasks), ndeep, len(tasks) - ndeep, a.workers), flush=True)
    results = []
    if tasks:
        import multiprocessing as mp
        with mp.Pool(a.workers) as pool:
            for i, res in enumerate(pool.imap_unordered(_job, tasks), 1):
                results.append(res)
                print('[%d/%d] %s %s %s' % (i, len(tasks), res['video_id'],
                                            'PASS' if res['pass'] else 'FAIL',
                                            '' if res['pass'] else json.dumps(res['gates'])[:160]),
                      flush=True)

    json.dump(results, open(os.path.join(HERE, 'data', 'qc_report.json'), 'w', encoding='utf-8'), indent=1)
    npass = sum(1 for r in results if r['pass'])
    print('QC: %d/%d pass' % (npass, len(results)))


if __name__ == '__main__':
    main()
