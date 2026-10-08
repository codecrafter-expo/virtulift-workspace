/**
 * gs-purchase.js — <gs-purchase> (colour swatches, size grid, variant resolution, Add to bag, mobile sticky bar,
 * stock-alert + mobile size sheets) and <gs-size-guide> (country / length / unit controls + tabs of the size guide).
 * Owner: PURCHASE (BUILD-CONTRACT §5, §8).
 *
 * Events (CustomEvents on `document`, via gs-ui `on`/`emit`):
 *   emits     gs:variant:change { variant, colour, size, productId, sectionId }
 *               - variant = the exact variant when a size is chosen, otherwise the colour's representative variant
 *                 (first available, else first) so price / gallery / payment terms stay in sync; null only when
 *                 nothing resolves. `size` is null until a size is chosen.
 *   emits     gs:cart:added     { variantId, quantity, response }   (only after a 2xx from /cart/add.js)
 *   emits     gs:wishlist:change { productId, saved }               (fallback wishlist element only)
 *   consumes  gs:sheet:opened / gs:sheet:open { id }                (size guide resets to its defaults)
 *
 * Live theme cart integration (THEME-INTEGRATION-BRIEF.md was not available at build time; the mechanism below is
 * read directly from theme-live/assets/theme.js, object `MasterTheme`):
 *   - CartStore.request() POSTs JSON `{ items, sections: <ids of every [data-cart-section] element>, sections_url }`
 *     to routes.cartAdd ("/cart/add", we append ".js") with `Accept: application/json`;
 *   - CartStore.applySections(sections) swaps the innerHTML of each `[data-cart-section="<id>"]` with the returned
 *     HTML and dispatches `sections:rendered`;
 *   - CartStore.fetchCart() GETs /cart.js into CartStore.state, then CartStore.emit({action:'add', added})
 *     dispatches `cart:updated {cart, action, added}` on document — CartBadge writes cart.item_count into every
 *     `[data-cart-count]`, <shipping-bar> re-renders, and the cart drawer's protection switch syncs;
 *   - the drawer opens on the document event `cart-drawer:open` (<cart-drawer id="CartDrawer">.open()), which
 *     the theme only dispatches when config.cartType === 'drawer'; we dispatch the same event.
 *   Failure (non-2xx, network) never shows a success state: the button resets and an inline role=alert error
 *   shows the response `description` (or the merchant's generic text) — the fixed behaviour from report 12-gaps-2.
 *
 * Globals: window.GS.GsPurchase, window.GS.GsSizeGuide (constructors), window.GS.cart { add, sync, openDrawer,
 * sectionsToRender } (shared cart helper, only defined when no other owner defined it first),
 * window.GS.purchase.TIMING. DOM hooks are data-gs-* attributes only.
 */
import * as UI from './gs-ui.js';

const GS = (window.GS = window.GS || {});

const TIMING = {
  LOADING_FADE: 200,          // overlay fade (CSS)
  SUCCESS_HOLD: 1200,         // tick visible
  DRAWER_OPEN_DELAY: 600,     // drawer opens after the tick appears
  CLEAR_SELECTION_AFTER: 2000,
  SHEET_CLOSE_AFTER_ADD: 300, // mobile size sheet closes after "Added"
  STATUS_CLEAR: 3000,
  WISHLIST_PULSE: 300,
};

const MQ_MOBILE = '(max-width: 749px)';
const MQ_BELOW_DESKTOP = '(max-width: 989px)';
const EMAIL_RE = /^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/;

const mq = (q) => (typeof window.matchMedia === 'function'
  ? window.matchMedia(q)
  : { matches: false, addEventListener() {}, removeEventListener() {}, addListener() {}, removeListener() {} });
const onMediaChange = (m, fn) => {
  if (typeof m.addEventListener === 'function') m.addEventListener('change', fn);
  else if (typeof m.addListener === 'function') m.addListener(fn);
};
const norm = (s) => String(s == null ? '' : s).trim().toLowerCase();
const vkey = (colour, size) => `${norm(colour)}||${norm(size)}`;
const warn = (...args) => { if (window.console && console.warn) console.warn('[gs-purchase]', ...args); };
const nextFrame = (fn) => (typeof requestAnimationFrame === 'function' ? requestAnimationFrame(fn) : setTimeout(fn, 16));

/* ------------------------------------------------------------------------------------------------------------------
 * gs-ui bridge. Resolved at call time so a helper added to window.GS by gs-ui.js is picked up too; every helper has
 * a small fallback so this block keeps working if the shared module is late or incomplete.
 * ---------------------------------------------------------------------------------------------------------------- */
function fallbackMoney(cents) {
  const n = Number(cents) || 0;
  const mt = window.MasterTheme;
  if (mt && typeof mt.formatMoney === 'function') {
    try { return mt.formatMoney(n); } catch (err) { /* fall through */ }
  }
  const currency = (window.Shopify && window.Shopify.currency && window.Shopify.currency.active) || 'USD';
  try {
    return new Intl.NumberFormat(document.documentElement.lang || 'en', { style: 'currency', currency }).format(n / 100);
  } catch (err) {
    return (n / 100).toFixed(2);
  }
}

const FOCUSABLE = 'a[href], button:not([disabled]), input:not([disabled]):not([type="hidden"]), select:not([disabled]), textarea:not([disabled]), [tabindex]:not([tabindex="-1"])';
let fallbackTrapState = null;
function fallbackTrapFocus(container) {
  fallbackReleaseFocus();
  const handler = (event) => {
    if (event.key !== 'Tab') return;
    const items = Array.from(container.querySelectorAll(FOCUSABLE)).filter((el) => el.offsetParent !== null || el === document.activeElement);
    if (!items.length) { event.preventDefault(); return; }
    const first = items[0];
    const last = items[items.length - 1];
    if (event.shiftKey && document.activeElement === first) { event.preventDefault(); last.focus(); }
    else if (!event.shiftKey && document.activeElement === last) { event.preventDefault(); first.focus(); }
  };
  container.addEventListener('keydown', handler);
  fallbackTrapState = { container, handler };
  const target = container.querySelector(FOCUSABLE) || container;
  if (typeof target.focus === 'function') target.focus({ preventScroll: true });
  return () => fallbackReleaseFocus();
}
function fallbackReleaseFocus() {
  if (!fallbackTrapState) return;
  fallbackTrapState.container.removeEventListener('keydown', fallbackTrapState.handler);
  fallbackTrapState = null;
}

