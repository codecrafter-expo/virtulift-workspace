"""State snapshot + PASS/FAIL recorder + pointer helpers for the round-2 behaviour runs."""
import json

SNAP_JS = r"""() => {
  const R = document.querySelector('.clx-pk'); if (!R) return {err: 'no .clx-pk'};
  const SID = R.getAttribute('data-section-id');
  const OV = document.getElementById('clx-pk-sheet-' + SID);
  const ae = document.activeElement;
  const desc = el => !el ? null : (el.tagName.toLowerCase() + (el.className && typeof el.className === 'string' ? '.' + el.className.trim().split(/\s+/).slice(0, 2).join('.') : '')
      + (el.getAttribute && el.getAttribute('data-pk-slot') !== null ? '[slot ' + el.getAttribute('data-pk-slot') + ']' : '')
      + (el.getAttribute && el.getAttribute('data-pk-preset') ? '[' + el.getAttribute('data-pk-preset') + ']' : '')
      + (el.getAttribute && (el.getAttribute('data-pk-sw') || el.getAttribute('data-pk-size') || el.getAttribute('data-pk-len')) ? '[' + (el.getAttribute('data-pk-sw') || el.getAttribute('data-pk-size') || el.getAttribute('data-pk-len')) + ']' : '')
      + (el.closest && el.closest('.clx-pk-sheet') ? ' (in-popup)' : ''));
  const vis = el => !!el && el.offsetParent !== null && getComputedStyle(el).visibility !== 'hidden';
  const lbl = document.getElementById('pdp-size-label-' + SID); const blk = lbl && lbl.closest('.pdp-size-option-block');
  const sizeBtns = blk ? [...blk.querySelectorAll('.pdp-option-selector')] : [];
  const st = b => { const c = getComputedStyle(b); return [c.borderTopColor, c.backgroundColor, c.color, c.boxShadow === 'none' ? 'noshadow' : 'shadow', c.fontWeight, c.outlineStyle].join('|'); };
  const atc = R.querySelector('[data-pk-atc]'); const ac = getComputedStyle(atc);
  const bundle = R.querySelector('[data-pk-bundle]'); const br = bundle.getBoundingClientRect();
  const tog = R.querySelector('[data-pk-colors-toggle]');
  const tilesBox = R.querySelector('[data-pk-tiles]'); const plus = R.querySelector('[data-pk-plus]');
  const err = document.getElementById('pdp-size-error-' + SID);
  /* the theme's toast is position:fixed (offsetParent null), so judge it by hidden/display/visibility/opacity */
  const toasts = [...document.querySelectorAll('.hl-size-toast, [class*="size-toast"]')].filter(t => { const c = getComputedStyle(t); return !t.hidden && c.display !== 'none' && c.visibility !== 'hidden' && c.opacity !== '0'; }).map(t => t.textContent.trim().slice(0, 40));
  const conf = OV && OV.querySelector('[data-pk-confirm]');
  const prog = OV && OV.querySelector('.clx-pk-sheet__progress'), bar = OV && OV.querySelector('[data-pk-progress]');
  const dc = R.querySelector('[data-pk-dc]'), dcb = R.querySelector('[data-pk-dc-btn]');
  const swBox = R.querySelector('[data-pk-swatches]');
  const strip = OV && OV.querySelector('[data-pk-strip]');
  return {
    url: location.search.replace(/preview_theme_id=\d+&?/, '').replace(/no_popup=1&?/g, ''),
    mode: R.getAttribute('data-mode'), tier: (R.querySelector('[data-pk-tier]:checked') || {}).value || null,
    qtyLabel: (R.querySelector('[data-pk-qty-label]') || {}).textContent,
    colorsWord: R.querySelector('[data-pk-colors-word]').textContent, colorsValue: R.querySelector('[data-pk-colors-value]').textContent,
    toggle: tog.hidden ? null : tog.textContent + '|' + tog.getAttribute('aria-expanded'),
    tiles: [...R.querySelectorAll('.clx-pk__tile-btn[data-pk-preset]')].map(b => ({id: b.getAttribute('data-pk-preset'), on: b.getAttribute('aria-checked') === 'true',
        off: b.closest('.clx-pk__tile').classList.contains('is-off'), ti: b.getAttribute('tabindex'), shown: vis(b)})),
    byo: (() => { const b = R.querySelector('[data-pk-byo]'); return b ? b.getAttribute('aria-checked') + '|ti=' + b.getAttribute('tabindex') : null; })(),
    tilesAll: tilesBox ? tilesBox.classList.contains('is-all') : null, tilesShown: tilesBox ? !tilesBox.hidden : false,
    plus: plus ? getComputedStyle(plus).display + '|' + plus.getAttribute('aria-expanded') : null,
    swatches: swBox && !swBox.hidden ? {n: swBox.querySelectorAll('[data-pk-sw]').length, on: (swBox.querySelector('[data-pk-sw][aria-checked="true"]') || {getAttribute: () => null}).getAttribute('data-pk-sw'),
        ti0: swBox.querySelectorAll('[role="radio"][tabindex="0"]').length, all: swBox.classList.contains('is-all')} : null,
    bundleShown: !bundle.hidden, bundle: {top: Math.round(br.top), bottom: Math.round(br.bottom), cy: Math.round((br.top + br.bottom) / 2)}, vh: innerHeight,
    bundleInnerOpacity: getComputedStyle(R.querySelector('.clx-pk__bundle-inner')).opacity,
    slots: [...R.querySelectorAll('[data-pk-slot]')].map(b => b.hasAttribute('data-pk-slot-filled') ? [...b.querySelectorAll('.clx-pk__slot-text > pk-t')].map(x => x.textContent).join(':') + (b.classList.contains('clx-pk__slot--off') ? '(oos)' : '') : '+'),
    count: (R.querySelector('[data-pk-count]') || {}).textContent,
    slotsShaking: R.querySelector('[data-pk-slots]').classList.contains('is-shaking'),
    atc: {text: atc.textContent, inner: atc.innerText, disabled: atc.disabled, aria: atc.getAttribute('aria-disabled'), op: ac.opacity, cursor: ac.cursor, pe: ac.pointerEvents, tt: ac.textTransform},
    size: blk ? {label: lbl.textContent, highlight: blk.classList.contains('clx-pk-highlight'), mixed: blk.classList.contains('clx-pk-mixed'), themeMissing: blk.classList.contains('is-size-missing'),
        active: sizeBtns.filter(b => b.classList.contains('active')).map(b => b.getAttribute('data-option-value')),
        activeLook: (sizeBtns.find(b => b.classList.contains('active')) ? st(sizeBtns.find(b => b.classList.contains('active'))) : null),
        idleLook: (sizeBtns.find(b => !b.classList.contains('active')) ? st(sizeBtns.find(b => !b.classList.contains('active'))) : null)} : null,
    mainLen: (document.querySelector('.pdp-option-selector[data-section-id="' + SID + '"][data-option-position="2"].active') || {getAttribute: () => null}).getAttribute('data-option-value'),
    mainColour: (document.querySelector('.pdp-option-selector[data-section-id="' + SID + '"][data-option-position="1"].active, .pdp-color-swatch[data-section-id="' + SID + '"].active') || {getAttribute: () => null}).getAttribute('data-option-value'),
    gate: {err: err ? (vis(err) ? err.textContent.trim() : 'hidden') : null, toasts},
    popup: OV ? {open: OV.getAttribute('data-open'), confirm: conf.textContent, confirmInner: conf.innerText, confirmTT: getComputedStyle(conf).textTransform, confirmDisabled: conf.disabled,
        sizeDisplay: OV.querySelector('[data-pk-size-display]').textContent, colour: OV.querySelector('[data-pk-sheet-colour]').textContent,
        size: (OV.querySelector('[data-pk-size][aria-checked="true"]') || {textContent: null}).textContent, len: (OV.querySelector('[data-pk-len][aria-checked="true"]') || {textContent: null}).textContent,
        ti0: ['[data-pk-lens]', '[data-pk-sizes]', '[data-pk-sheet-swatches]'].map(s => OV.querySelectorAll(s + ' [role="radio"][tabindex="0"]').length),
        progress: prog ? {display: getComputedStyle(prog).display, pct: prog.getBoundingClientRect().width ? Math.round(bar.getBoundingClientRect().width / prog.getBoundingClientRect().width * 1000) / 10 : null} : null,
        slides: OV.querySelectorAll('.clx-pk-sheet__slide').length, arrows: getComputedStyle(OV.querySelector('.clx-pk-sheet__arrows')).display,
        scrollLeft: Math.round(strip.scrollLeft), maxLeft: strip.scrollWidth - strip.clientWidth} : null,
    code: dc ? {applied: dc.getAttribute('data-applied'), text: dcb.innerText.replace(/\s+/g, ' ').trim(), busy: dcb.getAttribute('aria-busy'), loading: dcb.classList.contains('is-loading'), disabled: dcb.disabled,
        status: (() => { const s = R.querySelector('[data-pk-dc-status]'); return s && !s.hidden ? s.textContent : null; })()} : null,
    price: {per: (R.querySelector('[data-pk-per]').hidden ? null : R.querySelector('[data-pk-per]').textContent), was: (R.querySelector('[data-pk-was]').hidden ? null : R.querySelector('[data-pk-was]').textContent),
        total: R.querySelector('[data-pk-total]').textContent, dc: (R.querySelector('[data-pk-dc-price]') || {}).textContent, ship: R.querySelector('[data-pk-shipfree]').classList.contains('is-hidden') ? 'hidden' : 'Ships Free'},
    io: [...R.querySelectorAll('[data-pk-io] input')].map(i => i.name + '=' + i.value).join(' '),
    scrollY: Math.round(scrollY), active: desc(ae), net: (window.__net || []).length, clip: (window.__clip || []).slice()
  };
}"""


