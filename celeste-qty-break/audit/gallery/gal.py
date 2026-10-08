"""Gallery-audit helpers on top of audit/harness.py (own headless Chromium; read-only; never adds to cart)."""
import asyncio, json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
import harness as H

TC = "https://www.trueclassictees.com/products/"
DATA = os.path.join(H.ROOT, "data", "gallery")
os.makedirs(os.path.join(DATA, "raw"), exist_ok=True)
LOADS = os.path.join(DATA, "_page_loads.log")


async def gopen(s, url, vp="m", wait_ms=6000):
    """Same as harness Session.open but for an arbitrary TC URL (TC only - never Celeste)."""
    assert url.startswith("https://www.trueclassictees.com/"), url
    if s.browser is None:
        s.browser = await s.pw.chromium.launch(headless=True)
    ctx = await s.browser.new_context(**dict(H.VIEWPORTS[vp]))
    s.contexts.append(ctx)
    pg = await ctx.new_page()
    await pg.goto(url, wait_until="domcontentloaded", timeout=90000)
    with open(LOADS, "a", encoding="utf-8") as f:
        f.write("%s %s\n" % (vp, url))
    await pg.wait_for_timeout(wait_ms)
    await pg.evaluate("() => document.fonts && document.fonts.ready")
    await H.sweep(pg)
    await pg.wait_for_timeout(1200)
    await H.sweep(pg)
    return pg


# Main PDP gallery state (the product-gallery NOT inside t-custom-pack).
GALLERY_JS = r"""(sel) => {
  const pi = document.querySelector('product-info');
  const g = sel ? document.querySelector(sel) : [...document.querySelectorAll('product-gallery')].find(el => !el.closest('t-custom-pack'));
  if (!g) return {error: 'no gallery'};
  const sw = g.swiper, swEl = g.querySelector('.js-swiper');
  const R = el => { if (!el) return null; const r = el.getBoundingClientRect(); return {x: Math.round(r.x), y: Math.round(r.y), w: Math.round(r.width), h: Math.round(r.height)}; };
  const media = el => {
    const out = [];
    el.querySelectorAll('img, video').forEach(m => {
      if (m.tagName === 'IMG') out.push({t: 'img', src: (m.currentSrc || m.src || '').replace(/^https?:/, ''), alt: m.alt, w: m.getAttribute('width'), h: m.getAttribute('height'), nat: [m.naturalWidth, m.naturalHeight], loading: m.loading, srcset: (m.getAttribute('srcset') || '').slice(0, 200), sizes: m.getAttribute('sizes'), rect: R(m), cls: m.className});
      else out.push({t: 'video', src: (m.currentSrc || m.src || (m.querySelector('source') && m.querySelector('source').src) || '').replace(/^https?:/, ''), poster: m.poster, autoplay: m.autoplay, muted: m.muted, loop: m.loop, playsinline: m.playsInline, paused: m.paused, time: Math.round(m.currentTime * 10) / 10, dur: m.duration, rect: R(m), vw: m.videoWidth, vh: m.videoHeight, cls: m.className, preload: m.preload});
    });
    return out;
  };
  const slides = swEl ? [...swEl.querySelectorAll('.swiper-wrapper > .swiper-slide')].map((s, i) => ({
     i, cls: s.className, idx: s.getAttribute('data-swiper-slide-index'), rect: R(s),
     paired: s.classList.contains('js-paired-mobile-slide'), video: s.classList.contains('js-carousel-video'),
     overlay: [...s.querySelectorAll('.gallery-image-text-overlay')].map(o => o.innerText.trim()),
     media: media(s)})) : [];
  const thumbsEl = g.querySelector('.js-swiper-thumbs');
  const thumbs = thumbsEl ? [...thumbsEl.querySelectorAll('.swiper-wrapper > .swiper-slide')].map((s, i) => ({i, cls: s.className, rect: R(s), media: media(s).map(m => ({t: m.t, src: m.src, alt: m.alt, w: m.w, h: m.h}))})) : null;
  const pag = g.querySelector('.swiper-pagination');
  const pagFill = pag && pag.querySelector('.swiper-pagination-progressbar-fill');
  const cs = el => el ? (s => ({display: s.display, visibility: s.visibility, opacity: s.opacity, position: s.position, bg: s.backgroundColor, h: s.height, top: s.top, bottom: s.bottom}))(getComputedStyle(el)) : null;
  const nav = ['.js-swiper-button-prev', '.js-swiper-button-next'].map(q => { const b = g.querySelector(q); return b ? {q, rect: R(b), cs: cs(b), cls: b.className} : null; });
  return {
    piPackSize: pi && pi.dataset.productPackSize, piHandle: pi && pi.dataset.productHandle, piSelImgPos: pi && pi.dataset.selectedVariantImagePosition,
    bundleMode: pi && pi.dataset.bundleMode, url: location.pathname + location.search,
    gds: {...g.dataset}, gcls: g.className, grect: R(g), mainRect: R(document.querySelector('.liquid-pdp__gallery-main')),
    swiper: sw ? {active: sw.activeIndex, real: sw.realIndex, spv: sw.params.slidesPerView, loop: sw.params.loop, autoHeight: sw.params.autoHeight, space: sw.params.spaceBetween, nslides: sw.slides.length, progress: Math.round(sw.progress * 1000) / 1000} : null,
    initialIdx: g.dataset.initialSlideIndex,
    slides, thumbs, thumbsCs: cs(thumbsEl), thumbsRect: R(thumbsEl),
    pagination: pag ? {cls: pag.className, rect: R(pag), cs: cs(pag), fill: pagFill ? {transform: getComputedStyle(pagFill).transform, bg: getComputedStyle(pagFill).backgroundColor, rect: R(pagFill)} : null} : null,
    nav,
    promo: [...document.querySelectorAll('.gallery-promo-text-overlay')].map(o => ({text: o.innerText.trim(), rect: R(o)})),
    vday: [...document.querySelectorAll('.vday-badge')].map(o => o.innerText.trim()),
  };
}"""