const cssEscape = (value) => (window.CSS && typeof window.CSS.escape === 'function'
  ? window.CSS.escape(String(value))
  : String(value).replace(/["\\]/g, '\\$&'));

function findSheet(id) {
  if (!id) return null;
  return document.querySelector(`gs-sheet[data-gs-sheet-id="${cssEscape(id)}"]`)
    || document.getElementById(id);
}

const ui = {
  on(name, fn) {
    if (typeof UI.on === 'function') return UI.on(name, fn);
    document.addEventListener(name, fn);
    return () => document.removeEventListener(name, fn);
  },
  emit(name, detail) {
    if (typeof UI.emit === 'function') return UI.emit(name, detail);
    return document.dispatchEvent(new CustomEvent(name, { detail, bubbles: true }));
  },
  money(cents) {
    if (typeof UI.money === 'function') { try { return UI.money(cents); } catch (err) { /* fallback */ } }
    if (typeof GS.money === 'function') { try { return GS.money(cents); } catch (err) { /* fallback */ } }
    return fallbackMoney(cents);
  },
  openSheet(id) {
    if (typeof UI.openSheet === 'function') return UI.openSheet(id);
    if (typeof GS.openSheet === 'function') return GS.openSheet(id);
    const el = findSheet(id);
    if (el && typeof el.open === 'function') return el.open();
    return document.dispatchEvent(new CustomEvent('gs:sheet:open', { detail: { id } }));
  },
  closeSheet(id) {
    if (typeof UI.closeSheet === 'function') return UI.closeSheet(id);
    if (typeof GS.closeSheet === 'function') return GS.closeSheet(id);
    const el = findSheet(id);
    if (el && typeof el.close === 'function') return el.close('programmatic');
    return document.dispatchEvent(new CustomEvent('gs:sheet:close', { detail: { id } }));
  },
  toast(message) {
    if (!message) return;
    if (typeof UI.toast === 'function') return UI.toast(message);
    if (typeof GS.toast === 'function') return GS.toast(message);
    return document.dispatchEvent(new CustomEvent('gs:toast', { detail: { message } }));
  },
  lockScroll() {
    if (typeof UI.lockScroll === 'function') return UI.lockScroll();
    document.documentElement.style.overflow = 'hidden';
    return undefined;
  },
  unlockScroll() {
    if (typeof UI.unlockScroll === 'function') return UI.unlockScroll();
    document.documentElement.style.overflow = '';
    return undefined;
  },
  trapFocus(el) {
    if (typeof UI.trapFocus === 'function') return UI.trapFocus(el);
    return fallbackTrapFocus(el);
  },
  releaseFocus(handle) {
    if (typeof UI.releaseFocus === 'function') return UI.releaseFocus(handle);
    if (typeof handle === 'function') return handle();
    return fallbackReleaseFocus();
  },
};

/* ------------------------------------------------------------------------------------------------------------------
 * Shared cart helper (window.GS.cart). Other owners (product card quick add) may reuse it: it performs the request
 * with the live theme's `sections` mechanism, syncs the drawer + badge and opens the drawer.
 * ---------------------------------------------------------------------------------------------------------------- */
function cartAddUrl() {
  const mt = window.MasterTheme;
  const routes = (mt && mt.config && mt.config.routes) || {};
  let base = routes.cartAdd;
  if (!base) {
    const root = (window.Shopify && window.Shopify.routes && window.Shopify.routes.root) || '/';
    base = `${root.replace(/\/$/, '')}/cart/add`;
  }
  return /\.js$/.test(base) ? base : `${base}.js`;
}

function cartUrl() {
  const mt = window.MasterTheme;
  const routes = (mt && mt.config && mt.config.routes) || {};
  const base = routes.cart || '/cart';
  return /\.js$/.test(base) ? base : `${base}.js`;
}

const cartHelper = {
  TIMING,
  sectionsToRender() {
    return Array.from(document.querySelectorAll('[data-cart-section]'))
      .map((el) => el.getAttribute('data-cart-section'))
      .filter((id, index, list) => id && list.indexOf(id) === index);
  },
  async add(items, { openDrawer = true } = {}) {
    const payload = Array.isArray(items) ? items : [items];
    const sections = this.sectionsToRender();
    const body = { items: payload, sections_url: window.location.pathname };
    if (sections.length) body.sections = sections;
    const response = await fetch(cartAddUrl(), {
      method: 'POST',
      headers: { 'Content-Type': 'application/json', Accept: 'application/json' },
      body: JSON.stringify(body),
    });
    let data = null;
    try { data = await response.json(); } catch (err) { data = null; }
    if (!response.ok || !data || (typeof data.status === 'number' && data.status >= 400)) {
      const error = new Error((data && (data.description || data.message)) || `Cart request failed (${response.status})`);
      error.status = response.status;
      error.response = data;
      error.code = response.status === 422 ? 'stock' : (response.status >= 500 ? 'unknown' : 'invalid');
      error.description = data && data.description ? data.description : '';
      throw error;
    }
    await this.sync(data);
    if (openDrawer) this.openDrawer();
    return data;
  },
  async sync(data) {
    const store = window.MasterTheme && window.MasterTheme.cart;
    const added = (data && data.items) || (data ? [data] : []);
    if (store && typeof store.applySections === 'function') {
      try { store.applySections(data.sections); } catch (err) { warn('applySections', err); }
      if (typeof store.fetchCart === 'function') {
        try { await store.fetchCart(); } catch (err) { warn('fetchCart', err); }
      }
      if (typeof store.emit === 'function') {
        try { store.emit({ action: 'add', added }); } catch (err) { warn('emit', err); }
      }
      return;
    }
    // No MasterTheme store on the page: replicate its section swap + badge update.
    if (data && data.sections) {
      let replaced = false;
      Object.keys(data.sections).forEach((id) => {
        const html = data.sections[id];
        if (!html) return;
        const target = document.querySelector(`[data-cart-section="${id}"]`);
        if (!target) return;
        const source = new DOMParser().parseFromString(html, 'text/html').querySelector(`[data-cart-section="${id}"]`);
        if (source) { target.innerHTML = source.innerHTML; replaced = true; }
      });
      if (replaced) document.dispatchEvent(new CustomEvent('sections:rendered'));
    }
    let cart = null;
    try {
      const res = await fetch(cartUrl(), { headers: { Accept: 'application/json' } });
      cart = await res.json();
    } catch (err) { cart = null; }
    if (cart) {
      document.querySelectorAll('[data-cart-count]').forEach((el) => {
        el.textContent = cart.item_count;
        el.classList.toggle('is-empty', cart.item_count === 0);
      });
      document.dispatchEvent(new CustomEvent('cart:updated', { detail: { cart, action: 'add', added } }));
    }
  },
  openDrawer() {
    document.dispatchEvent(new CustomEvent('cart-drawer:open'));
  },
};
if (!GS.cart) GS.cart = cartHelper;

/* ------------------------------------------------------------------------------------------------------------------
 * Button state helper (markup from gs-ui.css: .gs-btn__label + .gs-btn__state). Uses GS.setButtonState when UI
 * exposes it, otherwise toggles the same attributes.
 * ---------------------------------------------------------------------------------------------------------------- */
function setButtonState(btn, state) {
  if (!btn) return;
  if (typeof GS.setButtonState === 'function') {
    try { GS.setButtonState(btn, state); } catch (err) { /* fall through to manual */ }
  }
  btn.setAttribute('data-gs-state', state || '');
  if (state === 'loading') btn.setAttribute('aria-busy', 'true'); else btn.removeAttribute('aria-busy');
  if (state) btn.setAttribute('data-gs-busy', 'true'); else btn.removeAttribute('data-gs-busy');
}

/* ------------------------------------------------------------------------------------------------------------------
 * <gs-purchase>
 * ---------------------------------------------------------------------------------------------------------------- */
class GsPurchase extends HTMLElement {
  connectedCallback() {
    if (this._ready) return;
    this._ready = true;
    try { this._setup(); } catch (err) { warn(err); }
  }

  disconnectedCallback() {
    if (this._io) { this._io.disconnect(); this._io = null; }
    if (typeof this._offSheet === 'function') this._offSheet();
  }

  /* ---------- setup ---------- */
  _setup() {
    const dataEl = this.querySelector('[data-gs-purchase-data]');
    if (!dataEl) return;
    this.data = JSON.parse(dataEl.textContent || '{}');
    const d = this.data;
    if (!d || !Array.isArray(d.variants)) return;

    this.sectionId = d.sectionId || this.dataset.gsSectionId || '';
    this.productId = d.productId || this.dataset.gsProductId;
    this.section = this.closest('[data-gs-section]')
      || (this.sectionId ? document.querySelector(`[data-gs-section="${this.sectionId}"]`) : null)
      || document;
    this.form = this.querySelector('form');

    const q = (sel) => this.querySelector(sel);
    // Sheet bodies: UI's <gs-sheet> may portal itself to <body> before this element upgrades, so look inside the
    // sheet element first and fall back to this element.
    const qs = (sheetId, sel) => {
      const sheet = findSheet(sheetId);
      return (sheet && sheet.querySelector(sel)) || this.querySelector(sel);
    };
    this.refs = {
      variantInput: q('[data-gs-variant-input]'),
      swatches: q('[data-gs-swatches]'),
      swatchMore: q('[data-gs-swatches-more]'),
      colourLabel: q('[data-gs-colour-label]'),
      grid: q('[data-gs-size-grid]'),
      sizeError: q('[data-gs-size-error]'),
      addError: q('[data-gs-add-error]'),
      status: q('[data-gs-atc-status]'),
      lowStock: q('[data-gs-low-stock]'),
      lowStockText: q('[data-gs-low-stock-text]'),
      atc: q('[data-gs-atc]'),
      atcLabel: q('[data-gs-atc-label]'),
      stickyBar: q('[data-gs-sticky-bar]'),
      stickyAtc: q('[data-gs-sticky-atc]'),
      stickyLabel: q('[data-gs-sticky-label]'),
      stickyPrice: q('[data-gs-sticky-price]'),
      stickyThumb: q('[data-gs-sticky-thumb]'),
      paymentSource: q('[data-gs-payment-terms-source]'),
      sizeSheet: qs('gs-size-sheet', '[data-gs-size-sheet]'),
      sheetError: qs('gs-size-sheet', '[data-gs-sheet-error]'),
      sheetColour: qs('gs-size-sheet', '[data-gs-sheet-colour]'),
      sheetPrice: qs('gs-size-sheet', '[data-gs-sheet-price]'),
      sheetThumb: qs('gs-size-sheet', '[data-gs-sheet-thumb]'),
      alert: qs('gs-stock-alert', '[data-gs-stock-alert]'),
      alertForm: qs('gs-stock-alert', '[data-gs-stock-alert] form'),
      alertFields: qs('gs-stock-alert', '[data-gs-alert-fields]'),
      alertSuccess: qs('gs-stock-alert', '[data-gs-alert-success]'),
      alertSuccessText: qs('gs-stock-alert', '[data-gs-alert-success-text]'),
      alertSizes: qs('gs-stock-alert', '[data-gs-alert-sizes]'),
      alertSizeError: qs('gs-stock-alert', '[data-gs-alert-size-error]'),
      alertEmail: qs('gs-stock-alert', '[data-gs-alert-email]'),
      alertEmailError: qs('gs-stock-alert', '[data-gs-alert-email-error]'),
      alertTags: qs('gs-stock-alert', '[data-gs-alert-tags]'),
      alertSubmit: qs('gs-stock-alert', '[data-gs-alert-submit]'),
      alertError: qs('gs-stock-alert', '[data-gs-alert-error]'),
      alertColour: qs('gs-stock-alert', '[data-gs-alert-colour]'),
      alertImage: qs('gs-stock-alert', '[data-gs-alert-image]'),
    };

    // Lookup maps
    this.byId = new Map();
    this.byKey = new Map();
    this.colours = new Map();
    d.variants.forEach((v) => {
      this.byId.set(String(v.id), v);
      const c = d.colourIndex >= 0 && Array.isArray(v.options) ? v.options[d.colourIndex] : '';
      const s = d.sizeIndex >= 0 && Array.isArray(v.options) ? v.options[d.sizeIndex] : '';
      this.byKey.set(vkey(c, s), v);
    });
    (d.colours || []).forEach((c) => this.colours.set(norm(c.name), c));

    this.state = {
      colour: d.hasColour ? String(d.selectedColour || '') : '',
      size: null,
      variant: null,
      busy: false,
      addToken: 0,
    };

    // ?variant= preselects colour + size (explicit link); otherwise the reference never preselects a size.
    let preset = null;
    try {
      const vid = new URLSearchParams(window.location.search).get('variant');
      preset = vid ? this.byId.get(String(vid)) || null : null;
    } catch (err) { preset = null; }
    if (preset && Array.isArray(preset.options)) {
      if (d.hasColour) this.state.colour = String(preset.options[d.colourIndex] || this.state.colour);
      if (d.hasSize) this.state.size = String(preset.options[d.sizeIndex] || '') || null;
    }

    this._bind();
    this._movePaymentTerms();
    this._renderColour();
    if (this.state.size) this._checkRadio(this.state.size);
    this._resolve({ updateUrl: !!preset });
    this._initStickyBar();
  }

  /* ---------- events ---------- */
  _bind() {
    const r = this.refs;
    const d = this.data;

    if (this.form) this.form.addEventListener('submit', (event) => { event.preventDefault(); this._submitFlow({ source: 'pdp' }); });

    if (r.swatches) {
      r.swatches.addEventListener('click', (event) => {
        const btn = event.target.closest('[data-gs-swatch]');
        if (!btn || !r.swatches.contains(btn)) return;
        this._selectColour(btn.getAttribute('data-gs-swatch'));
      });
      const hoverLabel = (event) => {
        const btn = event.target.closest('[data-gs-swatch]');
        if (btn && r.colourLabel) r.colourLabel.textContent = btn.getAttribute('data-gs-swatch');
      };
      const restoreLabel = () => { if (r.colourLabel) r.colourLabel.textContent = this.state.colour; };
      r.swatches.addEventListener('mouseover', hoverLabel);
      r.swatches.addEventListener('mouseleave', restoreLabel);
      r.swatches.addEventListener('focusin', hoverLabel);
      r.swatches.addEventListener('focusout', (event) => {
        if (!event.relatedTarget || !r.swatches.contains(event.relatedTarget)) restoreLabel();
      });
    }

    if (r.swatchMore && r.swatches) {
      r.swatchMore.addEventListener('click', () => {
        const expanded = r.swatches.getAttribute('data-gs-expanded') === 'true';
        r.swatches.setAttribute('data-gs-expanded', expanded ? 'false' : 'true');
        r.swatchMore.setAttribute('aria-expanded', expanded ? 'false' : 'true');
        r.swatchMore.textContent = expanded ? (r.swatchMore.dataset.gsLabelMore || '') : (r.swatchMore.dataset.gsLabelLess || '');
      });
    }

    if (r.grid) {
      r.grid.addEventListener('change', (event) => {
        const input = event.target.closest('[data-gs-size]');
        if (!input || !input.checked) return;
        this._selectSize(input.getAttribute('data-gs-size'));
      });
    }

    this.querySelectorAll('[data-gs-size-guide-open]').forEach((btn) => {
      btn.addEventListener('click', () => ui.openSheet('gs-size-guide'));
    });

    if (r.stickyAtc) {
      r.stickyAtc.addEventListener('click', () => {
        if (d.hasSize && !this.state.size && r.sizeSheet) { this._openSizeSheet(); return; }
        this._submitFlow({ source: 'sticky' });
      });
    }

    if (r.sizeSheet) {
      r.sizeSheet.addEventListener('click', (event) => {
        const row = event.target.closest('[data-gs-sheet-size]');
        if (!row) return;
        this._onSheetRow(row);
      });
    }

    if (r.alertForm) {
      r.alertForm.addEventListener('submit', (event) => this._onAlertSubmit(event));
      r.alertForm.addEventListener('change', (event) => {
        const input = event.target.closest('[data-gs-alert-size]');
        if (!input) return;
        this._syncAlertTags();
        this._clearAlertErrors('size');
      });
      if (r.alertEmail) {
        r.alertEmail.addEventListener('blur', () => {
          const value = r.alertEmail.value.trim();
          if (!value) return;
          this._setEmailValidity(EMAIL_RE.test(value));
        });
        r.alertEmail.addEventListener('input', () => this._clearAlertErrors('email'));
      }
    }

    // A programmatic size-guide open (Description tab) or ours: nothing extra to do here; <gs-size-guide> resets.
    this._offSheet = ui.on('gs:sheet:closed', (event) => {
      const id = event && event.detail && event.detail.id;
      if (id === 'gs-size-sheet') this._resetSheetRows();
    });
  }

  /* ---------- colour ---------- */
  _selectColour(name) {
    if (!this.data.hasColour || name == null) return;
    if (norm(name) === norm(this.state.colour)) return;
    this.state.colour = String(name);
    this._renderColour();
    // Keep the size only if that combination exists for the new colour; sold-out stays selectable (notify).
    if (this.state.size && !this.byKey.get(vkey(this.state.colour, this.state.size))) this._uncheckSizes();
    this._resolve({ updateUrl: true });
    if (this.state.size) this._maybeOpenStockAlert();
  }

  _renderColour() {
    const r = this.refs;
    const colour = this.state.colour;
    if (r.swatches) {
      r.swatches.querySelectorAll('[data-gs-swatch]').forEach((btn) => {
        const selected = norm(btn.getAttribute('data-gs-swatch')) === norm(colour);
        btn.classList.toggle('gs-swatch--selected', selected);
        btn.setAttribute('aria-pressed', selected ? 'true' : 'false');
      });
      // Ensure a selected swatch hidden behind "+N more" becomes visible.
      const selectedItem = r.swatches.querySelector('[aria-pressed="true"]');
      const item = selectedItem ? selectedItem.closest('[data-gs-swatch-extra]') : null;
      if (item && r.swatches.getAttribute('data-gs-expanded') !== 'true' && r.swatchMore) r.swatchMore.click();
    }
    if (r.colourLabel) r.colourLabel.textContent = colour;
    const c = this.colours.get(norm(colour));
    if (c) {
      if (r.stickyThumb && c.thumb) { r.stickyThumb.src = c.thumb; r.stickyThumb.srcset = c.thumb; }
      if (r.sheetThumb && c.image) { r.sheetThumb.src = c.image; r.sheetThumb.srcset = c.image; }
      if (r.alertImage && c.image) { r.alertImage.src = c.image; r.alertImage.srcset = c.image; }
    }
    if (r.sheetColour) r.sheetColour.textContent = colour;
    if (r.alertColour) r.alertColour.textContent = colour;
    this._updateTiles();
  }

  _variantFor(size) {
    const d = this.data;
    if (d.hasColour) return this.byKey.get(vkey(this.state.colour, size)) || null;
    return this.byKey.get(vkey('', size)) || null;
  }

  _tileState(v) {
    if (!v) return 'unavailable';
    if (!v.available) return 'oos';
    return 'available';
  }

  _isLow(v) {
    const d = this.data;
    return !!(v && v.available && v.inventory_management && v.inventory_policy === 'deny'
      && typeof v.inventory_quantity === 'number' && v.inventory_quantity > 0
      && v.inventory_quantity <= (Number(d.lowStockThreshold) || 5));
  }

  _updateTiles() {
    const d = this.data;
    const r = this.refs;
    if (!d.hasSize) return;
    const willRestock = d.willRestock !== false;
    const labels = r.sizeSheet ? r.sizeSheet.dataset : {};

    if (r.grid) {
      r.grid.querySelectorAll('[data-gs-size]').forEach((input) => {
        const size = input.getAttribute('data-gs-size');
        const v = this._variantFor(size);
        const state = this._tileState(v);
        const label = r.grid.querySelector(`[data-gs-size-tile="${cssEscape(size)}"]`) || input.nextElementSibling;
        input.value = v ? String(v.id) : '';
        input.setAttribute('data-gs-variant-id', v ? String(v.id) : '');
        input.setAttribute('data-gs-state', state);
        input.disabled = state === 'unavailable' || (state === 'oos' && !willRestock);
        if (state === 'oos') input.setAttribute('aria-disabled', 'true'); else input.removeAttribute('aria-disabled');
        if (label) {
          label.classList.toggle('gs-size-tile--available', state === 'available');
          label.classList.toggle('gs-size-tile--oos', state === 'oos');
          label.classList.toggle('gs-size-tile--unavailable', state === 'unavailable');
          label.classList.toggle('gs-size-tile--low', this._isLow(v));
          const sr = label.querySelector('[data-gs-size-state-text]');
          if (sr) {
            const oosText = r.grid.dataset.gsLabelOosA11y || 'out of stock, get notified';
            const unavailableText = r.grid.dataset.gsLabelUnavailableA11y || 'unavailable in this colour';
            sr.textContent = state === 'oos' ? `, ${oosText}` : state === 'unavailable' ? `, ${unavailableText}` : '';
          }
        }
      });
    }

    if (r.alertSizes) {
      r.alertSizes.querySelectorAll('[data-gs-alert-row]').forEach((row) => {
        const size = row.getAttribute('data-gs-alert-row');
        const v = this._variantFor(size);
        const state = this._tileState(v);
        row.hidden = state !== 'oos';
        const input = row.querySelector('[data-gs-alert-size]');
        if (input) {
          input.setAttribute('data-gs-variant-id', v ? String(v.id) : '');
          if (row.hidden && input.checked) input.checked = false;
        }
      });
      this._syncAlertTags();
    }

    if (r.sizeSheet) {
      r.sizeSheet.querySelectorAll('[data-gs-sheet-size]').forEach((row) => {
        const size = row.getAttribute('data-gs-sheet-size');
        const v = this._variantFor(size);
        const state = this._tileState(v);
        row.setAttribute('data-gs-variant-id', v ? String(v.id) : '');
        row.setAttribute('data-gs-state', state);
        row.setAttribute('data-gs-row-state', '');
        if (state === 'unavailable') row.setAttribute('aria-disabled', 'true'); else row.removeAttribute('aria-disabled');
        const action = row.querySelector('[data-gs-sheet-action]');
        if (action) {
          if (state === 'available') action.innerHTML = `${escapeHtml(labels.gsLabelAdd || 'Add to bag')} <span aria-hidden="true">+</span>`;
          else if (state === 'oos') action.textContent = labels.gsLabelNotify || 'Notify me';
          else action.textContent = labels.gsLabelOos || 'Out of stock';
        }
      });
    }
  }

  /* ---------- size ---------- */
  _selectSize(size) {
    if (!this.data.hasSize || size == null) return;
    this.state.size = String(size);
    this._checkRadio(this.state.size);
    this._clearSizeError();
    this._clearAddError();
    this._resolve({ updateUrl: true });
    this._maybeOpenStockAlert();
  }

  _checkRadio(size) {
    const r = this.refs;
    if (!r.grid) return;
    r.grid.querySelectorAll('[data-gs-size]').forEach((input) => {
      const match = norm(input.getAttribute('data-gs-size')) === norm(size);
      if (match && !input.checked) input.checked = true;
    });
  }

  _uncheckSizes() {
    const r = this.refs;
    if (r.grid) r.grid.querySelectorAll('[data-gs-size]').forEach((input) => { input.checked = false; });
    this.state.size = null;
  }

  _clearSelection(token) {
    if (token !== undefined && token !== this.state.addToken) return; // the shopper changed something meanwhile
    if (!this.data.hasSize) return;
    this._uncheckSizes();
    this._resolve({ updateUrl: true });
  }

  _maybeOpenStockAlert() {
    const v = this.state.variant;
    if (!this.state.size || !v || v.available) return;
    if (this.data.willRestock === false) return;
    this._openStockAlert(v);
  }

  /* ---------- resolution ---------- */
  _repVariant(colour) {
    const d = this.data;
    const c = this.colours.get(norm(colour));
    if (c && c.repVariantId && this.byId.get(String(c.repVariantId))) return this.byId.get(String(c.repVariantId));
    let first = null;
    for (const v of d.variants) {
      const vc = d.colourIndex >= 0 && Array.isArray(v.options) ? v.options[d.colourIndex] : '';
      if (norm(vc) !== norm(colour)) continue;
      if (!first) first = v;
      if (v.available) return v;
    }
    return first;
  }

  _resolve({ updateUrl = true, emit = true } = {}) {
    const d = this.data;
    let variant = null;
    if (d.hasSize && this.state.size) {
      variant = this._variantFor(this.state.size);
    } else if (d.hasColour) {
      variant = this._repVariant(this.state.colour);
    } else {
      variant = this.byId.get(String(d.selectedVariantId)) || d.variants[0] || null;
    }
    this.state.variant = variant;
    this.state.addToken += 1;

    if (this.refs.variantInput) this.refs.variantInput.value = variant ? String(variant.id) : '';
    this._updatePrice(variant);
    this._updateSku(variant);
    this._updatePaymentTerms(variant);
    this._updateLowStock();
    this._updateButton();
    this._updateStickyBar(variant);
    if (updateUrl && variant) this._replaceUrl(variant.id);
    if (emit) {
      ui.emit('gs:variant:change', {
        variant,
        colour: this.state.colour || null,
        size: this.state.size || null,
        productId: this.productId,
        sectionId: this.sectionId,
      });
    }
  }

  _replaceUrl(variantId) {
    try {
      const url = new URL(window.location.href);
      if (String(url.searchParams.get('variant')) === String(variantId)) return;
      url.searchParams.set('variant', String(variantId));
      window.history.replaceState(window.history.state, '', url.toString());
    } catch (err) { /* sandboxed or unsupported */ }
  }

  _priceRoots() {
    return Array.from(this.section.querySelectorAll('[data-gs-price]')).filter((root) =>
      !root.closest('.gs-card') && !root.closest('gs-quick-add') && !this.contains(root));
  }

  _updatePrice(variant) {
    if (!variant) return;
    this._priceRoots().forEach((root) => {
      root.setAttribute('data-gs-variant-id', String(variant.id));
      if (root.querySelector('[data-gs-price]')) return; // outer wrapper; the inner gs-price root is painted
      if (typeof GS.updatePrice === 'function') {
        try { GS.updatePrice(root, variant); return; } catch (err) { /* manual paint */ }
      }
      paintPrice(root, variant);
    });
  }

  _updateSku(variant) {
    const nodes = this.section.querySelectorAll('[data-gs-sku]');
    nodes.forEach((el) => {
      const sku = variant && variant.sku ? String(variant.sku) : '';
      const target = el.querySelector('[data-gs-sku-value]') || el;
      target.textContent = sku;
      if (el !== target || !el.hasAttribute('data-gs-sku-keep')) el.hidden = !sku && el === target;
    });
  }

  _movePaymentTerms() {
    const src = this.refs.paymentSource;
    if (!src) return;
    const node = src.querySelector('shopify-payment-terms') || src.firstElementChild;
    const target = this.section.querySelector('[data-gs-payment-terms]');
    if (!node || !target || target === src) return;
    target.appendChild(node);
    target.setAttribute('data-gs-empty', 'false');
    this.paymentTerms = node;
  }

  _updatePaymentTerms(variant) {
    if (!this.paymentTerms || !variant) return;
    this.paymentTerms.setAttribute('variant-id', String(variant.id));
  }

  _updateLowStock() {
    const r = this.refs;
    if (!r.lowStock || !r.lowStockText) return;
    const v = this.state.variant;
    const show = !!(this.state.size && this._isLow(v));
    const text = show
      ? (v.inventory_quantity === 1 ? (r.lowStock.dataset.gsLabelLast || r.lowStock.dataset.gsLabelLow) : r.lowStock.dataset.gsLabelLow)
      : '';
    if (r.lowStockText.textContent !== text) r.lowStockText.textContent = text || '';
    r.lowStock.classList.toggle('is-visible', show);
  }

  _buttonMode() {
    const d = this.data;
    const v = this.state.variant;
    const sizeChosen = !d.hasSize || !!this.state.size;
    const willRestock = d.willRestock !== false;
    if (d.productAvailable === false) return willRestock ? 'notify' : 'oos';
    if (sizeChosen && !v) return 'oos';
    if (sizeChosen && v && !v.available) return willRestock ? 'notify' : 'oos';
    return 'add';
  }

  _applyMode(btn, mode, labelEl) {
    if (!btn) return;
    const labels = { add: btn.dataset.gsLabelAdd || 'Add to bag', oos: btn.dataset.gsLabelOos || 'Out of stock', notify: btn.dataset.gsLabelNotify || 'Notify me' };
    btn.setAttribute('data-gs-mode', mode);
    const target = labelEl || btn;
    if (target.textContent.trim() !== labels[mode]) target.textContent = labels[mode];
    if (mode === 'oos') btn.setAttribute('aria-disabled', 'true'); else btn.removeAttribute('aria-disabled');
    if (mode === 'notify') { btn.setAttribute('aria-haspopup', 'dialog'); btn.setAttribute('aria-controls', 'gs-stock-alert'); }
    else { btn.removeAttribute('aria-haspopup'); btn.removeAttribute('aria-controls'); }
  }

  _updateButton() {
    const mode = this._buttonMode();
    this._applyMode(this.refs.atc, mode, this.refs.atcLabel);
    this._applyMode(this.refs.stickyAtc, mode, this.refs.stickyLabel);
  }

  _updateStickyBar(variant) {
    const r = this.refs;
    if (r.stickyPrice && variant) r.stickyPrice.textContent = ui.money(variant.price);
    if (r.sheetPrice && variant) r.sheetPrice.textContent = ui.money(variant.price);
  }

  /* ---------- validation ---------- */
  _showSizeError() {
    const r = this.refs;
    if (r.sizeError) r.sizeError.textContent = r.sizeError.dataset.gsMessage || 'Please select a size';
    if (r.grid) {
      r.grid.classList.add('gs-size-grid--error');
      const first = r.grid.querySelector('[data-gs-size]:not(:disabled)');
      if (first) first.focus({ preventScroll: false });
    }
  }

  _clearSizeError() {
    const r = this.refs;
    if (r.sizeError && r.sizeError.textContent) r.sizeError.textContent = '';
    if (r.grid) r.grid.classList.remove('gs-size-grid--error');
  }

  _showAddError(err, { retry } = {}) {
    const r = this.refs;
    if (!r.addError) return;
    const generic = r.addError.dataset.gsMessage || 'Something went wrong, please try again';
    const fromServer = err && (err.description || (err.response && (err.response.description || err.response.message)));
    const message = fromServer ? String(fromServer) : generic;
    r.addError.textContent = message;
    const isNetwork = !err || !err.status || err.status >= 500;
    if (isNetwork && typeof retry === 'function') {
      const btn = document.createElement('button');
      btn.type = 'button';
      btn.className = 'gs-purchase__retry';
      btn.textContent = r.addError.dataset.gsLabelRetry || 'Try again';
      btn.addEventListener('click', () => retry());
      r.addError.append(' ', btn);
    }
    if (r.stickyBar && r.stickyBar.classList.contains('is-visible')) ui.toast(message);
  }

  _clearAddError() {
    const r = this.refs;
    if (r.addError && r.addError.childNodes.length) r.addError.textContent = '';
  }

  _announce(text) {
    const r = this.refs;
    if (!r.status) return;
    r.status.textContent = text || r.status.dataset.gsMessage || 'Added to bag';
    clearTimeout(this._statusTimer);
    this._statusTimer = setTimeout(() => { r.status.textContent = ''; }, TIMING.STATUS_CLEAR);
  }

  /* ---------- add to bag ---------- */
  _submitFlow({ source } = {}) {
    if (this.state.busy) return;
    const d = this.data;
    const r = this.refs;
    if (d.hasSize && !this.state.size) {
      if (r.sizeSheet && (source === 'sticky' || mq(MQ_MOBILE).matches)) this._openSizeSheet();
      else this._showSizeError();
      return;
    }
    const mode = this._buttonMode();
    if (mode === 'notify') { this._openStockAlert(this.state.variant); return; }
    if (mode === 'oos' || !this.state.variant) return;
    this._add(this.state.variant, { source: source || 'pdp' }).catch(() => { /* surfaced inline */ });
  }

  async _add(variant, { source, row } = {}) {
    const r = this.refs;
    const token = this.state.addToken;
    this.state.busy = true;
    this._clearAddError();
    setButtonState(r.atc, 'loading');
    if (r.stickyAtc) { setButtonState(r.stickyAtc, 'loading'); r.stickyAtc.setAttribute('aria-disabled', 'true'); }
    try {
      const data = await cartHelper.add([{ id: variant.id, quantity: 1 }], { openDrawer: false });
      setButtonState(r.atc, 'success');
      if (r.stickyAtc) setButtonState(r.stickyAtc, 'success');
      this._announce();
      ui.emit('gs:cart:added', { variantId: variant.id, quantity: 1, response: data, source: source || 'pdp' });
      setTimeout(() => cartHelper.openDrawer(), TIMING.DRAWER_OPEN_DELAY);
      setTimeout(() => {
        setButtonState(r.atc, '');
        if (r.stickyAtc) { setButtonState(r.stickyAtc, ''); r.stickyAtc.removeAttribute('aria-disabled'); }
        this.state.busy = false;
      }, TIMING.SUCCESS_HOLD);
      setTimeout(() => this._clearSelection(token), TIMING.CLEAR_SELECTION_AFTER);
      return data;
    } catch (err) {
      setButtonState(r.atc, '');
      if (r.stickyAtc) { setButtonState(r.stickyAtc, ''); r.stickyAtc.removeAttribute('aria-disabled'); }
      this.state.busy = false;
      if (!row) this._showAddError(err, { retry: () => this._submitFlow({ source }) });
      throw err;
    }
  }

  /* ---------- mobile size sheet ---------- */
  _openSizeSheet() {
    const r = this.refs;
    if (!r.sizeSheet) return;
    if (r.sheetError) r.sheetError.textContent = '';
    this._resetSheetRows();
    ui.openSheet('gs-size-sheet');
  }

  _resetSheetRows() {
    const r = this.refs;
    if (!r.sizeSheet) return;
    r.sizeSheet.querySelectorAll('[data-gs-sheet-size]').forEach((row) => { row.setAttribute('data-gs-row-state', ''); });
    this._updateTiles();
  }

  _onSheetRow(row) {
    const r = this.refs;
    const state = row.getAttribute('data-gs-state');
    const size = row.getAttribute('data-gs-sheet-size');
    if (state === 'unavailable' || row.getAttribute('data-gs-row-state') === 'adding' || this.state.busy) return;
    const labels = r.sizeSheet ? r.sizeSheet.dataset : {};
    if (state === 'oos') {
      // Mirror the selection; the sold-out size opens the stock-alert sheet (stacked over this one).
      this._selectSize(size);
      return;
    }
    // Mirror the selection on the grid (reference briefly shows the size selected) without opening anything.
    this.state.size = String(size);
    this._checkRadio(this.state.size);
    this._clearSizeError();
    this._resolve({ updateUrl: true });
    const variant = this.state.variant;
    if (!variant || !variant.available) return;
    const action = row.querySelector('[data-gs-sheet-action]');
    row.setAttribute('data-gs-row-state', 'adding');
    if (action) action.textContent = labels.gsLabelAdding || 'Adding';
    if (r.sheetError) r.sheetError.textContent = '';
    this._add(variant, { source: 'size_sheet', row })
      .then(() => {
        row.setAttribute('data-gs-row-state', 'added');
        if (action) action.textContent = labels.gsLabelAdded || 'Added';
        setTimeout(() => ui.closeSheet('gs-size-sheet'), TIMING.SHEET_CLOSE_AFTER_ADD);
      })
      .catch((err) => {
        row.setAttribute('data-gs-row-state', '');
        if (action) action.innerHTML = `${escapeHtml(labels.gsLabelAdd || 'Add to bag')} <span aria-hidden="true">+</span>`;
        const generic = (r.addError && r.addError.dataset.gsMessage) || 'Something went wrong, please try again';
        const fromServer = err && (err.description || (err.response && err.response.description));
        if (r.sheetError) r.sheetError.textContent = fromServer ? String(fromServer) : generic;
      });
  }

  /* ---------- stock alert sheet ---------- */
  _openStockAlert(variant) {
    const r = this.refs;
    if (!r.alert) return;
    this._clearAlertErrors();
    if (r.alertFields && r.alertSuccess && !r.alertSuccess.hasAttribute('data-gs-posted')) {
      r.alertFields.hidden = false;
      r.alertSuccess.hidden = true;
    }
    if (r.alertSizes && variant) {
      const d = this.data;
      const size = d.sizeIndex >= 0 && Array.isArray(variant.options) ? variant.options[d.sizeIndex] : '';
      r.alertSizes.querySelectorAll('[data-gs-alert-size]').forEach((input) => {
        const row = input.closest('[data-gs-alert-row]');
        input.checked = !!size && norm(input.getAttribute('data-gs-alert-size')) === norm(size) && !(row && row.hidden);
      });
    }
    this._syncAlertTags(variant);
    ui.openSheet('gs-stock-alert');
  }

  _syncAlertTags(variant) {
    const r = this.refs;
    if (!r.alertTags) return;
    let id = '';
    const checked = r.alertSizes ? r.alertSizes.querySelector('[data-gs-alert-size]:checked') : null;
    if (checked) id = checked.getAttribute('data-gs-variant-id') || '';
    if (!id && variant) id = String(variant.id);
    if (!id && this.state.variant) id = String(this.state.variant.id);
    r.alertTags.value = id ? `gs-stock-alert:${id}` : 'gs-stock-alert';
  }

  _setEmailValidity(valid) {
    const r = this.refs;
    if (!r.alertEmail) return;
    r.alertEmail.setAttribute('aria-invalid', valid ? 'false' : 'true');
    if (r.alertEmailError) r.alertEmailError.textContent = valid ? '' : (r.alertEmailError.dataset.gsMessage || 'Please enter a valid email');
  }

  _clearAlertErrors(which) {
    const r = this.refs;
    if (!which || which === 'size') {
      if (r.alertSizeError) r.alertSizeError.textContent = '';
      if (r.alertSizes) r.alertSizes.classList.remove('gs-size-grid--error');
    }
    if (!which || which === 'email') {
      if (r.alertEmailError) r.alertEmailError.textContent = '';
      if (r.alertEmail) r.alertEmail.removeAttribute('aria-invalid');
    }
    if (!which && r.alertError) r.alertError.textContent = '';
  }

  async _onAlertSubmit(event) {
    const r = this.refs;
    event.preventDefault();
    if (this._alertBusy) return;
    this._clearAlertErrors();
    const d = this.data;
    if (d.hasSize && r.alertSizes) {
      const checked = r.alertSizes.querySelector('[data-gs-alert-size]:checked');
      if (!checked) {
        if (r.alertSizeError) r.alertSizeError.textContent = r.alertSizeError.dataset.gsMessage || 'Please select a size';
        r.alertSizes.classList.add('gs-size-grid--error');
        const first = r.alertSizes.querySelector('[data-gs-alert-row]:not([hidden]) [data-gs-alert-size]');
        if (first) first.focus();
        return;
      }
    }
    const email = r.alertEmail ? r.alertEmail.value.trim() : '';
    if (!EMAIL_RE.test(email)) {
      this._setEmailValidity(false);
      if (r.alertEmail) r.alertEmail.focus();
      return;
    }
    this._syncAlertTags();
    this._alertBusy = true;
    setButtonState(r.alertSubmit, 'loading');
    try {
      const form = r.alertForm;
      const response = await fetch(form.getAttribute('action') || window.location.pathname, {
        method: 'POST',
        body: new FormData(form),
        headers: { Accept: 'text/html' },
        credentials: 'same-origin',
      });
      if (response.url && /\/challenge/.test(response.url)) {
        // Shopify wants a bot challenge for this form post: complete it with a native submit.
        setButtonState(r.alertSubmit, '');
        this._alertBusy = false;
        form.submit();
        return;
      }
      if (!response.ok) throw new Error(`Stock alert request failed (${response.status})`);
      setButtonState(r.alertSubmit, 'success');
      setTimeout(() => setButtonState(r.alertSubmit, ''), TIMING.SUCCESS_HOLD);
      if (r.alertFields) r.alertFields.hidden = true;
      if (r.alertSuccess) {
        r.alertSuccess.hidden = false;
        if (r.alertSuccessText) r.alertSuccessText.focus({ preventScroll: true });
      }
      ui.emit('gs:stockalert:subscribed', { productId: this.productId, variantId: (r.alertTags && r.alertTags.value.split(':')[1]) || null });
      // Reference resets the PDP size after a stock-alert sign-up.
      this._clearSelection();
    } catch (err) {
      setButtonState(r.alertSubmit, '');
      if (r.alertError) r.alertError.textContent = r.alertError.dataset.gsMessage || 'Something went wrong, please try again';
    } finally {
      this._alertBusy = false;
    }
  }

  /* ---------- sticky bar ---------- */
  /* Reference rule (report 05 "Mobile floating / sticky ATC bar"): the floating row is shown only while the in-page
     button row is still below the fold. At scrollY 0 it sits 16 px above the bottom edge, after any scroll 8 px. It
     hides as soon as the in-page row reaches that position (hand-over) and stays hidden once the row is above the
     viewport, so it never shows over the tabs, recommendations, reviews or footer. */
  _initStickyBar() {
    const r = this.refs;
    const row = r.atc && (r.atc.closest('[data-gs-purchase-part="buttons"]') || r.atc);
    if (!r.stickyBar || !row) return;
    this._stickyRow = row;
    let queued = false;
    const onScroll = () => {
      if (queued) return;
      queued = true;
      requestAnimationFrame(() => { queued = false; this._syncStickyBar(); });
    };
    window.addEventListener('scroll', onScroll, { passive: true });
    window.addEventListener('resize', onScroll, { passive: true });
    onMediaChange(mq(MQ_BELOW_DESKTOP), () => this._syncStickyBar());
    this._syncStickyBar();
  }

  _syncStickyBar() {
    const r = this.refs;
    if (!r.stickyBar || !this._stickyRow) return;
    const atTop = window.scrollY <= 0;
    const inset = atTop ? 16 : 8;
    r.stickyBar.classList.toggle('is-top', atTop);
    const rect = this._stickyRow.getBoundingClientRect();
    const barHeight = r.stickyBar.offsetHeight || rect.height;
    // the in-page row is "below the fold" while its top is lower than where the floating row sits
    const below = rect.height > 0 && rect.top > window.innerHeight - inset - barHeight;
    const show = mq(MQ_BELOW_DESKTOP).matches && below;
    if (show === this._stickyShown) return;
    this._stickyShown = show;
    // one visible Add to bag at a time: the in-page row (still below the fold) is faded out while the floating row
    // shows. Opacity (not visibility) keeps it focusable: focusing it scrolls it into view, which hands back over.
    this._stickyRow.style.opacity = show ? '0' : '';
    clearTimeout(this._stickyTimer);
    if (show) {
      r.stickyBar.hidden = false;
      r.stickyBar.setAttribute('aria-hidden', 'false');
      r.stickyBar.classList.add('is-visible');
    } else {
      // instant hand-over: the in-page row is now where the floating row was
      r.stickyBar.classList.remove('is-visible');
      r.stickyBar.setAttribute('aria-hidden', 'true');
      r.stickyBar.hidden = true;
    }
  }
}

/* Price painter following the gs-price markup contract (snippets/gs-price.liquid). */
function paintPrice(root, variant) {
  const price = Number(variant.price) || 0;
  const compare = Number(variant.compare_at_price) || 0;
  const onSale = compare > price;
  const amountText = root.querySelector('[data-gs-price-amount-text]');
  const amount = root.querySelector('[data-gs-price-amount]');
  if (amountText) amountText.textContent = ui.money(price);
  else if (amount) amount.textContent = ui.money(price);
  else root.textContent = ui.money(price);
  const compareEl = root.querySelector('[data-gs-price-compare]');
  const compareText = root.querySelector('[data-gs-price-compare-text]');
  if (compareEl) {
    compareEl.hidden = !onSale;
    if (compareText) compareText.textContent = onSale ? ui.money(compare) : '';
    else if (onSale) compareEl.textContent = ui.money(compare);
  }
  const percent = root.querySelector('[data-gs-price-percent]');
  if (percent) {
    const allowed = root.getAttribute('data-gs-price-show-percent') !== 'false'
      && (root.closest('[data-gs-show-percent]') || root).getAttribute('data-gs-show-percent') !== 'false';
    percent.hidden = !(onSale && allowed);
    if (onSale) percent.textContent = `-${Math.round(((compare - price) * 100) / compare)}%`;
  }
  const sr = root.querySelector('[data-gs-price-sr]');
  if (sr) sr.textContent = onSale ? (root.getAttribute('data-gs-price-sale-label') || 'Sale price') : (root.getAttribute('data-gs-price-regular-label') || 'Regular price');
  root.classList.toggle('gs-price--sale', onSale);
  root.setAttribute('data-gs-on-sale', onSale ? 'true' : 'false');
}

function escapeHtml(str) {
  return String(str == null ? '' : str)
    .replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;');
}

/* ------------------------------------------------------------------------------------------------------------------
 * <gs-size-guide> — country / length / unit controls + Size Guide / Fit Guide tabs. Values for every country,
 * length and unit are already in the DOM; this only flips root attributes (CSS shows the active ones).
 * ---------------------------------------------------------------------------------------------------------------- */
class GsSizeGuide extends HTMLElement {
  connectedCallback() {
    if (this._ready) return;
    this._ready = true;
    this.tabs = Array.from(this.querySelectorAll('[data-gs-sg-tab]'));
    this.panels = Array.from(this.querySelectorAll('[data-gs-sg-panel]'));

    this.addEventListener('click', (event) => {
      const country = event.target.closest('[data-gs-country-btn]');
      if (country) { this.setCountry(country.getAttribute('data-gs-country-btn')); return; }
      const length = event.target.closest('[data-gs-length-btn]');
      if (length) { this.setLength(length.getAttribute('data-gs-length-btn')); return; }
      const unit = event.target.closest('[data-gs-unit-btn]');
      if (unit) { this.setUnit(unit.getAttribute('data-gs-unit-btn')); return; }
      const tab = event.target.closest('[data-gs-sg-tab]');
      if (tab) this.selectTab(tab.getAttribute('data-gs-sg-tab'), { focus: false });
    });

    const tablist = this.querySelector('[role="tablist"]');
    if (tablist) {
      tablist.addEventListener('keydown', (event) => {
        const index = this.tabs.indexOf(document.activeElement);
        if (index < 0) return;
        let next = null;
        if (event.key === 'ArrowRight' || event.key === 'ArrowDown') next = (index + 1) % this.tabs.length;
        else if (event.key === 'ArrowLeft' || event.key === 'ArrowUp') next = (index - 1 + this.tabs.length) % this.tabs.length;
        else if (event.key === 'Home') next = 0;
        else if (event.key === 'End') next = this.tabs.length - 1;
        if (next === null) return;
        event.preventDefault();
        this.selectTab(this.tabs[next].getAttribute('data-gs-sg-tab'), { focus: true });
      });
    }

    this._onOpen = (event) => {
      const id = event && event.detail && event.detail.id;
      if (id === 'gs-size-guide') this.reset();
    };
    this._offOpen = ui.on('gs:sheet:opened', this._onOpen);
    this._offOpen2 = ui.on('gs:sheet:open', this._onOpen);
  }

  disconnectedCallback() {
    if (typeof this._offOpen === 'function') this._offOpen();
    if (typeof this._offOpen2 === 'function') this._offOpen2();
  }

  _press(selector, attr, value) {
    this.querySelectorAll(selector).forEach((btn) => {
      btn.setAttribute('aria-pressed', btn.getAttribute(attr) === value ? 'true' : 'false');
    });
  }

  setCountry(code) {
    if (!code) return;
    this.setAttribute('data-gs-country', code);
    this._press('[data-gs-country-btn]', 'data-gs-country-btn', code);
  }

  setLength(code) {
    if (!code) return;
    this.setAttribute('data-gs-length', code);
    this._press('[data-gs-length-btn]', 'data-gs-length-btn', code);
  }

  setUnit(unit) {
    if (unit !== 'in' && unit !== 'cm') return;
    this.setAttribute('data-gs-unit', unit);
    this._press('[data-gs-unit-btn]', 'data-gs-unit-btn', unit);
  }

  selectTab(id, { focus } = {}) {
    if (!this.tabs.length) return;
    this.tabs.forEach((tab) => {
      const selected = tab.getAttribute('data-gs-sg-tab') === id;
      tab.setAttribute('aria-selected', selected ? 'true' : 'false');
      tab.setAttribute('tabindex', selected ? '0' : '-1');
      if (selected && focus) tab.focus();
    });
    this.panels.forEach((panel) => { panel.hidden = panel.getAttribute('data-gs-sg-panel') !== id; });
  }

  reset() {
    this.setCountry(this.dataset.gsDefaultCountry || this.getAttribute('data-gs-country'));
    this.setLength(this.dataset.gsDefaultLength || this.getAttribute('data-gs-length'));
    this.setUnit(this.dataset.gsDefaultUnit || this.getAttribute('data-gs-unit'));
    this.selectTab('size', { focus: false });
  }
}

/* ------------------------------------------------------------------------------------------------------------------
 * Guarded fallbacks for shared custom elements. gs-ui.js (imported above, so it has already run) owns these; the
 * definitions below only register when the shared module did not, so the purchase block never dead-ends.
 * ---------------------------------------------------------------------------------------------------------------- */
function defineFallbacks() {
  if (!customElements.get('gs-sheet')) {
    class GsSheetFallback extends HTMLElement {
      connectedCallback() {
        if (this._bound) return;
        this._bound = true;
        this.classList.add('gs-psheet--fallback');
        this.addEventListener('click', (event) => {
          if (event.target.closest('[data-gs-sheet-close]') || event.target.closest('[data-gs-sheet-overlay]')) this.close('close');
        });
        this._onKey = (event) => { if (event.key === 'Escape') { event.preventDefault(); this.close('escape'); } };
        if (this.hasAttribute('open')) this.open();
      }
      get sheetId() { return this.getAttribute('data-gs-sheet-id') || this.id; }
      open() {
        if (this.classList.contains('is-open')) return;
        this._opener = document.activeElement;
        this.hidden = false;
        this.setAttribute('open', '');
        nextFrame(() => this.classList.add('is-open'));
        ui.lockScroll();
        document.addEventListener('keydown', this._onKey);
        const panel = this.querySelector('[data-gs-sheet-panel]') || this;
        this._trap = ui.trapFocus(panel);
        ui.emit('gs:sheet:opened', { id: this.sheetId, reason: 'open' });
      }
      close(reason) {
        if (this.hidden) return;
        this.classList.remove('is-open');
        this.removeAttribute('open');
        document.removeEventListener('keydown', this._onKey);
        ui.releaseFocus(this._trap);
        setTimeout(() => {
          this.hidden = true;
          if (!document.querySelector('gs-sheet:not([hidden])')) ui.unlockScroll();
          const opener = this._opener;
          if (opener && typeof opener.focus === 'function') opener.focus({ preventScroll: true });
          ui.emit('gs:sheet:closed', { id: this.sheetId, reason: reason || 'close' });
        }, 300);
      }
    }
    customElements.define('gs-sheet', GsSheetFallback);
    document.addEventListener('gs:sheet:open', (event) => {
      const el = findSheet(event.detail && event.detail.id);
      if (el && typeof el.open === 'function') el.open();
    });
    document.addEventListener('gs:sheet:close', (event) => {
      const el = findSheet(event.detail && event.detail.id);
      if (el && typeof el.close === 'function') el.close('programmatic');
    });
    document.addEventListener('click', (event) => {
      const opener = event.target.closest('[data-gs-sheet-open]');
      if (!opener) return;
      const el = findSheet(opener.getAttribute('data-gs-sheet-open'));
      if (el && typeof el.open === 'function') { event.preventDefault(); el.open(); }
    });
  }

  if (!customElements.get('gs-tooltip')) {
    class GsTooltipFallback extends HTMLElement {
      connectedCallback() {
        if (this._bound) return;
        this._bound = true;
        const trigger = this.querySelector('.gs-tooltip__trigger, [data-gs-tooltip-trigger]');
        if (!trigger) return;
        const show = () => { this.classList.add('is-visible'); trigger.setAttribute('aria-expanded', 'true'); };
        const hide = () => { this.classList.remove('is-visible'); trigger.setAttribute('aria-expanded', 'false'); };
        trigger.addEventListener('click', () => (this.classList.contains('is-visible') ? hide() : show()));
        trigger.addEventListener('focus', show);
        trigger.addEventListener('blur', hide);
        if (mq('(hover: hover) and (pointer: fine)').matches) {
          this.addEventListener('mouseenter', show);
          this.addEventListener('mouseleave', hide);
        }
        this.addEventListener('keydown', (event) => { if (event.key === 'Escape') hide(); });
        document.addEventListener('click', (event) => { if (!this.contains(event.target)) hide(); });
      }
    }
    customElements.define('gs-tooltip', GsTooltipFallback);
  }

  if (!customElements.get('gs-wishlist-button')) {
    const STORE = 'gs-wishlist';
    const read = () => { try { const v = JSON.parse(localStorage.getItem(STORE) || '[]'); return Array.isArray(v) ? v.map(String) : []; } catch (err) { return []; } };
    const write = (list) => { try { localStorage.setItem(STORE, JSON.stringify(list)); } catch (err) { /* private mode */ } };
    class GsWishlistFallback extends HTMLElement {
      connectedCallback() {
        if (this._bound) return;
        this._bound = true;
        this.button = this.querySelector('button');
        this.productId = String(this.getAttribute('data-gs-product-id') || '');
        if (!this.button || !this.productId) return;
        this.render(read().includes(this.productId));
        this.button.addEventListener('click', () => this.toggle());
        this._onChange = (event) => {
          const detail = event.detail || {};
          if (String(detail.productId) === this.productId) this.render(!!detail.saved);
        };
        ui.on('gs:wishlist:change', this._onChange);
      }
      render(saved) {
        this.button.setAttribute('aria-pressed', saved ? 'true' : 'false');
        this.button.setAttribute('aria-label', saved ? (this.dataset.gsLabelRemove || 'Remove from wishlist') : (this.dataset.gsLabelSave || 'Add to wishlist'));
      }
      toggle() {
        const list = read();
        const saved = !list.includes(this.productId);
        const next = saved ? list.concat(this.productId) : list.filter((id) => id !== this.productId);
        write(next);
        this.render(saved);
        this.button.classList.add('is-animating');
        setTimeout(() => this.button.classList.remove('is-animating'), TIMING.WISHLIST_PULSE);
        ui.toast(saved ? (this.dataset.gsToastSaved || 'Saved to wishlist') : (this.dataset.gsToastRemoved || 'Removed from wishlist'));
        ui.emit('gs:wishlist:change', { productId: this.productId, saved });
      }
    }
    customElements.define('gs-wishlist-button', GsWishlistFallback);
  }
}

defineFallbacks();
if (!customElements.get('gs-size-guide')) customElements.define('gs-size-guide', GsSizeGuide);
if (!customElements.get('gs-purchase')) customElements.define('gs-purchase', GsPurchase);

GS.GsPurchase = GsPurchase;
GS.GsSizeGuide = GsSizeGuide;
GS.purchase = Object.assign(GS.purchase || {}, { TIMING, paintPrice });

export { GsPurchase, GsSizeGuide, TIMING, paintPrice };

// Sibling colour swatches (gymshark.colour_swatches): the swatches are links to the sibling products; hovering or
// focusing one previews its colour name in the label, leaving restores the current colour. Navigation is native.
(() => {
  const list = document.querySelector('[data-gs-siblings]');
  const label = document.querySelector('[data-gs-sibling-label]');
  if (!list || !label) return;
  const current = label.getAttribute('data-gs-current') || label.textContent;
  const preview = (event) => {
    const link = event.target.closest('[data-gs-sibling-swatch]');
    if (link) label.textContent = link.getAttribute('data-gs-sibling-swatch');
  };
  const restore = () => { label.textContent = current; };
  list.addEventListener('mouseover', preview);
  list.addEventListener('focusin', preview);
  list.addEventListener('mouseleave', restore);
  list.addEventListener('focusout', (event) => { if (!list.contains(event.relatedTarget)) restore(); });
})();
