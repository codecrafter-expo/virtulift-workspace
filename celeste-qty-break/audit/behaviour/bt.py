"""Behaviour-audit helpers shared by the TC and Celeste test scripts.

Safety: guard_tc() aborts every /cart/add request on True Classic and answers its /discount/ call locally,
so nothing state-changing ever reaches TC's servers. Celeste cart writes happen only in t_cart.py."""
import celeste_qa_ua  # noqa: F401  -- tags store requests as CelesteQAbot so Shopify files test runs as bots
import asyncio, json, os, sys, time
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import harness as H

AREA = "behaviour"

# ---------------------------------------------------------------- TC
TC_TAG = r"""() => {
  document.querySelectorAll('[data-audit]').forEach(e => e.removeAttribute('data-audit'));
  const pi = document.querySelector('product-info');
  if (!pi) return 0;
  const t = (el, name) => { if (el) el.setAttribute('data-audit', name); };
  const tcp = pi.querySelector('t-custom-pack');
  const mainVs = [...pi.querySelectorAll('variant-selects')].find(v => !v.closest('t-custom-pack') && v.style.display !== 'none');
  if (mainVs) mainVs.querySelectorAll('input[type=radio]').forEach(i => t(i.closest('label') || pi.querySelector('label[for="' + i.id + '"]'), 'main-size-' + i.value));
  pi.querySelectorAll('product-pack-selector input[type=radio]').forEach(i => t(i.closest('label'), 'tier-' + i.dataset.size));
  const pc = [...pi.querySelectorAll('product-colors')].find(p => !p.closest('t-custom-pack'));
  if (pc) {
    pc.querySelectorAll('.liquid-pdp__product-colors-button-wrapper label.liquid-pdp__product-colors-button').forEach((l, i) => t(l, 'tile-' + i));
    pc.querySelectorAll('[data-tcp-edit]').forEach((b, i) => t(b, 'edit-' + i));
    t(pc.querySelector('[data-tcp-byo]'), 'byo');
    t(pc.querySelector('.curated-packs-show-more-button--tile'), 'plus');
    t(pc.querySelector('#toggle-colors'), 'colors-toggle');
    t(pc.querySelector('.js-hidden-swatches-toggle'), 'sw-more');
    pc.querySelectorAll('.liquid-pdp__product-color-swatch').forEach((l, i) => t(l, 'sw-' + i));
  }
  t(pi.querySelector('.t-custom-pack-wrapper'), 'bundle');
  t(pi.querySelector('product-pack-selector'), 'tiers');
  if (pc) t(pc, 'colors');
  if (tcp) {
    t(tcp.querySelector('[data-tcp-header-cta]'), 'cta');
    tcp.querySelectorAll('[data-slot-index]').forEach(b => t(b, 'slot-' + b.dataset.slotIndex));
    t(tcp.querySelector('[data-fs-close]'), 'close');
    t(tcp.querySelector('[data-fs-confirm]'), 'confirm');
    t(tcp.querySelector('[data-fs-overlay]'), 'overlay');
    const mvs = tcp.querySelector('variant-selects');
    if (mvs) mvs.querySelectorAll('input[type=radio]').forEach(i => t(i.closest('label') || tcp.querySelector('label[for="' + i.id + '"]'), 'modal-size-' + i.value));
    tcp.querySelectorAll('.liquid-pdp__product-color-swatch').forEach((l, i) => t(l, 'modal-sw-' + i));
    t(tcp.querySelector('.js-hidden-swatches-toggle'), 'modal-sw-more');
  }
  t(pi.querySelector('product-form form button[type="submit"]'), 'atc');
  t(pi.querySelector('manual-discount-code button'), 'code');
  return 1;
}"""

