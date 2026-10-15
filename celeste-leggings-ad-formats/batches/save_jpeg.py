"""Decode a downloaded render and re-save it as JPEG at an exact path.

The decode is the point. im.load() forces the whole image through the decoder,
so a truncated or corrupt download fails here rather than three steps later -
this project has already had one download that was 6.8MB of garbage and still
reported clean metadata.

usage: save_jpeg.py <src> <dst>
"""
import os
import sys

from PIL import Image

src, dst = sys.argv[1], sys.argv[2]
im = Image.open(src)
im.load()
im.convert("RGB").save(dst, quality=95)
print("  %-30s %dx%d  %.0f KB"
      % (os.path.basename(dst), im.size[0], im.size[1],
         os.path.getsize(dst) / 1024.0))
