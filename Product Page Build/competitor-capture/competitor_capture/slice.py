"""STEP 3 — section slicing.

Identify top-level section roots (semantic landmarks, <section>, Shopify theme
wrappers like [id^="shopify-section-"], major layout blocks), tag each with a
stable `data-cap-section` id, and return one descriptor per section. We tag only
*top-level* roots — a candidate inside an already-tagged root is skipped so we
get one row per visually distinct band, not nested duplicates.
"""

from __future__ import annotations

from dataclasses import dataclass

from playwright.async_api import Page


@dataclass
class SectionDescriptor:
    cap_id: str
    role: str
    index: int


# In-page slicer. Deterministic ordering (document order). Assigns a role via
# tag + content heuristics, tags each root with data-cap-section="sec-<i>".
_SLICE_JS = r"""
() => {
  const isVisible = (el) => {
    const r = el.getBoundingClientRect();
    const s = getComputedStyle(el);
    return s.display !== 'none' && s.visibility !== 'hidden' &&
           (r.width * r.height) > 1000;
  };

  // Candidate roots, in document order.
  const sel = [
    'header', 'footer', 'nav', 'main', 'section',
    '[id^="shopify-section-"]',
    '[role="banner"]', '[role="contentinfo"]', '[role="navigation"]',
    '[data-section-type]', '[class*="cart-drawer"]', '[class*="CartDrawer"]',
  ].join(',');

  const all = Array.from(document.querySelectorAll(sel)).filter(isVisible);

  // Keep only top-level: drop any candidate contained by another candidate.
  const roots = all.filter(el => !all.some(other => other !== el && other.contains(el)));

  const roleOf = (el) => {
    const tag = el.tagName.toLowerCase();
    const role = (el.getAttribute('role') || '').toLowerCase();
    if (tag === 'header' || role === 'banner') return 'header';
    if (tag === 'footer' || role === 'contentinfo') return 'footer';
    if (tag === 'nav' || role === 'navigation') return 'nav';
    const cls = (el.className && el.className.toString ? el.className.toString() : '').toLowerCase();
    if (cls.includes('cart')) return 'cart-drawer';
    const cards = el.querySelectorAll('a[href*="/products/"], [class*="product-card"], [class*="ProductCard"]').length;
    if (cards >= 4) return 'product-grid';
    const imgs = el.querySelectorAll('img, video, picture').length;
    const heads = el.querySelectorAll('h1, h2').length;
    if (heads >= 1 && imgs >= 1 && el.getBoundingClientRect().height > 300) return 'hero';
    return 'section';
  };

  const out = [];
  roots.forEach((el, i) => {
    const capId = 'sec-' + i;
    el.setAttribute('data-cap-section', capId);
    out.push({ cap_id: capId, role: roleOf(el), index: i });
  });
  return out;
}
"""


async def slice_sections(page: Page) -> list[SectionDescriptor]:
    raw = await page.evaluate(_SLICE_JS)
    return [SectionDescriptor(cap_id=r["cap_id"], role=r["role"], index=r["index"]) for r in raw]


async def tag_section_nodes(page: Page) -> None:
    """Tag every descendant element of every section root with a unique
    `data-cap-node` index.

    This must run BEFORE STEP 4 (HTML capture) so the serialized HTML carries the
    tags, and the computed-CSS layer can target each node deterministically with
    `[data-cap-node="n"]` instead of a fragile structural path. The root element
    itself is left untagged (the computed layer targets it via the section scope).
    """
    await page.evaluate(
        """() => {
            let n = 0;
            document.querySelectorAll('[data-cap-section]').forEach(root => {
                root.querySelectorAll('*').forEach(el => {
                    el.setAttribute('data-cap-node', String(n++));
                });
            });
        }"""
    )
