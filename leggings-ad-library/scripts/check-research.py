"""Validate the generated research mirror and write a machine-readable QA receipt.

Usage: python scripts/check-research.py [--root PATH]
The command performs local reads only, apart from its .audit QA output. It does
not fetch source sites, build the mirror, change evidence, or deploy anything.
"""
from __future__ import annotations

import argparse
from collections import Counter
from datetime import datetime, timezone
import hashlib
from html.parser import HTMLParser
import json
from pathlib import Path, PurePosixPath
import re
from urllib.parse import unquote, urlsplit


# Regression floors from the initial mirrored snapshot. Added evidence is valid
# when the current manifest, archive index and physical files agree.
MIN_REVIEWS = 725
MIN_IMAGES = 682
MIN_SOURCE_HTML = 7
IMAGE_SUFFIXES = {".jpg", ".jpeg", ".png", ".webp", ".gif", ".svg"}
SHA256 = re.compile(r"^[0-9a-f]{64}$")
LOCAL_MACHINE = re.compile(r"file://|[Cc]:[/\\]+Users[/\\]+", re.I)
IGNORED_SCHEMES = {"http", "https", "mailto", "tel", "data", "blob"}
TEXT_SUFFIXES = {".html", ".json", ".jsonl", ".md", ".csv", ".txt", ".py", ".mjs", ".js", ".css"}


class LinkParser(HTMLParser):
    """HTMLParser does not reinterpret JavaScript strings as actual elements."""

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.links: list[dict] = []

    def handle_starttag(self, tag, attrs):
        for name, value in attrs:
            if name in {"href", "src"} and value is not None:
                self.links.append({"tag": tag, "attribute": name, "value": value,
                                   "line": self.getpos()[0]})

    handle_startendtag = handle_starttag


