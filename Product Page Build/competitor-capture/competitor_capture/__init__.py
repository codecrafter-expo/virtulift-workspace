"""Competitor Capture — Phase 1.

Deterministic single-page capture -> rebuild manifest for Shopify-Plus
competitor pages. SEPARATE from the BrandSearch ad pipeline: this package
must never import from or write to BrandSearch.

Phases 2-6 (rrweb interaction recording, component dedup/registry,
orchestration + monthly re-capture, Claude behavior-spec layer, SFCC/Akamai
managed-stealth path) are explicitly out of scope here. See README.
"""

__version__ = "0.1.0"
