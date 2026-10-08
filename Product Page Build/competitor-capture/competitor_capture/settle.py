"""Settle loop (spec §DETERMINISM): scroll to trigger lazy-load, then
screenshot -> re-screenshot -> compare; proceed when stable or on timeout.

Only snapshot after settle. Returns whether the page reached a stable state
(False => caller marks the page `partial`).
"""

from __future__ import annotations

from playwright.async_api import Page

# Compare two full-page screenshots; if their byte-identical-ish similarity is
# above this, the page is "stable". We use a cheap byte-diff ratio since motion
# is already frozen, so remaining diffs come from late-loading content.
_STABLE_RATIO = 0.999
_POLL_INTERVAL_MS = 600


async def scroll_full_page(page: Page) -> None:
    """Scroll top->bottom in steps to trigger lazy-loading, then back to top."""
    await page.evaluate(
        """async () => {
            const sleep = (ms) => new Promise(r => setTimeout(r, ms));
            const step = Math.max(window.innerHeight * 0.8, 400);
            let y = 0;
            const max = () => Math.max(
                document.body.scrollHeight, document.documentElement.scrollHeight);
            while (y < max()) {
                window.scrollTo(0, y);
                await sleep(120);
                y += step;
            }
            window.scrollTo(0, max());
            await sleep(200);
            window.scrollTo(0, 0);
            await sleep(120);
        }"""
    )
    # Force-load native lazy images that only swap on viewport entry.
    await page.evaluate(
        """() => {
            document.querySelectorAll('img[loading="lazy"]').forEach(i => i.loading = 'eager');
            document.querySelectorAll('img[data-src]').forEach(i => {
                if (!i.src && i.dataset.src) i.src = i.dataset.src;
            });
        }"""
    )


def _similarity(a: bytes, b: bytes) -> float:
    if not a or not b:
        return 0.0
    if a == b:
        return 1.0
    n = min(len(a), len(b))
    if n == 0:
        return 0.0
    same = sum(1 for i in range(0, n, 97) if a[i] == b[i])  # sampled byte compare
    sampled = (n + 96) // 97
    length_penalty = min(len(a), len(b)) / max(len(a), len(b))
    return (same / sampled) * length_penalty


async def settle(page: Page, *, timeout_ms: int) -> bool:
    """Run the settle loop. Return True if stable before timeout, else False."""
    await scroll_full_page(page)
    try:
        await page.wait_for_load_state("networkidle", timeout=min(timeout_ms, 8000))
    except Exception:
        pass  # networkidle is best-effort; the screenshot compare is the real gate

    elapsed = 0
    prev = await page.screenshot(full_page=True)
    while elapsed < timeout_ms:
        await page.wait_for_timeout(_POLL_INTERVAL_MS)
        elapsed += _POLL_INTERVAL_MS
        cur = await page.screenshot(full_page=True)
        if _similarity(prev, cur) >= _STABLE_RATIO:
            return True
        prev = cur
        await scroll_full_page(page)
    return False
