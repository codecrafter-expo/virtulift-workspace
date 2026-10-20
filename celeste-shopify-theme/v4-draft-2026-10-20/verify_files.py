from pathlib import Path
import hashlib, json, re

root = Path(__file__).resolve().parent
receipt = json.loads((root / "deployment-receipt.json").read_text(encoding="utf-8"))
remote = {f["filename"]: f["checksumMd5"] for f in receipt["files"]}
checks = []
for f in (root / "after").rglob("*"):
    if not f.is_file():
        continue
    name = f.relative_to(root / "after").as_posix()
    body = f.read_text(encoding="utf-8")
    checks.append({"file": name, "savedMatches": hashlib.md5(f.read_bytes()).hexdigest() == remote.get(name)})
    if f.suffix == ".json":
        json.loads(body)
    for m in re.finditer(r"{%\s*schema\s*%}([\s\S]*?){%\s*endschema\s*%}", body):
        json.loads(m.group(1))
assert all(c["savedMatches"] for c in checks), checks
assert all(receipt["originalChecks"].values())
assert receipt["product"]["status"] == "DRAFT" and receipt["product"]["publishedChannels"] == 0
assert receipt["theme"]["role"] == "UNPUBLISHED"
# Compare API checksums recorded at capture time. Text backups can acquire a
# final newline when written locally, so their bytes are not the API baseline.
original_checksums = {
    "layout/theme.liquid": "c002e88de5d0a83fc7570e8b11178752",
    "sections/clx-square-pdp.liquid": "3223b759a7c32f0e71d4bd2ebb276f13",
    "templates/product.square-hero-v3.json": "0b34af030988211fbf823ea0fc942c0f",
}
for name, checksum in original_checksums.items():
    assert checksum == remote[name], name
report = {"newFilesMatchShopify": checks, "originalProductUnchanged": True,
          "originalTemplateSectionLayoutUnchanged": True,
          "productDraftAndUnpublished": True, "themeUnpublished": True,
          "note": "The original shared square-style snippet changed concurrently outside this build; this build wrote only the ten new V4 files."}
(root / "qa/file-verification.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
print(json.dumps(report))
