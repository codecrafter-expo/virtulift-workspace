"""Probe halara.com for the fit matrix of the straight UltraSculpt 7/8 + Full legging.
halara.com is not a Celeste host, so no CelesteQAbot tag applies (global instruction)."""
import json, os, sys, urllib.request, urllib.parse, gzip, io

UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) "
      "Chrome/141.0.0.0 Safari/537.36")
OUT = os.path.dirname(os.path.abspath(__file__))


def get(url, hdr=None):
    h = {"User-Agent": UA, "Accept": "application/json, text/plain, */*",
         "Accept-Language": "en-US,en;q=0.9", "Accept-Encoding": "gzip"}
    if hdr:
        h.update(hdr)
    req = urllib.request.Request(url, headers=h)
    with urllib.request.urlopen(req, timeout=40) as r:
        raw = r.read()
        if r.headers.get("Content-Encoding") == "gzip":
            raw = gzip.decompress(raw)
        return r.status, raw.decode("utf-8", "replace")


def unwrap(txt):
    """api-proxy double-wraps: body.data.data holds the chart."""
    try:
        j = json.loads(txt)
    except Exception:
        return None
    d = j.get("data") if isinstance(j, dict) else None
    if isinstance(d, dict) and "data" in d:
        return d["data"]
    return d


def main():
    res = {"_source": "halara.com, direct API. No CelesteQAbot tag: not a Celeste host.", "probes": []}
    # 1. search for the straight UltraSculpt legging
    for term in ["UltraSculpt Side Pocket Shaping Yoga Leggings",
                 "UltraSculpt Leggings",
                 "High Waisted Tummy Control Side Pocket Shaping Yoga UltraSculpt Leggings"]:
        for tmpl in [
            "https://api-proxy.halara.com/mall-goods-rest/api/v1/search/goods?keyword=%s&pageNum=1&pageSize=20",
            "https://api-proxy.halara.com/mall-search-rest/api/v1/search?keyword=%s&pageNum=1&pageSize=20",
        ]:
            u = tmpl % urllib.parse.quote(term)
            try:
                st, txt = get(u)
            except Exception as e:
                res["probes"].append({"url": u, "error": repr(e)[:200]})
                continue
            res["probes"].append({"url": u, "status": st, "head": txt[:600]})
    with open(os.path.join(OUT, "_probe_halara.json"), "w", encoding="utf-8") as f:
        json.dump(res, f, indent=1, ensure_ascii=False)
    print(json.dumps(res, indent=1, ensure_ascii=False)[:4000])


if __name__ == "__main__":
    main()
