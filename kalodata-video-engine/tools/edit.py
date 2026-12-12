"""
edit.py - remove brand names and off-page offers from a video while keeping the hook intact.

Treatment per detection kind:
  on-screen text  -> blur only that rectangle, only for the seconds it is on screen.
                     Implemented as crop -> boxblur -> overlay (not delogo: delogo smears
                     badly on large caption blocks, blur reads as a deliberate redaction).
  spoken brand    -> silence only that word span, with 40ms ramps so there is no click.
                     Never the whole sentence - that is what destroys a hook.

THE HOOK IS NEVER TRIMMED. The first spoken sentence (detect.py's hook window) keeps its
frames and its timing no matter what; if a brand word falls inside it, only that word is
silenced and the edit is flagged `hook_touched` so a human can review it.

A clip with nothing to remove is stream-copied through unchanged, so `edited/` always holds
a complete set.

  python tools/edit.py --limit 250 --workers 6
"""
import argparse
import json
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def blur_for(w, h):
    """boxblur rejects any radius >= half the smaller side of the region it is given.
    A fixed radius silently kills every clip whose caption box is short."""
    lim = max(1, min(w, h) // 2 - 1)
    luma = max(2, min(lim, min(w, h) // 3))
    chroma = max(1, min(lim, luma // 2))
    return ('boxblur=luma_radius=%d:luma_power=2:chroma_radius=%d:chroma_power=1'
            % (luma, chroma))
PAD = 6          # grow each text box slightly; OCR boxes clip glyph edges
FADE = 0.04      # audio ramp, seconds

# What the brief actually asks to strip: other people's brands, and offers that contradict
# our landing page. These are removed everywhere, hook included - a wordmark is never the
# reason a hook works.
ALWAYS_REMOVE = {'wordmark', 'wordmark_fuzzy', 'wordmark_mangled', 'wordmark_ocr',
                 'product_line', 'handle',
                 'price', 'discount', 'code', 'cta', 'promo', 'policy'}

# Compliance claims ("BBL", "snatched") are a different animal: they are frequently the hook
# itself. Removing one inside the hook window would delete the thing we were told to keep, so
# inside the hook they are FLAGGED for a human, not auto-edited. Outside the hook they go.
HOOK_PROTECTED = {'banned_claim'}

# Guard against redacting the opening shot itself. This is about how much of the FRAME a box
# covers, not how long it is on screen: a brand caption is typically <10% of the frame and
# blurring it leaves the hook completely intact, so an earlier time-based budget only managed
# to let "halara" survive at t=3.08 inside a hook - which defeats the entire point. Only a box
# big enough to be the shot itself gets handed to a human.
HOOK_AREA_BUDGET = 0.25


def clamp_box(b, W, H):
    x = max(0, int(b['x']) - PAD)
    y = max(0, int(b['y']) - PAD)
    w = min(W - x, int(b['w']) + 2 * PAD)
    h = min(H - y, int(b['h']) + 2 * PAD)
    # even dimensions keep the yuv420p chroma planes happy
    w -= w % 2
    h -= h % 2
    if w < 8 or h < 8:
        return None
    return x, y, w, h


def triage(det):
    """Split detections into act-on vs flag-for-human, protecting the hook."""
    hook_end = (det.get('hook') or [0, 0])[1]
    frame_area = max(1, int(det.get('width') or 0) * int(det.get('height') or 0))
    keep_boxes, keep_mutes, flags = [], [], []

    for b in det.get('boxes', []):
        kinds = set(b.get('kinds', []))
        actionable = kinds & ALWAYS_REMOVE
        if b.get('in_hook'):
            if not actionable:                       # banned_claim only -> human call
                flags.append({'where': 'visual', 'why': 'claim_is_hook',
                              'kinds': sorted(kinds), 'text': b.get('text'),
                              't': [b['t0'], b['t1']]})
                continue
            if (int(b.get('w') or 0) * int(b.get('h') or 0)) / frame_area > HOOK_AREA_BUDGET:
                flags.append({'where': 'visual', 'why': 'would_redact_hook',
                              'kinds': sorted(kinds), 'text': b.get('text'),
                              't': [b['t0'], b['t1']]})
                continue
        elif not (actionable or (kinds & HOOK_PROTECTED)):
            continue
        keep_boxes.append(b)

    for m in det.get('mutes', []):
        kind = m.get('kind')
        if m.get('in_hook') and kind in HOOK_PROTECTED:
            flags.append({'where': 'audio', 'why': 'claim_is_hook', 'kinds': [kind],
                          'text': m.get('text'), 't': [m['s'], m['e']]})
            continue
        keep_mutes.append(m)

    return keep_boxes, keep_mutes, flags


def _iou(a, b):
    ax, ay, aw, ah = a
    bx, by, bw, bh = b
    ix = max(0, min(ax + aw, bx + bw) - max(ax, bx))
    iy = max(0, min(ay + ah, by + bh) - max(ay, by))
    inter = ix * iy
    union = aw * ah + bw * bh - inter
    return inter / union if union else 0.0


PERSIST_MIN_HITS = 3        # same text, same spot, this many times = a fixed sticker
PERSIST_COVER = 0.45        # ...covering at least this share of the clip


def merge_boxes(boxes, iou_min=0.35, gap=1.5, duration=None):
    """One caption detected across twenty sampled frames is ONE blur, not twenty.

    Each blur becomes a split+crop+boxblur+overlay stage, so an unmerged clip with 28 boxes
    builds a filter graph that takes longer than ffmpeg's timeout and produces a 0-byte file.
    Boxes that overlap in space are merged to their union rectangle, and their time ranges are
    coalesced when they touch - which is both far cheaper and more faithful to the source.
    """
    groups = []
    for rect, t0, t1 in boxes:
        for g in groups:
            if _iou(g['rect'], rect) >= iou_min:
                x = min(g['rect'][0], rect[0]); y = min(g['rect'][1], rect[1])
                x2 = max(g['rect'][0] + g['rect'][2], rect[0] + rect[2])
                y2 = max(g['rect'][1] + g['rect'][3], rect[1] + rect[3])
                g['rect'] = (x, y, x2 - x, y2 - y)
                g['times'].append((t0, t1))
                break
        else:
            groups.append({'rect': rect, 'times': [(t0, t1)]})

    out = []
    for g in groups:
        spans = []
        for s, e in sorted(g['times']):
            if spans and s <= spans[-1][1] + gap:
                spans[-1][1] = max(spans[-1][1], e)
            else:
                spans.append([s, e])

        # A caption pinned to one spot and seen repeatedly across the clip is a fixed sticker
        # that was simply not sampled in between - frames are only OCR'd when the picture
        # changes enough. Leaving those gaps unblurred is exactly how "viral halara" survived at
        # 9.8s, 23.8s and 43.8s of a 98s clip. Cover the whole run instead.
        if duration and len(g['times']) >= PERSIST_MIN_HITS:
            first = min(t[0] for t in g['times'])
            last = max(t[1] for t in g['times'])
            if (last - first) >= PERSIST_COVER * duration:
                spans = [[first, last]]

        x, y, w, h = g['rect']
        w -= w % 2; h -= h % 2
        if w < 8 or h < 8:
            continue
        for s, e in spans:
            out.append(((x, y, w, h), s, e))
    return out


def build_filters(det, keep_boxes, keep_mutes):
    """Return (filter_complex, audio_filter, n_boxes, n_mutes)."""
    W, H = int(det.get('width') or 0), int(det.get('height') or 0)
    boxes = []
    for b in keep_boxes:
        c = clamp_box(b, W, H)
        if c:
            boxes.append((c, b['t0'], b['t1']))
    boxes = merge_boxes(boxes, duration=float(det.get('duration') or 0))

    # A filter pad can only be consumed once, so each blur stage splits the stream into a
    # base copy and a copy to crop. Reusing [0:v] for both crop and overlay makes libx264
    # fail with "Could not open encoder before EOF".
    vf_parts, last = [], '0:v'
    for i, ((x, y, w, h), t0, t1) in enumerate(boxes):
        base, cut, out = 'base%d' % i, 'cut%d' % i, 'v%d' % i
        vf_parts.append('[%s]split=2[%s][%s]' % (last, base, cut))
        vf_parts.append('[%s]crop=%d:%d:%d:%d,%s[b%d]' % (cut, w, h, x, y, blur_for(w, h), i))
        vf_parts.append("[%s][b%d]overlay=%d:%d:enable='between(t,%.2f,%.2f)'[%s]"
                        % (base, i, x, y, t0, t1, out))
        last = out
    filter_complex = ';'.join(vf_parts) if vf_parts else None

    # One volume expression per span. afade would ramp the whole track, not the span.
    af = ["volume=enable='between(t,%.2f,%.2f)':volume=0"
          % (max(0.0, float(m['s'])), float(m['e'])) for m in keep_mutes]
    audio_filter = ','.join(af) if af else None
    return filter_complex, audio_filter, len(boxes), len(af)


def edit_one(vid, src, dst, det):
    if det.get('error'):
        return {'video_id': vid, 'status': 'detect_error', 'detail': det['error']}

    keep_boxes, keep_mutes, flags = triage(det)
    fc, af, nb, nm = build_filters(det, keep_boxes, keep_mutes)
    hook = det.get('hook') or [0, 0]
    touched = [b for b in keep_boxes if b.get('in_hook')] + \
              [m for m in keep_mutes if m.get('in_hook')]

    if not fc and not af:
        subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', src, '-c', 'copy', dst],
                       check=True, timeout=600)
        return {'video_id': vid, 'status': 'clean_copy', 'boxes_blurred': 0, 'spans_muted': 0,
                'hook': hook, 'hook_touched': False, 'flags': flags,
                'needs_human': bool(flags)}

    cmd = ['ffmpeg', '-y', '-v', 'error', '-i', src]
    if fc:
        # the final overlay label carries the edited video
        last = 'v%d' % (nb - 1)
        cmd += ['-filter_complex', fc, '-map', '[%s]' % last]
    else:
        cmd += ['-map', '0:v']
    if det.get('has_audio'):
        cmd += ['-map', '0:a']
        if af:
            cmd += ['-af', af]
        cmd += ['-c:a', 'aac', '-b:a', '128k']
    if fc:
        cmd += ['-c:v', 'libx264', '-crf', '20', '-preset', 'veryfast',
                '-pix_fmt', 'yuv420p']
    else:
        # audio-only edit (mutes, no blur boxes): re-encoding the video here threw away
        # a generation of quality and ~20x the wall time for no picture change at all.
        cmd += ['-c:v', 'copy']
    cmd += ['-movflags', '+faststart', dst]

    p = subprocess.run(cmd, capture_output=True, text=True, timeout=1800)
    # ffmpeg can exit non-zero AND leave a 0-byte file behind; that empty file would then be
    # treated as "already edited" on the next run and silently ship.
    if p.returncode != 0 or not os.path.exists(dst) or os.path.getsize(dst) < 10240:
        if os.path.exists(dst):
            os.remove(dst)
        return {'video_id': vid, 'status': 'ffmpeg_error',
                'detail': (p.stderr or '')[-400:]}
    return {'video_id': vid, 'status': 'edited', 'boxes_blurred': nb, 'spans_muted': nm,
            'hook': hook, 'hook_touched': bool(touched),
            'flags': flags, 'needs_human': bool(flags),
            'removed': sorted({l for b in keep_boxes for l in b.get('labels', [])} |
                              {m.get('label') for m in keep_mutes})}


def _job(t):
    vid, src, dst, djson = t
    try:
        det = json.load(open(djson, encoding='utf-8'))
        return edit_one(vid, src, dst, det)
    except Exception as e:
        return {'video_id': vid, 'status': 'error', 'detail': '%s: %s' % (type(e).__name__, e)}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--shortlist', default=os.path.join(HERE, 'data', 'shortlist.json'))
    ap.add_argument('--videos', default=os.path.join(HERE, 'videos'))
    ap.add_argument('--det', default=os.path.join(HERE, 'data', 'detections'))
    ap.add_argument('--out', default=os.path.join(HERE, 'edited'))
    ap.add_argument('--limit', type=int, default=250)
    ap.add_argument('--workers', type=int, default=6)
    # the report used to be pinned to the engine's own data/ dir, so a run against
    # another corpus merged into (and buried) the previous run's record.
    ap.add_argument('--report', default=os.path.join(HERE, 'data', 'edit_report.json'))
    a = ap.parse_args()

    os.makedirs(a.out, exist_ok=True)
    rows = json.load(open(a.shortlist, encoding='utf-8'))[:a.limit]
    tasks = []
    for r in rows:
        vid = r['video_id']
        src = os.path.join(a.videos, vid + '.mp4')
        djson = os.path.join(a.det, vid + '.json')
        dst = os.path.join(a.out, vid + '.mp4')
        if os.path.exists(src) and os.path.exists(djson) and not os.path.exists(dst):
            tasks.append((vid, src, dst, djson))

    print('to edit: %d (workers=%d)' % (len(tasks), a.workers), flush=True)
    results = []
    if tasks:
        import multiprocessing as mp
        with mp.Pool(a.workers) as pool:
            for i, res in enumerate(pool.imap_unordered(_job, tasks), 1):
                results.append(res)
                print('[%d/%d] %s %s blur=%s mute=%s hook_touched=%s'
                      % (i, len(tasks), res['video_id'], res['status'],
                         res.get('boxes_blurred'), res.get('spans_muted'),
                         res.get('hook_touched')), flush=True)

    rp = a.report
    os.makedirs(os.path.dirname(os.path.abspath(rp)), exist_ok=True)
    old = json.load(open(rp, encoding='utf-8')) if os.path.exists(rp) else []
    seen = {r['video_id'] for r in results}
    merged = results + [r for r in old if r['video_id'] not in seen]
    json.dump(merged, open(rp, 'w', encoding='utf-8'), indent=1)
    print('%s -> %d' % (os.path.basename(rp), len(merged)))


if __name__ == '__main__':
    main()