class Checks:
    def __init__(self, site, vp):
        self.site, self.vp, self.rows, self.steps = site, vp, [], []

    def check(self, row, what, ok, expected=None, actual=None, note=None):
        r = {"row": row, "site": self.site, "vp": self.vp, "check": what, "pass": bool(ok), "expected": expected, "actual": actual}
        if note:
            r["note"] = note
        self.rows.append(r)
        print(("PASS " if ok else "FAIL ") + "%s %s/%s %s | exp=%s | got=%s" % (row, self.site, self.vp, what, str(expected)[:90], str(actual)[:200]), flush=True)
        return ok

    def info(self, row, what, actual):
        self.rows.append({"row": row, "site": self.site, "vp": self.vp, "check": what, "pass": None, "actual": actual})
        print("INFO %s %s/%s %s | %s" % (row, self.site, self.vp, what, str(actual)[:240]), flush=True)


async def snap(pg, C, label, extra=None):
    s = await pg.evaluate(SNAP_JS)
    s["step"] = label
    if extra:
        s["extra"] = extra
    C.steps.append(s)
    return s


async def center(pg, sel, wait=350):
    await pg.evaluate("(s) => { const el = document.querySelector(s); if (el) el.scrollIntoView({block: 'center', behavior: 'instant'}); }", sel)
    await pg.wait_for_timeout(wait)


