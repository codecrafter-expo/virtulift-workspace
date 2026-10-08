"""STEP 2 — rule-based page-type tagging (LLM classification is Phase 5).

Deterministic signals: URL path patterns (/products/, /collections/), presence
of a cart drawer, and product JSON-LD. Good enough for the four known Shopify
brands. Returns the classified type plus a confidence note for the log.
"""

from __future__ import annotations

from urllib.parse import urlparse

from playwright.async_api import Page

from .models import PageType


async def classify_page_type(page: Page, url: str, *, expected: PageType | None = None) -> PageType:
    """Classify by deterministic signals. `expected` (the seed page type) breaks ties."""
    path = urlparse(url).path.lower().rstrip("/")

    # Strongest signal: path patterns used by every Shopify storefront.
    if "/products/" in (path + "/"):
        return "pdp"
    if "/collections/" in (path + "/") or path.endswith("/collections"):
        # A collection root with no /products/ is a PLP.
        if "/products/" not in path:
            return "plp"

    # Cart is reached by opening the drawer on a normal page; the caller passes
    # expected="cart" in that case. Honor it.
    if expected == "cart":
        return "cart"

    # JSON-LD Product => PDP even if the URL is masked.
    has_product_ld = await page.evaluate(
        """() => {
            const nodes = document.querySelectorAll('script[type="application/ld+json"]');
            for (const n of nodes) {
                try {
                    const j = JSON.parse(n.textContent || '{}');
                    const arr = Array.isArray(j) ? j : (j['@graph'] || [j]);
                    if (arr.some(x => x && (x['@type'] === 'Product' ||
                        (Array.isArray(x['@type']) && x['@type'].includes('Product'))))) return true;
                } catch (e) {}
            }
            return false;
        }"""
    )
    if has_product_ld:
        return "pdp"

    # A grid of product cards with no product LD => PLP.
    product_card_count = await page.evaluate(
        """() => document.querySelectorAll(
            'a[href*="/products/"], [class*="product-card"], [class*="ProductCard"]').length"""
    )
    if isinstance(product_card_count, int) and product_card_count >= 8 and expected != "homepage":
        return "plp"

    if expected:
        return expected
    return "homepage"
