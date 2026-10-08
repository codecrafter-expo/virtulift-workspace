"""STEP 1 — launch (stealth-lite), navigate, detect bot challenges.

Stealth-lite only: realistic UA, navigator.webdriver removed (init script),
human-ish pacing. We do NOT solve challenges, rotate fingerprints, or hammer.
If blocked we record status=blocked and move on; the run aborts (prompting for
PROXY) when the block-rate exceeds ~10% (enforced by the caller in pipeline.py).
"""

from __future__ import annotations

from dataclasses import dataclass

from playwright.async_api import (
    Browser,
    BrowserContext,
    Page,
    Playwright,
    TimeoutError as PWTimeoutError,
)

from .determinism import INIT_SCRIPT, apply_context_options

# Args that make headless Chromium behave more like a real browser without
# heavyweight stealth plugins (those are Phase 6).
_LAUNCH_ARGS = [
    "--disable-blink-features=AutomationControlled",
    "--no-sandbox",
    "--disable-dev-shm-usage",
    "--disable-gpu",
    "--font-render-hinting=none",
]

_CHALLENGE_TITLE_MARKERS = (
    "just a moment",
    "attention required",
    "checking your browser",
    "verify you are human",
    "access denied",
)
_CHALLENGE_DOM_SELECTORS = (
    "#challenge-running",
    "#cf-challenge-running",
    "div.cf-browser-verification",
    "#px-captcha",
    "iframe[src*='challenges.cloudflare.com']",
)


@dataclass
class NavResult:
    status: str           # "ok" | "blocked"
    http_status: int | None
    blocked_reason: str | None = None


async def launch_browser(pw: Playwright, proxy: str | None) -> Browser:
    proxy_opt = {"server": proxy} if proxy else None
    return await pw.chromium.launch(headless=True, args=_LAUNCH_ARGS, proxy=proxy_opt)


async def new_capture_context(
    browser: Browser,
    *,
    width: int,
    device_scale: int,
    user_agent: str,
    locale: str,
    timezone: str,
) -> BrowserContext:
    ctx = await browser.new_context(
        **apply_context_options(
            width=width,
            device_scale=device_scale,
            user_agent=user_agent,
            locale=locale,
            timezone=timezone,
        )
    )
    # Determinism + stealth-lite must be in place before any page script runs.
    await ctx.add_init_script(INIT_SCRIPT)
    return ctx


async def navigate(page: Page, url: str, *, settle_timeout_ms: int) -> NavResult:
    """Navigate with human-ish pacing and classify blocks."""
    http_status: int | None = None
    try:
        resp = await page.goto(url, wait_until="domcontentloaded", timeout=settle_timeout_ms * 2)
        http_status = resp.status if resp else None
    except PWTimeoutError:
        return NavResult(status="blocked", http_status=None, blocked_reason="nav-timeout")

    # HTTP-level block signals.
    if http_status in (403, 429, 503):
        if await _looks_like_challenge(page):
            return NavResult(status="blocked", http_status=http_status, blocked_reason=f"http-{http_status}-challenge")
        return NavResult(status="blocked", http_status=http_status, blocked_reason=f"http-{http_status}")

    # DOM/title-level challenge signals (Cloudflare interstitial, PerimeterX, etc.).
    if await _looks_like_challenge(page):
        return NavResult(status="blocked", http_status=http_status, blocked_reason="challenge-dom")

    return NavResult(status="ok", http_status=http_status)


async def _looks_like_challenge(page: Page) -> bool:
    try:
        title = (await page.title() or "").lower()
    except Exception:
        title = ""
    if any(m in title for m in _CHALLENGE_TITLE_MARKERS):
        return True
    for sel in _CHALLENGE_DOM_SELECTORS:
        try:
            if await page.query_selector(sel):
                return True
        except Exception:
            continue
    return False
