"""Shared headless harness for the True Classic vs Celeste pack-selector audit.

Every audit agent imports this so both sites load the same way, popups are cleared the same way,
and measurements come back in the same shape. Each caller gets its OWN headless Chromium - never
use the shared browser pane or the Playwright MCP for this audit (parallel agents would collide).

    import asyncio, harness as H
    async def main():
        async with H.session() as s:
            pg = await s.open("tc3", "m")          # site key, "m" (390x844) or "d" (1440x900)
            print(await H.styles(pg, ["product-pack-selector label"]))
            await H.shot(pg, "product-pack-selector", "tc3_tiers_m")
    asyncio.run(main())

Site keys: tc1 / tc3 / tc6 = True Classic Singles / 3-Pack / 6-Pack (crew long sleeve - the page
the owner pointed at), us = Celeste UltraSculpt, sc = Celeste Sculpt Scrunch (both on the
UNPUBLISHED dev theme 146164154419; open() refuses to return a Celeste page on any other theme). Celeste URLs
carry &no_popup=1, the capture suite's own opt-out (its hidden modal otherwise keeps an Escape handler that scrolls to top).
"""
import celeste_qa_ua  # noqa: F401  (store requests carry CelesteQAbot - global instruction)
import asyncio, contextlib, json, os
from playwright.async_api import async_playwright

ROOT = os.path.dirname(os.path.abspath(__file__))
SHOTS = os.path.join(ROOT, "shots")   # names may contain a subfolder, e.g. "tiers/tc3_m"
DEV_THEME = 146164154419

