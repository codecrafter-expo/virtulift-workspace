"""Validate the review's integrity without touching any live service."""
from pathlib import Path
from html.parser import HTMLParser
from urllib.parse import unquote, urlparse
from datetime import datetime, timezone
import json
import subprocess

ROOT = Path(__file__).resolve().parent
load = lambda filename: json.loads((ROOT / filename).read_text(encoding="utf-8-sig"))
rows = load("variant-matrix-REVIEW-ONLY.json")
before = load("shopify-admin-before.json")["data"]["product"]
after = load("shopify-admin-after.json")["data"]["product"]
assert before == after, "The compared Shopify product fields changed."
assert len(rows) == len({r["shopify_variant_id"] for r in rows}) == 96
assert {r["shopify_variant_id"] for r in rows} == {
    v["id"].rsplit("/", 1)[-1] for v in before["variants"]["nodes"]
}
assert all(r["autods_status"] == "NOT SAVED" for r in rows)
assert all(r["supplier_length"] == "Full Length" for r in rows)
assert {r["store_length"] for r in rows} == {"7/8 Length", "Full Length"}
missing = [r for r in rows if not r["candidate_asin_NOT_SAVED"]]
assert len(missing) == 20
assert all(r["store_size"] in ("3XL", "4XL") and r["store_color"] != "Black" for r in missing)
assert all(r["candidate_asin_NOT_SAVED"] != "B0F6CKKYFQ" for r in rows), "Capri fallback must never enter the matrix."
assert all(r["supplier_color_candidate"] == "Plum Purple" for r in rows if r["store_color"] == "Evening Red")

class ReportParser(HTMLParser):
    def __init__(self):
        super().__init__()
        self.links, self.ids, self.scripts = [], set(), []
        self.in_script = False

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if attrs.get("id"):
            self.ids.add(attrs["id"])
        for key in ("href", "src"):
            if attrs.get(key):
                self.links.append(attrs[key])
        if tag == "script":
            self.in_script = True

    def handle_endtag(self, tag):
        if tag == "script":
            self.in_script = False

    def handle_data(self, data):
        if self.in_script:
            self.scripts.append(data)

parser = ReportParser()
parser.feed((ROOT / "index.html").read_text(encoding="utf-8"))
checked_links = 0
for url in parser.links:
    parsed = urlparse(url)
    if parsed.scheme:
        continue
    if url.startswith("#"):
        assert url[1:] in parser.ids, url
    elif parsed.path != "validation.json":
        assert (ROOT / unquote(parsed.path)).is_file(), url
    checked_links += 1
subprocess.run(
    [r"C:\Program Files\nodejs\node.exe", "--check"],
    input="\n".join(parser.scripts), text=True, check=True, capture_output=True
)
receipt = {
    "checkedAt": datetime.now(timezone.utc).isoformat(),
    "matrixRows": 96,
    "uniqueShopifyVariantIds": 96,
    "missingNominalSupplierCombinations": 20,
    "savedMappings": 0,
    "allComparedShopifyFieldsUnchanged": True,
    "bothLengthOptionsTargetFullLength": True,
    "capriFallbackExcluded": True,
    "localLinksAndAnchorsChecked": checked_links,
    "inlineJavaScriptSyntax": "PASS",
    "browserRendering": "NOT TESTED - local file URL blocked by browser policy",
}
(ROOT / "validation.json").write_text(json.dumps(receipt, indent=2), encoding="utf-8")
print(json.dumps(receipt, indent=2))
