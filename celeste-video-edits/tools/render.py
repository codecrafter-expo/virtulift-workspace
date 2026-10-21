"""render.py - one ffmpeg pass per clip: take Halara out, put Celeste L'Amour in.

ORDER MATTERS, and it is this:

  1. garment logo     maskedmerge against a morphologically OPENED copy of the frame.
                      Erode then dilate deletes small bright features and leaves the
                      fabric that was around them, which is a real removal. Blurring
                      the same pixels would leave a pale smudge on black jersey and
                      read as a botched edit. Driven by logodet.py's per-frame mask.
  2. on-screen text   crop -> boxblur -> overlay, only the rectangle and only for the
                      seconds it is on screen. Blur, not opening: a caption is a big
                      bright block and opening would smear it across the frame.
  3. scale            to 1080x1920, cover-and-crop so nothing is stretched.
  4. plate            the Celeste wordmark and the offer block, composited whole.

Steps 1 and 2 run at the SOURCE resolution so every box and mask is in its own
coordinate system and nothing has to be rescaled by hand. The plate is drawn at
1080x1920 and lands on a frame that is already 1080x1920, so the type is as sharp as
the canvas allows rather than as sharp as a 540-wide source allows.

Audio: each spoken brand word is faded out and back in around its own span, 40ms each
way. Never the sentence - that is what destroys a creator's hook. Chained afade pairs
do this without re-encoding logic: an afade out leaves the gain at zero until the next
afade in picks it up.

  python tools/render.py --ids data/ids.txt --src <dir> [--workers 3]
"""
import argparse
import json
import os
import subprocess
from concurrent.futures import ThreadPoolExecutor, as_completed

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

OUT_W, OUT_H = 1080, 1920
# The mark is a bright glyph with a dark outline, so one operator is not enough.
# OPENING (erode then dilate) deletes the bright glyph and leaves the fabric around
# it - but the dark rim survives as a faint smudge, which is exactly what the first
# render showed. CLOSING (dilate then erode) afterwards deletes that rim the same way.
# Six 3x3 passes each gives ~6px of reach, enough for an 11px mark and its soft edge.
OPEN_STEPS = 6
CLOSE_STEPS = 5
PAD = 5                 # grow OCR boxes; the detector clips glyph edges
FADE = 0.04             # audio ramp, seconds
PLATE_IN, PLATE_FADE = 0.3, 0.45    # the reference film's own timing
CRF = 18