PAGE_JS = r"""() => {
  const R = el => { if (!el) return null; const r = el.getBoundingClientRect(); return {x: Math.round(r.x), y: Math.round(r.y + scrollY), w: Math.round(r.width), h: Math.round(r.height)}; };
  const pi = document.querySelector('product-info');
  const tiers = [...document.querySelectorAll('product-pack-selector input')].map(i => ({name: i.name, value: i.value, size: i.dataset.size, bundle: i.dataset.bundleMode, pid: i.dataset.productId, checked: i.checked, label: ((i.closest('label') && i.closest('label').innerText) || '').replace(/\s+/g, ' ').trim()}));
  const pc = [...document.querySelectorAll('product-colors')].filter(e => !e.closest('t-custom-pack'))[0];
  const tiles = pc ? [...pc.querySelectorAll('input[type=radio]')].map(i => { const l = i.closest('label'); const w = i.closest('.liquid-pdp__product-colors-button-wrapper') || l; const img = l && l.querySelector('img');
      return {name: i.name, value: i.value, pid: i.dataset.productId, colorList: i.dataset.colorList, colorPack: i.dataset.colorPack, checked: i.checked, disabled: i.dataset.disabled,
        text: ((w && w.innerText) || '').replace(/\s+/g, ' ').trim().slice(0, 140), img: img ? (img.currentSrc || img.src).replace(/^https?:/, '') : null, imgAlt: img && img.alt, origSrc: (img && img.dataset.originalSrc) || null,
        badge: [...((w && w.querySelectorAll('[class*=badge], [class*=tag], [class*=label]')) || [])].map(b => b.className + '::' + b.innerText.trim()).filter(t => t.split('::')[1]).slice(0, 4), cls: ((l && l.className) || '')}; }) : [];
  const custom = pc ? [...pc.querySelectorAll('[data-tcp-byo], [data-tcp-edit]')].map(b => ({cls: b.className, byo: b.hasAttribute('data-tcp-byo'), text: b.innerText.trim().slice(0, 60), img: (b.querySelector('img') && b.querySelector('img').src) || null})) : [];
  const styles = [...document.querySelectorAll('product-style input, .family-selector input, .js-your-cut-selector input, product-type-selector input')].map(i => { const host = i.closest('product-style, product-type-selector, .js-your-cut-selector'); const l = i.closest('label');
      return {host: host ? host.tagName + '.' + host.className : null, name: i.name, value: i.value, pid: i.dataset.productId, checked: i.checked, label: ((l && (l.innerText || l.dataset.value)) || '').replace(/\s+/g, ' ').trim(), ldv: l && l.dataset.value}; });
  const links = [...document.querySelectorAll('a, button')].filter(a => /compare (lengths|hems)|size (guide|chart)/i.test(a.innerText)).map(a => ({text: a.innerText.trim(), tag: a.tagName, cls: a.className, href: a.getAttribute('href'), data: {...a.dataset}}));
  const marquee = [...document.querySelectorAll('body *')].filter(e => e.children.length < 40 && /curved hem/i.test(e.innerText || '') && !e.closest('product-style') && e.getBoundingClientRect().height > 0 && e.getBoundingClientRect().height < 120).slice(0, 8).map(e => ({tag: e.tagName, cls: e.className, text: e.innerText.replace(/\s+/g, ' ').trim().slice(0, 200), rect: R(e)}));
  const ctxEl = document.querySelector('.js-pdp-product-context-json');
  return {title: document.querySelector('.js-product-title') && document.querySelector('.js-product-title').innerText.trim(), piData: pi ? {...pi.dataset} : null, tiers, tiles, custom, styles, links, marquee, hasCtx: !!ctxEl, ctxLen: ctxEl ? ctxEl.textContent.length : 0};
}"""

CTX_JS = r"""() => { const el = document.querySelector('.js-pdp-product-context-json'); return el ? JSON.parse(el.textContent) : null; }"""


def save(obj, name):
    return H.dump(obj, "gallery/" + name)


async def gal(pg, sel=None):
    return await pg.evaluate(GALLERY_JS, sel)


def brief(g):
    """One-line-per-slide summary of a gallery state."""
    out = ["url=%s pack=%s handle=%s bundle=%s swiper=%s init=%s" % (g.get("url"), g.get("piPackSize"), g.get("piHandle"), g.get("bundleMode"), g.get("swiper"), g.get("initialIdx"))]
    for s in g.get("slides", []):
        ms = " + ".join("%s:%s%s" % (m["t"], (m.get("src") or "").split("/")[-1].split("?")[0][:48], (" [%s]" % (m.get("alt") or "")[:50]) if m["t"] == "img" else (" paused=%s" % m.get("paused"))) for m in s["media"])
        out.append("  %2d idx=%s %s%s%s %s" % (s["i"], s["idx"], "PAIRED " if s["paired"] else "", "VIDEO " if s["video"] else "", ("ACTIVE " if "swiper-slide-active" in s["cls"] else ""), ms))
    return "\n".join(out)
