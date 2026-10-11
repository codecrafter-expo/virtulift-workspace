"""Does any OTHER live surface still print bootcut's B2G1F / 3-for-99 copy? Read-only GETs."""
import os, re, json, sys, urllib.request
sys.stdout.reconfigure(encoding="utf-8", errors="replace")

OUT = os.path.join(os.path.expanduser("~"), "OneDrive", "Desktop", "celeste-qty-break",
                   "audit", "data", "defects")
UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) "
      "Chrome/141.0.0.0 Safari/537.36 "
      "(compatible; CelesteQAbot/1.0; +https://celestelamour.com/robots.txt)")
BOOT_HANDLE = ("celeste-socinched-high-waisted-tummy-control-side-pocket-shaping-yoga-"
               "ultrasculpt-slight-flare-leggings-10-642")
URLS = {
    "collection_flare_leggings": "https://celestelamour.com/collections/flare-leggings?no_popup=1",
    "collection_buy_3_for_99": "https://celestelamour.com/collections/buy-3-for-99?no_popup=1",
    "collection_offer_volume_break": "https://celestelamour.com/collections/offer-volume-break?no_popup=1",
}

def get(u):
    req = urllib.request.Request(u, headers={"User-Agent": UA, "Accept": "text/html"})
    with urllib.request.urlopen(req, timeout=90) as r:
        return r.read().decode("utf-8", "replace")

res = {}
for name, u in URLS.items():
    try:
        html = get(u)
    except Exception as e:
        res[name] = {"error": str(e)[:200]}
        print("==", name, "ERROR", str(e)[:120])
        continue
    flat = re.sub(r"\s+", " ", html)
    # the card markup around the bootcut link
    cards = []
    for m in re.finditer(re.escape(BOOT_HANDLE), flat):
        seg = flat[max(0, m.start() - 1400):m.start() + 1400]
        promos = re.findall(r"(Buy 2,? Get 1 Free|Buy 4 Get 2 Free|Buy 2, 10% Off \| Buy 3, 20% Off|"
                            r"Mix &(?:amp;)? Match: 3 For \$99|3 [Ff]or \$?99)", seg)
        if promos:
            cards.append({"promos": sorted(set(promos))})
    res[name] = {"url": u, "bytes": len(html),
                 "bootcut_card_occurrences": len(re.findall(re.escape(BOOT_HANDLE), flat)),
                 "promo_strings_near_bootcut_card": cards[:6],
                 "page_level_3for99": sorted(set(re.findall(r"3 [Ff]or \$?99", flat)))[:4],
                 "page_level_b2g1f": sorted(set(re.findall(r"Buy 2,? Get 1 [Ff]ree", flat)))[:4],
                 "page_level_volume": sorted(set(re.findall(r"Buy 2, 10% Off \| Buy 3, 20% Off", flat)))[:2],
                 "collection_title": (re.search(r"<title>([^<]{0,120})</title>", html) or [None, None])[1]}
    print("==", name, "| bootcut cards:", res[name]["bootcut_card_occurrences"],
          "| near-card promos:", [c["promos"] for c in cards[:3]])
    print("   title:", res[name]["collection_title"])
    print("   page 3for99:", res[name]["page_level_3for99"], "| volume:", res[name]["page_level_volume"])

with open(os.path.join(OUT, "probe_card_surfaces.json"), "w", encoding="utf-8") as f:
    json.dump(res, f, indent=1, ensure_ascii=False)
print("WROTE probe_card_surfaces.json")
