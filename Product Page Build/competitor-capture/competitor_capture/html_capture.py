"""STEP 4 — post-hydration HTML per section.

Serialize each section's outer node AFTER hydration/settle (current DOM, lazy
content expanded). We capture exactly the subtree rooted at the tagged element so
the section is self-contained alongside its de-scoped CSS.
"""

from __future__ import annotations

from playwright.async_api import Page


async def capture_section_html(page: Page, cap_id: str) -> str:
    """Return outerHTML of the live (hydrated) section node, or '' if it vanished."""
    html = await page.evaluate(
        """(capId) => {
            const el = document.querySelector(`[data-cap-section="${capId}"]`);
            return el ? el.outerHTML : '';
        }""",
        cap_id,
    )
    return html or ""


async def collect_asset_urls(page: Page, cap_id: str) -> list[str]:
    """All distinct asset URLs referenced inside the section subtree.

    Covers <img src/srcset>, <source srcset>, <video>/<source src>, inline
    style background-image url(), and <use href> svg sprites. Returns absolute URLs.
    """
    urls = await page.evaluate(
        r"""(capId) => {
            const root = document.querySelector(`[data-cap-section="${capId}"]`);
            if (!root) return [];
            const out = new Set();
            const abs = (u) => { try { return new URL(u, document.baseURI).href; } catch (e) { return null; } };
            const addSrcset = (ss) => {
                if (!ss) return;
                ss.split(',').forEach(part => {
                    const u = part.trim().split(/\s+/)[0];
                    if (u) { const a = abs(u); if (a) out.add(a); }
                });
            };
            root.querySelectorAll('img').forEach(img => {
                if (img.currentSrc) { const a = abs(img.currentSrc); if (a) out.add(a); }
                if (img.getAttribute('src')) { const a = abs(img.getAttribute('src')); if (a) out.add(a); }
                addSrcset(img.getAttribute('srcset'));
            });
            root.querySelectorAll('source').forEach(s => {
                addSrcset(s.getAttribute('srcset'));
                if (s.getAttribute('src')) { const a = abs(s.getAttribute('src')); if (a) out.add(a); }
            });
            root.querySelectorAll('video').forEach(v => {
                if (v.getAttribute('poster')) { const a = abs(v.getAttribute('poster')); if (a) out.add(a); }
                if (v.getAttribute('src')) { const a = abs(v.getAttribute('src')); if (a) out.add(a); }
            });
            root.querySelectorAll('use').forEach(u => {
                const href = u.getAttribute('href') || u.getAttribute('xlink:href');
                if (href && !href.startsWith('#')) { const a = abs(href.split('#')[0]); if (a) out.add(a); }
            });
            // inline background-image url()
            const all = [root, ...root.querySelectorAll('*')];
            all.forEach(el => {
                const bg = getComputedStyle(el).backgroundImage;
                if (bg && bg !== 'none') {
                    const m = bg.matchAll(/url\((['"]?)(.*?)\1\)/g);
                    for (const g of m) {
                        const u = g[2];
                        if (u && !u.startsWith('data:')) { const a = abs(u); if (a) out.add(a); }
                    }
                }
            });
            return Array.from(out);
        }""",
        cap_id,
    )
    return list(urls or [])
