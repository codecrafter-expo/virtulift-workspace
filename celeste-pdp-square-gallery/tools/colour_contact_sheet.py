# -*- coding: utf-8 -*-
"""Build a labelled contact sheet of every SQUARE image available for a colour.

    python tools/colour_contact_sheet.py Black "Grass Grey Green"

Looks at the Files CDN, not at what the product currently carries, so shots that were
never put on the product still show up. Square only - the gallery is 1:1 and a portrait
frame would be cropped.
"""
import io, os, re, sys, urllib.request

sys.path.insert(0, r"C:\Users\keita\OneDrive\Desktop\celeste-pdp-rebuild\tools")
from shopify_api import gql  # noqa: E402
from PIL import Image, ImageDraw  # noqa: E402

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(HERE, "shots")
CACHE = os.path.join(HERE, "imgcache")
UA = ("Mozilla/5.0 CelesteQA/1.0 (compatible; CelesteQAbot/1.0; "
      "+https://celestelamour.com/robots.txt)")

Q = """query($q:String!,$c:String){ files(first:250, query:$q, after:$c){
  pageInfo{ hasNextPage endCursor }
  nodes{ ... on MediaImage { image{ url width height } } } } }"""


def listing(pattern):
    rows, cur = [], None
    while True:
        d = gql(Q, {"q": pattern, "c": cur})["files"]
        rows += [n["image"] for n in d["nodes"] if n and n.get("image")]
        if not d["pageInfo"]["hasNextPage"]:
            return rows
        cur = d["pageInfo"]["endCursor"]


def fetch(url, name):
    os.makedirs(CACHE, exist_ok=True)
    path = os.path.join(CACHE, name)
    if not os.path.exists(path):
        req = urllib.request.Request(url, headers={"User-Agent": UA})
        with urllib.request.urlopen(req, timeout=90) as r:
            open(path, "wb").write(r.read())
    return path


def sheet(colour, rows):
    cell, pad, cap = 210, 8, 26
    cols = 5
    n = len(rows)
    r = (n + cols - 1) // cols
    img = Image.new("RGB", (cols * (cell + pad) + pad, r * (cell + cap + pad) + pad), "#fff")
    d = ImageDraw.Draw(img)
    for i, (name, url) in enumerate(rows):
        x = pad + (i % cols) * (cell + pad)
        y = pad + (i // cols) * (cell + cap + pad)
        try:
            im = Image.open(fetch(url, name)).convert("RGB")
            im.thumbnail((cell, cell))
            img.paste(im, (x + (cell - im.size[0]) // 2, y))
        except Exception as e:
            d.text((x + 6, y + 6), "FAIL %s" % str(e)[:18], fill="#b00")
        short = re.sub(r"^celeste-(gallery|uniform-shadow)-mobile-", "", name)
        short = re.sub(r"-2026\d+\.png$", "", short)
        d.text((x + 2, y + cell + 4), "%2d %s" % (i, short[:30]), fill="#111")
    out = os.path.join(OUT, "sheet_%s.png" % colour.lower().replace(" ", "-"))
    img.save(out)
    print("  %s  (%d images) -> %s" % (colour, n, os.path.relpath(out, HERE)))


def main():
    os.makedirs(OUT, exist_ok=True)
    for colour in sys.argv[1:]:
        slug = colour.lower().replace(" ", "-").replace("'", "")
        rows = []
        for pat in ("filename:celeste-gallery-mobile-%s*" % slug,
                    "filename:celeste-uniform-shadow-mobile-%s*" % slug):
            for im in listing(pat):
                if im["width"] != im["height"]:
                    continue
                name = im["url"].split("/")[-1].split("?")[0]
                if not any(name == x[0] for x in rows):
                    rows.append((name, im["url"]))
        rows.sort(key=lambda x: x[0])
        sheet(colour, rows)


main()
