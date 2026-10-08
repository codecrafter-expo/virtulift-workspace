"""STEP 5 — scoped CSS resolution per section.

Two layers, both de-scoped under [data-cap-section="<id>"] so the section is
self-contained when re-hosted:

  computed (fidelity): in-page getComputedStyle of every tagged node ->
      `[data-cap-section="id"] [data-cap-node="n"] { resolved decls }`.
      A curated, comprehensive property set (layout + box + typography + paint).
  authored (intent): CDP CSS.getMatchedStylesForNode per node -> the matched
      authored rules with their original selectors (re-scoped), wrapped in their
      @media conditions, plus matching @keyframes and the page's @font-face rules.

Also captured: custom properties (--*) resolved at the section root (emitted at
the top of the computed layer so variables resolve when re-hosted), and the list
of @media query texts (CSS.getMediaQueries).

url() refs are left as absolute URLs here; assets.py rewrites them to
content-addressed paths once blobs are stored (so refs and bytes stay in sync).

Per spec error handling: if a CDP call fails on a node we fall back to
computed-only for that node and log it.
"""

from __future__ import annotations

import json

from playwright.async_api import CDPSession, Page

from .models import CssLayers

# Curated computed properties — enough to raw-rebuild a section faithfully
# without dumping all ~350 longhands per node. Box model, layout, fl/grid,
# typography, and paint.
_COMPUTED_PROPS = [
    "display", "position", "top", "right", "bottom", "left", "z-index", "float", "clear",
    "box-sizing", "width", "height", "min-width", "min-height", "max-width", "max-height",
    "margin-top", "margin-right", "margin-bottom", "margin-left",
    "padding-top", "padding-right", "padding-bottom", "padding-left",
    "border-top-width", "border-right-width", "border-bottom-width", "border-left-width",
    "border-top-style", "border-right-style", "border-bottom-style", "border-left-style",
    "border-top-color", "border-right-color", "border-bottom-color", "border-left-color",
    "border-top-left-radius", "border-top-right-radius",
    "border-bottom-left-radius", "border-bottom-right-radius",
    "overflow-x", "overflow-y", "visibility", "opacity",
    "flex-direction", "flex-wrap", "flex-grow", "flex-shrink", "flex-basis",
    "justify-content", "align-items", "align-content", "align-self", "gap", "order",
    "grid-template-columns", "grid-template-rows", "grid-auto-flow", "grid-column", "grid-row",
    "font-family", "font-size", "font-weight", "font-style", "line-height", "letter-spacing",
    "text-align", "text-transform", "text-decoration", "text-overflow", "white-space",
    "color", "background-color", "background-image", "background-size", "background-position",
    "background-repeat", "box-shadow", "transform", "transform-origin", "filter",
    "object-fit", "object-position", "aspect-ratio", "cursor", "list-style",
]


async def _computed_layer(page: Page, cap_id: str) -> tuple[str, dict[str, str], dict[str, list[str]]]:
    """In-page computed-style capture. Returns (css_text, custom_props, raw_values)."""
    result = await page.evaluate(
        """(args) => {
            const { capId, props } = args;
            const root = document.querySelector(`[data-cap-section="${capId}"]`);
            if (!root) return { rules: [], custom: {}, raw: {} };

            // Custom properties resolved at the section root.
            const rootStyle = getComputedStyle(root);
            const custom = {};
            for (let i = 0; i < rootStyle.length; i++) {
                const name = rootStyle[i];
                if (name.startsWith('--')) custom[name] = rootStyle.getPropertyValue(name).trim();
            }

            const raw = { color: new Set(), 'font-size': new Set(), 'line-height': new Set(),
                          spacing: new Set(), radius: new Set(), shadow: new Set() };
            const addRaw = (kind, v) => { if (v && v !== 'none' && v !== 'normal' && v !== 'auto') raw[kind].add(v); };

            const nodes = [root, ...root.querySelectorAll('[data-cap-node]')];
            const rules = [];
            for (const el of nodes) {
                const cs = getComputedStyle(el);
                const decls = [];
                for (const p of props) {
                    const v = cs.getPropertyValue(p);
                    if (v && v !== 'none' && v !== 'auto' && v !== 'normal' && v !== '0px' && v !== 'rgba(0, 0, 0, 0)') {
                        decls.push(`${p}:${v}`);
                    }
                }
                // collect raw design values for token extraction
                ['color', 'background-color', 'border-top-color'].forEach(p => addRaw('color', cs.getPropertyValue(p)));
                addRaw('font-size', cs.fontSize);
                addRaw('line-height', cs.lineHeight);
                ['margin-top','padding-top','padding-left','gap'].forEach(p => addRaw('spacing', cs.getPropertyValue(p)));
                addRaw('radius', cs.borderTopLeftRadius);
                addRaw('shadow', cs.boxShadow);

                if (decls.length) {
                    const key = el === root ? '' : `[data-cap-node="${el.getAttribute('data-cap-node')}"]`;
                    rules.push({ key, decls });
                }
            }
            const rawOut = {};
            for (const k of Object.keys(raw)) rawOut[k] = Array.from(raw[k]);
            return { rules, custom, raw: rawOut };
        }""",
        {"capId": cap_id, "props": _COMPUTED_PROPS},
    )

    scope = f'[data-cap-section="{cap_id}"]'
    lines: list[str] = []
    custom: dict[str, str] = result.get("custom", {})
    if custom:
        var_decls = ";".join(f"{k}:{v}" for k, v in custom.items())
        lines.append(f"{scope}{{{var_decls}}}")
    for rule in result.get("rules", []):
        selector = scope if not rule["key"] else f'{scope} {rule["key"]}'
        lines.append(f'{selector}{{{";".join(rule["decls"])}}}')

    raw_values = {k: list(v) for k, v in result.get("raw", {}).items()}
    return "\n".join(lines), custom, raw_values


