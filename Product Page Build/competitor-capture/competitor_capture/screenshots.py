"""STEP 8 — per-section screenshots at BOTH 390px and 1440px.

Captured post-settle with motion frozen. We clip to the section's bounding box.
Because the two viewport widths are different browser contexts, the caller passes
in the page already sized to each width; here we just clip-shoot the tagged node.
"""

from __future__ import annotations

from playwright.async_api import Page


async def screenshot_section(page: Page, cap_id: str) -> bytes | None:
    """PNG bytes of the section element, or None if it isn't visible/measurable."""
    el = await page.query_selector(f'[data-cap-section="{cap_id}"]')
    if el is None:
        return None
    box = await el.bounding_box()
    if not box or box["width"] < 1 or box["height"] < 1:
        return None
    # Scroll into view so element-screenshot captures painted content.
    try:
        await el.scroll_into_view_if_needed(timeout=3000)
    except Exception:
        pass
    try:
        return await el.screenshot(type="png")
    except Exception:
        return None
