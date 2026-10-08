"""Supabase Postgres persistence for the relational manifest.

All tables live in the `competitor_capture` schema (separate from BrandSearch).
Writes retry with backoff (max 5) then raise — never half-write a page.

Idempotency: re-running a (brand, url, page_type) deletes that page row first
(cascading its sections + section_assets), then re-inserts; content-addressed
blobs and the global `assets` rows are reused.
"""

from __future__ import annotations

import time
from typing import Any

from supabase import Client, create_client

_SCHEMA = "competitor_capture"
_MAX_RETRIES = 5


class DbWriteError(RuntimeError):
    pass


def _retry(fn, what: str):
    last: Exception | None = None
    for attempt in range(_MAX_RETRIES):
        try:
            return fn()
        except Exception as exc:
            last = exc
            time.sleep(0.5 * (2**attempt))
    raise DbWriteError(f"DB op {what!r} failed after {_MAX_RETRIES} tries: {last}")


class Database:
    def __init__(self, url: str, service_key: str) -> None:
        self._client: Client = create_client(url, service_key)

    def _t(self, name: str):
        return self._client.schema(_SCHEMA).table(name)

    # --- pre-flight ---------------------------------------------------------
    def ping(self) -> None:
        _retry(lambda: self._t("brands").select("id").limit(1).execute(), "ping")

    # --- brands -------------------------------------------------------------
    def upsert_brand(self, domain: str, name: str | None, platform: str) -> int:
        _retry(
            lambda: self._t("brands")
            .upsert({"domain": domain, "name": name, "platform": platform}, on_conflict="domain")
            .execute(),
            "upsert_brand",
        )
        res = _retry(
            lambda: self._t("brands").select("id").eq("domain", domain).single().execute(),
            "select_brand",
        )
        return int(res.data["id"])

    # --- pages (idempotent replace) ----------------------------------------
    def replace_page(self, page: dict[str, Any]) -> int:
        _retry(
            lambda: self._t("pages")
            .delete()
            .eq("brand_id", page["brand_id"])
            .eq("url", page["url"])
            .eq("page_type", page["page_type"])
            .execute(),
            "delete_page",
        )
        res = _retry(lambda: self._t("pages").insert(page).execute(), "insert_page")
        return int(res.data[0]["id"])

    # --- sections -----------------------------------------------------------
    def insert_sections(self, rows: list[dict[str, Any]]) -> list[int]:
        if not rows:
            return []
        res = _retry(lambda: self._t("sections").insert(rows).execute(), "insert_sections")
        return [int(r["id"]) for r in res.data]

    # --- assets (global, content-addressed) --------------------------------
    def known_asset_shas(self, shas: list[str]) -> set[str]:
        if not shas:
            return set()
        res = _retry(
            lambda: self._t("assets").select("sha256").in_("sha256", shas).execute(),
            "select_assets",
        )
        return {r["sha256"] for r in res.data}

    def upsert_assets(self, rows: list[dict[str, Any]]) -> None:
        if not rows:
            return
        _retry(
            lambda: self._t("assets").upsert(rows, on_conflict="sha256").execute(),
            "upsert_assets",
        )

    def link_section_assets(self, rows: list[dict[str, Any]]) -> None:
        if not rows:
            return
        _retry(
            lambda: self._t("section_assets")
            .upsert(rows, on_conflict="section_id,sha256")
            .execute(),
            "link_section_assets",
        )

    # --- tokens -------------------------------------------------------------
    def replace_brand_tokens(self, brand_id: int, rows: list[dict[str, Any]]) -> None:
        _retry(lambda: self._t("tokens").delete().eq("brand_id", brand_id).execute(), "del_brand_tokens")
        if rows:
            _retry(lambda: self._t("tokens").insert(rows).execute(), "insert_brand_tokens")

    def replace_cross_brand_tokens(self, rows: list[dict[str, Any]]) -> None:
        _retry(lambda: self._t("tokens").delete().is_("brand_id", None).execute(), "del_xbrand_tokens")
        if rows:
            _retry(lambda: self._t("tokens").insert(rows).execute(), "insert_xbrand_tokens")

    def all_brand_tokens(self) -> list[dict[str, Any]]:
        """For recomputing the cross-brand aggregate."""
        res = _retry(
            lambda: self._t("tokens").select("kind,our_token,raw_values").not_.is_("brand_id", None).execute(),
            "all_brand_tokens",
        )
        return res.data

    # --- read-only helpers for the rebuild-verification harness -------------
    # These do not modify capture data or behavior; they only read it back.
    def get_brand(self, brand_id: int) -> dict[str, Any] | None:
        res = _retry(lambda: self._t("brands").select("id,domain").eq("id", brand_id).limit(1).execute(), "get_brand")
        return res.data[0] if res.data else None

    def get_brand_by_domain(self, domain: str) -> dict[str, Any] | None:
        res = _retry(
            lambda: self._t("brands").select("id,domain").eq("domain", domain).limit(1).execute(),
            "get_brand_by_domain",
        )
        return res.data[0] if res.data else None

    def get_all_brands(self) -> list[dict[str, Any]]:
        res = _retry(lambda: self._t("brands").select("id,domain").execute(), "get_all_brands")
        return res.data

    def get_pages(self, brand_id: int, page_type: str | None = None) -> list[dict[str, Any]]:
        def q():
            sel = self._t("pages").select("id,url,page_type,brand_id").eq("brand_id", brand_id)
            if page_type:
                sel = sel.eq("page_type", page_type)
            return sel.execute()

        return _retry(q, "get_pages").data

    def get_page(self, page_id: int) -> dict[str, Any] | None:
        res = _retry(
            lambda: self._t("pages").select("id,url,page_type,brand_id").eq("id", page_id).limit(1).execute(),
            "get_page",
        )
        return res.data[0] if res.data else None

    def get_sections_by_pages(self, page_ids: list[int]) -> list[dict[str, Any]]:
        if not page_ids:
            return []
        res = _retry(
            lambda: self._t("sections").select("*").in_("page_id", page_ids).execute(),
            "get_sections_by_pages",
        )
        return res.data

    def get_section(self, section_id: int) -> dict[str, Any] | None:
        res = _retry(
            lambda: self._t("sections").select("*").eq("id", section_id).limit(1).execute(),
            "get_section",
        )
        return res.data[0] if res.data else None
