"""Verify the v2 batch against the measured reference spec.

Checks resolution/fps/audio/duration, that the square band lands on rows 420..1499
at several points, that the top-bar caption is actually present (ink in the black
bar above the band), and that the caption CHANGES between the first and last third
on A/B videos -- a silent failure of the caption switch would otherwise ship.
"""
import glob, io, json, os, subprocess
import numpy as np
from PIL import Image

REF_BAND = (420, 1499)
CAP_WINDOW = (330, 415)          # black bar above the band

spec = {v['name']: v for v in json.load(open('spec2.json'))['videos']}


def probe(p):
    j = json.loads(subprocess.run(
        ['ffprobe', '-v', 'error', '-show_entries',
         'format=duration:stream=codec_type,width,height,r_frame_rate',
         '-of', 'json', p], capture_output=True, text=True).stdout)
    v = next(s for s in j['streams'] if s['codec_type'] == 'video')
    a = any(s['codec_type'] == 'audio' for s in j['streams'])
    return float(j['format']['duration']), v, a


def frame(p, t):
    raw = subprocess.run(
        ['ffmpeg', '-v', 'error', '-ss', '%.2f' % t, '-i', p, '-frames:v', '1',
         '-f', 'image2pipe', '-vcodec', 'png', '-'], capture_output=True).stdout
    return np.array(Image.open(io.BytesIO(raw)).convert('L')) if raw else None


def band_of(a):
    rm = a.max(axis=1).copy()
    rm[:CAP_WINDOW[1]] = 0
    nz = np.nonzero(rm > 24)[0]
    return (int(nz[0]), int(nz[-1])) if len(nz) else None


def cap_sig(a):
    """Crude signature of the caption strip -- enough to tell two texts apart."""
    strip = a[CAP_WINDOW[0]:CAP_WINDOW[1]]
    cols = (strip.max(axis=0) > 90).astype(int)
    return cols.sum(), ''.join(str(c) for c in cols[::12])


rows, allok = [], True
for f in sorted(glob.glob('out_v2/*.mp4')):
    name = os.path.splitext(os.path.basename(f))[0]
    dur, v, has_a = probe(f)
    segs = spec[name]['segments']
    exp = round(sum(s['out'] - s['in'] for s in segs), 2)
    notes, ok = [], True

    if (v['width'], v['height']) != (1080, 1920):
        notes.append('RES %dx%d' % (v['width'], v['height'])); ok = False
    if v['r_frame_rate'] != '30/1':
        notes.append('FPS ' + v['r_frame_rate']); ok = False
    if not has_a:
        notes.append('NO AUDIO'); ok = False
    if abs(dur - exp) > 0.4:
        notes.append('DUR %.2f vs %.2f' % (dur, exp)); ok = False

    caps = []
    for frac in (0.12, 0.5, 0.88):
        a = frame(f, dur * frac)
        if a is None:
            notes.append('no frame @%.0f%%' % (frac * 100)); ok = False; continue
        b = band_of(a)
        if b is None or abs(b[0] - REF_BAND[0]) > 3 or abs(b[1] - REF_BAND[1]) > 3:
            notes.append('BAND@%.0f%% %s' % (frac * 100, b)); ok = False
        n, sig = cap_sig(a)
        caps.append((n, sig))
        if n < 40:
            notes.append('CAPTION MISSING @%.0f%%' % (frac * 100)); ok = False

    # A/B videos must show two different captions across the turn
    texts = {s['text'] for s in segs}
    if len(texts) > 1 and len(caps) == 3 and caps[0][1] == caps[-1][1]:
        notes.append('CAPTION DID NOT SWITCH'); ok = False

    allok &= ok
    rows.append((name, dur, exp, len(segs), 'PASS' if ok else 'FAIL',
                 '; '.join(notes)))

print('%-30s %7s %7s %4s %-5s %s'
      % ('VIDEO', 'DUR', 'EXP', 'SEG', 'OK', 'NOTES'))
for n, d, e, s, st, c in rows:
    print('%-30s %6.2fs %6.2fs %4d %-5s %s' % (n, d, e, s, st, c))
print('\n%d videos — %s' % (len(rows), 'ALL PASS' if allok else 'FAILURES PRESENT'))
