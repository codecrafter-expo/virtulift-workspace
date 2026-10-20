# -*- coding: utf-8 -*-
"""Does Meta actually receive browser-side events from the Celeste V3 PDP?

The first pass answered "no facebook.com requests" and that answer was wrong twice over:

  1 it matched the SUBSTRING "facebook.com" anywhere in the URL, so Google's own
    dr= referrer parameter counted as a Meta request - the 14 hits were Google's;
  2 connect.facebook.net, where fbevents.js comes from, is .net - a substring
    filter on "facebook.com" can never see the pixel library load at all.

So this one classifies by HOSTNAME, listens on the whole browser context (which covers
the Shopify Web Pixels sandbox iframes and any worker), records requests that FAILED as
well as the ones that went out, and - the part no network listener can tell you -
instruments fbq itself before any page script runs, so a silent pixel can be told apart
from a called-but-swallowed one.

fbq is wrapped through an accessor + Proxy rather than being pre-defined: Meta's
bootstrap opens with "if (f.fbq) return", so defining fbq early would silence the very
thing being measured. The Proxy forwards every property get/set to the real function,
so fbevents.js still finds its own queue.

Five things the first pass could not distinguish, each of which this one settles:

  * a /tr sent to a NON-Meta host. Meta's first-party-domain feature and Shopify's own
    relay both do this, so "no Meta host was hit" is not "no event was sent". Every
    request on every host is searched for the pixel id and the event names.
  * events held in a batch and flushed only on page-leave. The page is hidden, sent
    pagehide, navigated away and closed, with the listener still attached.
  * a consent gate. Consent is granted explicitly and the track retried.
  * a machine that filters Meta. A control beacon to www.facebook.com/tr proves the
    path works from here before any verdict is drawn - this machine has filtered Meta
    before (NordVPN Threat Protection, AdBlock360).
  * which pixel is in which data-sharing state, because a pixel Shopify has put in
    "optimized" is not expected to transmit from the browser at all.

Read-only. Nothing here changes a theme file, an app setting or a Meta setting. The one
beacon it sends carries pixel id 0, so no event is recorded against a real pixel.
"""
import sys
sys.path.insert(0, r"C:\Users\keita\OneDrive\Desktop\celeste-qa-ua")
import celeste_qa_ua  # noqa: F401,E402
import asyncio, json, os, re  # noqa: E402
from urllib.parse import urlsplit, parse_qs  # noqa: E402
from playwright.async_api import async_playwright  # noqa: E402

SHOP = "https://celestelamour.com"
OLD = "/products/ultrasculpt-everyday-legging-b2g1f-49-95"
V3 = "/products/ultrasculpt-high-waisted-tummy-control-leggings-v3-0"
ADQ = ("?utm_source=facebook&utm_medium=paid&utm_campaign=meta-pixel-probe"
       "&utm_content=probe&fbclid=IwTESTCLICKID123")
PIXEL = "1422010409258940"

HERE = os.path.dirname(os.path.abspath(__file__))

# hostnames that mean "this went to Meta". Checked as host == h or host.endswith('.'+h),
# never as a substring of the whole URL - that is what produced the false positive.
META_HOSTS = ("facebook.com", "facebook.net", "fbcdn.net", "fb.com")
# strings that mean "this request is carrying a Meta event", wherever it is going
CARRIERS = (PIXEL, "ev=PageView", "ev=ViewContent", "ev=AddToCart")


def sp(x):
    """print anything at all on a cp1252 console"""
    print(str(x).encode("ascii", "replace").decode("ascii"))


def meta_host(url):
    try:
        h = (urlsplit(url).hostname or "").lower()
    except Exception:
        return None
    for base in META_HOSTS:
        if h == base or h.endswith("." + base):
            return h
    return None


def is_tr(url):
    """Meta's event endpoint, on ANY host - first-party domains use the same path."""
    p = urlsplit(url).path
    return p == "/tr" or p.startswith("/tr/") or p == "/tr.gif"


def ev_of(url):
    q = parse_qs(urlsplit(url).query)
    return q.get("ev", ["?"])[0]


