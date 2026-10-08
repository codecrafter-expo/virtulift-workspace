"""STEP 3 — render a reconstructed document and screenshot the section clip.

Loads the doc from a local file:// URL in the SAME pinned Chromium as capture,
reuses the determinism init script (seeded RNG/clock, motion freeze), and BLOCKS
every http(s) request as a hard guard — the harness must not touch brand sites.
Returns PNG bytes of the [data-cap-section] element, or None if it can't render.
"""

from __future__ import annotations

from pathlib import Path

from playwright.async_api import Browser, Route

from ..determinism import INIT_SCRIPT, apply_context_options
from .config import VerifyConfig


async def _block_external(route: Route) -> None:
    url = route.request.url
    if url.startswith(("http://", "https://")):
        await route.abort()
    else:
        await route.continue_()


async def render_section(
    browser: Browser, doc_path: Path, *, width: int, cfg: VerifyConfig
) -> tuple[bytes | None, str | None]:
    """Returns (png_bytes, error). error is a message if rendering failed."""
    ctx = await browser.new_context(
        **apply_context_options(
            width=width,
            device_scale=cfg.base.device_scale,
            user_agent=cfg.base.user_agent,
            locale=cfg.base.locale,
            timezone=cfg.base.timezone,
        )
    )
    await ctx.add_init_script(INIT_SCRIPT)
    page = await ctx.new_page()
    await page.route("**/*", _block_external)
    try:
        await page.goto(doc_path.as_uri(), wait_until="load", timeout=15000)
        await page.wait_for_timeout(cfg.render_settle_ms)
        el = await page.query_selector("[data-cap-section]")
        if el is None:
            return None, "no [data-cap-section] node in rebuilt doc"
        box = await el.bounding_box()
        if not box or box["width"] < 1 or box["height"] < 1:
            return None, "rebuilt section has zero size"
        png = await el.screenshot(type="png")
        return png, None
    except Exception as exc:  # render failure is a finding, not a crash
        return None, f"render error: {exc}"
    finally:
        await ctx.close()