TC_SNAP = r"""() => {
  const pi = document.querySelector('product-info'); if (!pi) return {err: 'no product-info'};
  const tcp = pi.querySelector('t-custom-pack');
  const wrap = pi.querySelector('.t-custom-pack-wrapper');
  const mainVs = [...pi.querySelectorAll('variant-selects')].find(v => !v.closest('t-custom-pack') && v.style.display !== 'none');
  const pc = [...pi.querySelectorAll('product-colors')].find(p => !p.closest('t-custom-pack'));
  const ov = tcp && tcp.querySelector('[data-fs-overlay]');
  const btn = pi.querySelector('product-form form button[type="submit"]');
  const ae = document.activeElement;
  const desc = el => !el ? null : (el.tagName.toLowerCase() + (el.id ? '#' + el.id.slice(-30) : '') + (el.className && typeof el.className === 'string' ? '.' + el.className.trim().split(/\s+/).slice(0, 2).join('.') : '') + (el.getAttribute && el.getAttribute('aria-label') ? '[' + el.getAttribute('aria-label') + ']' : '') + (el.closest && el.closest('[data-fs-overlay]') ? ' (in-popup)' : ''));
  const tiles = pc ? [...pc.querySelectorAll('input[name*="curated-pack-selector"]')] : [];
  const mcheck = tcp ? tcp.querySelector('.liquid-pdp__product-color-swatch input:checked') : null;
  const r = wrap ? wrap.getBoundingClientRect() : null;
  return {
    url: location.pathname + location.search, hist: history.length,
    handle: pi.dataset.productHandle, pack: pi.dataset.productPackSize, bundleMode: pi.dataset.bundleMode, selectedSize: pi.dataset.selectedSize,
    loading: !!pi.querySelector('product-form.loading, product-form .loading'),
    tierChecked: (pi.querySelector('product-pack-selector input:checked') || {dataset: {}}).dataset.size || null,
    qtyLabel: (pi.querySelector('.liquid-pdp__pack-selector-current-value') || {}).textContent || null,
    colorDisplay: pc && pc.querySelector('#color-display') ? pc.querySelector('#color-display').textContent.trim() : null,
    colorToggle: pc && pc.querySelector('#toggle-colors') ? pc.querySelector('#toggle-colors').textContent.trim() + '|' + pc.querySelector('#toggle-colors').getAttribute('aria-expanded') : null,
    tilesChecked: tiles.map((i, k) => i.checked ? k : null).filter(x => x !== null),
    tilesExpanded: pc && pc.querySelector('.liquid-pdp__product-colors-buttons') ? pc.querySelector('.liquid-pdp__product-colors-buttons').classList.contains('colors-buttons-expanded') : null,
    plus: pc && pc.querySelector('.curated-packs-show-more-button--tile') ? (getComputedStyle(pc.querySelector('.curated-packs-show-more-button--tile')).display + '|' + pc.querySelector('.curated-packs-show-more-button--tile').getAttribute('aria-expanded')) : null,
    swMore: pc && pc.querySelector('.js-hidden-swatches-toggle') ? pc.querySelector('.js-hidden-swatches-toggle').textContent.trim() + '|' + pc.querySelector('.js-hidden-swatches-toggle').getAttribute('aria-expanded') : null,
    swChecked: pc ? ((pc.querySelector('.liquid-pdp__product-color-swatch input:checked') || {}).value || null) : null,
    mainSize: mainVs ? ([...mainVs.querySelectorAll('input:checked')].map(i => i.value).join('/') || null) : null,
    mainSizeLabel: mainVs && mainVs.querySelector('.js-selected-size-display') ? mainVs.querySelector('.js-selected-size-display').textContent.trim() : (pi.querySelector('.js-selected-size-display') || {textContent: ''}).textContent.trim(),
    bundleShown: wrap ? getComputedStyle(wrap).display !== 'none' : false,
    bundleRect: r ? {top: Math.round(r.top), bottom: Math.round(r.bottom), h: Math.round(r.height)} : null,
    count: tcp && tcp.querySelector('[data-slot-count-display]') ? tcp.querySelector('[data-slot-count-display]').textContent.trim() : null,
    slots: tcp ? [...tcp.querySelectorAll('[data-slot-index]')].map(b => b.hasAttribute('data-slot-filled') ? ((b.querySelector('.t-custom-pack__slot-color') || {}).textContent || '?') + ':' + ((b.querySelector('.t-custom-pack__slot-size') || {}).textContent || '-') + (b.classList.contains('t-custom-pack__slot--unavailable') ? '(oos)' : '') : '+') : null,
    slotsShaking: tcp && tcp.querySelector('[data-slots-grid]') ? tcp.querySelector('[data-slots-grid]').classList.contains('is-shaking') : null,
    ctaVisible: tcp && tcp.querySelector('[data-tcp-header-cta]') ? tcp.querySelector('[data-tcp-header-cta]').classList.contains('is-visible') : null,
    popupOpen: ov ? ov.dataset.open : null, popupAriaHidden: ov ? ov.getAttribute('aria-hidden') : null, popupInert: ov ? ov.hasAttribute('inert') : null,
    confirm: tcp && tcp.querySelector('[data-fs-confirm]') ? tcp.querySelector('[data-fs-confirm]').innerText.trim() + (tcp.querySelector('[data-fs-confirm]').disabled ? ' (disabled)' : '') : null,
    modalSize: tcp && tcp.querySelector('variant-selects') ? ([...tcp.querySelector('variant-selects').querySelectorAll('input:checked')].map(i => i.value).join('/') || null) : null,
    modalColour: mcheck ? (mcheck.dataset.colorList || mcheck.value) : null,
    modalColourDisplay: tcp && tcp.querySelector('[data-tcp-modal-color-display]') ? tcp.querySelector('[data-tcp-modal-color-display]').textContent.trim() : null,
    atc: btn ? btn.innerText.trim() + (btn.disabled ? ' (disabled)' : '') + (btn.getAttribute('aria-disabled') === 'true' ? ' (aria-disabled)' : '') : null,
    atcOpacity: btn ? getComputedStyle(btn).opacity + '|' + getComputedStyle(btn).backgroundColor + '|' + getComputedStyle(btn).color + '|' + getComputedStyle(btn).cursor : null,
    vsHighlight: mainVs ? mainVs.classList.contains('highlight-me') : null,
    price: ((pi.querySelector('.liquid-pdp__price-row') || {}).innerText || '').replace(/\s+/g, ' ').trim().slice(0, 140),
    ship: ((pi.querySelector('.cart-summary__expected-shipping') || {}).innerText || '').replace(/\s+/g, ' ').trim().slice(0, 100),
    qtySel: (() => { const q = [...pi.querySelectorAll('pdp-quantity-selector')].find(x => x.style.display !== 'none'); const sel = q && q.querySelector('select'); return sel ? sel.value + (getComputedStyle(q).display === 'none' ? ' (hidden)' : '') : 'none'; })(),
    code: (() => { const m = pi.querySelector('manual-discount-code'); if (!m) return null; const b = m.querySelector('button'); return m.dataset.applied + '|' + (b ? b.innerText.trim().replace(/\s+/g, ' ') + (b.disabled ? ' (disabled)' : '') + (b.classList.contains('is-loading') ? ' (loading)' : '') : ''); })(),
    scrollY: Math.round(scrollY), bodyOverflow: document.body.style.overflow, htmlOverflow: document.documentElement.style.overflow,
    active: desc(ae)
  };
}"""