URLS = {
    "tc1": "https://www.trueclassictees.com/products/black-triblend-long-sleeve",
    "tc3": "https://www.trueclassictees.com/products/classic-long-sleeve-crew-neck-tee-3-pack",
    "tc6": "https://www.trueclassictees.com/products/the-staple-long-sleeve-6-pack",
    "us": "https://celestelamour.com/products/ultrasculpt-everyday-legging-b2g1f-49-95?preview_theme_id=%d&no_popup=1" % DEV_THEME,
    "sc": "https://celestelamour.com/products/lamour-ultrasculpt-high-waisted-scrunch-butt-lifting-tummy-control-pocket-shaping-training-leggings?preview_theme_id=%d&no_popup=1" % DEV_THEME,
    # the pack page (copy product 7999863226419, template tc-pack) - the only page with the TC widget since 2026-10-06
    "pk": "https://celestelamour.com/products/ultrasculpt-high-rise-pocket-legging-packs?preview_theme_id=%d&no_popup=1" % DEV_THEME,
    # the PLUS (1X-4X) pack page - UNLISTED copy 8003770712115, template tc-pack-plus (built 2026-10-08)
    "pkp": "https://celestelamour.com/products/ultrasculpt-plus-pocket-legging-packs?preview_theme_id=%d&no_popup=1" % DEV_THEME,
    # LIVE (published theme) - read-only checks after an approved push; open() then insists on the MAIN theme instead
    "pk_live": "https://celestelamour.com/products/ultrasculpt-high-rise-pocket-legging-packs?no_popup=1",
    "pkp_live": "https://celestelamour.com/products/ultrasculpt-plus-pocket-legging-packs?no_popup=1",
    "us_live": "https://celestelamour.com/products/ultrasculpt-everyday-legging-b2g1f-49-95?no_popup=1",
    "sc_live": "https://celestelamour.com/products/lamour-ultrasculpt-high-waisted-scrunch-butt-lifting-tummy-control-pocket-shaping-training-leggings?no_popup=1",
}
CELESTE = ("us", "sc", "pk", "pkp", "pk_live", "pkp_live", "us_live", "sc_live")
LIVE_THEME = 146022301747
VIEWPORTS = {
    "m": dict(viewport={"width": 390, "height": 844}, device_scale_factor=2, is_mobile=True, has_touch=True,
              user_agent="Mozilla/5.0 (iPhone; CPU iPhone OS 17_5 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.5 Mobile/15E148 Safari/604.1"),
    "m375": dict(viewport={"width": 375, "height": 812}, device_scale_factor=2, is_mobile=True, has_touch=True,
                 user_agent="Mozilla/5.0 (iPhone; CPU iPhone OS 17_5 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.5 Mobile/15E148 Safari/604.1"),
    "d": dict(viewport={"width": 1440, "height": 900}, device_scale_factor=1,
              user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/141.0.0.0 Safari/537.36"),
}

QA_UA_TOKEN = "(compatible; CelesteQAbot/1.0; +https://celestelamour.com/robots.txt)"

# The widget's own nodes - never hidden by the popup sweep.
KEEP = ".clx-pk, .clx-pk-sheet, product-pack-selector, product-colors, t-custom-pack, [class*='custom-pack'], [class*='pdp-modal'], [id*='size-chart']"

SWEEP_JS = """(keep) => {
  if (!document.getElementById('audit-hide')) {
    const st = document.createElement('style'); st.id = 'audit-hide';
    st.textContent = '#PBarNextFrameWrapper,#preview-bar-iframe,iframe[src*="preview_bar"],iframe[id*="preview-bar"]{display:none!important}';
    document.head.appendChild(st);
  }
  // Shopify cookie banner: decline (privacy-preserving choice).
  for (const sel of ['#shopify-pc__banner__btn-decline', 'button[data-testid="decline-button"]']) {
    const b = document.querySelector(sel); if (b) { try { b.click(); } catch (e) {} }
  }
  for (const b of document.querySelectorAll('button')) {
    if (/^\\s*decline\\s*$/i.test(b.textContent || '') && b.offsetParent) { try { b.click(); } catch (e) {} }
  }
  // Remove large fixed overlays (email/SMS capture, spin wheels, chat bubbles) that are not the widget.
  const vw = innerWidth, vh = innerHeight; let removed = 0;
  for (const el of document.querySelectorAll('body *')) {
    if (el.closest(keep)) continue;
    const cs = getComputedStyle(el);
    if (cs.position !== 'fixed' && cs.position !== 'sticky') continue;
    const z = parseInt(cs.zIndex) || 0; const r = el.getBoundingClientRect();
    const big = (r.width * r.height) > vw * vh * 0.25;
    const vendor = /klaviyo|attentive|justuno|jx-|privy|postscript|wheel|spin|popup|modal-overlay|needsclick|gorgias|chat|kustomer|tidio|preview-bar|PBar/i.test((el.id || '') + ' ' + (el.className && el.className.baseVal === undefined ? el.className : ''));
    if ((big && z >= 10) || (vendor && z >= 10) || el.tagName === 'IFRAME' && /preview-bar|attentive|klaviyo|justuno/i.test(el.id + el.src)) {
      el.setAttribute('data-audit-hidden', '1'); el.style.setProperty('display', 'none', 'important'); removed++;
    }
  }
  document.documentElement.style.overflow = ''; document.body.style.overflow = '';
  document.body.classList.remove('overflow-hidden', 'no-scroll', 'klaviyo-prevent-body-scrolling');
  // Celeste's capture modal (clc) scroll-locks the page: <body> position:fixed with a negative top,
  // html.clc-modal-open, and <main>/sections marked [inert] (not clickable). Hiding the modal leaves
  // all three behind, so undo them - otherwise nothing scrolls and every click lands on <body>.
  const b = document.body, bcs = getComputedStyle(b);
  if (bcs.position === 'fixed') {
    const top = parseFloat(bcs.top) || 0;
    b.style.setProperty('position', 'static', 'important'); b.style.setProperty('top', 'auto', 'important');
    if (top < 0) window.scrollTo({top: -top, behavior: 'instant'});
  }
  document.documentElement.classList.remove('clc-modal-open');
  for (const el of document.querySelectorAll('[inert]')) { if (!el.closest('.clx-pk-sheet')) el.removeAttribute('inert'); }
  return removed;
}"""

STYLE_PROPS = ["display", "position", "boxSizing", "width", "height", "minHeight", "paddingTop", "paddingRight",
               "paddingBottom", "paddingLeft", "marginTop", "marginRight", "marginBottom", "marginLeft", "gap",
               "rowGap", "columnGap", "gridTemplateColumns", "flexDirection", "alignItems", "justifyContent",
               "fontFamily", "fontSize", "fontWeight", "lineHeight", "letterSpacing", "textTransform",
               "textDecorationLine", "textAlign", "color", "backgroundColor", "backgroundImage", "borderTopWidth",
               "borderTopStyle", "borderTopColor", "borderBottomWidth", "borderBottomColor", "borderLeftWidth",
               "borderRightWidth", "borderRadius", "boxShadow", "outline", "opacity", "transform", "transition",
               "cursor", "objectFit", "aspectRatio", "zIndex", "overflow", "whiteSpace"]


class Session:
    def __init__(self, pw):
        self.pw, self.browser, self.contexts = pw, None, []

    async def open(self, site, vp="m", wait_ms=5000, extra=""):
        """extra: more query parameters for the URL, e.g. "&pack=6"."""
        if self.browser is None:
            self.browser = await self.pw.chromium.launch(headless=True)
        opts = dict(VIEWPORTS[vp])
        if site in CELESTE:
            # Celeste's analytics counts plain headless/emulated browsers as HUMAN shoppers (and their add-to-carts);
            # a UA carrying CelesteQAbot is classified bot. Every Celeste storefront run must carry it.
            opts["user_agent"] = opts["user_agent"] + " " + QA_UA_TOKEN
        ctx = await self.browser.new_context(**opts)
        self.contexts.append(ctx)
        pg = await ctx.new_page()
        await pg.goto(URLS[site] + extra, wait_until="domcontentloaded", timeout=90000)
        await pg.wait_for_timeout(wait_ms)
        await pg.evaluate("() => document.fonts && document.fonts.ready")
        if site in CELESTE:
            tid = await pg.evaluate("() => window.Shopify && Shopify.theme && Shopify.theme.id")
            want = LIVE_THEME if site.endswith("_live") else DEV_THEME
            if tid != want:
                raise RuntimeError("Celeste page is on theme %r, not the expected theme %d - refusing" % (tid, want))
        await sweep(pg)
        await pg.wait_for_timeout(1500)
        await sweep(pg)       # late popups
        return pg

    async def close(self):
        for c in self.contexts:
            with contextlib.suppress(Exception):
                await c.close()
        if self.browser:
            await self.browser.close()


@contextlib.asynccontextmanager
async def session():
    async with async_playwright() as pw:
        s = Session(pw)
        try:
            yield s
        finally:
            await s.close()


async def sweep(pg):
    """Decline cookies, hide capture popups / chat / the Shopify preview bar. Safe to call any time
    the widget's own popup is NOT open (it keeps .clx-pk-sheet and TC's pack elements regardless)."""
    return await pg.evaluate(SWEEP_JS, KEEP)


async def to(pg, selector, block="center"):
    """Scroll an element to the middle of the viewport (works in headless where IO/rAF may lag)."""
    await pg.evaluate("([s, b]) => { const el = document.querySelector(s); if (el) el.scrollIntoView({block: b}); }", [selector, block])
    await pg.wait_for_timeout(500)


async def styles(pg, selectors, props=None, all_matches=False):
    """Computed styles + rect for each selector (first match, or every match with all_matches)."""
    props = props or STYLE_PROPS
    return await pg.evaluate("""([sels, props, all]) => {
      const out = {};
      for (const s of sels) {
        const els = all ? [...document.querySelectorAll(s)] : [document.querySelector(s)].filter(Boolean);
        out[s] = els.map(el => { const cs = getComputedStyle(el); const r = el.getBoundingClientRect();
          const o = {rect: {x: Math.round(r.x*10)/10, y: Math.round(r.y*10)/10, w: Math.round(r.width*10)/10, h: Math.round(r.height*10)/10},
                     text: (el.innerText || '').trim().slice(0, 80)};
          for (const p of props) o[p] = cs[p]; return o; });
        if (!all) out[s] = out[s][0] || null;
      }
      return out; }""", [selectors, props, all_matches])


async def pseudo(pg, selector, which="::before", props=None):
    props = props or STYLE_PROPS
    return await pg.evaluate("""([s, w, props]) => { const el = document.querySelector(s); if (!el) return null;
      const cs = getComputedStyle(el, w); const o = {content: cs.content}; for (const p of props) o[p] = cs[p]; return o; }""",
                             [selector, which, props])


async def shot(pg, selector, name, pad=0):
    """Element screenshot to shots/<name>.png (scrolls it into view first). Returns the path."""
    path = os.path.join(SHOTS, name + ".png")
    os.makedirs(os.path.dirname(path), exist_ok=True)
    el = pg.locator(selector).first
    await el.scroll_into_view_if_needed()
    await pg.wait_for_timeout(400)
    if pad:
        box = await el.bounding_box()
        await pg.screenshot(path=path, clip={"x": max(0, box["x"] - pad), "y": max(0, box["y"] - pad),
                                             "width": box["width"] + 2 * pad, "height": box["height"] + 2 * pad})
    else:
        await el.screenshot(path=path)
    return path


async def page_shot(pg, name, full=False):
    path = os.path.join(SHOTS, name + ".png")
    os.makedirs(os.path.dirname(path), exist_ok=True)
    await pg.screenshot(path=path, full_page=full)
    return path


def dump(obj, name):
    """Write measurements to audit/data/<name>.json."""
    path = os.path.join(ROOT, "data", name + ".json")
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(obj, f, indent=1, ensure_ascii=False)
    return path


if __name__ == "__main__":
    async def _selftest():
        async with session() as s:
            for site in ("tc3", "us"):
                for vp in ("m", "d"):
                    pg = await s.open(site, vp)
                    sel = "product-pack-selector" if site.startswith("tc") else ".clx-pk"
                    await pg.locator(sel).first.scroll_into_view_if_needed()
                    await pg.wait_for_timeout(600)
                    await page_shot(pg, "_selftest_%s_%s" % (site, vp))
                    print(site, vp, "ok", await pg.evaluate("() => location.host"))
    asyncio.run(_selftest())
