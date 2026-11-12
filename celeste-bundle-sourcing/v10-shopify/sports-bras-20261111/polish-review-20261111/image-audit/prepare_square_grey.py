"""Make cart-only square grey assets without changing the approved subjects."""
from pathlib import Path
import hashlib
import json
import numpy as np
import cv2
from PIL import Image

BASE = Path(__file__).resolve().parents[2]
SOURCE = BASE / 'images' / 'individual'
OUT = BASE / 'images' / 'cart-square-grey'
AUDIT = Path(__file__).resolve().parent
OUT.mkdir(parents=True, exist_ok=True)

SOURCES = {
    'Black': 'black.png', 'White': 'white-manual.png', 'Blue': 'blue.jpg',
    'Green': 'green.png', 'Grey': 'grey-matching-pose.png',
    'Light Grey': 'light-grey.png', 'Brown': 'brown.png', 'Red': 'red.png',
    'Dark Blue': 'dark-blue.png', 'Plum Red': 'plum-red.png',
    'Quetzal Green': 'quetzal-green.png', 'Colony Blue': 'colony-blue.png',
}

reference = np.asarray(Image.open(AUDIT / 'leggings-grey-reference.png').convert('RGB'))
rh, rw = reference.shape[:2]
sample = reference[int(.15*rh):int(.8*rh), :int(.15*rw)]
grey = np.median(sample.reshape(-1, 3), axis=0).astype(np.uint8)

def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

records = []
for colour, filename in SOURCES.items():
    src = SOURCE / filename
    original = np.asarray(Image.open(src).convert('RGB'))
    # The manually white-recoloured photograph is pixel-aligned to this original
    # dark garment. This avoids treating white fabric as white background.
    mask_source = SOURCE / 'manual-source.png' if colour == 'White' else src
    mask_rgb = np.asarray(Image.open(mask_source).convert('RGB'))
    assert mask_rgb.shape == original.shape
    lo = mask_rgb.min(axis=2).astype(np.int16)
    hi = mask_rgb.max(axis=2).astype(np.int16)
    candidate = ((lo >= 230) & ((hi-lo) <= 24)).astype(np.uint8)
    count, labels, stats, _ = cv2.connectedComponentsWithStats(candidate, 8)
    background = np.zeros(candidate.shape, np.uint8)
    # Keep background cavities between straps/arm, but never isolated highlights.
    for i in range(1, count):
        if stats[i, cv2.CC_STAT_AREA] >= 60:
            background[labels == i] = 1
    foreground = 1 - background
    alpha = cv2.GaussianBlur(foreground.astype(np.float32), (3, 3), .55)
    core = cv2.erode(foreground, np.ones((3, 3), np.uint8), iterations=2).astype(bool)
    alpha[core] = 1.0
    composed = np.rint(original * alpha[..., None] + grey * (1-alpha[..., None])).clip(0,255).astype(np.uint8)
    assert np.array_equal(composed[core], original[core])
    h, w = original.shape[:2]
    # Keep the original top/side framing. Padding would expose the source's
    # right-arm crop as a floating hard edge; crop only lower abdomen instead.
    side = min(h, w)
    x, y = (w-side)//2, 0
    square = composed[y:y+side, x:x+side]
    slug = colour.lower().replace(' ', '-')
    result = OUT / f'{slug}.png'
    Image.fromarray(square).resize((1024,1024), Image.Resampling.LANCZOS).save(result, optimize=True)
    Image.fromarray(background*255).save(AUDIT / f'{slug}-background-mask.png')
    # Orange overlay marks only pixels selected for background replacement.
    overlay = original.copy()
    b = background.astype(bool)
    overlay[b] = np.rint(.45*original[b] + .55*np.array([255, 80, 25])).astype(np.uint8)
    Image.fromarray(overlay).resize((560, round(h*560/w)), Image.Resampling.LANCZOS).save(AUDIT/f'{slug}-mask-proof.png')
    records.append({
        'colour': colour, 'source': str(src), 'source_sha256': sha(src),
        'mask_source': str(mask_source), 'output': str(result), 'output_sha256': sha(result),
        'source_size': [w,h], 'output_size': [1024,1024],
        'background_rgb': grey.tolist(), 'background_pixels': int(background.sum()),
        'protected_core_pixels': int(core.sum()), 'protected_core_max_rgb_change': 0,
        'framing': 'Square crop at original top edge; full bra and straps retained; lower abdomen/leggings trimmed only',
        'crop_box': [x,y,x+side,y+side],
        'mask_proof': str(AUDIT/f'{slug}-mask-proof.png'),
    })

manifest = {
    'purpose': 'Individual sports bra cart thumbnails only; no pack hero or product media change',
    'method': 'Non-generative mask of near-white background; grey sampled from approved leggings cart photo; square crop',
    'reference': str(AUDIT/'leggings-grey-reference.png'),
    'reference_sampling': 'Median RGB of left 15% margin between 15% and 80% image height',
    'background_hex': '#' + ''.join(f'{v:02X}' for v in grey),
    'records': records,
}
(AUDIT/'square-grey-manifest.json').write_text(json.dumps(manifest,indent=2),encoding='utf-8')
print(json.dumps({'count':len(records),'background':manifest['background_hex'],'output':str(OUT),'manifest':str(AUDIT/'square-grey-manifest.json')}))
