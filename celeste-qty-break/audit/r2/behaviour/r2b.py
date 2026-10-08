"""Round-2 behaviour verifier helpers (Celeste dev theme 146164154419 only; TC behaviour comes from its source,
read in round 1 under audit/behaviour/tc-src/).

- open_cl(): harness-identical load (same viewports, URL with &no_popup=1, same sweep, same dev-theme refusal) in a
  FRESH context, plus: popup-vendor scripts aborted (as round 1 did), every /cart/add aborted unless allow_add, checkout
  aborted always, an init-script that timestamps the entrance-animation class changes, a clipboard spy, and CDP
  Network capture so a request's JS initiator (stack) can be read.
- Every console error / page error / failed request is recorded with its source so widget errors can be told apart
  from errors the audit itself induces (aborted vendor scripts)."""
import asyncio, json, os, re, sys, time
HERE = os.path.dirname(os.path.abspath(__file__))
AUDIT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, AUDIT)
sys.path.insert(0, os.path.join(AUDIT, "behaviour"))
import harness as H   # noqa: E402
import bt             # noqa: E402

AREA = "r2behaviour"
VENDOR_RE = re.compile(r"recart|attn\.tv|attentivemobile|postscript\.io|justuno|privy\.com|wisepops|static\.klaviyo\.com/onsite/js/(?!.*klaviyo\.js)|klaviyo\.com/forms|fomo", re.I)
VENDOR_ROUTE = re.compile(r".*(recart|attn\.tv|attentivemobile|postscript|justuno|privy|wisepops|klaviyo|fomo).*", re.I)

INIT_JS = r"""
(() => {
  // 1) entrance-animation timeline: when each observed block gains clx-pk-anim / is-visible
  window.__anim = []; window.__animIO = [];
  const t0 = performance.now();
  // our own IntersectionObserver on each animated block: when did it FIRST intersect (the widget's IO fires in the same frame)
  const seenIO = new WeakSet();
  const io = new IntersectionObserver(es => es.forEach(en => { if (!en.isIntersecting) return; io.unobserve(en.target);
      const name = ['clx-pk__qty', 'clx-pk__colors', 'clx-pk__bundle-inner', 'clx-pk__price-row'].find(c => en.target.classList.contains(c)) || en.target.className;
      window.__animIO.push({t: Math.round(performance.now() - t0), el: name}); }));
  const mo = new MutationObserver(ms => { for (const m of ms) { const el = m.target; if (!el.classList) continue;
      if (!(el.classList.contains('clx-pk-anim') || /clx-pk-anim/.test(m.oldValue || ''))) continue;
      if (!seenIO.has(el)) { seenIO.add(el); io.observe(el); }
      const name = ['clx-pk__qty', 'clx-pk__colors', 'clx-pk__bundle-inner', 'clx-pk__price-row'].find(c => el.classList.contains(c)) || el.className;
      window.__anim.push({t: Math.round(performance.now() - t0), el: name, cls: (el.classList.contains('is-visible') ? 'is-visible' : 'anim-only')}); } });
  const start = () => mo.observe(document.documentElement, {subtree: true, attributes: true, attributeFilter: ['class'], attributeOldValue: true});
  if (document.documentElement) start(); else document.addEventListener('readystatechange', start, {once: true});
  // 2) clipboard spy (wraps, still calls through)
  window.__clip = [];
  try {
    const c = navigator.clipboard;
    if (c && c.writeText) { const orig = c.writeText.bind(c); c.writeText = (txt) => { window.__clip.push(String(txt)); return orig(txt); }; }
  } catch (e) { window.__clipErr = String(e); }
  // 3) fetch / XHR log with a JS stack (who asked for /cart/add)
  window.__net = [];
  const of = window.fetch;
  window.fetch = function (input, init) { try { const u = typeof input === 'string' ? input : (input && input.url) || '';
      if (/cart\/(add|change|update|clear)|discount\//.test(u)) window.__net.push({t: Math.round(performance.now() - t0), via: 'fetch', url: u, method: (init && init.method) || 'GET', body: init && typeof init.body === 'string' ? init.body.slice(0, 300) : (init && init.body ? Object.prototype.toString.call(init.body) : null), stack: (new Error().stack || '').split('\n').slice(2, 9).join(' | ')}); } catch (e) {}
    return of.apply(this, arguments); };
  const oo = XMLHttpRequest.prototype.open, os = XMLHttpRequest.prototype.send;
  XMLHttpRequest.prototype.open = function (m, u) { this.__u = u; this.__m = m; return oo.apply(this, arguments); };
  XMLHttpRequest.prototype.send = function (b) { try { if (/cart\/(add|change|update|clear)|discount\//.test(this.__u || '')) window.__net.push({t: Math.round(performance.now() - t0), via: 'xhr', url: this.__u, method: this.__m, body: typeof b === 'string' ? b.slice(0, 300) : null, stack: (new Error().stack || '').split('\n').slice(2, 9).join(' | ')}); } catch (e) {}
    return os.apply(this, arguments); };
})();
"""


