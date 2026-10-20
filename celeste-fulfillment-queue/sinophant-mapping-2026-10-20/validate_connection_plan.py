"""Verify the exact import allocation and SKU-only live change against saved evidence."""
from pathlib import Path
from html.parser import HTMLParser
from urllib.parse import urlparse, unquote
import csv
import json
import re
import subprocess

ROOT = Path(__file__).resolve().parent
WORK = ROOT / "connection-work"
load = lambda p: json.loads((ROOT / p).read_text(encoding="utf-8-sig"))
rows = load("connection-work/mapping-plan.json")
before = load("connection-work/shopify-before-sku-write.json")["data"]["product"]
after = load("connection-work/shopify-after-sku-write.json")["data"]["product"]
assert len(rows) == len({r["shopify_variant_id"] for r in rows}) == 96
assert len({r["shopify_sku"] for r in rows}) == 96
assert all(r["shopify_sku"] and r["selected_asin"] for r in rows)
assert {r["shopify_variant_id"] for r in rows} == {v["id"].split("/")[-1] for v in after["variants"]["nodes"]}
assert all(r["supplier_length"] == "Full Length" and r["autods_status"] == "NOT SAVED" for r in rows)
for row in rows:
    counterpart = [r for r in rows if (r["store_color"], r["store_size"]) == (row["store_color"], row["store_size"])]
    assert len(counterpart) == 2 and len({r["selected_asin"] for r in counterpart}) == 1
    if row["supplier_brand"] != "SINOPHANT":
        source = load(row["source_evidence"])
        assert re.search(r"/dp/([A-Z0-9]{10})", source["url"]).group(1) == row["selected_asin"]
        labels = {h["label"] for h in source["headers"]}
        assert f"Selected Size is {row['supplier_size']}. Tap to collapse." in labels
        assert f"Selected Color is {row['supplier_color']}. Tap to collapse." in labels
        if row["supplier_brand"] == "SUNCLOVE":
            assert "Selected Team Name is Full Length Two Pocket. Tap to collapse." in labels
        else:
            assert 'with Pockets 27"' in source["title"]
    if row["store_color"] == "Evening Red":
        assert row["supplier_color"] in ("Burgundy", "Deep Burgundy")
    if row["store_color"] == "Carbon":
        assert row["supplier_color"] in ("Navy", "Navy Blue")
    if row["store_size"] in ("2XL", "3XL", "4XL"):
        assert row["supplier_size"] == {"2XL": "X-Large Plus", "3XL": "XX-Large Plus", "4XL": "4X-Large Plus"}[row["store_size"]]

with (WORK / "autods-connect-DRAFT-DO-NOT-UPLOAD.csv").open(encoding="utf-8-sig", newline="") as f:
    reader = csv.DictReader(f)
    assert reader.fieldnames == ["BuyId", "ProductId", "Supplier", "SupplierRegion", "VariantSKU"]
    imported = list(reader)
assert len(imported) == 96
assert {(r["BuyId"], r["VariantSKU"]) for r in imported} == {(r["selected_asin"], r["shopify_sku"]) for r in rows}
assert all(r["ProductId"] == "8021469331507" and r["Supplier"] == "Amazon" and r["SupplierRegion"] == "US" for r in imported)

before_rows = {v["id"]: v for v in before["variants"]["nodes"]}
changed = []
for variant in after["variants"]["nodes"]:
    old = before_rows[variant["id"]]
    for key in variant:
        if old[key] != variant[key]:
            assert key == "sku" and not old[key] and variant[key]
            changed.append(variant["id"])
assert len(changed) == 24
for key in before:
    if key not in ("updatedAt", "variants"):
        assert before[key] == after[key]

class Page(HTMLParser):
    def __init__(self):
        super().__init__()
        self.ids, self.links, self.scripts = set(), [], []
        self.in_script = False
    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if attrs.get("id"):
            self.ids.add(attrs["id"])
        for key in ("href", "src"):
            if attrs.get(key):
                self.links.append(attrs[key])
        self.in_script = self.in_script or tag == "script"
    def handle_endtag(self, tag):
        if tag == "script":
            self.in_script = False
    def handle_data(self, data):
        if self.in_script:
            self.scripts.append(data)

page = Page()
page.feed((ROOT / "index.html").read_text(encoding="utf-8"))
checked = 0
for link in page.links:
    url = urlparse(link)
    if url.scheme or "${" in link:
        continue
    if url.path:
        assert (ROOT / unquote(url.path)).exists(), link
    elif url.fragment:
        assert url.fragment in page.ids, link
    checked += 1
script = WORK / "report-script-validation.js"
script.write_text("\n".join(page.scripts), encoding="utf-8")
subprocess.run(["C:/Program Files/nodejs/node.exe", "--check", str(script)], check=True, capture_output=True)
receipt = {"status": "PASS", "variants": 96, "unique_supplier_children": len({r["selected_asin"] for r in rows}),
           "csv_rows": 96, "sku_changes_only": 24, "local_links_checked": checked,
           "javascript_syntax": "PASS", "saved_autods_connections": 0}
(WORK / "validation.json").write_text(json.dumps(receipt, indent=2), encoding="utf-8")
print(json.dumps(receipt, indent=2))