# ---------------------------------------------------------------- Celeste
CL_TAG = r"""() => {
  document.querySelectorAll('[data-audit]').forEach(e => e.removeAttribute('data-audit'));
  const R = document.querySelector('.clx-pk'); if (!R) return 0;
  const SID = R.getAttribute('data-section-id');
  const sh = document.getElementById('clx-pk-sheet-' + SID);
  const t = (el, name) => { if (el) el.setAttribute('data-audit', name); };
  R.querySelectorAll('[data-pk-tier]').forEach(i => t(i.closest('label'), 'tier-' + (i.value === '1' ? 'Single' : i.value)));
  R.querySelectorAll('.clx-pk__tile-btn[data-pk-preset]').forEach((b, i) => t(b, 'tile-' + i));
  R.querySelectorAll('[data-pk-edit]').forEach((b, i) => t(b, 'edit-' + i));
  t(R.querySelector('[data-pk-byo]'), 'byo');
  t(R.querySelector('[data-pk-plus]'), 'plus');
  t(R.querySelector('[data-pk-colors-toggle]'), 'colors-toggle');
  t(R.querySelector('[data-pk-swatches] [data-pk-more]'), 'sw-more');
  R.querySelectorAll('[data-pk-swatches] [data-pk-sw]').forEach((b, i) => t(b, 'sw-' + i));
  t(R.querySelector('[data-pk-cta]'), 'cta');
  t(R.querySelector('[data-pk-bundle]'), 'bundle');
  t(R.querySelector('.clx-pk__tiers'), 'tiers');
  t(R.querySelector('.clx-pk__colors'), 'colors');
  R.querySelectorAll('[data-pk-slot]').forEach(b => t(b, 'slot-' + b.getAttribute('data-pk-slot')));
  t(R.querySelector('[data-pk-atc]'), 'atc');
  t(R.querySelector('[data-pk-dc-btn]'), 'code');
  t(R.querySelector('[data-pk-qtyselect]'), 'qtysel');
  if (sh) {
    t(sh, 'overlay'); t(sh.querySelector('[data-pk-close]'), 'close'); t(sh.querySelector('[data-pk-confirm]'), 'confirm');
    sh.querySelectorAll('[data-pk-size]').forEach(b => t(b, 'modal-size-' + b.getAttribute('data-pk-size')));
    sh.querySelectorAll('[data-pk-len]').forEach((b, i) => t(b, 'modal-len-' + i));
    sh.querySelectorAll('[data-pk-sw]').forEach((b, i) => t(b, 'modal-sw-' + i));
    t(sh.querySelector('[data-pk-more]'), 'modal-sw-more');
    t(sh.querySelector('[data-pk-guide]'), 'guide');
  }
  // the theme's own pickers (source of truth for size/length)
  document.querySelectorAll('.pdp-option-selector[data-section-id="' + SID + '"]').forEach(b => t(b, 'main-opt-' + b.getAttribute('data-option-position') + '-' + b.getAttribute('data-option-value')));
  t(document.getElementById('pdp-add-to-bag-' + SID), 'native-atc');
  t(document.getElementById('pp-sticky-atc-btn-' + SID), 'sticky-atc');
  return 1;
}"""