async def _authored_layer(
    page: Page, cdp: CDPSession, cap_id: str, on_node_fail
) -> str:
    """CDP matched/authored rules for the section subtree, re-scoped under cap_id."""
    scope = f'[data-cap-section="{cap_id}"]'

    doc = await cdp.send("DOM.getDocument", {"depth": -1, "pierce": True})
    root_node_id = doc["root"]["nodeId"]
    sec = await cdp.send("DOM.querySelector", {"nodeId": root_node_id, "selector": scope})
    sec_node_id = sec.get("nodeId", 0)
    if not sec_node_id:
        return ""

    descendants = await cdp.send("DOM.querySelectorAll", {"nodeId": sec_node_id, "selector": "*"})
    node_ids = [sec_node_id, *descendants.get("nodeIds", [])]

    seen_rules: set[str] = set()
    blocks: list[str] = []
    keyframes_seen: set[str] = set()
    keyframes_blocks: list[str] = []

    def rescope(selector_text: str) -> str:
        parts = [s.strip() for s in selector_text.split(",") if s.strip()]
        return ", ".join(f"{scope} {p}" for p in parts)

    def add_matched(matched: list[dict]) -> None:
        for m in matched or []:
            rule = m.get("rule", {})
            style = rule.get("style", {})
            css_text = (style.get("cssText") or "").strip()
            sel = rule.get("selectorList", {}).get("text", "")
            if not css_text or not sel:
                continue
            media = rule.get("media") or []
            scoped = f"{rescope(sel)}{{{css_text}}}"
            for med in reversed(media):  # wrap inner-most first
                cond = med.get("text", "")
                if cond:
                    scoped = f"@media {cond}{{{scoped}}}"
            key = scoped
            if key not in seen_rules:
                seen_rules.add(key)
                blocks.append(scoped)

    for node_id in node_ids:
        try:
            ms = await cdp.send("CSS.getMatchedStylesForNode", {"nodeId": node_id})
        except Exception as exc:  # CDP CSS call failed on this node -> computed-only fallback
            on_node_fail(node_id, exc)
            continue
        add_matched(ms.get("matchedCSSRules", []))
        for inh in ms.get("inherited", []) or []:
            add_matched(inh.get("matchedCSSRules", []))
        for pe in ms.get("pseudoElements", []) or []:
            add_matched(pe.get("matches", []))
        for kf in ms.get("cssKeyframesRules", []) or []:
            name = kf.get("animationName", {}).get("text", "")
            if name and name not in keyframes_seen:
                keyframes_seen.add(name)
                frames = "".join(
                    f'{k.get("keyText",{}).get("text","")}{{{k.get("style",{}).get("cssText","")}}}'
                    for k in kf.get("keyframes", [])
                )
                keyframes_blocks.append(f"@keyframes {name}{{{frames}}}")

    font_faces = await _font_faces(page, cap_id)
    media_index = await _media_queries(cdp)

    out = []
    if media_index:
        out.append("/* @media queries in scope: " + json.dumps(media_index) + " */")
    out.extend(font_faces)
    out.extend(keyframes_blocks)
    out.extend(blocks)
    return "\n".join(out)


async def _font_faces(page: Page, cap_id: str) -> list[str]:
    """Collect @font-face rules from the document's stylesheets (in-page)."""
    return await page.evaluate(
        r"""() => {
            const out = [];
            for (const sheet of Array.from(document.styleSheets)) {
                let rules;
                try { rules = sheet.cssRules; } catch (e) { continue; }  // cross-origin
                if (!rules) continue;
                for (const r of Array.from(rules)) {
                    if (r.constructor && r.constructor.name === 'CSSFontFaceRule') out.push(r.cssText);
                }
            }
            return Array.from(new Set(out));
        }"""
    )


async def _media_queries(cdp: CDPSession) -> list[str]:
    try:
        res = await cdp.send("CSS.getMediaQueries")
        return sorted({m.get("text", "") for m in res.get("medias", []) if m.get("text")})
    except Exception:
        return []


async def resolve_section_css(
    page: Page, cdp: CDPSession, cap_id: str, *, logger=None
) -> CssLayers:
    """Resolve both CSS layers for one section. Never raises on per-node CDP failure."""
    failed_nodes: list[int] = []

    def on_node_fail(node_id: int, exc: Exception) -> None:
        failed_nodes.append(node_id)
        if logger:
            logger.debug("CDP getMatchedStylesForNode failed on node %s: %s (computed-only)", node_id, exc)

    computed, custom, raw_values = await _computed_layer(page, cap_id)
    try:
        authored = await _authored_layer(page, cdp, cap_id, on_node_fail)
    except Exception as exc:  # whole-section CDP failure -> authored empty, keep computed
        if logger:
            logger.warning("Authored CSS resolution failed for %s: %s (computed-only)", cap_id, exc)
        authored = ""

    return CssLayers(
        computed=computed,
        authored=authored,
        custom_properties=custom,
        raw_values=raw_values,
    )


async def enable_cdp_css(page: Page) -> CDPSession:
    """Create a CDP session and enable the DOM + CSS domains for resolution."""
    cdp = await page.context.new_cdp_session(page)
    await cdp.send("DOM.enable")
    await cdp.send("CSS.enable")
    return cdp