class Rec:
    """Console / page errors / failed requests / cart requests, with sources."""
    def __init__(self, label):
        self.label = label
        self.t0 = time.time()
        self.console, self.pageerrors, self.failed, self.cartreqs, self.blocked = [], [], [], [], []

    def attach(self, pg):
        def on_console(m):
            if m.type in ("error", "warning"):
                loc = m.location or {}
                self.console.append({"t": round(time.time() - self.t0, 2), "type": m.type, "text": m.text[:300],
                                     "url": (loc.get("url") or "")[:200], "line": loc.get("lineNumber")})
        pg.on("console", on_console)
        pg.on("pageerror", lambda e: self.pageerrors.append({"t": round(time.time() - self.t0, 2), "msg": (getattr(e, "message", None) or str(e))[:300],
                                                             "stack": (getattr(e, "stack", None) or "")[:900]}))
        pg.on("requestfailed", lambda r: self.failed.append({"t": round(time.time() - self.t0, 2), "url": r.url[:200], "type": r.resource_type,
                                                             "err": (r.failure or "")[:80] if isinstance(r.failure, str) else str(r.failure)[:80],
                                                             "ours": bool(VENDOR_RE.search(r.url)) or any(k in r.url for k in ("/cart/add", "/checkout"))}))
        pg.on("request", lambda r: self.cartreqs.append({"t": round(time.time() - self.t0, 2), "m": r.method, "u": r.url[:200],
                                                         "body": (r.post_data or "")[:1500] if r.method == "POST" else None})
              if any(k in r.url for k in ("/cart/add", "/cart/change", "/cart/update", "/cart/clear", "/discount/")) else None)

    @staticmethod
    def source(url, text=""):
        if "ERR_FAILED" in text and (VENDOR_RE.search(url or "") or "/cart/add" in (url or "") or "checkout" in (url or "")):
            return "induced-by-audit"
        if not url:
            return "unknown"
        if "/products/" in url and "celestelamour.com" in url:
            return "pdp-document (widget or theme inline)"
        if "/cdn/shop/t/" in url or "celestelamour.com/cdn/" in url:
            return "theme-asset"
        if "celestelamour.com" in url:
            return "store-other"
        return "third-party"

    def summary(self):
        """Every console error / page error with its source. The widget's script is inline in the product document,
        so a widget error carries the /products/ page URL (console) or a stack frame on it (page error)."""
        cons_err = [dict(c, src=self.source(c["url"], c["text"])) for c in self.console if c["type"] == "error"]
        pe = []
        for p in self.pageerrors:
            st = p["stack"]
            frame = next((ln for ln in st.split("\n")[1:] if "http" in ln), "")
            m = re.search(r"(https?://[^\s)]+)", frame)
            pe.append(dict(p, src=self.source(m.group(1) if m else "", p["msg"]), frame=frame.strip()[:200]))
        by = {}
        for c in cons_err + pe:
            by[c["src"]] = by.get(c["src"], 0) + 1
        return {"consoleErrors": len(cons_err), "pageErrors": len(pe), "bySource": by,
                "notInduced": [c for c in cons_err + pe if c["src"] != "induced-by-audit"][:25],
                "widgetSuspects": [c for c in cons_err + pe if c["src"].startswith("pdp-document")][:10],
                "failedRequests_ours": len([f for f in self.failed if f["ours"]]),
                "failedRequests_other": [f for f in self.failed if not f["ours"]][:15],
                "warnings": len([c for c in self.console if c["type"] == "warning"])}