CL_SNAP = r"""() => {
  const R = document.querySelector('.clx-pk'); if (!R) return {err: 'no .clx-pk'};
  const SID = R.getAttribute('data-section-id');
  const sh = document.getElementById('clx-pk-sheet-' + SID);
  const ae = document.activeElement;
  const desc = el => !el ? null : (el.tagName.toLowerCase() + (el.id ? '#' + el.id.slice(-30) : '') + (el.className && typeof el.className === 'string' ? '.' + el.className.trim().split(/\s+/).slice(0, 2).join('.') : '') + (el.getAttribute && el.getAttribute('aria-label') ? '[' + el.getAttribute('aria-label') + ']' : '') + (el.closest && el.closest('.clx-pk-sheet') ? ' (in-popup)' : ''));
  const act = (pos) => { const b = document.querySelector('.pdp-option-selector[data-section-id="' + SID + '"][data-option-position="' + pos + '"].active'); return b ? b.getAttribute('data-option-value') : null; };
  const atc = R.querySelector('[data-pk-atc]');
  const bundle = R.querySelector('[data-pk-bundle]');
  const r = bundle ? bundle.getBoundingClientRect() : null;
  const tiles = [...R.querySelectorAll('.clx-pk__tile-btn[data-pk-preset]')];
  const tilesBox = R.querySelector('[data-pk-tiles]');
  const plus = R.querySelector('[data-pk-plus]');
  const tog = R.querySelector('[data-pk-colors-toggle]');
  const more = R.querySelector('[data-pk-swatches] [data-pk-more]');
  const ioIns = [...R.querySelectorAll('[data-pk-io] input')].map(i => i.name + '=' + i.value);
  const nid = document.getElementById('pdp-variant-id-' + SID);
  return {
    url: location.pathname.replace(/\/products\//, '/p/') + location.search.replace(/preview_theme_id=\d+&?/, ''), hist: history.length,
    mode: R.getAttribute('data-mode'),
    tierChecked: (R.querySelector('[data-pk-tier]:checked') || {}).value || null,
    qtyLabel: (R.querySelector('[data-pk-qty-label]') || {}).textContent || null,
    colorWord: (R.querySelector('[data-pk-colors-word]') || {}).textContent || null,
    colorDisplay: (R.querySelector('[data-pk-colors-value]') || {}).textContent || null,
    colorToggle: tog && !tog.hidden ? tog.textContent + '|' + tog.getAttribute('aria-expanded') : null,
    tilesChecked: tiles.map((b, k) => b.getAttribute('aria-checked') === 'true' ? k : null).filter(x => x !== null),
    byoChecked: R.querySelector('[data-pk-byo]') ? R.querySelector('[data-pk-byo]').getAttribute('aria-checked') : null,
    tilesExpanded: tilesBox ? tilesBox.classList.contains('is-all') : null,
    plus: plus ? getComputedStyle(plus).display + '|' + plus.getAttribute('aria-expanded') : null,
    swMore: more ? (more.hidden ? 'hidden' : more.textContent) : null,
    mainColour: act(1), mainLen: act(2), mainSize: act(3),
    mainSizeLabel: (() => { const l = document.querySelector('.pdp-option-selected-value, [data-selected-size], .pdp-size-selected'); return l ? l.textContent.trim().slice(0, 40) : null; })(),
    nativeId: nid ? nid.value + (nid.disabled ? ' (disabled)' : '') : null,
    io: ioIns,
    bundleShown: bundle ? !bundle.hidden : false,
    bundleRect: r ? {top: Math.round(r.top), bottom: Math.round(r.bottom), h: Math.round(r.height)} : null,
    count: (R.querySelector('[data-pk-count]') || {}).textContent || null,
    slots: [...R.querySelectorAll('[data-pk-slot]')].map(b => b.hasAttribute('data-pk-slot-filled') ? [...b.querySelectorAll('.clx-pk__slot-text > pk-t')].map(x => x.textContent).join(':') + (b.classList.contains('clx-pk__slot--off') ? '(oos)' : '') : '+'),
    slotsShaking: R.querySelector('[data-pk-slots]') ? R.querySelector('[data-pk-slots]').classList.contains('is-shaking') : null,
    ctaVisible: R.querySelector('[data-pk-cta]') ? R.querySelector('[data-pk-cta]').classList.contains('is-visible') : null,
    popupOpen: sh ? sh.getAttribute('data-open') : null, popupAriaHidden: sh ? sh.getAttribute('aria-hidden') : null, popupInert: sh ? sh.hasAttribute('inert') : null,
    confirm: sh ? sh.querySelector('[data-pk-confirm]').innerText.trim() + (sh.querySelector('[data-pk-confirm]').disabled ? ' (disabled)' : '') : null,
    modalSize: sh ? ((sh.querySelector('[data-pk-size][aria-checked="true"]') || {}).textContent || null) : null,
    modalLen: sh ? ((sh.querySelector('[data-pk-len][aria-checked="true"]') || {}).textContent || null) : null,
    modalColour: sh ? ((sh.querySelector('[data-pk-sheet-colour]') || {}).textContent || null) : null,
    atc: atc ? atc.innerText.trim() + (atc.disabled ? ' (disabled)' : '') : null,
    price: ((R.querySelector('.clx-pk__price-row') || {}).innerText || '').replace(/\s+/g, ' ').trim().slice(0, 140),
    ship: ((R.querySelector('.clx-pk__ship') || {}).innerText || '').replace(/\s+/g, ' ').trim().slice(0, 100),
    qtySel: (() => { const q = R.querySelector('[data-pk-qtysel]'); const sel = q && q.querySelector('select'); return sel ? sel.value + (getComputedStyle(q).display === 'none' ? ' (hidden)' : '') : 'none'; })(),
    atcOpacity: atc ? getComputedStyle(atc).opacity + '|' + getComputedStyle(atc).backgroundColor + '|' + getComputedStyle(atc).color + '|' + getComputedStyle(atc).cursor + '|pe=' + getComputedStyle(atc).pointerEvents : null,
    code: (() => { const d = R.querySelector('[data-pk-dc]'); if (!d) return null; const b = d.querySelector('[data-pk-dc-btn]'); const st = d.querySelector('[data-pk-dc-status]'); return d.getAttribute('data-applied') + '|' + b.innerText.trim().replace(/\s+/g, ' ') + (b.disabled ? ' (disabled)' : '') + (b.classList.contains('is-loading') ? ' (loading)' : '') + (st && !st.hidden ? ' status=' + st.textContent : ''); })(),
    scrollY: Math.round(scrollY), bodyOverflow: document.body.style.overflow, htmlOverflow: document.documentElement.style.overflow,
    active: desc(ae)
  };
}"""


