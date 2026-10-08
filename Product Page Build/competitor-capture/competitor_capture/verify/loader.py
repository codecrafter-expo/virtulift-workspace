"""STEP 0 — resolve TARGET to a set of section items and fetch their blobs.

SOURCE="local": read the OUT_DIR manifest mirror (manifest.json per page).
SOURCE="db":    read the Supabase `sections` table (rebuild_manifest jsonb).

Either way the blob BYTES (html/css/assets/screenshots) live in object storage,
content-addressed; BlobFetcher downloads them once and caches on disk. A missing
referenced blob is returned as None and recorded as a finding by the caller —
never a crash.

TARGET forms: None (all) | "domain" | "domain:page_type" | <section_id int, db only>.
"""

from __future__ import annotations

import json
from pathlib import Path

from ..db import Database
from ..env import require
from ..logging_setup import get_logger
from ..storage import ObjectStorage
from .config import VerifyConfig
from .models import SectionItem
from .targets import parse_target as _parse_target


class BlobFetcher:
    """Downloads + caches content-addressed blobs from object storage."""

    def __init__(self, storage: ObjectStorage, cache_root: Path) -> None:
        self._storage = storage
        self._root = cache_root
        self._mem: dict[str, bytes | None] = {}

    def fetch(self, ref: str | None) -> bytes | None:
        if not ref:
            return None
        if ref in self._mem:
            return self._mem[ref]
        local = self._root / ref
        if local.is_file():
            data = local.read_bytes()
            self._mem[ref] = data
            return data
        data = self._storage.try_download(ref)
        if data is not None:
            local.parent.mkdir(parents=True, exist_ok=True)
            local.write_bytes(data)
        self._mem[ref] = data
        return data

    def local_path(self, ref: str) -> Path:
        """Path where fetch() caches `ref` (used to host assets for rendering)."""
        return self._root / ref


def load_targets(cfg: VerifyConfig) -> tuple[list[SectionItem], BlobFetcher]:
    log = get_logger()
    storage = ObjectStorage(
        require("SUPABASE_URL"), require("SUPABASE_SERVICE_KEY"), cfg.base.storage_bucket
    )
    fetcher = BlobFetcher(storage, Path(cfg.report_dir) / "_blobs")

    if cfg.source == "local":
        items = _load_local(cfg)
    else:
        items = _load_db(cfg)

    log.info("loaded %d section(s) for target=%r via source=%s", len(items), cfg.target, cfg.source)
    if not items:
        raise SystemExit(
            f"No captured sections matched target={cfg.target!r} (source={cfg.source}). "
            f"Run a capture first, or check the target."
        )
    return items, fetcher


# --- local mirror -----------------------------------------------------------
def _load_local(cfg: VerifyConfig) -> list[SectionItem]:
    out_dir = Path(cfg.base.out_dir)
    if not out_dir.is_dir():
        raise SystemExit(f"OUT_DIR not found: {out_dir.resolve()} (nothing captured locally)")

    want_brand, want_type, want_id = _parse_target(cfg.target, allow_id=False)

    items: list[SectionItem] = []
    for manifest_path in sorted(out_dir.glob("*/*/manifest.json")):
        page = json.loads(manifest_path.read_text(encoding="utf-8"))
        brand, page_type, url = page.get("brand", ""), page.get("page_type", ""), page.get("url", "")
        if want_brand and brand != want_brand:
            continue
        if want_type and page_type != want_type:
            continue
        for m in page.get("sections", []):
            key = f"{brand}:{page_type}:{m.get('cap_id', m.get('section_index'))}"
            items.append(SectionItem.from_manifest(m, brand=brand, page_type=page_type, url=url, key=key))
    return items


# --- db ---------------------------------------------------------------------
def _load_db(cfg: VerifyConfig) -> list[SectionItem]:
    db = Database(require("SUPABASE_URL"), require("SUPABASE_SERVICE_KEY"))
    want_brand, want_type, want_id = _parse_target(cfg.target, allow_id=True)

    if want_id is not None:
        row = db.get_section(want_id)
        if not row:
            return []
        page = db.get_page(row["page_id"]) or {}
        brand = db.get_brand(page.get("brand_id", -1)) or {}
        return [_item_from_db_row(row, brand.get("domain", ""), page.get("page_type", ""), page.get("url", ""))]

    brands = (
        [db.get_brand_by_domain(want_brand)] if want_brand else db.get_all_brands()
    )
    items: list[SectionItem] = []
    for b in [b for b in brands if b]:
        pages = db.get_pages(b["id"], want_type)
        by_id = {p["id"]: p for p in pages}
        for row in db.get_sections_by_pages(list(by_id)):
            p = by_id[row["page_id"]]
            items.append(_item_from_db_row(row, b["domain"], p["page_type"], p["url"]))
    return items


def _item_from_db_row(row: dict, brand: str, page_type: str, url: str) -> SectionItem:  # noqa: E302
    # Prefer the rich rebuild_manifest jsonb; fall back to flat columns.
    m = dict(row.get("rebuild_manifest") or {})
    m.setdefault("cap_id", f"sec-{row.get('section_index')}")
    for col in (
        "section_index", "role", "html_ref", "css_computed_ref", "css_authored_ref",
        "screenshot_390_ref", "screenshot_1440_ref", "token_map", "our_tokens",
        "struct_hash", "content_hash",
    ):
        m.setdefault(col, row.get(col))
    return SectionItem.from_manifest(m, brand=brand, page_type=page_type, url=url, key=str(row["id"]))
