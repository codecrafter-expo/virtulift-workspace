"""Cached, polite fetcher for TC public product JSON (.js / .json). Read-only GETs; every response is cached
under audit/data/gallery/raw/ so a handle is never fetched twice."""
import json, os, sys, time, urllib.request, urllib.error
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RAW = os.path.join(ROOT, "data", "gallery", "raw")
os.makedirs(RAW, exist_ok=True)
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/141.0.0.0 Safari/537.36"
BASE = "https://www.trueclassictees.com"

def get(path, kind="js", force=False):
    """path = product handle (kind js|json) or a full path starting with '/'."""
    if path.startswith("/"):
        url = BASE + path; fn = path.strip("/").replace("/", "__").replace("?", "_").replace("&", "_").replace("=", "-")
    else:
        url = "%s/products/%s.%s" % (BASE, path, kind); fn = "%s.%s" % (path, kind)
    fp = os.path.join(RAW, fn + ("" if fn.endswith(".json") else ".json"))
    if os.path.exists(fp) and not force:
        with open(fp, encoding="utf-8") as f:
            return json.load(f)
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "application/json"})
    for attempt in range(3):
        try:
            with urllib.request.urlopen(req, timeout=30) as r:
                data = json.loads(r.read().decode("utf-8"))
            break
        except urllib.error.HTTPError as e:
            if e.code == 404:
                data = {"_error": 404, "_url": url}; break
            if e.code == 429:
                time.sleep(5 * (attempt + 1)); continue
            raise
    with open(fp, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=1, ensure_ascii=False)
    time.sleep(0.6)
    return data

if __name__ == "__main__":
    for h in sys.argv[1:]:
        d = get(h)
        if "_error" in d:
            print(h, "ERR", d); continue
        print(h, "| id", d.get("id"), "| title", d.get("title"), "| media", len(d.get("media", [])), "| variants", len(d.get("variants", [])),
              "| options", [o.get("name") if isinstance(o, dict) else o for o in d.get("options", [])])