import re as _re
POPUP_RE = _re.compile(r"recart|attn\.tv|attentivemobile|postscript\.io|justuno|privy\.com|wisepops|static\.klaviyo\.com/onsite/js/(?!.*klaviyo\.js)|klaviyo\.com/forms|fomo", _re.I)


async def block_popups(pg):
    """Third-party email/SMS capture popups (Recart, Attentive, Klaviyo forms...) lock <html> scrolling and
    steal focus mid-test. Abort their scripts; never interact with them."""
    async def _h(route):
        if POPUP_RE.search(route.request.url):
            await route.abort()
        else:
            await route.continue_()
    await pg.route(_re.compile(r".*(recart|attn\.tv|attentivemobile|postscript|justuno|privy|wisepops|klaviyo|fomo).*", _re.I), _h)
    await pg.add_style_tag(content="#recart-popup-root,[id^=recart],.recart-popup,[id*=attentive_overlay],#attentive_overlay{display:none!important}")
    await pg.evaluate("() => { document.documentElement.style.overflow=''; document.body.style.overflow=''; }")


async def open_page(s, site, vp="m", wait_ms=5000):
    """harness Session.open, with popup-script blocking (and the TC cart guard) registered on the context
    BEFORE navigation, so a time-delayed capture popup can never load. Same viewports, URLs, sweep and
    dev-theme refusal as the harness."""
    if s.browser is None:
        s.browser = await s.pw.chromium.launch(headless=True)
    ctx = await s.browser.new_context(**H.VIEWPORTS[vp])
    s.contexts.append(ctx)

    async def _h(route):
        if POPUP_RE.search(route.request.url):
            await route.abort()
        else:
            await route.continue_()
    await ctx.route(_re.compile(r".*(recart|attn\.tv|attentivemobile|postscript|justuno|privy|wisepops|klaviyo|fomo).*", _re.I), _h)
    if site.startswith("tc"):
        await guard_tc(ctx)
    pg = await ctx.new_page()
    url = H.URLS[site]
    if site in ("us", "sc"):
        # Celeste's own capture suite honours ?no_popup=1 ('query-opt-out'). Without it the modal opens at
        # scrollY 0, the sweep hides it, and its still-armed Escape handler later scrollTo(0, 0)s the page.
        url += "&no_popup=1"
    await pg.goto(url, wait_until="domcontentloaded", timeout=90000)
    await pg.wait_for_timeout(wait_ms)
    await pg.evaluate("() => document.fonts && document.fonts.ready")
    if site in ("us", "sc"):
        tid = await pg.evaluate("() => window.Shopify && Shopify.theme && Shopify.theme.id")
        if tid != H.DEV_THEME:
            raise RuntimeError("Celeste page is on theme %r, not the dev theme %d - refusing" % (tid, H.DEV_THEME))
    await H.sweep(pg)
    await pg.wait_for_timeout(1500)
    await H.sweep(pg)
    await pg.add_style_tag(content="#recart-popup-root,[id^=recart-],.recart-popup,[class*='clc-modal'],[class*='clc-teaser'],[class*='clc-overlay']{display:none!important}")
    await H.sweep(pg)
    pg._audit_lock = await pg.evaluate(LOCK_JS)
    return pg


