"""Read-only GET of the live/dev pages: confirm the served fit cue, the offer copy and the review count."""
import os, sys, json, re, urllib.request

sys.path.insert(0, r"C:\Users\keita\OneDrive\Desktop\celeste-qa-ua")
UA_TAG = "(compatible; CelesteQAbot/1.0; +https://celestelamour.com/robots.txt)"
BASE_UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) "
           "Chrome/141.0.0.0 Safari/537.36 " + UA_TAG)

OUT = os.path.join(os.path.expanduser("~"), "OneDrive", "Desktop", "celeste-qty-break",
                   "audit", "data", "defects")
DEV = 146164154419
PAGES = {
    "bootcut_live": "https://celestelamour.com/products/celeste-socinched-high-waisted-tummy-control-side-pocket-shaping-yoga-ultrasculpt-slight-flare-leggings-10-642?no_popup=1",
    "flare_live": "https://celestelamour.com/products/celeste-high-waisted-back-pocket-flare-yoga-leggings?no_popup=1",
    "plus_donor_live": "https://celestelamour.com/products/hl-high-waisted-side-pocket-plus-size-shaping-training-7-8-leggings?no_popup=1",
    "pk_dev": "https://celestelamour.com/products/ultrasculpt-high-rise-pocket-legging-packs?preview_theme_id=%d&no_popup=1" % DEV,
    "pkp_dev": "https://celestelamour.com/products/ultrasculpt-plus-pocket-legging-packs?preview_theme_id=%d&no_popup=1" % DEV,
}
PATS = {
    "fit_cue": re.compile(r"Fits true to size[^<]{0,80}", re.I),
    "size_up_compress": re.compile(r"size[\s\-]*up[^<.;]{0,60}compress[a-z]*", re.I),
    "size_down_compress": re.compile(r"size[\s\-]*down[^<.;]{0,60}compress[a-z]*", re.I),
    "halara": re.compile(r"Halara", re.I),
    "rating_block": re.compile(r"4\.\d\s*(?:&nbsp;|\s)*\(\s*[\d,]+\s*\)"),
    "review_count_num": re.compile(r"\(\s*([\d,]{3,})\s*\)"),
    "mix_match_99": re.compile(r"3\s*For\s*\$?99", re.I),
    "b2g1f_copy": re.compile(r"Buy\s*2[,]?\s*Get\s*1\s*Free", re.I),
    "save10": re.compile(r"Buy\s*2,?\s*Save\s*10%", re.I),
    "theme_role": re.compile(r'Shopify\.theme\s*=\s*\{[^}]*"role":"([a-z]+)"'),
    "theme_id": re.compile(r'Shopify\.theme\s*=\s*\{\s*"id":(\d+)'),
}

res = {}
for name, url in PAGES.items():
    req = urllib.request.Request(url, headers={"User-Agent": BASE_UA, "Accept": "text/html"})
    with urllib.request.urlopen(req, timeout=90) as r:
        html = r.read().decode("utf-8", "replace")
    row = {"url": url, "bytes": len(html)}
    for k, p in PATS.items():
        ms = p.findall(html)
        if k in ("theme_role", "theme_id"):
            row[k] = ms[0] if ms else None
        elif k == "halara":
            row[k] = len(ms)
        else:
            uniq = []
            for m in ms:
                m = m if isinstance(m, str) else m[0]
                if m not in uniq:
                    uniq.append(m)
            row[k] = uniq[:8]
    # alt attributes that mention Halara
    alts = re.findall(r'alt="([^"]*)"', html)
    row["alts_total"] = len(alts)
    row["alts_with_halara"] = sorted(set(a for a in alts if "halara" in a.lower()))[:12]
    row["alts_with_halara_count"] = sum(1 for a in alts if "halara" in a.lower())
    res[name] = row
    print("==", name, "theme", row["theme_id"], row["theme_role"], "| bytes", row["bytes"])
    print("   fit_cue:", row["fit_cue"])
    print("   size_up+compress:", row["size_up_compress"], "| size_down+compress:", row["size_down_compress"])
    print("   rating_block:", row["rating_block"], "| counts:", row["review_count_num"][:5])
    print("   3For99:", row["mix_match_99"], "| B2G1F:", row["b2g1f_copy"][:2], "| Save10:", row["save10"])
    print("   Halara occurrences:", row["halara"], "| alts w/ Halara:", row["alts_with_halara_count"], "of", row["alts_total"])

with open(os.path.join(OUT, "probe_live_pages.json"), "w", encoding="utf-8") as f:
    json.dump(res, f, indent=1, ensure_ascii=False)
print("WROTE probe_live_pages.json")
