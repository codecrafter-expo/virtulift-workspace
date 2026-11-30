# -*- coding: utf-8 -*-
"""Cut each 3-bra pack photo into three single-bra images on white.

The pack photos are flat-lays on white, so the garments are just the non-white
blobs. Each crop is padded and centred on a 4:5 white canvas so every colour ends
up the same shape as the rest of the catalogue.
"""
import json, os
import cv2
import numpy as np

SRC = ["81jNj7MbzPL.jpg", "81vKnWr3SLL.jpg", "81aSOTK-n7L.jpg", "81QE071MA-L.jpg",
       "81zf8CIyvmL.jpg", "81IhqPeb7wL.jpg", "810uL2PXcNL.jpg", "719LM9O8jiL.jpg",
       "81NQ8Esd_mL.jpg", "81_0TDTB7lL.jpg", "711NVqfi4gL.jpg", "71ctU_ialXL.jpg",
       "71jFRZvuLNL.jpg"]
OUT = "crops"
os.makedirs(OUT, exist_ok=True)
rows = []
for name in SRC:
    img = cv2.imread(name)
    h, w = img.shape[:2]
    grey = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    # Non-white: the backdrop is pure white, the garments are not.
    mask = (grey < 242).astype(np.uint8) * 255
    mask = cv2.morphologyEx(mask, cv2.MORPH_CLOSE, np.ones((25, 25), np.uint8))
    mask = cv2.morphologyEx(mask, cv2.MORPH_OPEN, np.ones((9, 9), np.uint8))
    n, labels, stats, _ = cv2.connectedComponentsWithStats(mask, 8)
    blobs = sorted([(stats[i, cv2.CC_STAT_AREA], i) for i in range(1, n)], reverse=True)
    blobs = [b for b in blobs if b[0] > (h * w) * 0.01][:3]
    # top-to-bottom, then left-to-right, so the order is stable per photo
    boxes = []
    for area, i in blobs:
        x, y, bw, bh = (stats[i, cv2.CC_STAT_LEFT], stats[i, cv2.CC_STAT_TOP],
                        stats[i, cv2.CC_STAT_WIDTH], stats[i, cv2.CC_STAT_HEIGHT])
        boxes.append((y, x, bw, bh, i, area))
    boxes.sort(key=lambda b: (b[0] // 200, b[1]))
    for k, (y, x, bw, bh, i, area) in enumerate(boxes):
        pad = int(max(bw, bh) * 0.06)
        x0, y0 = max(0, x - pad), max(0, y - pad)
        x1, y1 = min(w, x + bw + pad), min(h, y + bh + pad)
        # Keep ONLY this garment: a padded box reaches into the neighbour above,
        # which left a dark streak along the top edge of four colours.
        own = (labels == i).astype(np.uint8)
        own = cv2.dilate(own, np.ones((7, 7), np.uint8))
        clean = img.copy()
        clean[own == 0] = 255
        crop = clean[y0:y1, x0:x1]
        ch, cw = crop.shape[:2]
        # 4:5 white canvas, garment centred
        tw, th = 1200, 1500
        scale = min((tw * 0.88) / cw, (th * 0.88) / ch)
        rs = cv2.resize(crop, (int(cw * scale), int(ch * scale)), interpolation=cv2.INTER_AREA)
        canvas = np.full((th, tw, 3), 255, np.uint8)
        oy, ox = (th - rs.shape[0]) // 2, (tw - rs.shape[1]) // 2
        canvas[oy:oy + rs.shape[0], ox:ox + rs.shape[1]] = rs
        # A WHITE garment cannot be masked off a white backdrop by brightness - the
        # mask eats chunks out of it. For those, keep the unmasked pixels and simply
        # trim the top, which is the only place a neighbour intrudes.
        raw = img[y0 + int((y1 - y0) * 0.035):y1, x0:x1]
        rh, rw = raw.shape[:2]
        rscale = min((1200 * 0.88) / rw, (1500 * 0.88) / rh)
        rrs = cv2.resize(raw, (int(rw * rscale), int(rh * rscale)), interpolation=cv2.INTER_AREA)
        rcanvas = np.full((1500, 1200, 3), 255, np.uint8)
        roy, rox = (1500 - rrs.shape[0]) // 2, (1200 - rrs.shape[1]) // 2
        rcanvas[roy:roy + rrs.shape[0], rox:rox + rrs.shape[1]] = rrs
        cv2.imwrite(os.path.join(OUT, "%s-%d-raw.jpg" % (name.split(".")[0], k)),
                    rcanvas, [cv2.IMWRITE_JPEG_QUALITY, 92])
        out_name = "%s-%d.jpg" % (name.split(".")[0], k)
        cv2.imwrite(os.path.join(OUT, out_name), canvas, [cv2.IMWRITE_JPEG_QUALITY, 92])
        # mean colour of the garment pixels only
        sub = labels[y:y + bh, x:x + bw] == i
        px = img[y:y + bh, x:x + bw][sub]
        mean = px.mean(axis=0)[::-1]  # BGR -> RGB
        rows.append({"source": name, "crop": out_name, "index": k,
                     "box": [int(x), int(y), int(bw), int(bh)], "areaFrac": round(area / (h * w), 4),
                     "meanRGB": [int(v) for v in mean]})
        print("%-22s crop %d  box=%4d,%4d %4dx%4d  meanRGB=%s"
              % (name, k, x, y, bw, bh, [int(v) for v in mean]))
    if len(boxes) != 3:
        print("   !! %s produced %d blobs, not 3" % (name, len(boxes)))
json.dump(rows, open("crops/index.json", "w"), indent=1)
print("")
print("%d crops written to %s" % (len(rows), os.path.abspath(OUT)))
