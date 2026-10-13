"""Local visual QA contact sheets. Does not edit deliverable images."""
from pathlib import Path
from PIL import Image, ImageOps, ImageDraw
ROOT = Path(__file__).resolve().parent
OUT = ROOT / 'qa'
OUT.mkdir(exist_ok=True)
files = sorted((ROOT/'images').glob('fb-*.png')) + sorted((ROOT/'images').glob('hero-0*.png'))
for offset in range(0, len(files), 8):
    canvas = Image.new('RGB', (1600, 1100), '#eeeeee')
    draw = ImageDraw.Draw(canvas)
    for i, path in enumerate(files[offset:offset+8]):
        x, y = (i % 4)*400, (i // 4)*550
        draw.text((x+8,y+8), path.stem, fill='black')
        im = ImageOps.contain(Image.open(path).convert('RGB'), (390,510))
        canvas.paste(im,(x+(400-im.width)//2,y+30))
    canvas.save(OUT/f'saved-review-{offset//8+1}.jpg')
print(f'Created QA sheets for {len(files)} images')
