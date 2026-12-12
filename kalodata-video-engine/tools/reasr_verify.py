"""Transcribe the EDITED audio and re-run every matcher on it.

Checking that a span measures RMS 0 proves the editor silenced what it was told to.
It does not prove the detector was told the right thing. Re-transcribing the render and
matching again is the only check that closes that loop: if a brand name survives in the
output, this sees it, whatever the detection json claimed.
"""
import os, sys, json, argparse
from concurrent.futures import ProcessPoolExecutor, as_completed
ENGINE = r'C:\Users\keita\OneDrive\Desktop\.claude\worktrees\elated-ptolemy-8e22a8\kalodata-video-engine\tools'
sys.path.insert(0, ENGINE)


def one(path):
    import rules as R
    from faster_whisper import WhisperModel
    m = globals().get('_m')
    if m is None:
        m = WhisperModel('small', device='cpu', compute_type='int8', num_workers=1)
        globals()['_m'] = m
    segs, _ = m.transcribe(path, language='en', beam_size=1, vad_filter=True)
    tx = ' '.join(s.text for s in segs).strip()
    ctx = R.build()
    ex = R.scan(tx, ctx)
    fz = R.scan_fuzzy_brands(tx, ctx, exclude_spans=[h['span'] for h in ex])
    mg = R.scan_mangled(tx, ctx, exclude_spans=[h['span'] for h in ex + fz])
    BRAND = {'wordmark', 'wordmark_fuzzy', 'wordmark_mangled', 'product_line', 'handle'}
    brand = [h for h in ex + fz + mg
             if h['kind'] in BRAND and h.get('label') == 'halara']
    return {'video_id': os.path.splitext(os.path.basename(path))[0],
            'transcript': tx, 'brand_survivors': [h.get('text') for h in brand],
            'other': [h.get('text') for h in ex + fz + mg if h not in brand]}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--shortlist', required=True)
    ap.add_argument('--edited', default='edited')
    ap.add_argument('--workers', type=int, default=3)
    ap.add_argument('--out', default='reasr_verify.json')
    a = ap.parse_args()
    sl = json.load(open(a.shortlist))
    ids = [x['video_id'] if isinstance(x, dict) else x for x in sl]
    paths = [os.path.join(a.edited, i + '.mp4') for i in ids]
    paths = [p for p in paths if os.path.exists(p)]
    print('re-transcribing %d edited files' % len(paths), flush=True)
    out = []
    with ProcessPoolExecutor(max_workers=a.workers) as ex:
        for f in as_completed({ex.submit(one, p): p for p in paths}):
            r = f.result()
            out.append(r)
            flag = 'SURVIVOR' if r['brand_survivors'] else 'clean   '
            print('  %s %-22s %s' % (flag, r['video_id'], r['brand_survivors'] or ''), flush=True)
    json.dump(out, open(a.out, 'w'), indent=1)
    bad = [r for r in out if r['brand_survivors']]
    print('\nfiles checked        : %d' % len(out))
    print('brand still audible  : %d' % len(bad))
    for b in bad:
        print('   ', b['video_id'], b['brand_survivors'])


if __name__ == '__main__':
    main()
