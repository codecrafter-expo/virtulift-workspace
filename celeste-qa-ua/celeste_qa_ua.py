"""Mark test-browser traffic to the Celeste storefront as a bot, so Shopify Analytics leaves it out.

Shopify decides "human or bot" from the User-Agent *request header* (tested 2026-10-06: a header
carrying "CelesteQAbot" is filed as bot even when navigator.userAgent looks like a real iPhone; the
reverse is filed as human). So this module rewrites the header only, and only on requests to the
store. The page's own JavaScript still sees the device's normal user agent, and requests to every
other site (competitors, CDNs, apps) go out untouched.

Usage - one line near the top of any Playwright script, sync or async:

    import celeste_qa_ua  # noqa: F401

Importing patches Playwright for the whole process: every context created afterwards (new_context,
new_page, launch_persistent_context, connect_over_cdp) gets the tag, including requests that the
script's own route handlers pass on with route.continue_() / route.fetch(), and context.request calls.
"""
import re
import weakref

TOKEN = "(compatible; CelesteQAbot/1.0; +https://celestelamour.com/robots.txt)"
STORE_URL = re.compile(r"^https?://([^/?#]*\.)?(celestelamour\.com|5k20rb-1r\.myshopify\.com)(:\d+)?([/?#]|$)", re.I)
FALLBACK_UA = "Mozilla/5.0 " + TOKEN


def tag(ua):
    """Return ua with the CelesteQAbot token appended (idempotent)."""
    ua = (ua or "").strip()
    if "CelesteQAbot" in ua:
        return ua
    return (ua + " " + TOKEN) if ua else FALLBACK_UA


def is_store(url):
    return bool(url and STORE_URL.match(url))


def _tagged_headers(base):
    h = dict(base or {})
    key = next((k for k in h if k.lower() == "user-agent"), "user-agent")
    h[key] = tag(h.get(key))
    return h


def _route_headers(route, headers):
    """Headers for a store request leaving through a route: the caller's override, else the request's own."""
    return _tagged_headers(headers if headers is not None else route.request.headers)


_done = weakref.WeakSet()


def _install():
    from playwright import sync_api as S, async_api as A

    if getattr(S.Route, "_celeste_qa_ua", False):
        return

    # --- requests that a script's own route handler passes on ---------------------------------
    for mod, is_async in ((S, False), (A, True)):
        R = mod.Route
        for name in ("continue_", "fetch"):
            orig = getattr(R, name)

            def make(orig, is_async):
                if is_async:
                    async def wrapper(self, *, url=None, headers=None, **kw):
                        if is_store(url or self.request.url):
                            headers = _route_headers(self, headers)
                        return await orig(self, url=url, headers=headers, **kw)
                else:
                    def wrapper(self, *, url=None, headers=None, **kw):
                        if is_store(url or self.request.url):
                            headers = _route_headers(self, headers)
                        return orig(self, url=url, headers=headers, **kw)
                wrapper.__wrapped__ = orig
                return wrapper

            setattr(R, name, make(orig, is_async))

        # --- context.request / playwright.request calls ----------------------------------------
        API = mod.APIRequestContext
        for name in ("fetch", "get", "post", "put", "patch", "delete", "head"):
            orig = getattr(API, name)

            def target(a, kw):
                u = a[0] if a else kw.get("url", kw.get("url_or_request"))
                return u if isinstance(u, str) else getattr(u, "url", "")

            def make_api(orig, is_async):
                if is_async:
                    async def wrapper(self, *a, headers=None, **kw):
                        if is_store(target(a, kw)):
                            headers = _tagged_headers(headers)
                        return await orig(self, *a, headers=headers, **kw)
                else:
                    def wrapper(self, *a, headers=None, **kw):
                        if is_store(target(a, kw)):
                            headers = _tagged_headers(headers)
                        return orig(self, *a, headers=headers, **kw)
                wrapper.__wrapped__ = orig
                return wrapper

            setattr(API, name, make_api(orig, is_async))

    # --- every browser context: a store-only route that tags the header -------------------------
    def apply_sync(ctx):
        if ctx in _done:
            return ctx
        _done.add(ctx)
        ctx.route(STORE_URL, lambda route: route.fallback(headers=_route_headers(route, None)))
        return ctx

    async def apply_async(ctx):
        if ctx in _done:
            return ctx
        _done.add(ctx)

        async def handler(route):
            await route.fallback(headers=_route_headers(route, None))

        await ctx.route(STORE_URL, handler)
        return ctx

    def wrap_sync(cls, name, pick):
        orig = getattr(cls, name)

        def wrapper(self, *a, **kw):
            out = orig(self, *a, **kw)
            for ctx in pick(out):
                apply_sync(ctx)
            return out
        wrapper.__wrapped__ = orig
        setattr(cls, name, wrapper)

    def wrap_async(cls, name, pick):
        orig = getattr(cls, name)

        async def wrapper(self, *a, **kw):
            out = await orig(self, *a, **kw)
            for ctx in pick(out):
                await apply_async(ctx)
            return out
        wrapper.__wrapped__ = orig
        setattr(cls, name, wrapper)

    itself = lambda ctx: [ctx]
    page_ctx = lambda page: [page.context]
    browser_ctxs = lambda browser: list(browser.contexts)
    for mod, wrap in ((S, wrap_sync), (A, wrap_async)):
        wrap(mod.Browser, "new_context", itself)
        wrap(mod.Browser, "new_page", page_ctx)
        wrap(mod.BrowserType, "launch_persistent_context", itself)
        wrap(mod.BrowserType, "connect_over_cdp", browser_ctxs)
        wrap(mod.BrowserType, "connect", browser_ctxs)

    S.Route._celeste_qa_ua = True


_install()