def digest(path: Path) -> str:
    result = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            result.update(chunk)
    return result.hexdigest()


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[1])
    args = parser.parse_args()
    root = args.root.resolve()
    mirror = root / "research"
    workspace = mirror / "workspace"
    failures: list[dict] = []
    warnings: list[dict] = []
    checks = Counter()
    parsed_json: dict[Path, object] = {}
    manifest_review_count = None

    def fail(code, path, detail):
        failures.append({"code": code, "path": str(path), "detail": detail})

    def safe_path(base: Path, rel, context: str):
        if not isinstance(rel, str) or not rel or "\\" in rel:
            fail("invalid_manifest_path", context, "Expected a nonempty POSIX relative path.")
            return None
        pp = PurePosixPath(rel)
        if pp.is_absolute() or ".." in pp.parts or re.match(r"^[A-Za-z]:", rel):
            fail("unsafe_manifest_path", context, "Path must stay within its documented root.")
            return None
        result = (base / rel).resolve()
        if not result.is_relative_to(base.resolve()):
            fail("escaped_manifest_path", context, "Resolved path escapes its documented root.")
            return None
        return result

    def read_json(path: Path):
        if path in parsed_json:
            return parsed_json[path]
        try:
            value = json.loads(path.read_text(encoding="utf-8-sig"))
            parsed_json[path] = value
            return value
        except (OSError, UnicodeError, json.JSONDecodeError) as exc:
            fail("json_unreadable", path.relative_to(root) if path.is_relative_to(root) else path.name,
                 f"{type(exc).__name__}: {exc}")
            return None

    def verify_rows(rows, base, scope):
        if not isinstance(rows, list):
            fail("manifest_files_invalid", scope, "files must be an array.")
            return set()
        seen = set()
        for row in rows:
            if not isinstance(row, dict):
                fail("manifest_row_invalid", scope, "File row is not an object.")
                continue
            rel = row.get("path")
            target = safe_path(base, rel, scope)
            if target is None:
                continue
            if rel in seen:
                fail("duplicate_manifest_path", rel, scope)
            seen.add(rel)
            expected = row.get("sha256", "")
            if not isinstance(expected, str) or not SHA256.fullmatch(expected):
                fail("invalid_sha256", rel, scope)
            if not target.is_file():
                fail("manifest_file_missing", rel, scope)
                continue
            checks[scope + "_files"] += 1
            actual = digest(target)
            if expected != actual:
                fail("sha256_mismatch", rel, scope + ": file differs from its manifest.")
            if "bytes" in row and row["bytes"] != target.stat().st_size:
                fail("byte_count_mismatch", rel, scope)
            if scope == "source_manifest":
                source_hash = row.get("sourceSha256", "")
                if not isinstance(source_hash, str) or not SHA256.fullmatch(source_hash):
                    fail("invalid_source_sha256", rel, "Missing or malformed source provenance hash.")
        return seen

    manifest = read_json(mirror / "manifest.json")
    receipt = read_json(root / "data/research-import.json")
    if isinstance(manifest, dict):
        entries = manifest.get("files")
        source_paths = verify_rows(entries, workspace, "source_manifest")
        generated_workspace_paths = {"review-archive/hosted-review-bodies.json"}
        actual_workspace_paths = {p.relative_to(workspace).as_posix()
                                  for p in workspace.rglob("*") if p.is_file()}
        for rel in sorted(actual_workspace_paths - source_paths - generated_workspace_paths):
            fail("unexpected_workspace_file", rel, "File is neither source-manifest evidence nor an expected generated workspace file.")
        checks["workspace_source_files"] = len(actual_workspace_paths - generated_workspace_paths)
        kinds = Counter(row.get("kind") for row in entries if isinstance(row, dict)) if isinstance(entries, list) else Counter()
        counts = manifest.get("counts", {})
        manifest_review_count = counts.get("reviews")
        if type(manifest_review_count) is not int or manifest_review_count < MIN_REVIEWS:
            fail("review_inventory_below_floor", "research/manifest.json", f"Expected at least {MIN_REVIEWS} captured reviews; reported {manifest_review_count!r}.")
        for name, actual in [("files", len(source_paths)), ("images", kinds["image"]), ("html", kinds["page"])]:
            checks["manifest_" + name] = actual
            if counts.get(name) != actual:
                fail("manifest_count_mismatch", "research/manifest.json", f"{name}: reported {counts.get(name)!r}, counted {actual}.")
        actual_images = sum(Path(rel).suffix.lower() in IMAGE_SUFFIXES for rel in actual_workspace_paths)
        actual_html = sum(Path(rel).suffix.lower() == ".html" for rel in actual_workspace_paths)
        checks["workspace_images"] = actual_images
        checks["workspace_html"] = actual_html
        for name, actual in [("files", checks["workspace_source_files"]), ("images", actual_images), ("html", actual_html)]:
            if counts.get(name) != actual:
                fail("workspace_count_mismatch", "research/manifest.json", f"{name}: reported {counts.get(name)!r}, found {actual} physical source files.")
        if kinds["image"] < MIN_IMAGES:
            fail("image_inventory_below_floor", "research/manifest.json", f"Expected at least {MIN_IMAGES} preserved source images; found {kinds['image']}.")
        if kinds["page"] < MIN_SOURCE_HTML:
            fail("html_inventory_below_floor", "research/manifest.json", f"Expected at least {MIN_SOURCE_HTML} original HTML pages; found {kinds['page']}.")
        for section in manifest.get("sections", []):
            for item in section.get("items", []):
                rel = item.get("path")
                target = safe_path(workspace, rel, "curated section")
                checks["curated_links"] += 1
                if target is not None and (not target.is_file() or rel not in source_paths):
                    fail("curated_link_missing", rel, f"Section: {section.get('id', 'unknown')}.")
    elif manifest is not None:
        fail("manifest_invalid", "research/manifest.json", "Manifest must be an object.")

    if isinstance(receipt, dict):
        imported_paths = verify_rows(receipt.get("files"), root, "import_receipt")
        actual_paths = {p.relative_to(root).as_posix() for p in mirror.rglob("*") if p.is_file()}
        for rel in sorted(actual_paths - imported_paths):
            fail("hosted_file_not_in_receipt", rel, "Every hosted file needs a hash receipt.")
        for rel in sorted(imported_paths):
            if not rel.startswith("research/"):
                fail("receipt_outside_mirror", rel, "Import receipt may only cover research/ files.")
    elif receipt is not None:
        fail("receipt_invalid", "data/research-import.json", "Import receipt must be an object.")

    for path in sorted(mirror.rglob("*")):
        if not path.is_file():
            continue
        rel = path.relative_to(root).as_posix()
        if path.suffix.lower() == ".json":
            read_json(path)
            checks["json_files"] += 1
        if path.suffix.lower() not in TEXT_SUFFIXES:
            continue
        try:
            text = path.read_text(encoding="utf-8-sig")
        except (OSError, UnicodeError) as exc:
            fail("text_unreadable", rel, type(exc).__name__)
            continue
        if path.suffix.lower() == ".jsonl":
            for n, line in enumerate(text.splitlines(), 1):
                if not line.strip():
                    continue
                try:
                    json.loads(line)
                except json.JSONDecodeError as exc:
                    fail("jsonl_invalid", rel, f"Line {n}: {exc.msg}")
        matches = LOCAL_MACHINE.findall(text)
        if matches:
            warnings.append({"code": "textual_local_path_reference", "path": rel,
                             "count": len(matches), "detail": "Text or source receipt contains a local path; inspect provenance sanitation. Not necessarily a clickable link."})
        if path.suffix.lower() != ".html":
            continue
        hp = LinkParser()
        try:
            hp.feed(text)
        except Exception as exc:
            fail("html_parse_error", rel, type(exc).__name__)
            continue
        checks["html_files"] += 1
        for link in hp.links:
            value = link["value"].strip()
            if LOCAL_MACHINE.search(value):
                fail("local_machine_html_attribute", rel, f"{link['attribute']} at line {link['line']} points to a local machine path.")
                continue
            if not value or value.startswith("#"):
                continue
            # Literal interpolation placeholders are templates, not static URLs.
            if any(marker in value for marker in ("${", "{{", "<%", "'+", '"+')):
                checks["template_links_skipped"] += 1
                continue
            try:
                u = urlsplit(value)
            except ValueError:
                fail("html_url_invalid", rel, f"Malformed attribute at line {link['line']}.")
                continue
            if u.scheme.lower() in IGNORED_SCHEMES or u.netloc:
                continue
            if u.scheme:
                fail("unsupported_html_url_scheme", rel, f"Scheme {u.scheme!r} at line {link['line']}.")
                continue
            decoded = unquote(u.path)
            if not decoded:
                continue
            target = (root / decoded.lstrip("/")) if decoded.startswith("/") else (path.parent / decoded)
            target = target.resolve()
            checks["static_local_html_links"] += 1
            if not target.is_relative_to(root):
                fail("html_link_escapes_project", rel, f"Attribute at line {link['line']} escapes the project.")
            elif not target.is_file() and not (target.is_dir() and (target / "index.html").is_file()):
                fail("html_link_missing", rel, f"{link['attribute']}={value!r} at line {link['line']}.")

    body_path = workspace / "review-archive/hosted-review-bodies.json"
    bodies = read_json(body_path)
    archive_path = workspace / "review-archive/review-index.json"
    archive = read_json(archive_path)
    archive_ids = None
    if isinstance(archive, dict):
        records = archive.get("reviews")
        if isinstance(records, list):
            archive_ids = [row.get("reviewId") for row in records if isinstance(row, dict)]
            archive_count = archive.get("uniqueReviewsArchived")
            checks["archive_review_ids"] = len(archive_ids)
            if (len(archive_ids) != len(records) or len(set(archive_ids)) != len(records)
                    or any(not isinstance(x, str) or not x for x in archive_ids)):
                fail("archive_review_ids_invalid", archive_path.relative_to(root), "Every archive-index row must have a unique nonempty review ID.")
            if archive_count != len(records) or archive_count != manifest_review_count:
                fail("archive_review_count_mismatch", archive_path.relative_to(root), f"Index reports {archive_count!r}, lists {len(records)} rows; manifest reports {manifest_review_count!r}.")
        else:
            fail("archive_review_rows_invalid", archive_path.relative_to(root), "reviews must be an array.")
    elif archive is not None:
        fail("archive_index_invalid", archive_path.relative_to(root), "Expected an object.")
    if isinstance(bodies, list):
        ids = [row.get("reviewId") for row in bodies if isinstance(row, dict)]
        checks["hosted_review_bodies"] = len(bodies)
        if (len(bodies) != manifest_review_count or len(bodies) < MIN_REVIEWS
                or len(ids) != len(bodies) or len(set(ids)) != len(bodies)
                or any(not isinstance(x, str) or not x for x in ids)):
            fail("hosted_review_count_mismatch", body_path.relative_to(root), f"Manifest expects {manifest_review_count!r} unique review entries (minimum {MIN_REVIEWS}); found {len(bodies)} rows / {len(set(ids))} unique IDs.")
        expected_ids = {p.stem for p in (workspace / "review-archive/reviews").glob("*.json")}
        checks["review_record_files"] = len(expected_ids)
        if set(ids) != expected_ids:
            fail("hosted_review_ids_mismatch", body_path.relative_to(root), f"Missing {len(expected_ids - set(ids))}; unexpected {len(set(ids) - expected_ids)}.")
        if archive_ids is not None and set(archive_ids) != set(ids):
            fail("archive_hosted_review_ids_mismatch", body_path.relative_to(root), f"Missing {len(set(archive_ids) - set(ids))} archive IDs; unexpected {len(set(ids) - set(archive_ids))} hosted IDs.")
        missing_body = [r.get("reviewId") for r in bodies if isinstance(r, dict) and not isinstance(r.get("bodyText"), str)]
        if missing_body:
            fail("hosted_review_body_missing", body_path.relative_to(root), f"{len(missing_body)} rows lack a string bodyText.")
    elif bodies is not None:
        fail("hosted_review_bodies_invalid", body_path.relative_to(root), "Expected an array.")
    reader_path = workspace / "review-archive/review-browser.html"
    if reader_path.is_file():
        reader = reader_path.read_text(encoding="utf-8-sig")
        auto_loader = bool(re.search(r"\bfetch\(\s*['\"][^'\"]*hosted-review-bodies\.json['\"]", reader))
        if not auto_loader or "localRecords.set" not in reader:
            fail("review_auto_loader_missing", reader_path.relative_to(root), "Reader must automatically fetch and register hosted full review bodies.")
        if "connect-src 'none'" in reader:
            fail("review_csp_blocks_loader", reader_path.relative_to(root), "CSP still blocks hosted archive loading.")
        checks["review_auto_loader"] = int(auto_loader)
    else:
        fail("review_reader_missing", reader_path.relative_to(root), "Hosted reader is absent.")

    result = {"status": "pass" if not failures else "fail", "checkedAt": datetime.now(timezone.utc).isoformat(),
              "scope": "generated research mirror; local static integrity checks, not a browser or production-deployment check",
              "checks": dict(checks), "failureCount": len(failures), "warningCount": len(warnings),
              "failures": failures, "warnings": warnings}
    output = root / ".audit/research-mirror/qa.json"
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"status": result["status"], "checks": dict(checks), "failures": len(failures),
                      "warnings": len(warnings), "report": str(output)}))
    return 0 if not failures else 1


if __name__ == "__main__":
    raise SystemExit(main())
