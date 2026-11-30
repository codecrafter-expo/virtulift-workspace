"""Every colour's image is live on Shopify's CDN and is a real image.

This is the data a cart line and a checkout line draw from: Shopify takes the
line image from the VARIANT first, the product's featured image second. Before
this fix product 8085767815219 had neither, which is why the bra lines were blank.

Writes media-served.json beside the record. Run from the record folder.
"""
import json
import sys
import urllib.request
from pathlib import Path

sys.path.insert(0, r"C:\Users\keita\AppData\Local\Temp\claude\becbb8ec49427274"
                   r"\9b549e8a-fd92-4a4f-9d2a-8b2363dec80e\scratchpad")
import mr_lib  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
PRODUCT = "gid://shopify/Product/8085767815219"
UA = "CelesteOps (compatible; CelesteQAbot/1.0; +https://celestelamour.com/robots.txt)"
Q = """query($id:ID!){ product(id:$id){ handle status
  featuredMedia{ ... on MediaImage { alt } }
  variants(first:250){ nodes{ legacyResourceId title image{ url width height altText }
    selectedOptions{ name value } } } } }"""
p = mr_lib.gql(Q, {"id": PRODUCT})["product"]
seen, rows, fails = {}, [], []
for v in p["variants"]["nodes"]:
    colour = next((o["value"] for o in v["selectedOptions"]
                   if o["name"].lower() in ("colour", "color")), None)
    img = v.get("image") or {}
    if not img.get("url"):
        fails.append((v["legacyResourceId"], colour, "variant has no image"))
        continue
    if colour in seen:
        if seen[colour] != img["url"]:
            fails.append((v["legacyResourceId"], colour, "a second image for one colour"))
        continue
    seen[colour] = img["url"]
    req = urllib.request.Request(img["url"], headers={"User-Agent": UA, "Accept": "image/*"})
    with urllib.request.urlopen(req, timeout=60) as r:
        body, status, ctype = r.read(), r.status, r.headers.get("content-type")
    ok = status == 200 and (ctype or "").startswith("image/") and len(body) > 20000
    rows.append({"colour": colour, "url": img["url"], "status": status, "contentType": ctype,
                 "bytes": len(body), "declared": [img.get("width"), img.get("height")]})
    print("%-14s HTTP %s  %-10s %7d bytes  %sx%s  %s"
          % (colour, status, ctype, len(body), img.get("width"), img.get("height"),
             "ok" if ok else "*** BAD ***"))
    if not ok:
        fails.append((v["legacyResourceId"], colour, "image did not serve"))
out = {"product": PRODUCT, "handle": p["handle"], "status": p["status"],
       "featuredAlt": (p["featuredMedia"] or {}).get("alt"),
       "coloursWithOwnImage": len(seen), "variants": len(p["variants"]["nodes"]),
       "served": rows, "fails": fails}
(ROOT / "media-served.json").write_text(json.dumps(out, indent=2) + "\n",
                                       encoding="utf-8", newline="\n")
print("")
print("%d colours, %d variants, featured=%r" % (len(seen), len(p["variants"]["nodes"]),
                                                out["featuredAlt"]))
print("PASS: every colour serves its own image" if not fails else "FAIL: %s" % fails)
raise SystemExit(1 if fails else 0)