def blur_for(w, h):
    """boxblur rejects any radius >= half the smaller side of the region.

    A fixed radius silently fails on every short caption box, so it is derived from
    the box instead.
    """
    lim = max(1, min(w, h) // 2 - 1)
    luma = max(2, min(lim, min(w, h) // 3))
    chroma = max(1, min(lim, luma // 2))
    return ('boxblur=luma_radius=%d:luma_power=2:chroma_radius=%d:chroma_power=1'
            % (luma, chroma))


def clamp_box(b, W, H):
    x = max(0, int(b['x']) - PAD)
    y = max(0, int(b['y']) - PAD)
    w = min(W - x, int(b['w']) + 2 * PAD)
    h = min(H - y, int(b['h']) + 2 * PAD)
    w -= w % 2
    h -= h % 2
    if w < 8 or h < 8:
        return None
    return x, y, w, h


def merge_boxes(boxes, W, H):
    """Collapse the per-keyframe boxes of one caption into one box per time range.

    OCR re-reports the same burned-in caption every keyframe with a pixel or two of
    jitter. Blurring each report separately would build a 40-link filter chain for
    one subtitle.
    """
    out = []
    for b in sorted(boxes, key=lambda z: z['t0']):
        hit = None
        for o in out:
            if (abs(o['x'] - b['x']) < 24 and abs(o['y'] - b['y']) < 24
                    and b['t0'] <= o['t1'] + 1.2):
                hit = o
                break
        if hit:
            hit['x'] = min(hit['x'], b['x'])
            hit['y'] = min(hit['y'], b['y'])
            hit['x2'] = max(hit['x2'], b['x'] + b['w'])
            hit['y2'] = max(hit['y2'], b['y'] + b['h'])
            hit['w'] = hit['x2'] - hit['x']
            hit['h'] = hit['y2'] - hit['y']
            hit['t1'] = max(hit['t1'], b['t1'])
        else:
            out.append({'x': b['x'], 'y': b['y'], 'w': b['w'], 'h': b['h'],
                        'x2': b['x'] + b['w'], 'y2': b['y'] + b['h'],
                        't0': b['t0'], 't1': b['t1']})
    return out


def build_filter(audit, logo, plate_idx, mask_idx, mute_spans):
    """Assemble the whole video chain, plus the audio chain if anything is muted."""
    W, H = audit['width'], audit['height']
    parts = []
    cur = '0:v'
    parts.append('[%s]format=yuv420p,setpts=PTS-STARTPTS[v0]' % cur)
    cur = 'v0'

    if mask_idx is not None:
        opening = (','.join(['erosion'] * OPEN_STEPS) + ',' +
                   ','.join(['dilation'] * OPEN_STEPS))
        closing = (','.join(['dilation'] * CLOSE_STEPS) + ',' +
                   ','.join(['erosion'] * CLOSE_STEPS))
        parts.append('[%s]split=2[vkeep][vfix]' % cur)
        parts.append('[vfix]%s,%s[opened]' % (opening, closing))
        parts.append('[%d:v]format=gray,setpts=PTS-STARTPTS[lmask]' % mask_idx)
        parts.append('[vkeep][opened][lmask]maskedmerge[vlogo]')
        cur = 'vlogo'

    raw = [b for b in audit.get('halara_visual', [])]
    for i, m in enumerate(merge_boxes(raw, W, H)):
        cb = clamp_box(m, W, H)
        if not cb:
            continue
        x, y, w, h = cb
        parts.append('[%s]split=2[bk%d][bc%d]' % (cur, i, i))
        parts.append('[bc%d]crop=%d:%d:%d:%d,%s[bb%d]'
                     % (i, w, h, x, y, blur_for(w, h), i))
        parts.append("[bk%d][bb%d]overlay=%d:%d:enable='between(t,%.2f,%.2f)'[bo%d]"
                     % (i, i, x, y, max(0.0, m['t0'] - 0.1), m['t1'] + 0.1, i))
        cur = 'bo%d' % i

    parts.append('[%s]scale=%d:%d:force_original_aspect_ratio=increase:flags=lanczos,'
                 'crop=%d:%d,setsar=1[scaled]'
                 % (cur, OUT_W, OUT_H, OUT_W, OUT_H))
    parts.append('[%d:v]format=rgba,fade=t=in:st=%.2f:d=%.2f:alpha=1,'
                 'setpts=PTS-STARTPTS[plate]' % (plate_idx, PLATE_IN, PLATE_FADE))
    parts.append("[scaled][plate]overlay=0:0:enable='gte(t,%.2f)':shortest=1[v]"
                 % PLATE_IN)

    if mute_spans:
        parts.append('[0:a]%s[a]' % ','.join(mute_chain(mute_spans)))
    return ';'.join(parts)


def merge_spans(spans, gap=0.12):
    """Fold overlapping and near-touching mute windows into one each."""
    out = []
    for s in sorted(spans, key=lambda z: z['s']):
        a, b = max(0.0, float(s['s'])), float(s['e'])
        if out and a <= out[-1][1] + gap:
            out[-1][1] = max(out[-1][1], b)
        else:
            out.append([a, b])
    return out


def mute_chain(spans):
    """One `volume` filter per window, each a gate that ramps instead of clicking.

    NOT a pair of afades. `afade=t=in:st=X` is zero for ALL time before X, so a
    chain of out/in pairs does not carve a hole in the middle of a track - the first
    fade-in mutes everything that came before it. That shipped a clip whose entire
    transcript came back empty, which the verifier happily passed because no Halara
    was spoken in it.

    The gate is max(ramp_before, ramp_after): 1 outside the window, 0 inside, linear
    over FADE at each edge. Chained filters multiply, so overlapping windows compose
    correctly and nothing outside any window is ever touched.
    """
    chain = []
    for a, b in merge_spans(spans):
        chain.append(
            "volume='max(min(max((%.3f-t)/%.3f,0),1),min(max((t-%.3f)/%.3f,0),1))'"
            ":eval=frame" % (a, FADE, b, FADE))
    return chain


def one(args):
    vid, src, audit_dir, logo_dir, plate_dir, out_dir, report_dir = args
    try:
        audit = json.load(open(os.path.join(audit_dir, vid + '.json'), encoding='utf-8'))
        # A missing logo report must stop the render, not quietly produce a file with
        # the garment mark still in it. "No mask" and "not scanned yet" look identical
        # downstream, and only one of them is safe to ship.
        logo_p = os.path.join(logo_dir, vid + '.json')
        if not os.path.exists(logo_p):
            return vid, False, 'no logo scan - run tools/logodet.py first'
        logo = json.load(open(logo_p, encoding='utf-8'))
        plate = os.path.join(plate_dir, vid + '.png')
        if not os.path.exists(plate):
            return vid, False, 'no plate'

        mask = logo.get('mask')
        mask_path = os.path.join(HERE, mask) if mask else None
        if mask_path and not os.path.exists(mask_path):
            mask_path = None

        spans = audit.get('halara_spoken', [])
        has_audio = audit.get('has_audio')

        cmd = ['ffmpeg', '-y', '-loglevel', 'error', '-i', os.path.join(src, vid + '.mp4')]
        idx = 1
        mask_idx = None
        if mask_path:
            cmd += ['-i', mask_path]
            mask_idx = idx
            idx += 1
        cmd += ['-loop', '1', '-i', plate]
        plate_idx = idx

        mute = spans if (has_audio and spans) else []
        fc = build_filter(audit, logo, plate_idx, mask_idx, mute)
        out = os.path.join(out_dir, vid + '.mp4')
        cmd += ['-filter_complex', fc, '-map', '[v]']
        if has_audio:
            cmd += ['-map', '[a]' if mute else '0:a']
        # Measured on a 44s clip: the filter chain is 78s of the work and the encode
        # is the rest - 72s at `slow`, 29s at `medium`. At a fixed CRF the preset
        # buys file size, not quality, and a few percent of file size is not worth
        # an extra hour across the set.
        cmd += ['-c:v', 'libx264', '-preset', 'medium', '-crf', str(CRF),
                '-pix_fmt', 'yuv420p', '-profile:v', 'high', '-level', '4.0']
        if has_audio:
            cmd += ['-c:a', 'aac', '-b:a', '192k', '-ar', '48000']
        cmd += ['-movflags', '+faststart', out]

        r = subprocess.run(cmd, capture_output=True, text=True, timeout=1800)
        if r.returncode != 0:
            return vid, False, (r.stderr or '')[-400:]

        rep = {'id': vid, 'out': out, 'logo_mask': bool(mask_path),
               'logo_frames_masked': logo.get('frames_masked', 0),
               'text_boxes_blurred': len(merge_boxes(audit.get('halara_visual', []),
                                                     audit['width'], audit['height'])),
               'audio_spans_muted': len(mute),
               'muted': [[s['s'], s['e'], s['text']] for s in mute]}
        with open(os.path.join(report_dir, vid + '.json'), 'w', encoding='utf-8') as f:
            json.dump(rep, f, indent=1)
        return vid, True, ('logo=%s text=%d mute=%d'
                           % ('yes' if mask_path else 'no',
                              rep['text_boxes_blurred'], rep['audio_spans_muted']))
    except Exception as e:
        return vid, False, '%s: %s' % (type(e).__name__, e)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--ids', default=os.path.join(HERE, 'data', 'ids.txt'))
    ap.add_argument('--src', required=True)
    ap.add_argument('--audit', default=os.path.join(HERE, 'data', 'audit'))
    ap.add_argument('--logos', default=os.path.join(HERE, 'data', 'logos'))
    ap.add_argument('--plates', default=os.path.join(HERE, 'data', 'plates'))
    ap.add_argument('--out', default=os.path.join(HERE, 'out'))
    ap.add_argument('--report', default=os.path.join(HERE, 'data', 'render'))
    ap.add_argument('--workers', type=int, default=3)
    ap.add_argument('--only', default=None)
    ap.add_argument('--force', action='store_true')
    a = ap.parse_args()

    ids = [x.strip() for x in open(a.ids, encoding='utf-8') if x.strip()]
    if a.only:
        ids = [x for x in ids if x in set(a.only.split(','))]
    os.makedirs(a.out, exist_ok=True)
    os.makedirs(a.report, exist_ok=True)
    todo = [i for i in ids
            if a.force or not os.path.exists(os.path.join(a.out, i + '.mp4'))]
    print('rendering %d of %d' % (len(todo), len(ids)), flush=True)
    done = 0
    with ThreadPoolExecutor(max_workers=a.workers) as ex:
        futs = [ex.submit(one, (i, a.src, a.audit, a.logos, a.plates, a.out, a.report))
                for i in todo]
        for f in as_completed(futs):
            vid, ok, msg = f.result()
            done += 1
            print('[%3d/%3d] %s %s  %s' % (done, len(todo), 'ok ' if ok else 'ERR',
                                           vid, msg), flush=True)


if __name__ == '__main__':
    main()
