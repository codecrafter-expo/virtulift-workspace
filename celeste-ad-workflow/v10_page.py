"""Read the live v10 PDP and extract the offer ladder it actually renders.

Identifies as CelesteQAbot per the workspace rule, and hits the myshopify
origin because celestelamour.com Cloudflare-blocks that UA.
"""
import re
import sys

import requests

UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36 "
      "(compatible; CelesteQAbot/1.0; +https://celestelamour.com/robots.txt)")
URL = ("https://5k20rb-1r.myshopify.com/products/"
       "ultrasculpt-high-waisted-tummy-control-leggings-v10-0")

r = requests.get(URL, headers={"User-Agent": UA}, timeout=90)
print(f"GET {URL}\n  {r.status_code}  {len(r.text):,} bytes")
if r.status_code != 200:
    sys.exit(f"non-200: {r.text[:300]}")
h = r.text


def sa(x):
    return str(x).encode("ascii", "replace").decode("ascii")


print("\nPRICES PRESENT IN THE PAGE")
for p in sorted({m for m in re.findall(r"\$\s?\d{1,3}(?:\.\d\d)?", h)},
                key=lambda x: -float(x.replace("$", "").strip())):
    n = h.count(p)
    if n >= 2:
        print(f"  {p:<10} x{n}")

print("\nOFFER PHRASES PRESENT")
pats = [r"[Bb]uy\s*1,?\s*[Gg]et\s*1\s*[Ff]ree", r"[Bb]uy\s*2,?\s*[Gg]et\s*1\s*[Ff]ree",
        r"[Bb]uy\s*2,?\s*[Gg]et\s*2\s*[Ff]ree", r"[Bb]uy\s*3,?\s*[Gg]et\s*3\s*[Ff]ree",
        r"[Bb]uy\s*3,?\s*[Gg]et\s*2\s*[Ff]ree", r"[Bb]uy\s*4,?\s*[Gg]et\s*2\s*[Ff]ree",
        r"[Bb]uy\s*1,?\s*[Gg]et\s*2\s*[Ff]ree"]
for p in pats:
    f = re.findall(p, h)
    if f:
        print(f"  {f[0]:<22} x{len(f)}")

print("\nLADDER / TIER BLOCKS (price near a quantity word)")
for m in re.finditer(r"[^>]{0,90}(?:buy|pack|pair|tier|bundle)[^<>]{0,90}", h,
                     re.I):
    s = " ".join(m.group(0).split())
    if "$" in s and len(s) < 180:
        print(f"  {sa(s)[:170]}")

print("\nJSON OFFER DATA EMBEDDED IN THE PAGE")
for key in ("offer_family", "offer_primary_label", "offer_secondary_label",
            "tierPrices", "tier_prices", "bundlePrice", "packPrice"):
    for m in re.finditer(re.escape(key) + r"[\"']?\s*[:=]\s*(.{0,120})", h):
        print(f"  {key} = {sa(m.group(1))[:110]}")
        break
