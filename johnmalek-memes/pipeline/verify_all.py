"""Verify every rendered video against the measured reference spec.

Checks resolution, fps, audio presence, expected duration, and -- the one that
actually matters -- that the square footage band lands on rows 420..1499 at
several points through the video, not just the first frame.
"""
import glob, io, json, os, subprocess
import numpy as np
from PIL import Image

REF = {'w': 1080, 'h': 1920, 'fps': '30/1', 'band_top': 420, 'band_bot': 1499}
spec = json.load(open('spec.json'))
expected = {v['name']: round(sum(s['out'] - s['in'] for s in v['segments']), 2)
            for v in spec['videos']}


def probe(path):
    j = json.loads(subprocess.run(
        ['ffprobe', '-v', 'error', '-show_entries',
         'format=duration:stream=codec_type,width,height,r_frame_rate',
         '-of', 'json', path], capture_output=True, text=True).stdout)
    v = next(s for s in j['streams'] if s['codec_type'] == 'video')
    has_a = any(s['codec_type'] == 'audio' for s in j['streams'])
    return float(j['format']['duration']), v, has_a


def band_at(path, t):
    raw = subprocess.run(
        ['ffmpeg', '-v', 'error', '-ss', '%.2f' % t, '-i', path,
         '-frames:v', '1', '-f', 'image2pipe', '-vcodec', 'png', '-'],
        capture_output=True).stdout
    if not raw:
        return None
    a = np.array(Image.open(io.BytesIO(raw)).convert('L'))
    rowmax = a.max(axis=1).copy()
    rowmax[:400] = 0          # ignore the watermark band
    nz = np.nonzero(rowmax > 24)[0]
    return (int(nz[0]), int(nz[-1])) if len(nz) else None


rows, allok = [], True
for f in sorted(glob.glob('out/*.mp4')):
    name = os.path.splitext(os.path.basename(f))[0]
    dur, v, has_a = probe(f)
    exp = expected.get(name)
    checks = []
    ok = True

    if (v['width'], v['height']) != (REF['w'], REF['h']):
        checks.append('RES %dx%d' % (v['width'], v['height'])); ok = False
    if v['r_frame_rate'] != REF['fps']:
        checks.append('FPS ' + v['r_frame_rate']); ok = False
    if not has_a:
        checks.append('NO AUDIO'); ok = False
    if exp and abs(dur - exp) > 0.35:
        checks.append('DUR %.2f vs %.2f' % (dur, exp)); ok = False

    bands = []
    for frac in (0.1, 0.35, 0.6, 0.85):
        b = band_at(f, dur * frac)
        bands.append(b)
        if b != (REF['band_top'], REF['band_bot']):
            checks.append('BAND@%.0f%% %s' % (frac * 100, b)); ok = False

    allok &= ok
    rows.append((name, dur, exp, 'PASS' if ok else 'FAIL', '; '.join(checks)))

print('%-20s %7s %7s  %-5s %s' % ('VIDEO', 'DUR', 'EXP', 'OK', 'NOTES'))
for n, d, e, s, c in rows:
    print('%-20s %6.2fs %6.2fs  %-5s %s' % (n, d, e or 0, s, c))
print('\n%d videos, %s' % (len(rows), 'ALL PASS' if allok else 'FAILURES PRESENT'))
