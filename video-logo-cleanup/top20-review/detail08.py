from pathlib import Path
import cv2
from PIL import Image, ImageDraw

D = Path(__file__).parent
cap = cv2.VideoCapture(str(D / '08-input-frozen.mp4'))
ranges = [(624, 744, (160, 430, 400, 640)),
          (768, 820, (45, 500, 285, 710)),
          (1008, 1135, (130, 450, 370, 660)),
          (1310, 1390, (170, 510, 410, 720))]
for lo, hi, box in ranges:
    items = []
    for n in range(lo, hi + 1):
        cap.set(cv2.CAP_PROP_POS_FRAMES, n)
        ok, frame = cap.read()
        assert ok
        if lo == 768:
            # Follow the waistband down and up through the cat pickup.
            y = round(float(__import__('numpy').interp(n, [768, 780, 790, 800, 810, 820], [500, 620, 705, 700, 590, 470])))
            box = (45, y, 285, y + 210)
        items.append((n, Image.fromarray(cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)).crop(box)))
    for st in range(0, len(items), 48):
        batch = items[st:st + 48]
        sheet = Image.new('RGB', (1440, ((len(batch)+5)//6)*230))
        draw = ImageDraw.Draw(sheet)
        for k, (n, im) in enumerate(batch):
            x, y = (k % 6)*240, (k // 6)*230
            sheet.paste(im, (x, y))
            draw.text((x, y+210), str(n), fill='white')
        sheet.save(D / f'08-detail-{lo}-{st}.jpg', quality=97)
cap.release()
print('Detailed crops generated; generation does not imply review.')
