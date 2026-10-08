"""Contact-sheet builder for curation.

Each row = one source clip, shown as 4 frames in the SAME square centre-crop the
final render uses, so what I judge here is what actually ships. Rows are labelled
with a stable CLIP ID that the meme spec then references.
"""
import glob, io, json, os, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont

THUMB = 240
NFRAMES = 4
ROWS_PER_SHEET = 8
LABEL_W = 250
SRC = 'src2'
OUTDIR = 'sheets2'

try:
    FONT = ImageFont.truetype('C:/Windows/Fonts/arialbd.ttf', 15)
    FONT_S = ImageFont.truetype('C:/Windows/Fonts/arial.ttf', 13)
except Exception:
    FONT = FONT_S = ImageFont.load_default()


def probe(path):
    out = subprocess.run(
        ['ffprobe', '-v', 'error', '-show_entries',
         'format=duration:stream=width,height', '-select_streams', 'v',
         '-of', 'json', path], capture_output=True, text=True).stdout
    try:
        j = json.loads(out)
        d = float(j['format']['duration'])
        st = j['streams'][0]
        return d, int(st['width']), int(st['height'])
    except Exception:
        return None, None, None


def grab(path, t):
    """One frame, centre-cropped square and scaled -- matches render framing."""
    vf = ('scale=%d:%d:force_original_aspect_ratio=increase,crop=%d:%d'
          % (THUMB, THUMB, THUMB, THUMB))
    raw = subprocess.run(
        ['ffmpeg', '-v', 'error', '-ss', '%.2f' % t, '-i', path,
         '-frames:v', '1', '-vf', vf, '-f', 'image2pipe',
         '-vcodec', 'png', '-'], capture_output=True).stdout
    if not raw:
        return Image.new('RGB', (THUMB, THUMB), (30, 30, 30))
    return Image.open(io.BytesIO(raw)).convert('RGB')


def brightness(im):
    return float(np.array(im.convert('L')).mean())


def main():
    files = sorted(glob.glob(os.path.join(SRC, '*.*')))
    files = [f for f in files if f.lower().endswith(('.mp4', '.mov'))]
    os.makedirs(OUTDIR, exist_ok=True)

    index = []
    for f in files:
        d, w, h = probe(f)
        if not d or d < 1.2:
            continue
        index.append({'file': f, 'dur': round(d, 2), 'w': w, 'h': h})

    print('CLIPS %d' % len(index))
    sheet_n = 0
    for start in range(0, len(index), ROWS_PER_SHEET):
        chunk = index[start:start + ROWS_PER_SHEET]
        sheet = Image.new('RGB',
                          (LABEL_W + THUMB * NFRAMES, THUMB * len(chunk)),
                          (12, 12, 12))
        dr = ImageDraw.Draw(sheet)
        for r, item in enumerate(chunk):
            cid = start + r
            item['id'] = cid
            y = r * THUMB
            d = item['dur']
            ts = [d * p for p in (0.15, 0.38, 0.62, 0.85)]
            bs = []
            for c, t in enumerate(ts):
                im = grab(item['file'], t)
                bs.append(brightness(im))
                sheet.paste(im, (LABEL_W + c * THUMB, y))
            item['bright'] = round(sum(bs) / len(bs), 1)

            name = os.path.basename(item['file'])
            folder = name.split('__')[0].replace('B_Roll_', '').replace('_', ' ')
            short = name.split('__')[-1][:26]
            dr.rectangle([0, y, LABEL_W - 1, y + THUMB - 1], fill=(20, 20, 26))
            dr.text((8, y + 8), 'CLIP %d' % cid, font=FONT, fill=(120, 220, 255))
            dr.text((8, y + 30), folder[:30], font=FONT_S, fill=(255, 255, 255))
            dr.text((8, y + 48), short, font=FONT_S, fill=(170, 170, 170))
            dr.text((8, y + 68), '%.1fs  %dx%d' % (d, item['w'], item['h']),
                    font=FONT_S, fill=(170, 170, 170))
            dr.text((8, y + 86), 'lum %.0f' % item['bright'],
                    font=FONT_S, fill=(170, 170, 170))
            dr.line([0, y, sheet.width, y], fill=(70, 70, 70))

        p = os.path.join(OUTDIR, 'sheet%02d.png' % sheet_n)
        sheet.save(p)
        print('SHEET', p, '(clips %d-%d)' % (start, start + len(chunk) - 1))
        sheet_n += 1

    json.dump(index, open('clips2.json', 'w'), indent=1)
    print('wrote clips.json')


if __name__ == '__main__':
    main()
