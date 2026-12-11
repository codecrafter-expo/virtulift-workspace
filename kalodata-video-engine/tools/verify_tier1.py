"""Check a muted batch: the words are gone and the picture was not touched.

Two things can go wrong silently. The mute filter can be built from the wrong keys
and apply nothing, in which case the brand is still spoken. And the video can be
re-encoded when it should be stream-copied, which costs a generation of quality for
no change. Both look like success in the edit report.
"""
import json
import os
import random
import subprocess
import sys

import numpy as np


_AUD = {}


def audio(path):
    """Whole track as mono 16k samples. Decoding once and slicing by index is exact;
    ffmpeg -ss before -i fast-seeks, and on a 0.44s window that lands far enough
    outside the span to make a muted word read as merely quiet."""
    if path not in _AUD:
        p = subprocess.run(['ffmpeg', '-v', 'error', '-i', path, '-vn', '-f', 's16le',
                            '-ac', '1', '-ar', '16000', '-'],
                           capture_output=True, timeout=300)
        _AUD[path] = (np.frombuffer(p.stdout, dtype=np.int16).astype(np.float32)
                      if p.returncode == 0 and p.stdout else None)
    return _AUD[path]


def rms(path, t0, t1, inset=0.2):
    """Level over the middle of a window, so a ramp at either edge cannot flatter it."""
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
                        '-f', 'md5', '-'], capture_output=True, text=True, timeout=300)
    return p.stdout.strip() if p.returncode == 0 else None


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    src_dir = os.path.join(os.path.dirname(here), 'videos')
    out_dir = os.path.join(here, 'edited')
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 12
    rows = json.load(open(os.path.join(here, 'edit_report_tier1.json'), encoding='utf-8'))
    random.seed(11)
    picked = random.sample([r for r in rows if r.get('spans_muted')], n)

    ok_mute = ok_copy = 0
    fails = []
    for r in picked:
        vid = r['video_id']
        src = os.path.join(src_dir, vid + '.mp4')
        dst = os.path.join(out_dir, vid + '.mp4')
        det = json.load(open(os.path.join(here, 'detections', vid + '.json'), encoding='utf-8'))
        spans = [m for m in (det.get('mutes') or []) if isinstance(m, dict)]
        if not spans or not os.path.exists(dst):
            continue
        m = spans[0]
        s, e = float(m['s']), float(m['e'])
        before = rms(src, s, e)
        after = rms(dst, s, e)
        quiet = (after is not None and before is not None
                 and (after < 30.0 or after < before * 0.04))
        same = video_md5(src) == video_md5(dst)
        ok_mute += bool(quiet)
        ok_copy += bool(same)
        if not quiet or not same:
            fails.append((vid, round(before or -1, 1), round(after or -1, 1), quiet, same))
        print('%s  "%s" %.2f-%.2fs  rms %7.1f -> %7.1f  %s   video bytes %s'
              % (vid[-8:], m.get('text', '')[:12], s, e, before or -1, after or -1,
                 'MUTED' if quiet else 'STILL AUDIBLE', 'identical' if same else 'RE-ENCODED'),
              flush=True)

    print('\n%d of %d muted, %d of %d picture-identical' % (ok_mute, len(picked), ok_copy, len(picked)))
    for f in fails:
        print('  FAIL', f)


if __name__ == '__main__':
    main()