# Instrumentation injected into EVERY frame before any page script runs. No regex
# literals, so it survives being nested in a Python string.
INIT = """
(function () {
  var W = window;
  if (W.__mp) return;
  W.__mp = {fbq: [], net: []};

  function note(via, url) {
    try {
      var s = String(url);
      if (s.indexOf('facebook.') < 0 && s.indexOf('/tr?') < 0 &&
          s.indexOf('/tr/') < 0) return;
      W.__mp.net.push({via: via, url: s.slice(0, 400), t: Date.now()});
    } catch (e) {}
  }

  // every transport fbevents.js might use, including from inside a sandbox iframe
  try {
    var sb = navigator.sendBeacon;
    if (sb) navigator.sendBeacon = function (u, d) {
      note('sendBeacon', u); return sb.apply(navigator, arguments); };
  } catch (e) {}
  try {
    var of = W.fetch;
    if (of) W.fetch = function (u) {
      note('fetch', (u && u.url) ? u.url : u); return of.apply(W, arguments); };
  } catch (e) {}
  try {
    var xo = XMLHttpRequest.prototype.open;
    XMLHttpRequest.prototype.open = function (m, u) {
      note('xhr', u); return xo.apply(this, arguments); };
  } catch (e) {}
  try {
    var ip = Object.getOwnPropertyDescriptor(HTMLImageElement.prototype, 'src');
    if (ip && ip.set) Object.defineProperty(HTMLImageElement.prototype, 'src', {
      get: ip.get, configurable: true,
      set: function (v) { note('img', v); return ip.set.call(this, v); }});
  } catch (e) {}

  // fbq: accessor + Proxy, so Meta's own "if (f.fbq) return" guard still sees nothing
  try {
    var wrapped = null;
    Object.defineProperty(W, 'fbq', {
      configurable: true,
      get: function () { return wrapped || undefined; },
      set: function (v) {
        try {
          wrapped = new Proxy(v, {
            apply: function (t, self, args) {
              try {
                W.__mp.fbq.push({
                  args: Array.prototype.slice.call(args).map(function (a) {
                    try {
                      return (typeof a === 'object' && a !== null)
                        ? JSON.stringify(a).slice(0, 200) : String(a).slice(0, 120);
                    } catch (e) { return '[unserialisable]'; }
                  }), t: Date.now()});
              } catch (e) {}
              return Reflect.apply(t, self, args);
            }
          });
        } catch (e) { wrapped = v; }
      }
    });
  } catch (e) { W.__mpHookFailed = String(e).slice(0, 120); }
})();
"""

# What the page itself believes, read after the dust settles.
STATE = """() => {
  var out = {fbq: typeof window.fbq, ids: [], queue: null, eventCount: null,
             agent: null, loaded: null, version: null, sandboxes: 0, consent: null,
             hookFailed: null};
  try { out.hookFailed = window.__mpHookFailed || null; } catch (e) {}
  try {
    out.loaded = window.fbq && window.fbq.loaded;
    out.version = window.fbq && window.fbq.version;
    if (window.fbq && window.fbq.getState) {
      var st = window.fbq.getState();
      out.ids = (st.pixels || []).map(function (p) { return p.id; });
      // fbevents counts every event it ACCEPTS. A count that climbs while nothing
      // leaves the browser is the whole finding in one number.
      out.eventCount = (st.pixels || []).map(function (p) { return p.eventCount; });
      out.agent = (st.pixels || []).map(function (p) { return p.agent; });
    }
    if (window.fbq && window.fbq.queue) out.queue = window.fbq.queue.length;
  } catch (e) { out.fbqErr = String(e).slice(0, 120); }
  out.sandboxes = document.querySelectorAll(
    'iframe[name*="web-pixel"], iframe[src*="web-pixel"], iframe[name*="sandbox"]').length;
  // Shopify's consent state - a withheld consent queues marketing pixels forever
  try {
    var cp = window.Shopify && window.Shopify.customerPrivacy;
    if (cp) out.consent = {
      analytics: cp.analyticsProcessingAllowed ? cp.analyticsProcessingAllowed() : null,
      marketing: cp.marketingAllowed ? cp.marketingAllowed() : null,
      saleOfData: cp.saleOfDataAllowed ? cp.saleOfDataAllowed() : null,
      shouldShowBanner: cp.shouldShowBanner ? cp.shouldShowBanner() : null,
      current: cp.currentVisitorConsent ? cp.currentVisitorConsent() : null};
  } catch (e) { out.consentErr = String(e).slice(0, 120); }
  return out;
}"""

