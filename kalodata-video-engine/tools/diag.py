"""Where is the mark still on screen? Scan EVERY frame of the render, not every fifth.

A step-5 scan reports the mark in a frame it sampled. It says nothing about the four
frames in between, and a flash is exactly what lives there.
"""
import json, cv2, sys
sys.path.insert(0, '.')
import glyph_find as GF

v = sys.argv[1]; src = sys.argv[2]
cap = cv2.VideoCapture('%s/%s.mp4' % (src, v))
hits = []; fi = 0
while True:
    ok, img = cap.read()
    if not ok: break
    c = GF.dense(img, 0.50, 3)
    if c:
        b = max(c, key=lambda z: z['ncc'])
        hits.append({'f': fi, 'x': b['x'], 'y': b['y'], 'ncc': b['ncc'], 's': b.get('scale', 0)})
    fi += 1
cap.release()
hits.sort(key=lambda z: -z['ncc'])
json.dump({'video': v, 'frames': fi, 'hits': hits}, open('diag_%s.json' % v, 'w'))
print('%s  %d frames  %d hits  top %.3f' % (v, fi, len(hits), hits[0]['ncc'] if hits else 0))
