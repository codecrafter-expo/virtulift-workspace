"""Phase 1 pipeline orchestration (STEP 0-9) + brand-level token pass + persistence.

Flow per brand:
  A. capture each page (STEP 1-8): navigate, settle, classify, slice, per-section
     HTML + dual-layer CSS + assets + dual-viewport screenshots, all stored to
     object storage; struct/content hashes computed. Sections held in memory.
  B. token pass (STEP 6): aggregate the brand's raw scales, build the rule map,
     optionally refine with one Claude call, apply per section.
  C. persist pages + sections (with token_map + rebuild_manifest), brand tokens,
     and a local manifest.json mirror per page.
After all brands: recompute the cross-brand tokens aggregate (brand_id NULL).

Block-rate guard: if blocked pages exceed ~10% of attempted pages, abort and tell
the user to set PROXY.
"""

from __future__ import annotations

import json
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import httpx
from playwright.async_api import BrowserContext, async_playwright

from . import tokens as tok
from .assets import fetch_section_assets, rewrite_refs
from .classify import classify_page_type
from .config import Config
from .css_resolve import enable_cdp_css, resolve_section_css
from .db import Database
from .env import optional, require
from .hashing import content_hash, struct_hash
from .html_capture import capture_section_html, collect_asset_urls
from .logging_setup import get_logger, step
from .manifest import build_manifest
from .models import PageStatus, PageType, SectionCapture
from .navigate import launch_browser, navigate, new_capture_context
from .screenshots import screenshot_section
from .settle import settle
from .slice import slice_sections, tag_section_nodes
from .storage import ObjectStorage

_BLOCK_RATE_ABORT = 0.10


class BlockRateExceeded(RuntimeError):
    pass


@dataclass
class PageCapture:
    brand: str
    url: str
    page_type: PageType
    status: PageStatus
    sections: list[SectionCapture] = field(default_factory=list)
    status_hash: str = ""


@dataclass
class RunStats:
    pages_attempted: int = 0
    pages_blocked: int = 0

    @property
    def block_rate(self) -> float:
        return self.pages_blocked / self.pages_attempted if self.pages_attempted else 0.0