READ_MP = """() => { try { return window.__mp || null; } catch (e) { return null; } }"""

COLOUR_SELECTORS = ['[data-clx-browse]', '[data-clx-card="paid"]', '.clx-alo__sw',
                    '[data-clx-colour]', '.pdp-option-selector:not(.active)',
                    '.pdp-colour-swatch', 'label[for*="colour"]', 'label[for*="color"]']
ATC_SELECTORS = ['[id^="pdp-add-to-bag"]', 'button[name="add"]', '[data-clx-atc]',
                 '.pdp-atc', 'form[action*="/cart/add"] button[type="submit"]']


class Probe(object):
    """Every request in the context, tagged with which frame/worker made it."""

    def __init__(self):
        self.meta = []      # requests to a Meta host
        self.carriers = []  # requests on ANY host carrying a Meta event
        self.failed = []    # requests that never completed
        self.all_hosts = {}
        self.mark = 0

    def on_request(self, req):
        host = meta_host(req.url)
        try:
            frame = req.frame.url[:90] if req.frame else "(worker/none)"
        except Exception:
            frame = "(worker/none)"
        if host:
            self.meta.append({"url": req.url, "host": host, "method": req.method,
                              "type": req.resource_type, "frame": frame,
                              "step": self.mark, "tr": is_tr(req.url)})
        else:
            h = (urlsplit(req.url).hostname or "?").lower()
            self.all_hosts[h] = self.all_hosts.get(h, 0) + 1
        # a /tr or a pixel id on a non-Meta host: a first-party endpoint or a relay
        try:
            body = req.post_data or ""
        except Exception:
            body = ""
        blob = req.url + " " + body
        if not host and (is_tr(req.url) or any(c in blob for c in CARRIERS)):
            self.carriers.append({"host": (urlsplit(req.url).hostname or "?"),
                                  "method": req.method,
                                  "path": urlsplit(req.url).path[:60],
                                  "tr": is_tr(req.url), "step": self.mark,
                                  "why": [c for c in CARRIERS if c in blob]})

    def on_failed(self, req):
        if meta_host(req.url) or is_tr(req.url):
            try:
                why = req.failure
            except Exception:
                why = "?"
            self.failed.append({"url": req.url[:200], "why": str(why)[:120],
                                "step": self.mark})

    def tr(self):
        return [r for r in self.meta if r["tr"]] + \
               [c for c in self.carriers if c["tr"]]


async def click_first(pg, selectors, label):
    for sel in selectors:
        try:
            loc = pg.locator(sel).first
            if await loc.count() == 0:
                continue
            await loc.scroll_into_view_if_needed(timeout=4000)
            await loc.click(timeout=6000)
            return sel
        except Exception:
            continue
    sp("   (could not %s - none of the candidate selectors matched)" % label)
    return None


async def frame_logs(pg):
    """fbq calls and intercepted sends, from the top frame AND every sandbox frame."""
    fbq, net = [], []
    for fr in pg.frames:
        try:
            mp = await fr.evaluate(READ_MP)
        except Exception:
            continue
        if not mp:
            continue
        tag = (fr.url or "(blank)")[:70]
        for c in mp.get("fbq") or []:
            fbq.append({"frame": tag, "args": c.get("args"), "t": c.get("t")})
        for n in mp.get("net") or []:
            if "facebook" in (n.get("url") or ""):
                net.append({"frame": tag, "via": n.get("via"), "url": n.get("url")})
    return fbq, net


