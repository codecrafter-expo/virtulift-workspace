"""Dataclasses passed between verify steps."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any


@dataclass
class SectionItem:
    """One section resolved from the manifest (local mirror or DB), with the
    refs needed to reconstruct + score it."""
    key: str                       # stable label, e.g. "skims.com:homepage:sec-3" or DB id
    brand: str
    page_type: str
    url: str
    cap_id: str
    role: str | None
    section_index: int
    html_ref: str | None
    css_computed_ref: str | None
    css_authored_ref: str | None
    screenshot_390_ref: str | None
    screenshot_1440_ref: str | None
    token_map: dict[str, str]
    our_tokens: list[str]
    asset_refs: list[dict[str, Any]] = field(default_factory=list)
    struct_hash: str = ""
    content_hash: str = ""

    @classmethod
    def from_manifest(cls, m: dict[str, Any], *, brand: str, page_type: str, url: str, key: str) -> "SectionItem":
        return cls(
            key=key,
            brand=brand,
            page_type=page_type,
            url=url,
            cap_id=m.get("cap_id", ""),
            role=m.get("role"),
            section_index=int(m.get("section_index", 0)),
            html_ref=m.get("html_ref"),
            css_computed_ref=m.get("css_computed_ref"),
            css_authored_ref=m.get("css_authored_ref"),
            screenshot_390_ref=m.get("screenshot_390_ref"),
            screenshot_1440_ref=m.get("screenshot_1440_ref"),
            token_map=m.get("token_map", {}) or {},
            our_tokens=m.get("our_tokens", []) or [],
            asset_refs=m.get("asset_refs", []) or [],
            struct_hash=m.get("struct_hash", ""),
            content_hash=m.get("content_hash", ""),
        )


@dataclass
class ViewportScore:
    viewport: str                  # "mobile" | "desktop"
    width: int
    raw_ssim: float | None = None
    raw_mae: float | None = None
    raw_best_layer: str | None = None   # "authored" | "computed"
    token_ssim: float | None = None
    token_mae: float | None = None
    original_img: str | None = None     # relative path under report images dir
    raw_img: str | None = None
    token_img: str | None = None
    diff_img: str | None = None
    note: str = ""                       # e.g. "original screenshot missing"


@dataclass
class SectionScore:
    item: SectionItem
    viewports: dict[str, ViewportScore] = field(default_factory=dict)
    unmapped_value_count: int = 0
    missing_asset_count: int = 0
    render_errors: list[str] = field(default_factory=list)

    @property
    def has_token_map(self) -> bool:
        return bool(self.item.token_map)