LOCK_JS = r"""() => ({bodyPosition: getComputedStyle(document.body).position, inert: [...document.querySelectorAll('[inert]')].map(e => e.tagName.toLowerCase() + '.' + String(e.className).split(' ')[0]),
  clcOpen: document.documentElement.classList.contains('clc-modal-open'),
  ourPopupOpen: !!document.querySelector('.clx-pk-sheet[data-open="true"], [data-fs-overlay][data-open="true"]')})"""


async def ensure_unlocked(pg):
    """Re-sweep if a capture modal re-locked the page - but never while the widget's own popup is open
    (its body overflow lock is part of what is being tested)."""
    st = await pg.evaluate(LOCK_JS)
    locked = st["bodyPosition"] == "fixed" or st["clcOpen"] or any(x.startswith("main") for x in st["inert"])
    if locked and not st["ourPopupOpen"]:
        await H.sweep(pg)
        return "re-swept"
    return None


def guard_tc(pg_or_ctx):
    """Abort any add-to-cart on TC; answer TC's /discount/ GET locally (never reaches TC)."""
    async def _abort(route):
        await route.abort()

    async def _disc(route):
        await route.fulfill(status=200, content_type="text/html", body="<html></html>")
    return asyncio.gather(
        pg_or_ctx.route("**/cart/add**", _abort),
        pg_or_ctx.route("**/discount/**", _disc),
    )


