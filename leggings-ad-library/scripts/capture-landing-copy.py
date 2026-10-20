"""Read-only, bot-tagged capture for the landing-page copy review."""
from pathlib import Path
from datetime import datetime, timezone
import hashlib, json, sys, urllib.request
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / ".audit/python-deps"))
from bs4 import BeautifulSoup

OUT = Path(__file__).resolve().parents[1] / ".audit/landing-copy"
OUT.mkdir(parents=True, exist_ok=True)
BASE = "https://celestelamour.com"
HANDLE = "ultrasculpt-high-waisted-tummy-control-leggings-v3-0"
UA = "Mozilla/5.0 (compatible; CelesteQAbot/1.0; +https://celestelamour.com/robots.txt)"
URLS = {
    "product": f"{BASE}/products/{HANDLE}?variant=45111678894131",
    "product-data": f"{BASE}/products/{HANDLE}.js",
    "shipping": f"{BASE}/policies/shipping-policy",
    "returns": f"{BASE}/policies/refund-policy",
}
receipt = {"capturedAt": datetime.now(timezone.utc).isoformat(), "userAgent": UA, "pages": []}
for name, url in URLS.items():
    try:
        req = urllib.request.Request(url, headers={"User-Agent": UA})
        with urllib.request.urlopen(req, timeout=70) as response:
            raw = response.read()
            final = response.url
            status = response.status
        (OUT / f"{name}.{'json' if name == 'product-data' else 'html'}").write_bytes(raw)
        record = {"name": name, "requestedUrl": url, "finalUrl": final, "status": status,
                  "sha256": hashlib.sha256(raw).hexdigest(), "bytes": len(raw)}
        if name != "product-data":
            soup = BeautifulSoup(raw, "html.parser")
            for el in soup(["script", "style", "noscript", "svg"]):
                el.decompose()
            main = soup.find("main") or soup
            (OUT / f"{name}-text.txt").write_text(main.get_text("\n", strip=True), encoding="utf-8")
            sections = []
            for el in main.select("[id^='shopify-section-']"):
                sections.append({"id": el.get("id"), "headings": [h.get_text(" ", strip=True) for h in el.select("h1,h2,h3,h4")],
                                 "text": el.get_text("\n", strip=True)})
            (OUT / f"{name}-sections.json").write_text(json.dumps(sections, ensure_ascii=False, indent=2), encoding="utf-8")
            record["sectionCount"] = len(sections)
        receipt["pages"].append(record)
        print(json.dumps(record))
    except Exception as exc:
        receipt["pages"].append({"name": name, "requestedUrl": url, "error": str(exc)})
        print(name, str(exc))
(OUT / "capture-receipt.json").write_text(json.dumps(receipt, indent=2), encoding="utf-8")
