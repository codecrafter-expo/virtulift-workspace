"""Extract timestamped study frames and a local speech transcript. No remote API."""
import argparse
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SOURCE = Path(r'C:\Users\keita\Downloads\2._Facebook_Ad_Creative.mp4')

def frames():
    import cv2
    from PIL import Image, ImageDraw
    out = ROOT / 'frames'
    out.mkdir(exist_ok=True)
    cap = cv2.VideoCapture(str(SOURCE))
    duration = cap.get(cv2.CAP_PROP_FRAME_COUNT) / cap.get(cv2.CAP_PROP_FPS)
    times = list(range(0, int(duration), 30))
    for start in range(0, len(times), 12):
        sheet = Image.new('RGB', (1440, 4 * 294), '#18202b')
        draw = ImageDraw.Draw(sheet)
        for j, t in enumerate(times[start:start + 12]):
            cap.set(cv2.CAP_PROP_POS_MSEC, t * 1000)
            ok, frame = cap.read()
            if not ok:
                continue
            im = Image.fromarray(cv2.cvtColor(frame, cv2.COLOR_BGR2RGB))
            im.save(out / f'{t:04d}.jpg', quality=88)
            im.thumbnail((480, 270))
            x, y = (j % 3) * 480, (j // 3) * 294
            sheet.paste(im, (x, y))
            draw.text((x + 8, y + 274), f'{t // 60:02d}:{t % 60:02d}', fill='white')
        sheet.save(out / f'contact-{start // 12 + 1:02d}.jpg', quality=92)
    cap.release()
    cap = cv2.VideoCapture(str(SOURCE))
    for t in [2194, 2420, 2468, 2532]:
        cap.set(cv2.CAP_PROP_POS_MSEC, t * 1000)
        ok, frame = cap.read()
        if ok:
            cv2.imwrite(str(out / f'{t:04d}.jpg'), frame)
    cap.release()
    print(json.dumps({'duration': duration, 'frames': len(times)}), flush=True)

def transcribe():
    from faster_whisper import WhisperModel
    model = WhisperModel('base.en', device='cpu', compute_type='int8', cpu_threads=6, local_files_only=True)
    segments, info = model.transcribe(str(SOURCE), language='en', vad_filter=True, beam_size=3)
    rows = []
    with (ROOT / 'transcript.txt').open('w', encoding='utf-8') as f:
        for s in segments:
            row = {'start': s.start, 'end': s.end, 'text': s.text.strip()}
            rows.append(row)
            stamp = f'{int(s.start)//60:02d}:{int(s.start)%60:02d}'
            f.write(f'[{stamp}] {s.text.strip()}\n')
            f.flush()
            if len(rows) % 35 == 0:
                print(f'Transcribed through {stamp}', flush=True)
    (ROOT / 'transcript.json').write_text(json.dumps(rows, ensure_ascii=False, indent=2), encoding='utf-8')
    print(f'Done: {len(rows)} segments', flush=True)

if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('mode', choices=['frames', 'transcribe'])
    args = p.parse_args()
    frames() if args.mode == 'frames' else transcribe()