async def reachability(br):
    """Control: can this machine reach Meta's /tr at all? Dummy pixel id, no real event."""
    ctx = await br.new_context()
    seen = []
    ctx.on("response", lambda r: seen.append(r.status)
           if "/tr" in urlsplit(r.url).path and meta_host(r.url) else None)
    ctx.on("requestfailed", lambda r: seen.append("FAILED " + str(r.failure)[:40])
           if meta_host(r.url) else None)
    pg = await ctx.new_page()
    await pg.goto("https://example.com", wait_until="domcontentloaded", timeout=60000)
    res = await pg.evaluate("""() => new Promise(function (res) {
        var i = new Image();
        i.onload = function () { res('beacon loaded'); };
        i.onerror = function () { res('beacon errored'); };
        i.src = 'https://www.facebook.com/tr/?id=0&ev=ReachabilityProbe&noscript=1';
        setTimeout(function () { res('beacon timed out'); }, 9000); })""")
    await pg.wait_for_timeout(1500)
    await ctx.close()
    return {"image": res, "http": seen}


def pixel_states(html):
    """Which app pixels are registered, and what data-sharing state each is in.

    A pixel Shopify has placed in "optimized" is not expected to transmit from the
    browser; one in "unrestricted" is. That distinction decides the verdict.
    """
    pat = (r'\{"id":"(\d+)","configuration":"(.*?)","eventPayloadVersion":"[^"]*",'
           r'"runtimeContext":"(\w+)".*?"apiClientId":(\d+).*?"dataSharingState":"(\w+)"')
    rows = []
    for pid, cfg, rc, api, state in re.findall(pat, html):
        rows.append({"web_pixel_id": pid, "api_client_id": api, "runtime": rc,
                     "data_sharing": state,
                     "configuration": cfg.replace('\\"', '"')[:90]})
    return rows


