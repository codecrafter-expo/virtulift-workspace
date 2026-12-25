import json, io, os, sys, subprocess, tempfile
from concurrent.futures import ThreadPoolExecutor
from PIL import Image, ImageDraw
PROBE, VID, OUT = sys.argv[1], sys.argv[2], sys.argv[3]
os.makedirs(OUT, exist_ok=True)
rows = [r for r in json.load(io.open(PROBE, encoding='utf-8')) if r.get('ok')]
FRAC = [0.06, 0.24, 0.42, 0.58, 0.76, 0.92]
TW = 320

def sheet(r):
    dst = os.path.join(OUT, r['filename'].replace('.mp4', '.jpg'))
    if os.path.exists(dst) and os.path.getsize(dst) > 5000: return ('skip', r['filename'])
    src = os.path.join(VID, r['filename'])
    dur = r['duration']
    imgs = []
    with tempfile.TemporaryDirectory() as td:
        for i, f in enumerate(FRAC):
            t = max(0.0, min(dur - 0.15, dur * f))
            p = os.path.join(td, f'{i}.jpg')
            subprocess.run(['ffmpeg', '-v', 'error', '-ss', f'{t:.2f}', '-i', src,
                            '-frames:v', '1', '-q:v', '3', '-y', p],
                           capture_output=True, timeout=120)
            if os.path.exists(p) and os.path.getsize(p) > 500:
                try: imgs.append((f, Image.open(p).convert('RGB').copy()))
                except Exception: pass
    if not imgs: return ('fail', r['filename'])
    th = max(int(im.height * TW / im.width) for _, im in imgs)
    cols, pad, lab = 3, 6, 26
    rws = (len(imgs) + cols - 1) // cols
    W = cols * TW + (cols + 1) * pad
    H = rws * (th + lab) + (rws + 1) * pad + 30
    sh = Image.new('RGB', (W, H), (248, 248, 250))
    d = ImageDraw.Draw(sh)
    d.text((pad, 8), f"{r['filename']}  |  {dur:.0f}s  |  {r['width']}x{r['height']}", fill=(15, 15, 15))
    for i, (f, im) in enumerate(imgs):
        im = im.resize((TW, int(im.height * TW / im.width)))
        cx, cy = i % cols, i // cols
        x = pad + cx * (TW + pad)
        y = 30 + pad + cy * (th + lab + pad)
        sh.paste(im, (x, y))
        d.text((x + 2, y + th + 4), f"t={f*dur:5.1f}s ({int(f*100)}%)", fill=(40, 40, 40))
    sh.save(dst, 'JPEG', quality=72, optimize=True)
    return ('ok', r['filename'])

with ThreadPoolExecutor(max_workers=6) as ex:
    res = list(ex.map(sheet, rows))
from collections import Counter
print(dict(Counter(s for s, _ in res)))
for s, f in res:
    if s == 'fail': print('FAIL', f)
import glob
fs = glob.glob(os.path.join(OUT, '*.jpg'))
print('sheets:', len(fs), 'total MB:', round(sum(os.path.getsize(f) for f in fs) / 1e6, 1))
