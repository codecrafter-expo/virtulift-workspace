"""Find the Halara source for Celeste's FLARE legging (celeste-high-waisted-back-pocket-flare-yoga-leggings)
so the clone-fix tool can offer real numbers instead of the plus product's. halara.com: no QA tag."""
import json, os, gzip, urllib.request, urllib.parse

OUT = os.path.dirname(os.path.abspath(__file__))
UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) "
      "Chrome/141.0.0.0 Safari/537.36")


def get(u):
    req = urllib.request.Request(u, headers={"User-Agent": UA, "Accept": "application/json",
                                             "Accept-Encoding": "gzip", "Origin": "https://www.halara.com",
                                             "Referer": "https://www.halara.com/"})
    with urllib.request.urlopen(req, timeout=40) as r:
        raw = r.read()
        if r.headers.get("Content-Encoding") == "gzip":
            raw = gzip.decompress(raw)
        return json.loads(raw.decode("utf-8", "replace"))


def unwrap(j):
    d = j.get("data") if isinstance(j, dict) else None
    if isinstance(d, dict) and "data" in d:
        return d["data"]
    return d


res = {"_source": "halara.com 2026-10-08, no QA UA (not a Celeste host)", "candidates": [], "errors": []}
for spu in (303582, 163228):
    for ep in ("rec/similarstyles", "rec/moretolove"):
        u = ("https://api-proxy.halara.com/mall-goods-rest/api/v1/%s?spuId=%d&pageNum=1&pageSize=50" % (ep, spu))
        try:
            d = unwrap(get(u))
        except Exception as e:
            res["errors"].append({"url": u, "error": repr(e)[:160]})
            continue
        lst = None
        if isinstance(d, dict):
            for k in ("list", "records", "goodsList", "content", "items", "data"):
                if isinstance(d.get(k), list):
                    lst = d[k]
                    break
        elif isinstance(d, list):
            lst = d
        for g in (lst or []):
            if not isinstance(g, dict):
                continue
            name = g.get("productName") or g.get("goodsName") or g.get("title") or ""
            if "flare" in name.lower() or "bootcut" in name.lower() or "wide leg" in name.lower():
                res["candidates"].append({"from": u, "productId": g.get("productId") or g.get("spuId"),
                                          "name": name, "url": g.get("productUrl") or g.get("seoUrl") or g.get("url")})
with open(os.path.join(OUT, "_probe_halara6.json"), "w", encoding="utf-8") as f:
    json.dump(res, f, indent=1, ensure_ascii=False)
print(json.dumps(res, indent=1, ensure_ascii=False)[:4000])