async def open_cl(s, site, vp, extra_query="", allow_add=False, block_vendors=True, cdp=False, wait_ms=5000, grant_clipboard=True):
    """A fresh context per call (throwaway cart/session). Same load path as harness.Session.open."""
    if s.browser is None:
        s.browser = await s.pw.chromium.launch(headless=True)
    opts = dict(H.VIEWPORTS[vp])
    # every Celeste storefront context carries the QA bot token so Shopify analytics files it as a bot (never strip it)
    if H.QA_UA_TOKEN not in opts["user_agent"]:
        opts["user_agent"] = opts["user_agent"] + " " + H.QA_UA_TOKEN
    ctx = await s.browser.new_context(**opts)
    s.contexts.append(ctx)
    if grant_clipboard:
        try:
            await ctx.grant_permissions(["clipboard-read", "clipboard-write"], origin="https://celestelamour.com")
        except Exception:
            pass
    if block_vendors:
        async def _v(route):
            if VENDOR_RE.search(route.request.url):
                await route.abort()
            else:
                await route.continue_()
        await ctx.route(VENDOR_ROUTE, _v)

    async def _no_checkout(route):
        # Shop Pay's automatic asset preload is a script, not a checkout visit: answer it locally (no server hit,
        # no induced console error). Anything else under /checkout is refused.
        if "preloads.js" in route.request.url:
            await route.fulfill(status=200, content_type="application/javascript", body="/* audit: preload answered locally */")
        else:
            await route.abort()
    await ctx.route("**/checkout**", _no_checkout)
    await ctx.route("**/checkouts/**", _no_checkout)
    adds = []
    if not allow_add:
        async def _no_add(route):
            adds.append({"url": route.request.url, "body": (route.request.post_data or "")[:5000]})
            await route.abort()
        await ctx.route("**/cart/add**", _no_add)
    await ctx.add_init_script(INIT_JS)
    pg = await ctx.new_page()
    pg._blocked_adds = adds
    rec = Rec("%s_%s" % (site, vp))
    rec.attach(pg)
    pg._rec = rec
    if cdp:
        cd = await ctx.new_cdp_session(pg)
        await cd.send("Network.enable")
        pg._initiators = []

        def _rws(ev):
            u = ev.get("request", {}).get("url", "")
            if "/cart/add" in u or "/cart/change" in u:
                ini = ev.get("initiator", {})
                frames = []
                st = ini.get("stack")
                while st:
                    for f in st.get("callFrames", [])[:12]:
                        frames.append("%s %s:%s:%s" % (f.get("functionName") or "(anon)", f.get("url", "")[-90:], f.get("lineNumber"), f.get("columnNumber")))
                    st = st.get("parent")
                    if len(frames) > 30:
                        break
                pg._initiators.append({"url": u, "method": ev.get("request", {}).get("method"), "post": (ev.get("request", {}).get("postData") or "")[:400],
                                       "type": ini.get("type"), "frames": frames[:30]})
        cd.on("Network.requestWillBeSent", _rws)
        pg._cdp = cd
    url = H.URLS[site] + extra_query
    await pg.goto(url, wait_until="domcontentloaded", timeout=90000)
    await pg.wait_for_timeout(wait_ms)
    await pg.evaluate("() => document.fonts && document.fonts.ready")
    tid = await pg.evaluate("() => window.Shopify && Shopify.theme && Shopify.theme.id")
    if tid != H.DEV_THEME:
        raise RuntimeError("Celeste page is on theme %r, not the dev theme %d - refusing" % (tid, H.DEV_THEME))
    await H.sweep(pg)
    await pg.wait_for_timeout(1500)
    await H.sweep(pg)
    await pg.add_style_tag(content="#recart-popup-root,[id^=recart-],.recart-popup,[class*='clc-modal'],[class*='clc-teaser'],[class*='clc-overlay']{display:none!important}")
    return pg


def dump(obj, name):
    return H.dump(obj, "%s/%s" % (AREA, name))


SHOTS = os.path.join(AUDIT, "shots", AREA)


async def page_shot(pg, name):
    os.makedirs(SHOTS, exist_ok=True)
    p = os.path.join(SHOTS, name + ".png")
    try:
        await pg.screenshot(path=p)
        return p
    except Exception as e:
        return "shot-fail " + str(e)[:80]


async def el_shot(pg, sel, name, pad=8):
    os.makedirs(SHOTS, exist_ok=True)
    p = os.path.join(SHOTS, name + ".png")
    try:
        box = await pg.locator(sel).first.bounding_box()
        if not box:
            return "no-box"
        vw = await pg.evaluate("() => innerWidth")
        vh = await pg.evaluate("() => innerHeight")
        x0, y0 = max(0, box["x"] - pad), max(0, box["y"] - pad)
        await pg.screenshot(path=p, clip={"x": x0, "y": y0, "width": min(vw - x0, box["width"] + 2 * pad), "height": min(vh - y0, box["height"] + 2 * pad)})
        return p
    except Exception as e:
        return "shot-fail " + str(e)[:80]
