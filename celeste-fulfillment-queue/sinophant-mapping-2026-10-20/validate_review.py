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
backups = [r for r in rows if r["backup_candidate_asin_NOT_SAVED"]]
assert len(backups) == 12
assert {r["store_color"] for r in backups} == {"Hot Fudge", "Volcanic Ash", "Grass Grey Green"}
assert all(not r["candidate_asin_NOT_SAVED"] and r["store_size"] in ("3XL", "4XL") for r in backups)
unresolved = [r for r in missing if not r["backup_candidate_asin_NOT_SAVED"]]
assert len(unresolved) == 8
assert {r["store_color"] for r in unresolved} == {"Carbon", "Evening Red"}
catalog = load("additional-suppliers/verified-children.json")
assert len(catalog) == 6
assert {r["backup_candidate_asin_NOT_SAVED"] for r in backups} == {c["asin"] for c in catalog} == {
    "B0D9NJW9BW", "B0D9NJDCVB", "B0D9NGJG5P", "B0D9NJ214K", "B0F5H4JTH7", "B0F5H6CVWZ"
}
for child in catalog:
    source = load(child["evidence_file"])
    labels = [h["label"] for h in source["headers"]]
    assert f"Selected Color is {child['color']}. Tap to collapse." in labels
    assert f"Selected Size is {child['supplier_size']}. Tap to collapse." in labels
    assert "/dp/" + child["asin"] in source["url"]
    assert source["availability"].strip() == "In Stock"
    assert "with Pockets" in source["title"]
assert all("Leafigure-Brown-3xl" not in c["evidence_file"] for c in catalog)
for filename, expected_style, expected_size in [
    ("backup-3xl-fresh.json", "No Pocket", "3X-Large"),
    ("backup-4xl-fresh.json", "No Pocket", "4X-Large"),
    ("backup-two-pocket-fallback.json", "Two Pocket", "Small-Medium"),
]:
    labels = [h["label"] for h in load(filename)["headers"]]
    assert f"Selected Special Size is {expected_style}. Tap to collapse." in labels
    assert f"Selected Size is {expected_size}. Tap to collapse." in labels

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
    "backupGapsClosed": 0,
    "verifiedPocketedBackupChildren": 6,
    "provisionalBackupRows_NOT_APPROVED": 12,
    "rowsWithoutPrimaryOrBackupProposal": 8,
    "carbonNotCollapsedIntoGrey": True,
    "misleadingLeafigureBrownCaptureExcluded": True,
    "backupStyleAndSizeResetsRecorded": True,
    "allComparedShopifyFieldsUnchanged": True,
    "shopifyComparisonTime": "2026-10-20 04:28 EDT / 08:28 UTC; no new API comparison in supplier follow-up",
    "bothLengthOptionsTargetFullLength": True,
    "capriFallbackExcluded": True,
    "localLinksAndAnchorsChecked": checked_links,
    "inlineJavaScriptSyntax": "PASS",
    "browserRendering": "NOT TESTED - local file URL blocked by browser policy",
}
(ROOT / "validation.json").write_text(json.dumps(receipt, indent=2), encoding="utf-8")
print(json.dumps(receipt, indent=2))