class Log:
    def __init__(self, site, vp, snap_js, tag_js):
        self.site, self.vp, self.snap_js, self.tag_js = site, vp, snap_js, tag_js
        self.steps, self.console, self.errors, self.requests = [], [], [], []
        self.t0 = time.time()
        self.last_y = None

    def attach(self, pg):
        pg.on("console", lambda m: self.console.append({"t": round(time.time() - self.t0, 2), "type": m.type, "text": m.text[:300]}) if m.type in ("error", "warning") else None)
        pg.on("pageerror", lambda e: self.errors.append({"t": round(time.time() - self.t0, 2), "err": str(e)[:400]}))
        pg.on("request", lambda r: self.requests.append({"t": round(time.time() - self.t0, 2), "m": r.method, "u": r.url[:160]}) if any(k in r.url for k in ("/cart/add", "/cart/clear", "/discount/", "/cart.js", "/cart/change", "section_id=", "/products/") ) and r.resource_type in ("fetch", "xhr", "document") else None)

    async def snap(self, pg, label, extra=None):
        try:
            s = await pg.evaluate(self.snap_js)
        except Exception as e:
            s = {"err": str(e)[:200]}
        if extra:
            s["extra"] = extra
        s["step"] = label
        s["t"] = round(time.time() - self.t0, 2)
        self.steps.append(s)
        return s

    async def tag(self, pg):
        try:
            return await pg.evaluate(self.tag_js)
        except Exception:
            return 0

    def dump(self, name):
        return H.dump({"site": self.site, "vp": self.vp, "steps": self.steps, "console": self.console, "pageerrors": self.errors,
                       "requests": self.requests}, "%s/%s" % (AREA, name))


CENTER_JS = r"""(n) => { const el = document.querySelector('[data-audit="' + n + '"]'); if (!el) return null;
  if (!el.closest('[data-fs-overlay], .clx-pk-sheet')) el.scrollIntoView({block: 'center', inline: 'nearest'});
  return Math.round(scrollY); }"""