async def box_of(pg, sel):
    return await pg.evaluate("(s) => { const el = document.querySelector(s); if (!el) return null; const r = el.getBoundingClientRect(); return {x: r.x + r.width / 2, y: r.y + r.height / 2, w: r.width, h: r.height, top: r.top, left: r.left}; }", sel)


async def mclick(pg, sel, scroll=True, wait=400):
    """A real pointer click at the element's centre (what a shopper's tap hits; pointer-events:none falls through)."""
    if scroll:
        await center(pg, sel)
    b = await box_of(pg, sel)
    if not b:
        return "missing " + sel
    await pg.mouse.click(b["x"], b["y"])
    await pg.wait_for_timeout(wait)
    return "ok"


WATCH_JS = r"""([sel, key]) => { const el = document.querySelector(sel); if (!el) return false; const log = window['__w_' + key] = []; const t0 = performance.now();
  if (el['__mo_' + key]) el['__mo_' + key].disconnect();
  const rec = () => log.push(Math.round(performance.now() - t0) + 'ms ' + el.className.toString().slice(0, 120));
  (el['__mo_' + key] = new MutationObserver(rec)).observe(el, {attributes: true, attributeFilter: ['class']}); return true; }"""


def j(x, n=300):
    return json.dumps(x, ensure_ascii=False)[:n]


async def wait_popup(pg, state, timeout=4000):
    """Poll until the popup's data-open == state and (when opening) its panel has finished moving."""
    t = 0
    while t < timeout:
        st = await pg.evaluate("""() => { const o = document.querySelector('.clx-pk-sheet'); const p = o && o.querySelector('.clx-pk-sheet__panel');
            return o ? o.getAttribute('data-open') + '|' + getComputedStyle(p).transform + '|' + getComputedStyle(p).opacity : null; }""")
        if st and st.startswith(state) and (state == "false" or st.endswith("|1") and ("none" in st or "matrix(1, 0, 0, 1, 0, 0)" in st)):
            return True
        await pg.wait_for_timeout(100)
        t += 100
    return False


async def wait_scroll_stable(pg, sel, timeout=3000):
    last, same, t = None, 0, 0
    while t < timeout:
        v = await pg.evaluate("(s) => Math.round(document.querySelector(s).scrollLeft)", sel)
        same = same + 1 if v == last else 0
        if same >= 3:
            return v
        last = v
        await pg.wait_for_timeout(100)
        t += 100
    return last
