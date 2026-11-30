# -*- coding: utf-8 -*-
"""One crop per colour, chosen so each is corroborated by its source photo's alt."""
import json, os
import cv2
import numpy as np

# colour -> (crop file, the alt that proves it)
PICKS = [
    ("Black",         "81jNj7MbzPL-0.jpg", "Black+black+black"),
    ("Blue",          "71ctU_ialXL-0.jpg", "Black+white+blue"),
    ("Green",         "71jFRZvuLNL-0.jpg", "Black+white+green"),
    ("Grey",          "719LM9O8jiL-2.jpg", "Black+white+grey"),
    ("Colony Blue",   "81aSOTK-n7L-2.jpg", "Black+grey+colony Blue"),
    ("Dark Blue",     "81QE071MA-L-2.jpg", "Black+grey+dark Blue"),
    ("Plum Red",      "81zf8CIyvmL-2.jpg", "Black+grey+plum Red"),
    ("Quetzal Green", "81IhqPeb7wL-2.jpg", "Black+grey+quetzal Green"),
    ("Light Grey",    "81_0TDTB7lL-0.jpg", "Light Grey+brown+colony Blue"),
    ("Brown",         "810uL2PXcNL-2.jpg", "Black+light Grey+brown"),
    ("White",         "719LM9O8jiL-1-raw.jpg", "Black+white+grey"),
    ("Red",           "81NQ8Esd_mL-0.jpg", "Red+grey+quetzal Green"),
]
idx = {r["crop"]: r for r in json.load(open("crops/index.json"))}
idx.update({k.replace(".jpg", "-raw.jpg"): v for k, v in list(idx.items())})
os.makedirs("picked", exist_ok=True)
cols, cell = 4, 420
rows = (len(PICKS) + cols - 1) // cols
sheet = np.full((rows * (cell + 46), cols * cell, 3), 255, np.uint8)
out = []
for n, (colour, crop, alt) in enumerate(PICKS):
    img = cv2.imread(os.path.join("crops", crop))
    assert img is not None, crop
    dest = "picked/%s.jpg" % colour.lower().replace(" ", "-")
    cv2.imwrite(dest, img, [cv2.IMWRITE_JPEG_QUALITY, 92])
    out.append({"colour": colour, "file": dest, "fromCrop": crop,
                "sourcePhoto": idx[crop]["source"], "sourceAlt": alt,
                "meanRGB": idx[crop]["meanRGB"]})
    thumb = cv2.resize(img, (cell - 20, int((cell - 20) * 1.25)), interpolation=cv2.INTER_AREA)
    thumb = thumb[: cell - 20]
    r, c = n // cols, n % cols
    y0, x0 = r * (cell + 46) + 40, c * cell + 10
    sheet[y0:y0 + thumb.shape[0], x0:x0 + thumb.shape[1]] = thumb
    cv2.putText(sheet, "%d %s" % (n + 1, colour), (x0, y0 - 12),
                cv2.FONT_HERSHEY_SIMPLEX, 0.62, (0, 0, 0), 2, cv2.LINE_AA)
cv2.imwrite("contact-sheet.jpg", sheet, [cv2.IMWRITE_JPEG_QUALITY, 88])
json.dump(out, open("picked/index.json", "w"), indent=1)
for o in out:
    print("%-14s <- %-20s %-30s meanRGB=%s" % (o["colour"], o["fromCrop"], o["sourceAlt"], o["meanRGB"]))
print("")
print("sheet: %s" % os.path.abspath("contact-sheet.jpg"))
