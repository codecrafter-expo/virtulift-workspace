"""Exactly what offer copy the LIVE bootcut PDP serves. Read-only GET, CelesteQAbot UA."""
import os, re, json, urllib.request
sys_out = None
import sys
sys.stdout.reconfigure(encoding="utf-8", errors="replace")

OUT = os.path.join(os.path.expanduser("~"), "OneDrive", "Desktop", "celeste-qty-break",
                   "audit", "data", "defects")
UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) "
      "Chrome/141.0.0.0 Safari/537.36 "
      "(compatible; CelesteQAbot/1.0; +https://celestelamour.com/robots.txt)")
URL = ("https://celestelamour.com/products/celeste-socinched-high-waisted-tummy-control-"
       "side-pocket-shaping-yoga-ultrasculpt-slight-flare-leggings-10-642?no_popup=1")
req = urllib.request.Request(URL, headers={"User-Agent": UA, "Accept": "text/html"})
with urllib.request.urlopen(req, timeout=90) as r:
    html = r.read().decode("utf-8", "replace")

def ctx(pat, n=6, w=200):
    out = []
    for m in re.finditer(pat, html, re.I):
        s = html[max(0, m.start() - w):m.end() + w]
        out.append(re.sub(r"\s+", " ", s))
        if len(out) >= n:
            break
    return out

res = {"url": URL, "bytes": len(html)}
for name, pat in [
    ("promo_pill", r'class="[^"]*pdp-promo-text[^"]*"[^>]*>[^<]{0,80}'),
    ("3_for_99", r"3\s*[Ff]or\s*\$?99"),
    ("buy2get1", r"Buy\s*2[,]?\s*Get\s*1\s*Free"),
    ("save_10_20", r"(?:10%\s*Off|Save\s*10%|20%\s*Off|Save\s*20%)"),
    ("qty_break_widget", r"clx-qty|quantity-break|qty-break"),
    ("offer_pill_cl", r"cl-offer|cl_offer"),
]:
    res[name] = ctx(pat)
    print("\n==", name, "(%d shown)" % len(res[name]))
    for c in res[name]:
        print("   ", c[:330])

with open(os.path.join(OUT, "probe_bootcut_rendered.json"), "w", encoding="utf-8") as f:
    json.dump(res, f, indent=1, ensure_ascii=False)
print("\nWROTE probe_bootcut_rendered.json")