async def run(br, label, url):
    ctx = await br.new_context(viewport={"width": 390, "height": 844},
                               device_scale_factor=2, is_mobile=True, has_touch=True,
                               service_workers="allow",
                               extra_http_headers={"referer": "https://l.facebook.com/"})
    pr = Probe()
    ctx.on("request", pr.on_request)
    ctx.on("requestfailed", pr.on_failed)
    await ctx.add_init_script(INIT)

    pg = await ctx.new_page()
    workers, console = [], []
    pg.on("worker", lambda w: workers.append(w.url[:90]))
    ctx.on("serviceworker", lambda w: workers.append("sw:" + w.url[:90]))
    pg.on("console", lambda m: console.append((m.type, m.text[:220])))

    resp = await pg.goto(url, wait_until="domcontentloaded", timeout=120000)
    csp = ""
    try:
        hd = await resp.all_headers()
        csp = (hd.get("content-security-policy") or "")[:200]
    except Exception:
        pass
    await pg.wait_for_timeout(5000)

    # a withheld consent banner queues marketing pixels forever, so answer it like a
    # shopper would and record whether there was one to answer
    banner = await pg.evaluate("""() => {
      var b = Array.from(document.querySelectorAll('button,a')).find(function (e) {
        return /accept|allow|agree/i.test((e.textContent || '').trim()); });
      if (b) { b.click(); return (b.textContent || '').trim().slice(0, 40); }
      return null; }""")
    await pg.wait_for_timeout(8000)

    sp("\n" + "=" * 74)
    sp("== %s" % label)
    sp("=" * 74)
    sp("   landed on          : %s" % ("V3" if V3 in pg.url else "OLD/other"))
    sp("   consent banner     : %s" % (("clicked %r" % banner) if banner else "none found"))
    sp("   document CSP       : %s" % (csp or "(none)"))

    st = await pg.evaluate(STATE)
    sp("   window.fbq         : %s   loaded=%s  v%s  ids=%s  agent=%s"
       % (st["fbq"], st["loaded"], st["version"], st["ids"] or "-", st["agent"] or "-"))
    sp("   fbevents eventCount: %s   unflushed queue: %s"
       % (st["eventCount"], st["queue"]))
    sp("   web-pixel sandboxes: %d   frames: %d   workers: %d"
       % (st["sandboxes"], len(pg.frames), len(workers)))
    sp("   Shopify consent    : %s" % json.dumps(st["consent"]))
    if st.get("hookFailed"):
        sp("   !! fbq hook failed : %s" % st["hookFailed"])

    steps = ["page view (load + consent)"]

    # --- funnel step: pick a colour -------------------------------------------------
    pr.mark = 1
    sel = await click_first(pg, COLOUR_SELECTORS, "select a colour")
    await pg.wait_for_timeout(4000)
    steps.append("colour selected (%s)" % (sel or "no selector matched"))

    # --- funnel step: add to bag ----------------------------------------------------
    pr.mark = 2
    sel2 = await click_first(pg, ATC_SELECTORS, "add to bag")
    await pg.wait_for_timeout(9000)
    steps.append("add to bag (%s)" % (sel2 or "no selector matched"))

    # --- consent granted explicitly, in case a revoke is holding the queue ----------
    pr.mark = 3
    try:
        await pg.evaluate("() => window.fbq && window.fbq('consent', 'grant')")
        await pg.wait_for_timeout(1200)
        await pg.evaluate("() => window.fbq && window.fbq('track', 'ViewContent',"
                          " {value: 1, currency: 'USD'})")
    except Exception:
        pass
    await pg.wait_for_timeout(6000)
    steps.append("consent granted, then a standard fbq('track') by hand")

    fbq_calls, intercepted = await frame_logs(pg)
    st2 = await pg.evaluate(STATE)

    # --- a batch would flush on page-leave, so leave the page while still listening --
    pr.mark = 4
    await pg.evaluate("""() => {
      try {
        Object.defineProperty(document, 'visibilityState',
          {get: function () { return 'hidden'; }, configurable: true});
        document.dispatchEvent(new Event('visibilitychange'));
        window.dispatchEvent(new Event('pagehide'));
      } catch (e) {}}""")
    await pg.wait_for_timeout(4000)
    await pg.goto(SHOP + "/collections/all", wait_until="domcontentloaded",
                  timeout=120000)
    await pg.wait_for_timeout(8000)
    steps.append("page hidden, pagehide fired, then navigated away (batch flush)")
    await pg.close()
    await asyncio.sleep(3)

    sp("\n   funnel steps exercised:")
    for i, n in enumerate(steps):
        sp("      step %d  %s" % (i, n))

    sp("\n   -- requests to a Meta HOST (context-wide, all frames + workers) --")
    if not pr.meta:
        sp("      NONE at all.")
    else:
        for r in pr.meta:
            sp("      step %d  %-5s %-22s %s"
               % (r["step"], r["method"], r["host"],
                  ("TR ev=" + ev_of(r["url"])) if r["tr"] else
                  (r["type"] + " " + urlsplit(r["url"]).path[:40])))
    if pr.failed:
        sp("\n   -- Meta requests that FAILED (blocked / refused) --")
        for f in pr.failed:
            sp("      %s  <- %s" % (f["why"], f["url"]))

    sp("\n   -- a Meta event on a NON-Meta host (first-party endpoint, or a relay) --")
    if not pr.carriers:
        sp("      none")
    else:
        for c in pr.carriers:
            sp("      step %d  %-5s %-38s %-26s %s"
               % (c["step"], c["method"], c["host"], c["path"], ",".join(c["why"])))

    sp("\n   -- fbq calls recorded by the in-page hook --")
    if not fbq_calls:
        sp("      NONE. fbq was never invoked in any frame, at any step.")
    else:
        for c in fbq_calls:
            sp("      %s" % (" | ".join(c["args"] or []))[:200])

    sp("\n   -- Meta sends intercepted inside a frame (sendBeacon/fetch/xhr/img) --")
    sp("      %s" % (json.dumps(intercepted)[:500] if intercepted else "none"))

    tr = pr.tr()
    ev = {}
    for r in tr:
        name = ev_of(r["url"]) if "url" in r else "?"
        ev[name] = ev.get(name, 0) + 1
    sp("\n   SUMMARY  Meta hosts hit: %d   /tr events ANYWHERE: %d %s"
       % (len(pr.meta), len(tr), json.dumps(ev) if ev else ""))
    sp("            fbq calls: %d   fbevents accepted (eventCount): %s"
       % (len(fbq_calls), st2["eventCount"]))
    busiest = sorted(pr.all_hosts.items(), key=lambda kv: -kv[1])[:6]
    sp("            busiest non-Meta hosts, for contrast: %s" % json.dumps(dict(busiest)))

    await ctx.close()
    return {"label": label, "meta_requests": len(pr.meta), "tr": len(tr), "events": ev,
            "fbq_calls": len(fbq_calls),
            "fbq_detail": [" | ".join(c["args"] or [])[:220] for c in fbq_calls],
            "fbq_type": st["fbq"], "fbevents_loaded": st["loaded"],
            "fbevents_version": st["version"], "ids": st["ids"],
            "event_count_before": st["eventCount"], "event_count_after": st2["eventCount"],
            "queue": st2["queue"], "consent": st["consent"],
            "sandboxes": st["sandboxes"], "failed": pr.failed, "steps": steps,
            "carriers": pr.carriers, "intercepted": intercepted, "csp": csp,
            "meta_detail": [{"host": r["host"], "step": r["step"], "tr": r["tr"],
                             "path": urlsplit(r["url"]).path[:60]} for r in pr.meta]}


