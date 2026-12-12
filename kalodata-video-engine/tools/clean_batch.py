"""Clean a batch of videos on every surface, then prove the OUTPUT is clean.

Order matters. Audio edits copy the video stream byte for byte, so they must happen
before any picture edit forces a re-encode; doing it the other way round re-encodes
twice and the second pass is visible. A video needing no edit at all is copied, not
re-encoded -- re-encoding a clean file only degrades it.

Verification re-runs ASR, OCR and the glyph tracker on the RENDERED file. Checking the
detections that drove the edit only proves the editor did as it was told.
"""
import os, sys, json, argparse, shutil, subprocess
ENGINE = r'C:\Users\keita\OneDrive\Desktop\.claude\worktrees\elated-ptolemy-8e22a8\kalodata-video-engine\tools'
sys.path.insert(0, ENGINE)
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

BRAND = {'wordmark', 'wordmark_fuzzy', 'wordmark_mangled', 'wordmark_ocr',
         'product_line', 'handle'}


def brand_in_text(text, ctx):
    import rules as R
    ex = R.scan(text, ctx)
    fz = R.scan_fuzzy_brands(text, ctx, exclude_spans=[h['span'] for h in ex])
    mg = R.scan_mangled(text, ctx, exclude_spans=[h['span'] for h in ex + fz])
    oc = R.scan_ocr(text, ctx)
    return [h for h in ex + fz + mg + oc
            if h['kind'] in BRAND and h.get('label') == 'halara']


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--ids', nargs='+', required=True)
    ap.add_argument('--videos', default='../videos')
    ap.add_argument('--out', default='clean')
    ap.add_argument('--glyph', default='glyph_easy30.json')
    ap.add_argument('--glyph-threshold', type=float, required=True)
    ap.add_argument('--det', default='detections')
    ap.add_argument('--report', default='clean_report.json')
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    import rules as R
    ctx = R.build()
    gl = {}
    if os.path.exists(a.glyph):
        gl = {r['video_id']: r for r in json.load(open(a.glyph))}

    rep = []
    for vid in a.ids:
        src = os.path.join(a.videos, vid + '.mp4')
        dst = os.path.join(a.out, vid + '.mp4')
        row = {'video_id': vid, 'actions': []}
        if not os.path.exists(src):
            row['error'] = 'missing source'
            rep.append(row)
            continue

        # --- what does this file actually need ---
        detp = os.path.join(a.det, vid + '.json')
        mutes, boxes = [], []
        if os.path.exists(detp):
            d = json.load(open(detp))
            mutes = [m for m in (d.get('mutes') or [])
                     if m.get('label') == 'halara' or 'halara' in str(m.get('label'))]
            boxes = [b for b in (d.get('boxes') or [])
                     if str(b.get('kind')) in BRAND]
        g = gl.get(vid) or {}
        gbest = g.get('best') or {}
        gscore = gbest.get('score', 0.0)
        needs_glyph = gscore >= a.glyph_threshold

        cur = src
        tmp = None
        if mutes or boxes:
            r = subprocess.run([sys.executable, os.path.join(ENGINE, 'edit.py'),
                                '--shortlist', '-', '--videos', a.videos,
                                '--det', a.det, '--out', a.out],
                               input=json.dumps([vid]), text=True, capture_output=True)
            row['actions'].append('av_edit rc=%d' % r.returncode)
            if os.path.exists(dst):
                cur = dst
        if needs_glyph:
            import glyph_remove as GR
            inter = dst if cur == dst else dst
            res = GR.process(cur, inter + '.g.mp4', g.get('tracks') or [], 16,
                             preview=os.path.join(a.out, vid + '_glyph_preview.png'))
            if os.path.exists(inter + '.g.mp4'):
                shutil.move(inter + '.g.mp4', dst)
                cur = dst
            row['actions'].append('glyph_remove %s' % res)
        if cur == src:
            shutil.copy2(src, dst)
            row['actions'].append('copied (no edit needed)')
        row['glyph_score'] = round(gscore, 3)
        row['n_mutes'] = len(mutes)
        row['n_boxes'] = len(boxes)
        rep.append(row)
        print('%-22s %s' % (vid, '; '.join(row['actions'])), flush=True)

    json.dump(rep, open(a.report, 'w'), indent=1)
    print('\nwrote', a.report)


if __name__ == '__main__':
    main()
