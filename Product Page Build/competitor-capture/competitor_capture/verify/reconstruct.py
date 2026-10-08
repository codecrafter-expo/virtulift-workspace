"""STEP 1 & 2 — reconstruct the RAW and TOKEN documents from a section manifest.

RAW  (capture fidelity): host doc + de-scoped CSS + locally-hosted assets. Two
     variants — authored CSS and computed CSS — so the scorer can report which
     layer rebuilds better (the ~85-property computed set vs the matched rules).
TOKEN (fidelity target): same host doc, but the computed CSS has every raw value
     that appears in token_map swapped for its OUR-token concrete value
     (token_resolve.resolve). Unmapped values are left as-is and counted.

All assets are written to a local render dir and refs resolve relative to the doc
— there is NO network egress to brand sites (the renderer also blocks http(s)).
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from pathlib import Path
from typing import TYPE_CHECKING

from . import token_resolve
from .models import SectionItem

if TYPE_CHECKING:  # avoid importing Supabase-backed loader for pure reconstruction logic
    from .loader import BlobFetcher

# Content-addressed asset path as embedded by capture (assets.put_content_addressed).
_ASSET_REF_RE = re.compile(r"assets/[0-9a-f]{2}/[0-9a-f]{64}\.[A-Za-z0-9]+")
_FONT_FACE_RE = re.compile(r"@font-face\s*\{[^}]*\}", re.I | re.S)
_DESIGN_VALUE_RE = re.compile(r"#[0-9a-fA-F]{3,8}\b|rgba?\([^)]*\)|-?\d*\.?\d+px")

_RESET = (
    "html,body{margin:0;padding:0;background:#fff;}"
    "*{box-sizing:border-box;}"
    # neutralize UA focus rings / scrollbars that would dirty the diff
    "::-webkit-scrollbar{display:none;}"
)


@dataclass
class ReconstructResult:
    render_dir: Path
    raw_authored_doc: Path | None
    raw_computed_doc: Path | None
    token_doc: Path | None
    unmapped_value_count: int
    missing_asset_count: int
    errors: list[str] = field(default_factory=list)


def _extract_font_faces(*css_texts: str) -> str:
    seen, out = set(), []
    for css in css_texts:
        for m in _FONT_FACE_RE.findall(css):
            if m not in seen:
                seen.add(m)
                out.append(m)
    return "\n".join(out)


def _extract_var_block(computed_css: str, cap_id: str) -> str:
    """Pull the `[data-cap-section="id"]{--x:..}` custom-property block from the
    computed layer so the authored doc can resolve var() refs too."""
    scope = f'[data-cap-section="{cap_id}"]'
    # first block for the scope selector that defines custom properties
    pat = re.compile(re.escape(scope) + r"\s*\{[^}]*--[^}]*\}")
    m = pat.search(computed_css)
    return m.group(0) if m else ""


def _host_assets(text_blobs: list[str], item: SectionItem, fetcher: BlobFetcher, render_dir: Path) -> int:
    """Fetch every content-addressed asset referenced in the markup and write it
    into render_dir preserving its ref path. Returns the missing-asset count =
    (blobs that fail to download now) + (assets that 404'd at capture time)."""
    refs: set[str] = set()
    for t in text_blobs:
        refs.update(_ASSET_REF_RE.findall(t))

    now_missing = 0
    for ref in refs:
        data = fetcher.fetch(ref)
        if data is None:
            now_missing += 1  # storage blob gone — itself a finding
            continue
        dest = render_dir / ref
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_bytes(data)

    capture_missing = sum(1 for a in item.asset_refs if a.get("missing"))
    return now_missing + capture_missing


def _doc(lang: str, head_css: list[str], body_html: str) -> str:
    styles = "\n".join(f"<style>{c}</style>" for c in head_css if c)
    return (
        f'<!doctype html><html lang="{lang}"><head><meta charset="utf-8">'
        f'<meta name="viewport" content="width=device-width,initial-scale=1">'
        f"{styles}</head><body>{body_html}</body></html>"
    )


def substitute_tokens(computed_css: str, token_map: dict[str, str]) -> str:
    """Swap each raw value present in token_map for its OUR-token concrete value."""
    repl: dict[str, str] = {}
    for raw, tok in token_map.items():
        concrete = token_resolve.resolve(tok)
        if concrete is not None and raw:
            repl[raw] = concrete
    if not repl:
        return computed_css
    keys = sorted(repl, key=len, reverse=True)
    pattern = re.compile(r"(?<![\w.#-])(" + "|".join(re.escape(k) for k in keys) + r")(?![\w%-])")
    return pattern.sub(lambda m: repl[m.group(1)], computed_css)


def count_unmapped_values(computed_css: str, token_map: dict[str, str]) -> int:
    keys = set(token_map)
    found = {m.group(0) for m in _DESIGN_VALUE_RE.finditer(computed_css)}
    # ignore zero-ish values that carry no design intent
    ignorable = {"0px", "#000", "#fff", "rgba(0, 0, 0, 0)"}
    return len([v for v in found if v not in keys and v not in ignorable])


def reconstruct(item: SectionItem, fetcher: BlobFetcher, report_dir: Path) -> ReconstructResult:
    render_dir = report_dir / "_render" / _safe(item.key)
    render_dir.mkdir(parents=True, exist_ok=True)
    errors: list[str] = []

    html_bytes = fetcher.fetch(item.html_ref)
    if html_bytes is None:
        errors.append(f"html blob missing: {item.html_ref}")
        return ReconstructResult(render_dir, None, None, None, 0, 0, errors)
    section_html = html_bytes.decode("utf-8", "replace")

    authored = (fetcher.fetch(item.css_authored_ref) or b"").decode("utf-8", "replace")
    computed = (fetcher.fetch(item.css_computed_ref) or b"").decode("utf-8", "replace")
    if not authored and not computed:
        errors.append("both CSS layers missing/empty")

    font_faces = _extract_font_faces(authored, computed)
    var_block = _extract_var_block(computed, item.cap_id)

    missing_assets = _host_assets([section_html, authored, computed], item, fetcher, render_dir)

    # RAW — authored layer (vars from computed prepended so var() resolves)
    raw_authored_doc = None
    if authored:
        doc = _doc("en", [_RESET, font_faces, var_block, authored], section_html)
        raw_authored_doc = render_dir / "raw_authored.html"
        raw_authored_doc.write_text(doc, encoding="utf-8")

    # RAW — computed layer (already carries the var block + resolved values)
    raw_computed_doc = None
    if computed:
        doc = _doc("en", [_RESET, font_faces, computed], section_html)
        raw_computed_doc = render_dir / "raw_computed.html"
        raw_computed_doc.write_text(doc, encoding="utf-8")

    # TOKEN — computed layer with token substitution
    token_doc = None
    unmapped = 0
    if computed:
        token_css = substitute_tokens(computed, item.token_map)
        unmapped = count_unmapped_values(computed, item.token_map)
        doc = _doc("en", [_RESET, font_faces, token_css], section_html)
        token_doc = render_dir / "token.html"
        token_doc.write_text(doc, encoding="utf-8")

    return ReconstructResult(
        render_dir=render_dir,
        raw_authored_doc=raw_authored_doc,
        raw_computed_doc=raw_computed_doc,
        token_doc=token_doc,
        unmapped_value_count=unmapped,
        missing_asset_count=missing_assets,
        errors=errors,
    )


def _safe(key: str) -> str:
    return re.sub(r"[^A-Za-z0-9._-]", "_", key)