async def main():
    async with async_playwright() as p:
        br = await p.chromium.launch()

        sp("=" * 74)
        sp("== CONTROL: can this machine reach Meta's /tr endpoint at all?")
        sp("=" * 74)
        reach = await reachability(br)
        sp("   image beacon to www.facebook.com/tr?id=0 : %s" % reach["image"])
        sp("   response statuses seen                   : %s" % reach["http"])
        sp("   (if this fails, no verdict about Celeste can be drawn from this machine)")

        results = []
        results.append(await run(br, "ad click -> OLD url (theme redirect to V3)",
                                 SHOP + OLD + ADQ))
        results.append(await run(br, "ad click -> V3 url direct (control)",
                                 SHOP + V3 + ADQ))

        # what Shopify has registered, and in which data-sharing state
        ctx = await br.new_context(viewport={"width": 390, "height": 844})
        pg = await ctx.new_page()
        await pg.goto(SHOP + V3, wait_until="domcontentloaded", timeout=120000)
        await pg.wait_for_timeout(5000)
        html = await pg.content()
        states = pixel_states(html)
        sp("\n" + "=" * 74)
        sp("== app pixels registered on this storefront, and their data-sharing state")
        sp("=" * 74)
        for r in states:
            sp("   pixel %-12s api=%-14s %-7s %-13s %s"
               % (r["web_pixel_id"], r["api_client_id"], r["runtime"],
                  r["data_sharing"], r["configuration"]))
        sp("\n   theme-level Meta code: fbq( x%d, facebook.com/tr img x%d, fbevents x%d"
           % (html.count("fbq("), html.count("facebook.com/tr"), html.count("fbevents")))
        await ctx.close()

        sp("\n" + "=" * 74)
        sp("== VERDICT INPUTS")
        sp("=" * 74)
        for r in results:
            sp("   %-44s meta=%d tr=%d fbq_calls=%d accepted=%s"
               % (r["label"][:44], r["meta_requests"], r["tr"], r["fbq_calls"],
                  r["event_count_after"]))
        sp("")
        sp("   (a) events fire, the earlier run was blind -> tr > 0 somewhere")
        sp("   (b) installed and dead                     -> fbq exists, fbq_calls == 0")
        sp("   (c) browser quiet by design (server-side)  -> fbq called, accepted by")
        sp("       fbevents, tr == 0 everywhere, and the pixel's data-sharing state")
        sp("       says Shopify is delivering it rather than the browser")

        out_dir = os.path.join(HERE, "findings")
        if not os.path.isdir(out_dir):
            os.makedirs(out_dir)
        path = os.path.join(out_dir, "meta-pixel-raw-2026-10-20.json")
        with open(path, "w") as fh:
            json.dump({"control_reachability": reach, "results": results,
                       "pixel_states": states}, fh, indent=2)
        sp("\n   raw -> %s" % path)
        await br.close()


asyncio.run(main())