async def click(pg, log, name, wait=600, force=False, timeout=6000, center=True, retry=True):
    """Click a tagged element (data-audit=name) like a shopper would: re-tag, centre it in the viewport (so
    sticky bars cannot sit on it), then a real mouse click. Returns a status string; log.last_y holds scrollY
    at the moment of the click. retry=False never falls back to a forced coordinate click."""
    log.reswept = await ensure_unlocked(pg)
    await log.tag(pg)
    loc = pg.locator('[data-audit="%s"]' % name).first
    try:
        if await loc.count() == 0:
            return "missing"
        if center:
            await pg.evaluate(CENTER_JS, name)
            await pg.wait_for_timeout(250)
        log.last_y = await pg.evaluate("() => Math.round(scrollY)")
        await loc.click(timeout=timeout, force=force)
    except Exception as e:
        msg = str(e).split("\n")[0][:160]
        # a late capture popup may sit on top: sweep (only when the widget's popup is shut) and retry once
        if not retry:
            return "fail: " + msg
        try:
            await ensure_unlocked(pg)
            await loc.click(timeout=timeout, force=True)
            await pg.wait_for_timeout(wait)
            return "retried: " + msg
        except Exception as e2:
            return "fail: " + str(e2).split("\n")[0][:160]
    await pg.wait_for_timeout(wait)
    return "ok"


async def tc_settle(pg, ms=700, timeout=12000):
    """Wait until TC's product-form is not loading (section swaps), then a little more."""
    t0 = time.time()
    while time.time() - t0 < timeout / 1000:
        busy = await pg.evaluate("() => !!document.querySelector('product-info product-form.loading')")
        if not busy:
            break
        await pg.wait_for_timeout(150)
    await pg.wait_for_timeout(ms)


async def tab_walk(pg, n=12, shift=False):
    out = []
    for _ in range(n):
        await pg.keyboard.press("Shift+Tab" if shift else "Tab")
        await pg.wait_for_timeout(60)
        out.append(await pg.evaluate("""() => { const el = document.activeElement; if (!el) return null;
          const inPop = !!(el.closest && (el.closest('[data-fs-overlay]') || el.closest('.clx-pk-sheet')));
          return (inPop ? 'IN ' : 'OUT ') + el.tagName.toLowerCase() + (el.getAttribute('aria-label') ? '[' + el.getAttribute('aria-label').slice(0, 30) + ']' : '') + (el.className && typeof el.className === 'string' ? '.' + el.className.trim().split(/\\s+/)[0].slice(0, 40) : '') + ' "' + (el.innerText || el.value || '').trim().slice(0, 20).replace(/\\s+/g, ' ') + '"'; }"""))
    return out


async def shot(pg, sel, name, pad=8):
    try:
        return await H.shot(pg, sel, name, pad=pad)
    except Exception as e:
        return "shot-fail: " + str(e).splitlines()[0][:100]


async def page_shot(pg, name):
    try:
        return await H.page_shot(pg, name)
    except Exception as e:
        return "shot-fail: " + str(e).splitlines()[0][:100]


ANIM_JS = r"""(sel) => { const el = document.querySelector(sel); if (!el) return null; const cs = getComputedStyle(el);
  return {animation: cs.animationName + ' ' + cs.animationDuration + ' ' + cs.animationTimingFunction + ' delay ' + cs.animationDelay + ' x' + cs.animationIterationCount,
          transition: cs.transitionProperty.slice(0, 80) + ' ' + cs.transitionDuration + ' ' + cs.transitionTimingFunction.slice(0, 60) + ' delay ' + cs.transitionDelay}; }"""


async def anim(pg, sel):
    return await pg.evaluate(ANIM_JS, sel)


WATCH_CLASS = r"""(sel) => { window.__auditMut = []; const el = document.querySelector(sel); if (!el) return false;
  const t0 = performance.now();
  new MutationObserver(ms => ms.forEach(m => window.__auditMut.push(Math.round(performance.now() - t0) + 'ms ' + m.attributeName + '=' + (m.target.getAttribute(m.attributeName) || '').slice(0, 80)))).observe(el, {attributes: true, attributeFilter: ['class', 'style', 'data-open']});
  return true; }"""