class CaptureRun:
    def __init__(self, cfg: Config) -> None:
        self.cfg = cfg
        self.log = get_logger()
        self.stats = RunStats()
        # Secrets via env (fail fast).
        sb_url = require("SUPABASE_URL")
        sb_key = require("SUPABASE_SERVICE_KEY")
        self.db = Database(sb_url, sb_key)
        self.storage = ObjectStorage(sb_url, sb_key, cfg.storage_bucket)
        self.anthropic_key = optional("ANTHROPIC_API_KEY") if cfg.ai_enabled else None
        self._ai_disabled = False  # flipped on 401

    # --- STEP 0 -------------------------------------------------------------
    async def preflight(self) -> None:
        self.log.info("STEP 0 pre-flight: checking Supabase + bucket + Chromium")
        self.db.ping()
        self.storage.ensure_bucket()
        async with async_playwright() as pw:
            browser = await launch_browser(pw, self.cfg.proxy)
            await browser.close()
        if self.cfg.ai_enabled and not self.anthropic_key:
            self.log.warning("TOKEN_NORMALIZE includes ai but ANTHROPIC_API_KEY unset; will use rules only")
            self._ai_disabled = True
        self.log.info("STEP 0 pre-flight OK")

    # --- run modes ----------------------------------------------------------
    async def run(self) -> dict[str, Any]:
        await self.preflight()
        if self.cfg.mode == "verify":
            brands_pages = [("skims.com", ["homepage"])]
        else:
            brands_pages = [(b, list(self.cfg.page_types)) for b in self.cfg.brands]

        summary: dict[str, Any] = {"brands": {}}
        async with async_playwright() as pw:
            browser = await launch_browser(pw, self.cfg.proxy)
            async with httpx.AsyncClient(headers={"User-Agent": self.cfg.user_agent}) as http:
                for brand, page_types in brands_pages:
                    summary["brands"][brand] = await self._run_brand(browser, http, brand, page_types)
            await browser.close()

        # Cross-brand aggregate (brand_id NULL).
        self._recompute_cross_brand_tokens()
        summary["block_rate"] = round(self.stats.block_rate, 3)
        return summary

    # --- per brand ----------------------------------------------------------
    async def _run_brand(self, browser, http, brand: str, page_types: list[str]) -> dict[str, Any]:
        brand_id = self.db.upsert_brand(brand, name=brand.split(".")[0].title(), platform="shopify")
        captures: list[PageCapture] = []
        for pt in page_types:
            url = self._seed_url(brand, pt)
            if not url:
                self.log.warning("No seed URL for %s/%s; skipping", brand, pt)
                continue
            cap = await self._capture_page(browser, http, brand, pt, url)  # STEP 1-8 + store blobs
            captures.append(cap)

        # STEP 6 token pass over all the brand's captured sections.
        all_sections = [s for c in captures for s in c.sections]
        brand_map = tok.build_brand_token_map(tok.aggregate_raw(all_sections))
        if self.cfg.ai_enabled and not self._ai_disabled and self.anthropic_key and all_sections:
            brand_map = self._ai_refine(brand_map, all_sections)
        for s in all_sections:
            tok.apply_to_section(s, brand_map)

        # STEP 9 + persist.
        page_summaries = {}
        for cap in captures:
            page_summaries[cap.page_type] = self._persist_page(brand_id, cap)
        self._persist_brand_tokens(brand_id, brand_map)

        return page_summaries

    def _ai_refine(self, brand_map, all_sections):
        import anthropic
        try:
            return tok.ai_refine_brand_map(
                brand_map,
                tok.aggregate_raw(all_sections),
                api_key=self.anthropic_key,  # type: ignore[arg-type]
                model=self.cfg.anthropic_model,
                logger=self.log,
            )
        except anthropic.AuthenticationError:
            self.log.warning("Anthropic 401 — falling back to rules-only token normalization")
            self._ai_disabled = True
            return brand_map

    # --- STEP 1-8 for one page ---------------------------------------------
    async def _capture_page(self, browser, http, brand: str, page_type: PageType, url: str) -> PageCapture:
        self.stats.pages_attempted += 1
        self._log(brand, url, page_type, "navigate", "start")

        # Primary (desktop) context: HTML + CSS + assets + desktop screenshot.
        ctx = await new_capture_context(
            browser,
            width=self.cfg.viewports["desktop"],
            device_scale=self.cfg.device_scale,
            user_agent=self.cfg.user_agent,
            locale=self.cfg.locale,
            timezone=self.cfg.timezone,
        )
        page = await ctx.new_page()
        nav = await navigate(page, url, settle_timeout_ms=self.cfg.settle_timeout_ms)
        if nav.status == "blocked":
            self.stats.pages_blocked += 1
            self._log(brand, url, page_type, "navigate", "blocked", nav.blocked_reason or "")
            await ctx.close()
            self._maybe_abort_for_block_rate()
            return PageCapture(brand=brand, url=url, page_type=page_type, status="blocked")

        stable = await settle(page, timeout_ms=self.cfg.settle_timeout_ms)
        page_status: PageStatus = "ok" if stable else "partial"
        if not stable:
            self._log(brand, url, page_type, "settle", "partial", "settle timeout")

        if page_type == "cart":
            await self._open_cart_drawer(page)
            await settle(page, timeout_ms=min(self.cfg.settle_timeout_ms, 6000))

        actual_type = await classify_page_type(page, url, expected=page_type)
        if actual_type != page_type:
            self._log(brand, url, page_type, "classify", "ok", f"classified={actual_type}")

        await tag_section_nodes(page)  # before HTML capture so tags are serialized
        descriptors = await slice_sections(page)
        cdp = await enable_cdp_css(page)

        sections: list[SectionCapture] = []
        for d in descriptors:
            html = await capture_section_html(page, d.cap_id)
            if not html:
                continue
            css = await resolve_section_css(page, cdp, d.cap_id, logger=self.log)
            asset_urls = await collect_asset_urls(page, d.cap_id)
            assets = await fetch_section_assets(
                asset_urls, storage=self.storage, db=self.db, client=http, logger=self.log
            )

            # Rewrite url()/src refs to content-addressed paths in both HTML + CSS.
            html_rw = rewrite_refs(html, assets.url_to_ref)
            css_computed_rw = rewrite_refs(css.computed, assets.url_to_ref)
            css_authored_rw = rewrite_refs(css.authored, assets.url_to_ref)

            shot_desktop = await screenshot_section(page, d.cap_id)

            sec = SectionCapture(
                section_index=d.index,
                cap_id=d.cap_id,
                role=d.role,
                html=html_rw,
                css=css.model_copy(update={"computed": css_computed_rw, "authored": css_authored_rw}),
                assets=assets.refs,
                screenshot_1440=shot_desktop,
            )
            present_shas = [a.sha256 for a in assets.refs if a.sha256]
            sec.struct_hash = struct_hash(html_rw)
            sec.content_hash = content_hash(html_rw, present_shas)
            sections.append(sec)

        await ctx.close()
        self._log(brand, url, page_type, "capture", "ok", f"sections={len(sections)}")

        # Mobile context: 390px screenshots only, matched by cap_id.
        await self._capture_mobile_screenshots(browser, url, sections, page_type)

        # Upload blobs + set refs.
        self._store_section_blobs(brand, page_type, sections)

        status_payload = "|".join(sorted(s.struct_hash for s in sections))
        from .hashing import sha256_text
        return PageCapture(
            brand=brand, url=url, page_type=page_type, status=page_status,
            sections=sections, status_hash=sha256_text(status_payload),
        )

    async def _capture_mobile_screenshots(
        self, browser, url: str, sections: list[SectionCapture], page_type: PageType
    ) -> None:
        ctx: BrowserContext = await new_capture_context(
            browser,
            width=self.cfg.viewports["mobile"],
            device_scale=self.cfg.device_scale,
            user_agent=self.cfg.user_agent,
            locale=self.cfg.locale,
            timezone=self.cfg.timezone,
        )
        page = await ctx.new_page()
        nav = await navigate(page, url, settle_timeout_ms=self.cfg.settle_timeout_ms)
        if nav.status == "blocked":
            await ctx.close()
            return
        await settle(page, timeout_ms=self.cfg.settle_timeout_ms)
        if page_type == "cart":
            await self._open_cart_drawer(page)
            await settle(page, timeout_ms=min(self.cfg.settle_timeout_ms, 6000))
        await slice_sections(page)  # re-tag data-cap-section in mobile DOM order
        for sec in sections:
            sec.screenshot_390 = await screenshot_section(page, sec.cap_id)
        await ctx.close()

    async def _open_cart_drawer(self, page) -> None:
        """Best-effort open of the unauthenticated cart drawer (empty state)."""
        await page.evaluate(
            """() => {
                const sels = [
                    '[aria-label*="cart" i]', '[href="/cart"]', 'a[href$="/cart"]',
                    '.cart-toggle', '[data-action="open-cart"]', '[class*="cart-icon"]',
                    'button[class*="cart" i]',
                ];
                for (const s of sels) {
                    const el = document.querySelector(s);
                    if (el) { el.click(); return; }
                }
            }"""
        )
        await page.wait_for_timeout(800)

    # --- blob storage (STEP 4/5/8 -> object storage) -----------------------
    def _store_section_blobs(self, brand: str, page_type: str, sections: list[SectionCapture]) -> None:
        for sec in sections:
            html_blob = self.storage.put_content_addressed(
                "html", sec.html.encode("utf-8"), ext="html", content_type="text/html"
            )
            sec.html_ref = html_blob.storage_ref
            css_c = self.storage.put_content_addressed(
                "css", sec.css.computed.encode("utf-8"), ext="css", content_type="text/css"
            )
            sec.css_computed_ref = css_c.storage_ref
            css_a = self.storage.put_content_addressed(
                "css", sec.css.authored.encode("utf-8"), ext="css", content_type="text/css"
            )
            sec.css_authored_ref = css_a.storage_ref
            if sec.screenshot_390:
                s = self.storage.put_content_addressed(
                    "shots", sec.screenshot_390, ext="png", content_type="image/png"
                )
                sec.screenshot_390_ref = s.storage_ref
            if sec.screenshot_1440:
                s = self.storage.put_content_addressed(
                    "shots", sec.screenshot_1440, ext="png", content_type="image/png"
                )
                sec.screenshot_1440_ref = s.storage_ref
            self._log(brand, "", page_type, "store-blobs", "ok", sec.cap_id)

    # --- STEP 9 + DB persist -----------------------------------------------
    def _persist_page(self, brand_id: int, cap: PageCapture) -> dict[str, Any]:
        page_row = {
            "brand_id": brand_id,
            "url": cap.url,
            "page_type": cap.page_type,
            "ua": self.cfg.user_agent,
            "locale": self.cfg.locale,
            "viewport_set": self.cfg.viewport_set(),
            "status": cap.status,
            "status_hash": cap.status_hash,
        }
        page_id = self.db.replace_page(page_row)

        section_rows: list[dict[str, Any]] = []
        manifests: list[dict[str, Any]] = []
        for sec in cap.sections:
            manifest = build_manifest(
                sec,
                html_ref=sec.html_ref,
                css_computed_ref=sec.css_computed_ref,
                css_authored_ref=sec.css_authored_ref,
                screenshot_390_ref=sec.screenshot_390_ref,
                screenshot_1440_ref=sec.screenshot_1440_ref,
                viewport_set=self.cfg.viewport_set(),
                user_agent=self.cfg.user_agent,
                locale=self.cfg.locale,
                timezone=self.cfg.timezone,
            )
            manifest_json = manifest.model_dump(mode="json")
            manifests.append(manifest_json)
            section_rows.append(
                {
                    "page_id": page_id,
                    "section_index": sec.section_index,
                    "role": sec.role,
                    "struct_hash": sec.struct_hash,
                    "content_hash": sec.content_hash,
                    "html_ref": sec.html_ref,
                    "css_computed_ref": sec.css_computed_ref,
                    "css_authored_ref": sec.css_authored_ref,
                    "screenshot_390_ref": sec.screenshot_390_ref,
                    "screenshot_1440_ref": sec.screenshot_1440_ref,
                    "token_map": sec.token_map,
                    "our_tokens": sec.our_tokens,
                    "rebuild_manifest": manifest_json,
                }
            )

        section_ids = self.db.insert_sections(section_rows)

        # section_assets links (+ ensure asset rows exist for reused blobs)
        link_rows: list[dict[str, Any]] = []
        for sid, sec in zip(section_ids, cap.sections):
            for a in sec.assets:
                if a.sha256 and not a.missing:
                    link_rows.append({"section_id": sid, "sha256": a.sha256})
        self.db.link_section_assets(link_rows)

        self._write_local_manifest(cap, manifests)
        counts = self._status_counts(cap)
        self._log(cap.brand, cap.url, cap.page_type, "persist", "ok", json.dumps(counts))
        return {"status": cap.status, "sections": len(cap.sections), **counts}

    def _persist_brand_tokens(self, brand_id: int, brand_map: tok.BrandTokenMap) -> None:
        rows: list[dict[str, Any]] = []
        for (kind, our_token), raws in brand_map.token_to_raws().items():
            rows.append(
                {
                    "brand_id": brand_id,
                    "scope": "brand",
                    "kind": kind,
                    "our_token": our_token,
                    "raw_values": sorted(set(raws)),
                }
            )
        self.db.replace_brand_tokens(brand_id, rows)

    def _recompute_cross_brand_tokens(self) -> None:
        """Union of all brand tokens into brand_id NULL rows (common palette etc.)."""
        agg: dict[tuple[str, str], set[str]] = {}
        for r in self.db.all_brand_tokens():
            key = (r["kind"], r["our_token"])
            agg.setdefault(key, set()).update(r.get("raw_values") or [])
        rows = [
            {"brand_id": None, "scope": "cross-brand", "kind": kind, "our_token": tokn, "raw_values": sorted(vals)}
            for (kind, tokn), vals in agg.items()
        ]
        self.db.replace_cross_brand_tokens(rows)
        self.log.info("cross-brand tokens recomputed: %d rows", len(rows))

    # --- local manifest mirror ---------------------------------------------
    def _write_local_manifest(self, cap: PageCapture, manifests: list[dict[str, Any]]) -> None:
        out = Path(self.cfg.out_dir) / cap.brand / cap.page_type
        out.mkdir(parents=True, exist_ok=True)
        payload = {
            "brand": cap.brand,
            "url": cap.url,
            "page_type": cap.page_type,
            "status": cap.status,
            "status_hash": cap.status_hash,
            "bucket": self.cfg.storage_bucket,
            "viewport_set": self.cfg.viewport_set(),
            "sections": manifests,
        }
        (out / "manifest.json").write_text(json.dumps(payload, indent=2), encoding="utf-8")

    # --- helpers ------------------------------------------------------------
    def _seed_url(self, brand: str, page_type: str) -> str | None:
        return self.cfg.seed_urls.get(brand, {}).get(page_type)

    def _maybe_abort_for_block_rate(self) -> None:
        if self.stats.pages_attempted >= 3 and self.stats.block_rate > _BLOCK_RATE_ABORT:
            raise BlockRateExceeded(
                f"Block-rate {self.stats.block_rate:.0%} exceeds {_BLOCK_RATE_ABORT:.0%} "
                f"({self.stats.pages_blocked}/{self.stats.pages_attempted}). "
                f"Set PROXY (residential) in config/env and re-run. Not hammering."
            )

    @staticmethod
    def _status_counts(cap: PageCapture) -> dict[str, int]:
        # Per spec FINAL line: ok/partial/blocked counts at the section granularity.
        # A blocked page has no sections; partial page sections may be incomplete.
        if cap.status == "blocked":
            return {"ok": 0, "partial": 0, "blocked": 1}
        if cap.status == "partial":
            return {"ok": 0, "partial": len(cap.sections), "blocked": 0}
        return {"ok": len(cap.sections), "partial": 0, "blocked": 0}

    def _log(self, brand: str, url: str, page_type: str, step_name: str, status: str, detail: str = "") -> None:
        step(self.log, brand=brand, url=url, page_type=page_type, step=step_name, status=status, detail=detail)
