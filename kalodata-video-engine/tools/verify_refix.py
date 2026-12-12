"""Verify EVERY mute span of every video in a shortlist, not just the first.

verify_tier1.py checks spans[0]. On the refixed videos the span that matters is usually
the SECOND one -- the mangled product line, muted after the brand word -- so checking
only the first would pass a video whose new mute never happened.

Level is measured by decoding the whole track once and slicing by sample index. ffmpeg
-ss before -i fast-seeks to a keyframe, which on a half-second window lands outside the
span and makes a fully muted word read as merely quiet.
"""
import json, os, subprocess, sys
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(os.path.dirname(HERE), 'videos')
OUT = os.path.join(HERE, 'edited')
_AUD = {}


def audio(path):
    if path not in _AUD:
        p = subprocess.run(['ffmpeg', '-v', 'error', '-i', path, '-vn', '-f', 's16le',
                            '-ac', '1', '-ar', '16000', '-'], capture_output=True, timeout=600)
        _AUD[path] = (np.frombuffer(p.stdout, dtype=np.int16).astype(np.float32)
                      if p.returncode == 0 and p.stdout else None)
    return _AUD[path]


def rms(path, t0, t1, inset=0.2):
    """Middle 60% of the window, so a ramp at either edge cannot flatter the result."""
    a = audio(path)
    if a is None:
        return None
    d = (t1 - t0) * inset
    i0, i1 = int((t0 + d) * 16000), int((t1 - d) * 16000)
    i0, i1 = max(0, i0), min(len(a), max(i0 + 160, i1))
    seg = a[i0:i1]
    return float(np.sqrt((seg ** 2).mean())) if seg.size else 0.0


def video_md5(path):
    p = subprocess.run(['ffmpeg', '-v', 'error', '-i', path, '-map', '0:v', '-c', 'copy',
                        '-f', 'md5', '-'], capture_output=True, text=True, timeout=600)
    return p.stdout.strip() if p.returncode == 0 else None


def main():
    sl = sys.argv[1] if len(sys.argv) > 1 else 'shortlist_mangled_refix.json'
    ids = [r['video_id'] for r in json.load(open(sl, encoding='utf-8'))]

    span_ok = span_tot = vid_ok = vid_tot = 0
    bad = []
    for vid in ids:
        src, dst = os.path.join(SRC, vid + '.mp4'), os.path.join(OUT, vid + '.mp4')
        dj = os.path.join(HERE, 'detections', vid + '.json')
        if not (os.path.exists(dst) and os.path.exists(dj)):
            bad.append((vid, 'missing output or detection'))
            continue
        det = json.load(open(dj, encoding='utf-8'))
        spans = [m for m in (det.get('mutes') or []) if isinstance(m, dict)]
        boxes = det.get('boxes') or []
        same = video_md5(src) == video_md5(dst)
        vid_tot += 1
        # picture must be untouched unless this video legitimately has blur boxes
        pic_ok = same or bool(boxes)
        vid_ok += bool(pic_ok)
        print('\n%s  %d span(s), %d box(es)  picture: %s'
              % (vid, len(spans), len(boxes),
                 'identical' if same else ('re-encoded (has blur boxes)' if boxes
                                           else 'RE-ENCODED WITH NO REASON')))
        if not pic_ok:
            bad.append((vid, 'picture re-encoded with no blur boxes'))
        for m in spans:
            s, e = float(m['s']), float(m['e'])
            b, af = rms(src, s, e), rms(dst, s, e)
            quiet = (af is not None and b is not None and (af < 30.0 or af < b * 0.04))
            span_tot += 1
            span_ok += bool(quiet)
            print('    %-18s %6.2f-%6.2fs  rms %8.1f -> %8.1f  %s'
                  % (('%r' % (m.get('text') or '')[:16]), s, e, b if b is not None else -1,
                     af if af is not None else -1, 'MUTED' if quiet else 'STILL AUDIBLE'))
            if not quiet:
                bad.append((vid, 'span %.2f-%.2f "%s" still audible'
                            % (s, e, (m.get('text') or '')[:20])))
        _AUD.clear()

    print('\n==================================================')
    print('spans silent      : %d of %d' % (span_ok, span_tot))
    print('picture as expected: %d of %d' % (vid_ok, vid_tot))
    if bad:
        print('\nPROBLEMS (%d):' % len(bad))
        for v, why in bad:
            print('  %s  %s' % (v, why))
    else:
        print('\nno problems found')


if __name__ == '__main__':
    main()
