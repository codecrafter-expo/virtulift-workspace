/*
  gs-ui.js
  Purpose : Shared UI runtime for the GS-style product template. ES module, no
            dependencies, no build step. Exposes the event bus, scroll lock,
            focus trap, money formatting, section fetching, sheet/toast helpers
            and the cart bridge to the live theme, and defines the custom
            elements <gs-sheet>, <gs-tabs>, <gs-accordion>, <gs-tooltip>,
            <gs-carousel>, <gs-wishlist-button>, <gs-quick-add>.
            Everything is also published on window.GS for non-module callers
            (this file is loaded first; other gs-*.js files may either
            `import { on } from './gs-ui.js'` or read window.GS).
  Owner   : UI
  Events emitted   (all CustomEvents on document, detail shapes in BUILD-CONTRACT §7)
            gs:toast {message, variant, duration}
            gs:cart:added {variantId, quantity, response, items}
            gs:sheet:opened {id, sheet, trigger} / gs:sheet:closed {id, reason}
            gs:tabs:change {id, groupId, index, tab, panel}
            gs:accordion:toggle {id, open, item}
            gs:carousel:change {index, total, method, carousel}
            gs:wishlist:change {productId, saved}
  Events consumed  gs:sheet:open {id, trigger} / gs:sheet:close {id}
            gs:tabs:select {id, focus}
            gs:toast {message}
  Live-theme bridge (theme-live/assets/theme.js, sections/cart-drawer.liquid):
            window.MasterTheme.cart (applySections/fetchCart/emit), the
            `cart-drawer:open` document event, `[data-cart-section]` ids,
            the `cart:updated` event (header count), `[data-toast]` region,
            `#MasterThemeConfig` (moneyFormat, routes, strings).
*/

const doc = document;
const win = window;
const GENERIC_ERROR = 'Something went wrong, please try again';
const WISHLIST_KEY = 'gs-wishlist';
let uid = 0;

/* ------------------------------------------------------------------
   DOM + event helpers
   ------------------------------------------------------------------ */

export const $ = (selector, root = doc) => root.querySelector(selector);
export const $$ = (selector, root = doc) => Array.from(root.querySelectorAll(selector));

export function on(name, fn, options) {
  doc.addEventListener(name, fn, options);
  return () => doc.removeEventListener(name, fn, options);
}

export function off(name, fn, options) {
  doc.removeEventListener(name, fn, options);
}

export function emit(name, detail = {}) {
  const event = new CustomEvent(name, { detail, bubbles: false, cancelable: true });
  doc.dispatchEvent(event);
  return event;
}

export function debounce(fn, wait = 250) {
  let timer;
  return (...args) => {
    clearTimeout(timer);
    timer = setTimeout(() => fn(...args), wait);
  };
}

export const wait = (ms) => new Promise((resolve) => setTimeout(resolve, ms));

export const prefersReducedMotion = () =>
  typeof win.matchMedia === 'function' && win.matchMedia('(prefers-reduced-motion: reduce)').matches;

export const isFinePointer = () =>
  typeof win.matchMedia === 'function' && win.matchMedia('(hover: hover) and (pointer: fine)').matches;

export const isCoarsePointer = () =>
  typeof win.matchMedia === 'function' && win.matchMedia('(pointer: coarse)').matches;

const el = (tag, className, text) => {
  const node = doc.createElement(tag);
  if (className) node.className = className;
  if (text != null) node.textContent = text;
  return node;
};

const escapeHtml = (value) =>
  String(value == null ? '' : value)
    .replace(/&/g, '&amp;')
    .replace(/</g, '&lt;')
    .replace(/>/g, '&gt;')
    .replace(/"/g, '&quot;');

/* Small inline icon set used by JS-built markup (mirrors snippets/gs-icon.liquid). */
const SVG_OPEN = '<svg class="gs-icon" width="{s}" height="{s}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false">';
const ICONS = {
  close: '<path d="M18 6 6 18M6 6l12 12"/>',
  plus: '<path d="M12 5v14M5 12h14"/>',
  check: '<path d="M20 6 9 17l-5-5"/>',
  spinner: '<path d="M12 3a9 9 0 1 0 9 9" stroke-width="2"/>',
  'bag-add': '<path d="M6 7h12l1 13H5L6 7Z"/><path d="M9 7a3 3 0 0 1 6 0"/><path d="M12 11v6M9 14h6"/>',
};
export const icon = (name, size = 24) => `${SVG_OPEN.replace(/\{s\}/g, size)}${ICONS[name] || ICONS.plus}</svg>`;

/* ------------------------------------------------------------------
   Live theme config (layout/theme.liquid #MasterThemeConfig)
   ------------------------------------------------------------------ */

let configCache = null;
export function themeConfig() {
  if (configCache) return configCache;
  configCache = {};
  try {
    const node = doc.getElementById('MasterThemeConfig');
    if (node) configCache = JSON.parse(node.textContent) || {};
  } catch (_) {
    configCache = {};
  }
  if (win.MasterTheme && win.MasterTheme.config) configCache = { ...win.MasterTheme.config, ...configCache };
  return configCache;
}

const shopRoot = () => (win.Shopify && win.Shopify.routes && win.Shopify.routes.root) || '/';

/* ------------------------------------------------------------------
   Money
   ------------------------------------------------------------------ */

function formatMoney(cents, format) {
  let value = cents;
  if (typeof value === 'string') value = value.replace('.', '');
  value = Number(value) || 0;
  const withDelimiters = (num, precision = 2, thousands = ',', decimal = '.') => {
    const fixed = (num / 100).toFixed(precision);
    const [whole, fraction] = fixed.split('.');
    const spaced = whole.replace(/(\d)(?=(\d\d\d)+(?!\d))/g, `$1${thousands}`);
    return fraction ? `${spaced}${decimal}${fraction}` : spaced;
  };
  const placeholder = /\{\{\s*(\w+)\s*\}\}/;
  const match = String(format).match(placeholder);
  if (!match) return String(format);
  let formatted;
  switch (match[1]) {
    case 'amount_no_decimals': formatted = withDelimiters(value, 0); break;
    case 'amount_with_comma_separator': formatted = withDelimiters(value, 2, '.', ','); break;
    case 'amount_no_decimals_with_comma_separator': formatted = withDelimiters(value, 0, '.', ','); break;
    case 'amount_with_apostrophe_separator': formatted = withDelimiters(value, 2, "'", '.'); break;
    case 'amount_no_decimals_with_space_separator': formatted = withDelimiters(value, 0, ' ', ''); break;
    case 'amount_with_space_separator': formatted = withDelimiters(value, 2, ' ', ','); break;
    case 'amount_with_period_and_space_separator': formatted = withDelimiters(value, 2, ' ', '.'); break;
    default: formatted = withDelimiters(value, 2);
  }
  return String(format).replace(placeholder, formatted).replace(/<[^>]*>/g, '').trim();
}

/**
 * money(cents[, format]) → "$38.00" using the live theme's money format
 * (theme.moneyFormat via #MasterThemeConfig / window.MasterTheme.formatMoney),
 * falling back to Intl with window.Shopify.currency.active.
 */
export function money(cents, format) {
  // Reference prints whole amounts without decimals ("$38", "$34.95").
  return stripZeros(moneyRaw(cents, format));
}

function stripZeros(text) {
  return String(text).replace(/([.,])00(?=\D*$)/, '');
}

function moneyRaw(cents, format) {
  const mt = win.MasterTheme;
  if (!format && mt && typeof mt.formatMoney === 'function') {
    try { return mt.formatMoney(cents); } catch (_) { /* fall through */ }
  }
  const fmt = format
    || themeConfig().moneyFormat
    || (win.theme && win.theme.moneyFormat)
    || null;
  if (fmt) return formatMoney(cents, fmt);
  const currency = (win.Shopify && win.Shopify.currency && win.Shopify.currency.active) || 'USD';
  try {
    return new Intl.NumberFormat(doc.documentElement.lang || undefined, { style: 'currency', currency }).format((Number(cents) || 0) / 100);
  } catch (_) {
    return formatMoney(cents, '${{amount}}');
  }
}

/* ------------------------------------------------------------------
   Scroll lock (reference counted). CSS: html.gs-scroll-locked { overflow: hidden }
   ------------------------------------------------------------------ */

let lockCount = 0;

export function lockScroll() {
  lockCount += 1;
  if (lockCount > 1) return;
  const root = doc.documentElement;
  const gap = Math.max(0, win.innerWidth - root.clientWidth);
  root.style.setProperty('--gs-scrollbar-gap', `${gap}px`);
  root.classList.add('gs-scroll-locked');
}

export function unlockScroll() {
  lockCount = Math.max(0, lockCount - 1);
  if (lockCount > 0) return;
  const root = doc.documentElement;
  root.classList.remove('gs-scroll-locked');
  root.style.removeProperty('--gs-scrollbar-gap');
}

/* ------------------------------------------------------------------
   Focus trap (stack based; releaseFocus() restores focus to the opener)
   ------------------------------------------------------------------ */

const FOCUSABLE = [
  'a[href]', 'area[href]', 'button:not([disabled])', 'input:not([disabled]):not([type="hidden"])',
  'select:not([disabled])', 'textarea:not([disabled])', 'iframe', 'audio[controls]', 'video[controls]',
  '[tabindex]:not([tabindex="-1"])', '[contenteditable="true"]',
].join(', ');

const isVisible = (node) => !!(node.offsetWidth || node.offsetHeight || node.getClientRects().length)
  && getComputedStyle(node).visibility !== 'hidden';

export function getFocusable(container) {
  return $$(FOCUSABLE, container).filter((node) => isVisible(node)
    && !node.closest('[inert]')
    && node.getAttribute('aria-hidden') !== 'true');
}

const trapStack = [];

/**
 * trapFocus(container, { initial, returnTo }) → release()
 * initial: Element | 'first' | CSS selector | undefined (focus the container, needs tabindex=-1)
 */
export function trapFocus(container, { initial, returnTo } = {}) {
  if (!container) return () => {};
  const previous = returnTo || (doc.activeElement !== doc.body ? doc.activeElement : null);
  const entry = { container, previous, active: true };

  const onKeydown = (event) => {
    if (event.key !== 'Tab' || trapStack[trapStack.length - 1] !== entry) return;
    const items = getFocusable(container);
    if (!items.length) {
      event.preventDefault();
      container.focus({ preventScroll: true });
      return;
    }
    const first = items[0];
    const last = items[items.length - 1];
    const current = doc.activeElement;
    if (event.shiftKey && (current === first || !container.contains(current))) {
      event.preventDefault();
      last.focus({ preventScroll: true });
    } else if (!event.shiftKey && (current === last || !container.contains(current))) {
      event.preventDefault();
      first.focus({ preventScroll: true });
    }
  };

  const onFocusIn = (event) => {
    if (trapStack[trapStack.length - 1] !== entry) return;
    if (container.contains(event.target)) return;
    const items = getFocusable(container);
    (items[0] || container).focus({ preventScroll: true });
  };

  doc.addEventListener('keydown', onKeydown, true);
  doc.addEventListener('focusin', onFocusIn);
  entry.release = () => {
    if (!entry.active) return;
    entry.active = false;
    doc.removeEventListener('keydown', onKeydown, true);
    doc.removeEventListener('focusin', onFocusIn);
    const index = trapStack.indexOf(entry);
    if (index > -1) trapStack.splice(index, 1);
  };
  trapStack.push(entry);

  let target = null;
  if (initial instanceof Element) target = initial;
  else if (initial === 'first') target = getFocusable(container)[0];
  else if (typeof initial === 'string' && initial) target = $(initial, container);
  if (!target) target = container;
  requestAnimationFrame(() => {
    if (entry.active && target && typeof target.focus === 'function') target.focus({ preventScroll: true });
  });
  return entry.release;
}

/**
 * releaseFocus([container], { restore = true }) — releases the trap for the
 * given container (or the top-most one) and returns focus to the element
 * that was focused when the trap was created.
 */
export function releaseFocus(container, { restore = true } = {}) {
  const entry = container
    ? trapStack.find((item) => item.container === container)
    : trapStack[trapStack.length - 1];
  if (!entry) return;
  entry.release();
  const previous = entry.previous;
  if (restore && previous && typeof previous.focus === 'function' && doc.contains(previous)) {
    previous.focus({ preventScroll: true });
  }
}

/* ------------------------------------------------------------------
   Section Rendering API helper
   ------------------------------------------------------------------ */

/**
 * fetchSection(url, { selector, signal }) → Element | null
 * Fetches `url` (e.g. `/recommendations/products?section_id=…`) and returns the
 * parsed `#shopify-section-…` element (or the first body element). Use
 * `.innerHTML` / `.children` on the result; pass `selector` to pick a node inside.
 */
export async function fetchSection(url, { selector, signal } = {}) {
  const response = await fetch(url, { headers: { Accept: 'text/html' }, signal });
  if (!response.ok) throw new Error(`Section request failed (${response.status})`);
  const html = await response.text();
  const parsed = new DOMParser().parseFromString(html, 'text/html');
  if (selector) return parsed.querySelector(selector);
  return parsed.querySelector('[id^="shopify-section-"]') || parsed.body.firstElementChild;
}

/* ------------------------------------------------------------------
   Toast — bridges to the live theme's [data-toast] region when present
   ------------------------------------------------------------------ */

let toastTimer = null;

function showToast(message, { variant = 'info', duration = 4000 } = {}) {
  if (!message) return;
  const live = $('[data-toast]');
  if (live) {
    live.classList.add('gs-toast-host');
    live.textContent = message;
    live.dataset.variant = variant;
    live.classList.add('is-visible');
    clearTimeout(live._gsTimer);
    live._gsTimer = setTimeout(() => live.classList.remove('is-visible'), duration);
    return;
  }
  let node = $('.gs-toast');
  if (!node) {
    node = el('div', 'gs-toast');
    node.setAttribute('role', 'status');
    node.setAttribute('aria-live', 'polite');
    doc.body.appendChild(node);
  }
  node.textContent = message;
  node.dataset.variant = variant;
  void node.offsetWidth;
  node.classList.add('is-visible');
  clearTimeout(toastTimer);
  toastTimer = setTimeout(() => node.classList.remove('is-visible'), duration);
}

/** toast(message, { variant: 'info'|'success'|'error', duration }) */
export function toast(message, options = {}) {
  emit('gs:toast', { message, ...options });
}

on('gs:toast', (event) => {
  const detail = event.detail || {};
  showToast(detail.message, detail);
});

/* ------------------------------------------------------------------
   Cart bridge (live theme cart drawer)
   ------------------------------------------------------------------ */

export function cartSectionIds() {
  return Array.from(new Set($$('[data-cart-section]').map((node) => node.dataset.cartSection).filter(Boolean)));
}

function applyCartSections(sections) {
  if (!sections) return false;
  let replaced = false;
  Object.entries(sections).forEach(([id, html]) => {
    if (!html) return;
    const target = $(`[data-cart-section="${id}"]`);
    if (!target) return;
    const source = new DOMParser().parseFromString(html, 'text/html').querySelector(`[data-cart-section="${id}"]`);
    if (source) {
      target.innerHTML = source.innerHTML;
      replaced = true;
    }
  });
  if (replaced) doc.dispatchEvent(new CustomEvent('sections:rendered'));
  return replaced;
}

/** openCartDrawer() → true when a cart drawer (<gs-cart-drawer> or the theme's <cart-drawer>) exists and was asked to open. */
export function openCartDrawer() {
  if (!$('gs-cart-drawer, cart-drawer')) return false;
  doc.dispatchEvent(new CustomEvent('cart-drawer:open'));
  return true;
}

/* Own POST /cart/add.js mirroring theme.js CartStore.request (sections from
   [data-cart-section] + sections_url), used only when window.MasterTheme.cart is absent. */
async function cartAddFallback(payload, sections) {
  const ids = sections || cartSectionIds();
  const body = { items: payload, sections_url: win.location.pathname };
  if (ids.length) body.sections = ids;
  const response = await fetch(`${shopRoot()}cart/add.js`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json', Accept: 'application/json' },
    body: JSON.stringify(body),
  });
  let data = null;
  try { data = await response.json(); } catch (_) { data = null; }
  if (!response.ok) {
    const strings = themeConfig().strings || {};
    const error = new Error((data && (data.description || data.message)) || strings.cartError || GENERIC_ERROR);
    error.response = data;
    error.status = response.status;
    throw error;
  }
  applyCartSections(data && data.sections);
  let cart = null;
  try {
    cart = await (await fetch(`${shopRoot()}cart.js`, { headers: { Accept: 'application/json' } })).json();
  } catch (_) { cart = null; }
  doc.dispatchEvent(new CustomEvent('cart:updated', { detail: { cart, action: 'add', added: (data && data.items) || payload } }));
  return data;
}

/**
 * cartAdd(items, { openDrawer = true, sections }) → /cart/add response
 * items: [{ id, quantity, properties?, selling_plan? }] (a single object is accepted too).
 * Goes through the live theme's cart store (window.MasterTheme.cart.add with
 * openDrawer:false — it POSTs with the drawer's section ids, swaps the drawer
 * HTML, refreshes cart state and emits `cart:updated {action:'add'}` so the
 * header count, shipping bar, shipping-protection switch and Justuno sync all
 * stay in step); falls back to an equivalent own request when the store is
 * missing. Then emits gs:cart:added and opens the drawer. Throws Error(message)
 * on failure (response `description` or the theme's cart error string) —
 * never a false success. Note: the store also emits `cart:error`, so the live
 * toast shows the message too.
 */
export async function cartAdd(items, { openDrawer = true, sections } = {}) {
  const payload = (Array.isArray(items) ? items : [items]).map((item) => ({ quantity: 1, ...item }));
  const store = win.MasterTheme && win.MasterTheme.cart;
  let data = null;
  if (store && typeof store.add === 'function' && !sections) {
    data = await store.add(payload, { openDrawer: false });
  } else {
    data = await cartAddFallback(payload, sections);
  }

  const first = payload[0] || {};
  emit('gs:cart:added', { variantId: first.id, quantity: first.quantity || 1, response: data, items: payload });
  if (openDrawer && !openCartDrawer()) {
    toast((themeConfig().strings && themeConfig().strings.addedToCart) || 'Added to bag', { variant: 'success' });
  }
  return data;
}

/* ------------------------------------------------------------------
   Button state + price helpers (used by purchase and quick add)
   ------------------------------------------------------------------ */

/** setButtonState(button, 'loading' | 'success' | '') */
export function setButtonState(button, state = '') {
  if (!button) return;
  if (state) button.dataset.gsState = state;
  else delete button.dataset.gsState;
  button.setAttribute('aria-busy', state === 'loading' ? 'true' : 'false');
}

/**
 * updatePrice(root, { price, compare_at_price }) — rewrites a snippets/gs-price
 * block in place (amount, compare-at, -N%, sale class, sr-only prefix).
 */
export function updatePrice(root, variant = {}) {
  if (!root) return;
  const amount = Number(variant.price) || 0;
  const compare = Number(variant.compare_at_price) || 0;
  const onSale = compare > amount;
  const amountText = $('[data-gs-price-amount-text]', root);
  if (amountText) amountText.textContent = money(amount);
  const sr = $('[data-gs-price-sr]', root);
  if (sr) sr.textContent = onSale ? (root.dataset.gsPriceSaleLabel || 'Sale price') : (root.dataset.gsPriceRegularLabel || 'Regular price');
  const compareNode = $('[data-gs-price-compare]', root);
  if (compareNode) {
    compareNode.hidden = !onSale;
    const text = $('[data-gs-price-compare-text]', compareNode);
    if (text) text.textContent = onSale ? money(compare) : '';
  }
  const percent = $('[data-gs-price-percent]', root);
  if (percent) {
    const show = onSale && root.dataset.gsPriceShowPercent === 'true';
    percent.hidden = !show;
    if (show) percent.textContent = `-${Math.round(((compare - amount) / compare) * 100)}%`;
  }
  const from = $('[data-gs-price-from]', root);
  if (from) from.hidden = true;
  root.classList.toggle('gs-price--sale', onSale);
}

/* ------------------------------------------------------------------
   Wishlist store — localStorage['gs-wishlist'] = [productId, …]
   ------------------------------------------------------------------ */

const normaliseId = (id) => (/^\d+$/.test(String(id)) ? Number(id) : String(id));

export const wishlist = {
  list() {
    try {
      const raw = win.localStorage.getItem(WISHLIST_KEY);
      const parsed = raw ? JSON.parse(raw) : [];
      return Array.isArray(parsed) ? parsed.map(normaliseId) : [];
    } catch (_) {
      return [];
    }
  },
  save(list) {
    try { win.localStorage.setItem(WISHLIST_KEY, JSON.stringify(list)); } catch (_) { /* storage unavailable */ }
  },
  has(id) {
    return this.list().some((item) => String(item) === String(id));
  },
  add(id) {
    const list = this.list();
    if (!list.some((item) => String(item) === String(id))) {
      list.push(normaliseId(id));
      this.save(list);
    }
    emit('gs:wishlist:change', { productId: normaliseId(id), saved: true });
    return true;
  },
  remove(id) {
    this.save(this.list().filter((item) => String(item) !== String(id)));
    emit('gs:wishlist:change', { productId: normaliseId(id), saved: false });
    return false;
  },
  toggle(id) {
    return this.has(id) ? this.remove(id) : this.add(id);
  },
};

/* ------------------------------------------------------------------
   <gs-sheet>
   ------------------------------------------------------------------ */

const openSheets = [];

function sheetTransitionMs(node) {
  if (prefersReducedMotion()) return 0;
  const value = getComputedStyle(node).transitionDuration.split(',')[0].trim();
  const ms = value.endsWith('ms') ? parseFloat(value) : parseFloat(value) * 1000;
  return Number.isFinite(ms) ? ms : 300;
}

class GsSheet extends HTMLElement {
  static get observedAttributes() { return ['open']; }

  connectedCallback() {
    // Sheets rendered inside the sticky buy box are trapped in its stacking context (header, gallery rail and later
    // sections paint over them). Move each sheet to <body> once; appendChild re-runs connectedCallback.
    if (!this._portaled && this.parentElement && this.parentElement !== doc.body) {
      this._portaled = true;
      const sheetId = this.getAttribute('data-gs-sheet-id') || this.id;
      if (sheetId) {
        doc.querySelectorAll('body > gs-sheet').forEach((el) => {
          if (el !== this && (el.getAttribute('data-gs-sheet-id') || el.id) === sheetId) el.remove();
        });
      }
      doc.body.appendChild(this);
      return;
    }
    if (this._bound) return;
    this._bound = true;
    this.panel = $('[data-gs-sheet-panel]', this) || $('.gs-sheet__panel', this);
    this.overlay = $('[data-gs-sheet-overlay]', this) || $('.gs-sheet__overlay', this);
    this.body = $('[data-gs-sheet-body]', this);
    this._pointerDownOnOverlay = false;

    this.addEventListener('pointerdown', (event) => {
      this._pointerDownOnOverlay = event.target === this.overlay;
    });
    this.addEventListener('click', (event) => {
      if (event.target.closest('[data-gs-sheet-close]')) {
        event.preventDefault();
        this.close('close-button');
        return;
      }
      if (event.target === this.overlay && this._pointerDownOnOverlay) {
        this.close('overlay');
      }
      this._pointerDownOnOverlay = false;
    });

    if (this.hasAttribute('open')) this._doOpen();
    else this.hidden = true;
  }

  disconnectedCallback() {
    const index = openSheets.indexOf(this);
    if (index > -1) {
      openSheets.splice(index, 1);
      unlockScroll();
      releaseFocus(this.panel, { restore: false });
    }
  }

  attributeChangedCallback(name, oldValue, newValue) {
    if (name !== 'open' || !this._bound) return;
    if (newValue !== null && !this.isOpen) this._doOpen();
    else if (newValue === null && this.isOpen) this._doClose('attribute');
  }

  get sheetId() { return this.dataset.gsSheetId || this.id; }
  get isOpen() { return this.classList.contains('is-open'); }

  /** open({ trigger }) — trigger receives focus back on close. */
  open({ trigger } = {}) {
    this._trigger = trigger || (doc.activeElement && doc.activeElement !== doc.body ? doc.activeElement : null);
    if (!this.hasAttribute('open')) this.setAttribute('open', '');
    else if (!this.isOpen) this._doOpen();
  }

  close(reason = 'close') {
    this._closeReason = reason;
    if (this.hasAttribute('open')) this.removeAttribute('open');
    else if (this.isOpen) this._doClose(reason);
  }

  _doOpen() {
    clearTimeout(this._closeTimer);
    this.hidden = false;
    lockScroll();
    void this.offsetWidth; // flush so the transition runs from the closed state
    this.classList.add('is-open');
    openSheets.push(this);
    const initial = this.dataset.gsInitialFocus || null; // 'first' | selector | null → panel
    trapFocus(this.panel, { initial, returnTo: this._trigger || undefined });
    if (this._trigger && this._trigger.setAttribute) this._trigger.setAttribute('aria-expanded', 'true');
    emit('gs:sheet:opened', { id: this.sheetId, sheet: this, trigger: this._trigger || null });
  }

  _doClose(reason) {
    if (!this.isOpen) return;
    const why = reason || this._closeReason || 'close';
    this._closeReason = null;
    this.classList.remove('is-open');
    const index = openSheets.indexOf(this);
    if (index > -1) openSheets.splice(index, 1);
    unlockScroll();
    releaseFocus(this.panel);
    if (this._trigger && this._trigger.setAttribute) this._trigger.setAttribute('aria-expanded', 'false');
    const ms = sheetTransitionMs(this.panel);
    clearTimeout(this._closeTimer);
    this._closeTimer = setTimeout(() => {
      this.hidden = true;
      emit('gs:sheet:closed', { id: this.sheetId, sheet: this, reason: why });
    }, ms + 20);
  }
}

export function getSheet(id) {
  if (!id) return null;
  if (id instanceof Element) return id;
  const safe = typeof CSS !== 'undefined' && CSS.escape ? CSS.escape(id) : id;
  return $(`gs-sheet[data-gs-sheet-id="${safe}"]`) || (doc.getElementById(id) && doc.getElementById(id).tagName === 'GS-SHEET' ? doc.getElementById(id) : null);
}

/** openSheet(id, { trigger }) → the <gs-sheet> element or null */
export function openSheet(id, options = {}) {
  const sheet = getSheet(id);
  if (sheet && typeof sheet.open === 'function') sheet.open(options);
  return sheet;
}

/** closeSheet(id) — closes the sheet, or the top-most open sheet when id is omitted. */
export function closeSheet(id, reason = 'close') {
  const sheet = id ? getSheet(id) : openSheets[openSheets.length - 1];
  if (sheet && typeof sheet.close === 'function') sheet.close(reason);
  return sheet;
}

on('gs:sheet:open', (event) => {
  const detail = event.detail || {};
  openSheet(detail.id, { trigger: detail.trigger });
});

on('gs:sheet:close', (event) => {
  const detail = event.detail || {};
  closeSheet(detail.id, detail.reason || 'event');
});

doc.addEventListener('click', (event) => {
  const opener = event.target.closest('[data-gs-sheet-open], [data-gs-open-sheet]');
  if (!opener) return;
  const sheet = getSheet(opener.getAttribute('data-gs-sheet-open') || opener.getAttribute('data-gs-open-sheet'));
  if (!sheet) return;
  event.preventDefault();
  sheet.open({ trigger: opener });
});

doc.addEventListener('keydown', (event) => {
  if (event.key !== 'Escape' || !openSheets.length) return;
  event.preventDefault();
  event.stopPropagation();
  openSheets[openSheets.length - 1].close('escape');
}, true);

/* ------------------------------------------------------------------
   <gs-tabs>
   ------------------------------------------------------------------ */

class GsTabs extends HTMLElement {
  connectedCallback() {
    if (this._bound) return;
    this._bound = true;
    this.list = $('[role="tablist"]', this);
    if (!this.list) return;
    this.tabs = $$('[role="tab"]', this.list);
    this.activation = this.dataset.gsActivation || 'manual';
    this.indicator = $('.gs-tabs__indicator, [data-gs-tabs-indicator]', this.list);
    if (!this.indicator) {
      this.indicator = el('span', 'gs-tabs__indicator');
      this.indicator.setAttribute('aria-hidden', 'true');
      this.list.appendChild(this.indicator);
    }

    this.list.addEventListener('click', (event) => {
      const tab = event.target.closest('[role="tab"]');
      if (tab && this.tabs.includes(tab)) {
        event.preventDefault();
        this.select(tab, { focus: true });
      }
    });
    this.list.addEventListener('keydown', (event) => this._onKeydown(event));

    const initial = this.tabs.find((tab) => tab.getAttribute('aria-selected') === 'true')
      || this._find(this.dataset.gsDefault)
      || this.tabs[0];
    if (initial) this._apply(initial);

    this._resize = new ResizeObserver(() => this._positionIndicator());
    this._resize.observe(this.list);
    if (doc.fonts && doc.fonts.ready) doc.fonts.ready.then(() => this._positionIndicator());
    requestAnimationFrame(() => {
      this._positionIndicator();
      this.classList.add('is-ready');
    });

    this._unsubscribe = on('gs:tabs:select', (event) => {
      const detail = event.detail || {};
      const tab = this._find(detail.id);
      if (tab) this.select(tab, { focus: !!detail.focus });
    });
  }

  disconnectedCallback() {
    if (this._resize) this._resize.disconnect();
    if (this._unsubscribe) this._unsubscribe();
  }

  get selectedTab() { return this.tabs.find((tab) => tab.getAttribute('aria-selected') === 'true') || null; }

  panelFor(tab) {
    if (!tab) return null;
    const id = tab.getAttribute('aria-controls');
    if (id && doc.getElementById(id)) return doc.getElementById(id);
    const name = tab.dataset.gsTab;
    if (!name) return null;
    const safe = typeof CSS !== 'undefined' && CSS.escape ? CSS.escape(name) : name;
    return $(`[data-gs-tab-panel="${safe}"]`, this);
  }

  _find(target) {
    if (target instanceof Element) return this.tabs.includes(target) ? target : null;
    if (typeof target === 'number') return this.tabs[target] || null;
    if (typeof target === 'string' && target) {
      return this.tabs.find((tab) => tab.dataset.gsTab === target || tab.getAttribute('aria-controls') === target || tab.id === target) || null;
    }
    return null;
  }

  /** select(tab | index | id, { focus }) */
  select(target, { focus = false } = {}) {
    const tab = this._find(target);
    if (!tab) return;
    const changed = tab.getAttribute('aria-selected') !== 'true';
    this._apply(tab);
    if (focus) tab.focus({ preventScroll: true });
    if (changed) {
      emit('gs:tabs:change', {
        id: tab.dataset.gsTab || tab.getAttribute('aria-controls'),
        groupId: this.dataset.gsTabs || this.id || null,
        index: this.tabs.indexOf(tab),
        tab,
        panel: this.panelFor(tab),
      });
    }
  }

  _apply(tab) {
    this.tabs.forEach((item) => {
      const selected = item === tab;
      item.setAttribute('aria-selected', String(selected));
      item.tabIndex = selected ? 0 : -1;
      const panel = this.panelFor(item);
      if (panel) panel.hidden = !selected;
    });
    this._scrollTabIntoView(tab);
    this._positionIndicator();
  }

  _scrollTabIntoView(tab) {
    const list = this.list;
    const behavior = prefersReducedMotion() ? 'auto' : 'smooth';
    if (tab.offsetLeft < list.scrollLeft) {
      list.scrollTo({ left: tab.offsetLeft - 8, behavior });
    } else if (tab.offsetLeft + tab.offsetWidth > list.scrollLeft + list.clientWidth) {
      list.scrollTo({ left: tab.offsetLeft + tab.offsetWidth - list.clientWidth + 8, behavior });
    }
  }

  _positionIndicator() {
    const tab = this.selectedTab;
    if (!tab || !this.indicator) return;
    this.indicator.style.width = `${tab.offsetWidth}px`;
    this.indicator.style.transform = `translateX(${tab.offsetLeft}px)`;
  }

  _onKeydown(event) {
    const index = this.tabs.indexOf(doc.activeElement);
    if (index < 0) return;
    const count = this.tabs.length;
    let next = null;
    switch (event.key) {
      case 'ArrowRight': next = (index + 1) % count; break;
      case 'ArrowLeft': next = (index - 1 + count) % count; break;
      case 'Home': next = 0; break;
      case 'End': next = count - 1; break;
      case 'Enter':
      case ' ':
        event.preventDefault();
        this.select(this.tabs[index]);
        return;
      default: return;
    }
    event.preventDefault();
    const tab = this.tabs[next];
    tab.focus({ preventScroll: true });
    this._scrollTabIntoView(tab);
    if (this.activation === 'auto') this.select(tab);
  }
}

/* ------------------------------------------------------------------
   <gs-accordion>  (wraps native <details class="gs-accordion__item">)
   ------------------------------------------------------------------ */

class GsAccordion extends HTMLElement {
  connectedCallback() {
    if (this._bound) return;
    this._bound = true;
    this.single = this.hasAttribute('data-gs-single');
    this.addEventListener('toggle', (event) => this._onToggle(event), true);
    this.addEventListener('click', (event) => this._onClick(event));
  }

  get items() { return $$('details', this).filter((item) => item.closest('gs-accordion') === this); }

  _onClick(event) {
    const summary = event.target.closest('summary');
    if (!summary || !this.contains(summary) || prefersReducedMotion()) return;
    const details = summary.parentElement;
    const panel = summary.nextElementSibling;
    if (!(details instanceof HTMLDetailsElement) || !panel || !panel.animate) return;
    if (details.open) {
      // animate close, then really close
      event.preventDefault();
      if (details._gsClosing) return;
      details._gsClosing = true;
      const animation = panel.animate(
        [{ height: `${panel.offsetHeight}px`, opacity: 1 }, { height: '0px', opacity: 0 }],
        { duration: 200, easing: 'ease-out' },
      );
      animation.onfinish = animation.oncancel = () => {
        details.open = false;
        details._gsClosing = false;
      };
    } else {
      requestAnimationFrame(() => {
        if (!details.open) return;
        panel.animate(
          [{ height: '0px', opacity: 0 }, { height: `${panel.offsetHeight}px`, opacity: 1 }],
          { duration: 250, easing: 'ease-out' },
        );
      });
    }
  }

  _onToggle(event) {
    const details = event.target;
    if (!(details instanceof HTMLDetailsElement) || !this.contains(details)) return;
    if (details.open && this.single) {
      this.items.forEach((item) => {
        if (item !== details && item.open) item.open = false;
      });
    }
    emit('gs:accordion:toggle', { id: details.id || details.dataset.gsAccordionItem || null, open: details.open, item: details });
  }
}

/* ------------------------------------------------------------------
   <gs-tooltip>
   ------------------------------------------------------------------ */

class GsTooltip extends HTMLElement {
  connectedCallback() {
    if (this._bound) return;
    this._bound = true;
    this.trigger = $('.gs-tooltip__trigger', this) || $('button, [tabindex]', this);
    this.bubble = $('.gs-tooltip__bubble', this) || $('[role="tooltip"]', this);
    if (!this.trigger || !this.bubble) return;
    if (!this.bubble.id) this.bubble.id = `gs-tooltip-${++uid}`;
    if (!this.bubble.getAttribute('role')) this.bubble.setAttribute('role', 'tooltip');
    if (!this.trigger.getAttribute('aria-describedby')) this.trigger.setAttribute('aria-describedby', this.bubble.id);
    this._pinned = false;

    this.trigger.addEventListener('pointerenter', () => { if (isFinePointer()) this.show(); });
    this.trigger.addEventListener('pointerleave', () => this._scheduleHide());
    this.bubble.addEventListener('pointerenter', () => clearTimeout(this._hideTimer));
    this.bubble.addEventListener('pointerleave', () => this._scheduleHide());
    this.trigger.addEventListener('focus', () => this.show());
    this.trigger.addEventListener('blur', () => { if (!this._pinned) this.hide(); });
    this.trigger.addEventListener('click', (event) => {
      event.preventDefault();
      if (this.isVisible && this._pinned) { this.hide(); return; }
      this._pinned = true;
      this.show();
    });
    this._onDocKey = (event) => {
      if (event.key === 'Escape' && this.isVisible) {
        event.stopPropagation();
        this.hide();
        this.trigger.focus({ preventScroll: true });
      }
    };
    this._onDocPointer = (event) => {
      if (this.isVisible && !this.contains(event.target)) this.hide();
    };
    doc.addEventListener('keydown', this._onDocKey, true);
    doc.addEventListener('pointerdown', this._onDocPointer);
  }

  disconnectedCallback() {
    doc.removeEventListener('keydown', this._onDocKey, true);
    doc.removeEventListener('pointerdown', this._onDocPointer);
  }

  get isVisible() { return this.classList.contains('is-visible'); }

  show() {
    clearTimeout(this._hideTimer);
    this.classList.add('is-visible');
    if (this.trigger.hasAttribute('aria-expanded')) this.trigger.setAttribute('aria-expanded', 'true');
    this._position();
  }

  hide() {
    clearTimeout(this._hideTimer);
    this._pinned = false;
    this.classList.remove('is-visible');
    if (this.trigger.hasAttribute('aria-expanded')) this.trigger.setAttribute('aria-expanded', 'false');
  }

  _scheduleHide() {
    if (this._pinned) return;
    clearTimeout(this._hideTimer);
    this._hideTimer = setTimeout(() => {
      if (doc.activeElement !== this.trigger) this.hide();
    }, 100);
  }

  _position() {
    this.style.setProperty('--gs-tooltip-shift', '0px');
    this.classList.remove('is-below');
    const trigger = this.trigger.getBoundingClientRect();
    let bubble = this.bubble.getBoundingClientRect();
    if (trigger.top - bubble.height - 12 < 0 && win.innerHeight - trigger.bottom > bubble.height + 12) {
      this.classList.add('is-below');
      bubble = this.bubble.getBoundingClientRect();
    }
    const margin = 8;
    let shift = 0;
    if (bubble.left < margin) shift = margin - bubble.left;
    else if (bubble.right > win.innerWidth - margin) shift = win.innerWidth - margin - bubble.right;
    this.style.setProperty('--gs-tooltip-shift', `${Math.round(shift)}px`);
  }
}

/* ------------------------------------------------------------------
   <gs-carousel>
   ------------------------------------------------------------------ */

class GsCarousel extends HTMLElement {
  connectedCallback() {
    if (this._bound) return;
    this._bound = true;
    this.track = $('[data-gs-carousel-track]', this) || $('.gs-carousel__track', this);
    if (!this.track) return;
    const map = { gsPerView: '--gs-per-view', gsPerViewTablet: '--gs-per-view-tablet', gsPerViewMobile: '--gs-per-view-mobile', gsGap: '--gs-carousel-gap' };
    Object.entries(map).forEach(([key, prop]) => {
      if (this.dataset[key]) this.style.setProperty(prop, this.dataset[key]);
    });
    this.prevButton = $('[data-gs-carousel-prev]', this);
    this.nextButton = $('[data-gs-carousel-next]', this);
    this.labelTemplate = this.dataset.gsSlideLabel || 'Slide {n} of {m}';
    this._lastIndex = -1;

    if (this.prevButton) this.prevButton.addEventListener('click', () => this.prev());
    if (this.nextButton) this.nextButton.addEventListener('click', () => this.next());
    this.track.addEventListener('scroll', debounce(() => this._sync('scroll'), 40), { passive: true });
    this.addEventListener('keydown', (event) => {
      if (event.target.closest('input, textarea, select, [contenteditable="true"]')) return;
      if (event.key === 'ArrowRight') { event.preventDefault(); this.next(); }
      else if (event.key === 'ArrowLeft') { event.preventDefault(); this.prev(); }
    });
    this._setupDrag();
    this._resize = new ResizeObserver(() => this._sync('resize'));
    this._resize.observe(this.track);
    this._mutation = new MutationObserver(() => this.refresh());
    this._mutation.observe(this.track, { childList: true });
    this.refresh();
  }

  disconnectedCallback() {
    if (this._resize) this._resize.disconnect();
    if (this._mutation) this._mutation.disconnect();
  }

  /** Re-read slides (after the owner injects new ones). */
  refresh() {
    this.slides = $$('.gs-carousel__slide, [data-gs-carousel-slide]', this.track).filter((slide) => slide.parentElement === this.track);
    const total = this.slides.length;
    this.slides.forEach((slide, index) => {
      if (!slide.hasAttribute('role')) slide.setAttribute('role', 'group');
      if (!slide.hasAttribute('aria-roledescription')) slide.setAttribute('aria-roledescription', 'slide');
      slide.setAttribute('aria-label', this.labelTemplate.replace('{n}', index + 1).replace('{m}', total));
    });
    this._sync('refresh');
  }

  get paddingStart() { return parseFloat(getComputedStyle(this.track).paddingInlineStart) || 0; }

  get index() {
    const left = this.track.scrollLeft + this.paddingStart;
    let best = 0;
    let bestDistance = Infinity;
    this.slides.forEach((slide, i) => {
      const distance = Math.abs(slide.offsetLeft - left);
      if (distance < bestDistance) { bestDistance = distance; best = i; }
    });
    return best;
  }

  get perView() {
    const slide = this.slides[0];
    if (!slide || !slide.offsetWidth) return 1;
    return Math.max(1, Math.floor((this.track.clientWidth + 1) / slide.offsetWidth));
  }

  get step() { return this.dataset.gsStep === 'page' ? this.perView : 1; }

  goTo(index, method = 'button') {
    const clamped = Math.max(0, Math.min(index, this.slides.length - 1));
    const slide = this.slides[clamped];
    if (!slide) return;
    this.track.scrollTo({ left: slide.offsetLeft - this.paddingStart, behavior: prefersReducedMotion() ? 'auto' : 'smooth' });
    this._method = method;
  }

  next() {
    if (this.nextButton && this.nextButton.getAttribute('aria-disabled') === 'true') return;
    this.goTo(this.index + this.step);
  }

  prev() {
    if (this.prevButton && this.prevButton.getAttribute('aria-disabled') === 'true') return;
    this.goTo(this.index - this.step);
  }

  _sync(method) {
    const track = this.track;
    const atStart = track.scrollLeft <= 1;
    const atEnd = track.scrollLeft + track.clientWidth >= track.scrollWidth - 2;
    const overflowing = track.scrollWidth > track.clientWidth + 1;
    if (this.prevButton) this.prevButton.setAttribute('aria-disabled', String(atStart || !overflowing));
    if (this.nextButton) this.nextButton.setAttribute('aria-disabled', String(atEnd || !overflowing));
    this.toggleAttribute('data-gs-overflowing', overflowing);
    const index = this.index;
    this.slides.forEach((slide, i) => {
      if (i === index) slide.setAttribute('data-gs-active', 'true');
      else slide.removeAttribute('data-gs-active');
    });
    if (index !== this._lastIndex) {
      this._lastIndex = index;
      emit('gs:carousel:change', { index, total: this.slides.length, method: this._method || method, carousel: this });
      this._method = null;
    }
  }

  _setupDrag() {
    const track = this.track;
    let dragging = false;
    let moved = false;
    let startX = 0;
    let startLeft = 0;
    track.addEventListener('pointerdown', (event) => {
      if (event.pointerType !== 'mouse' || event.button !== 0) return;
      dragging = true;
      moved = false;
      startX = event.clientX;
      startLeft = track.scrollLeft;
    });
    track.addEventListener('pointermove', (event) => {
      if (!dragging) return;
      const dx = event.clientX - startX;
      if (!moved && Math.abs(dx) > 5) {
        moved = true;
        track.classList.add('is-dragging');
        try { track.setPointerCapture(event.pointerId); } catch (_) { /* ignore */ }
      }
      if (moved) {
        event.preventDefault();
        track.scrollLeft = startLeft - dx;
      }
    });
    const end = () => {
      if (!dragging) return;
      dragging = false;
      if (moved) {
        track.classList.remove('is-dragging');
        this.goTo(this.index, 'drag');
        this._suppressClick = true;
        setTimeout(() => { this._suppressClick = false; }, 60);
      }
    };
    track.addEventListener('pointerup', end);
    track.addEventListener('pointercancel', end);
    track.addEventListener('dragstart', (event) => { if (dragging) event.preventDefault(); });
    track.addEventListener('click', (event) => {
      if (this._suppressClick) {
        event.preventDefault();
        event.stopPropagation();
      }
    }, true);
  }
}

/* ------------------------------------------------------------------
   <gs-wishlist-button>
   ------------------------------------------------------------------ */

class GsWishlistButton extends HTMLElement {
  connectedCallback() {
    if (this._bound) return;
    this._bound = true;
    this.button = $('button', this);
    if (!this.button) return;
    this.productId = this.dataset.gsProductId;
    this._render(wishlist.has(this.productId), false);
    this.button.addEventListener('click', (event) => {
      event.preventDefault();
      event.stopPropagation();
      const saved = wishlist.toggle(this.productId);
      toast(saved ? (this.dataset.gsToastSaved || 'Saved to wishlist') : (this.dataset.gsToastRemoved || 'Removed from wishlist'));
    });
    this._unsubscribe = on('gs:wishlist:change', (event) => {
      const detail = event.detail || {};
      if (String(detail.productId) === String(this.productId)) this._render(!!detail.saved, true);
    });
    this._onStorage = (event) => {
      if (event.key === WISHLIST_KEY) this._render(wishlist.has(this.productId), false);
    };
    win.addEventListener('storage', this._onStorage);
  }

  disconnectedCallback() {
    if (this._unsubscribe) this._unsubscribe();
    win.removeEventListener('storage', this._onStorage);
  }

  _render(saved, animate) {
    this.button.setAttribute('aria-pressed', String(saved));
    this.button.setAttribute('aria-label', saved ? (this.dataset.gsLabelRemove || 'Remove from wishlist') : (this.dataset.gsLabelSave || 'Save to wishlist'));
    this.toggleAttribute('data-gs-saved', saved);
    if (animate && !prefersReducedMotion()) {
      this.button.classList.remove('is-animating');
      void this.button.offsetWidth;
      this.button.classList.add('is-animating');
      clearTimeout(this._timer);
      this._timer = setTimeout(() => this.button.classList.remove('is-animating'), 320);
    }
  }
}

/* ------------------------------------------------------------------
   <gs-quick-add>
   ------------------------------------------------------------------ */

let quickAddSheet = null;

function ensureQuickAddSheet() {
  if (quickAddSheet && doc.contains(quickAddSheet)) return quickAddSheet;
  const sheet = doc.createElement('gs-sheet');
  sheet.className = 'gs-sheet gs-quick-add-sheet';
  sheet.id = 'gs-quick-add';
  sheet.dataset.gsSheetId = 'gs-quick-add';
  sheet.dataset.gsSheetWidth = 'default';
  sheet.dataset.gsSheetAlign = 'center';
  sheet.hidden = true;
  sheet.innerHTML = `
    <div class="gs-sheet__overlay" data-gs-sheet-overlay></div>
    <div class="gs-sheet__panel" role="dialog" aria-modal="true" aria-labelledby="gs-quick-add-title" tabindex="-1" data-gs-sheet-panel>
      <div class="gs-sheet__header">
        <h2 class="gs-sheet__title" id="gs-quick-add-title" data-gs-sheet-title></h2>
        <button type="button" class="gs-sheet__close gs-btn gs-btn--icon" data-gs-sheet-close aria-label="Close">${icon('close', 22)}</button>
      </div>
      <div class="gs-sheet__body" data-gs-sheet-body></div>
      <div class="gs-sheet__safe-zone" aria-hidden="true"></div>
    </div>`;
  doc.body.appendChild(sheet);
  quickAddSheet = sheet;
  return sheet;
}

class GsQuickAdd extends HTMLElement {
  connectedCallback() {
    if (this._bound) return;
    this._bound = true;
    this.trigger = $('button', this);
    if (!this.trigger) return;
    this.trigger.addEventListener('click', (event) => {
      event.preventDefault();
      event.stopPropagation();
      this.openSheet();
    });
  }

  get variants() {
    if (!this._variants) {
      try {
        const script = $('script[data-gs-variants]', this);
        const parsed = script ? JSON.parse(script.textContent) : [];
        this._variants = Array.isArray(parsed) ? parsed.slice(0, 40) : [];
      } catch (_) {
        this._variants = [];
      }
    }
    return this._variants;
  }

  get optionNames() {
    return (this.dataset.gsOptionNames || '').split('|').map((name) => name.trim()).filter(Boolean);
  }

  get labels() {
    const d = this.dataset;
    return {
      title: d.gsLabelTitle || 'Quick add',
      select: d.gsLabelSelect || 'Select size',
      add: d.gsLabelAdd || 'Add to bag',
      adding: d.gsLabelAdding || 'Adding',
      added: d.gsLabelAdded || 'Added',
      soldout: d.gsLabelSoldout || 'Out of stock',
      error: d.gsLabelError || GENERIC_ERROR,
      close: d.gsLabelClose || 'Close',
    };
  }

  openSheet() {
    const sheet = ensureQuickAddSheet();
    const labels = this.labels;
    $('[data-gs-sheet-title]', sheet).textContent = labels.title;
    $('[data-gs-sheet-close]', sheet).setAttribute('aria-label', labels.close);
    const body = $('[data-gs-sheet-body]', sheet);
    body.innerHTML = '';
    body.appendChild(this._buildContent(labels, sheet));
    sheet.open({ trigger: this.trigger });
  }

  _buildContent(labels, sheet) {
    const names = this.optionNames;
    const variants = this.variants;
    const sizeIndex = names.findIndex((name) => /size/i.test(name));
    const colourIndex = names.findIndex((name) => /colou?r/i.test(name));
    const sizeKey = sizeIndex >= 0 ? `option${sizeIndex + 1}` : (names.length ? `option${names.length}` : 'option1');
    const colourKey = colourIndex >= 0 && colourIndex !== sizeIndex ? `option${colourIndex + 1}` : null;
    const colours = colourKey ? Array.from(new Set(variants.map((v) => v[colourKey]).filter(Boolean))) : [];
    let colour = colours.find((c) => variants.some((v) => v[colourKey] === c && v.available)) || colours[0] || null;
    const singleVariant = variants.length === 1 && (!names.length || (variants[0][sizeKey] || '').toLowerCase() === 'default title');

    const fragment = doc.createDocumentFragment();

    /* product row */
    const row = el('div', 'gs-quick-add__product');
    const imageLink = el('a', 'gs-quick-add__image');
    imageLink.href = this.dataset.gsProductUrl || '#';
    imageLink.tabIndex = -1;
    imageLink.setAttribute('aria-hidden', 'true');
    if (this.dataset.gsProductImage) {
      const img = doc.createElement('img');
      img.src = this.dataset.gsProductImage;
      img.alt = '';
      img.width = 96;
      img.height = 120;
      img.loading = 'lazy';
      imageLink.appendChild(img);
    }
    row.appendChild(imageLink);
    const details = el('div', 'gs-quick-add__details');
    const titleLink = el('a', 'gs-quick-add__title', this.dataset.gsProductTitle || '');
    titleLink.href = this.dataset.gsProductUrl || '#';
    details.appendChild(titleLink);
    const priceNode = el('div', 'gs-price gs-price--sm');
    priceNode.innerHTML = '<span class="gs-price__amount" data-gs-price-amount><span class="gs-sr-only" data-gs-price-sr></span><span data-gs-price-amount-text></span></span><s class="gs-price__compare" data-gs-price-compare hidden><span data-gs-price-compare-text></span></s>';
    updatePrice(priceNode, { price: this.dataset.gsProductPrice, compare_at_price: this.dataset.gsProductCompare });
    details.appendChild(priceNode);
    row.appendChild(details);
    fragment.appendChild(row);

    /* heading + colour chips */
    if (!singleVariant) fragment.appendChild(el('p', 'gs-quick-add__heading', labels.select));
    const list = el('ul', 'gs-quick-add__sizes');
    list.setAttribute('role', 'list');
    const error = el('p', 'gs-quick-add__error');
    error.setAttribute('role', 'alert');
    error.hidden = true;

    const colourChips = colours.length > 1 ? el('div', 'gs-quick-add__colours') : null;
    if (colourChips) {
      colourChips.setAttribute('role', 'group');
      colourChips.setAttribute('aria-label', names[colourIndex] || 'Colour');
      colours.forEach((value) => {
        const chip = el('button', 'gs-quick-add__colour', value);
        chip.type = 'button';
        chip.setAttribute('aria-pressed', String(value === colour));
        chip.addEventListener('click', () => {
          colour = value;
          $$('.gs-quick-add__colour', colourChips).forEach((c) => c.setAttribute('aria-pressed', String(c === chip)));
          renderSizes();
        });
        colourChips.appendChild(chip);
      });
      fragment.appendChild(colourChips);
    }

    const renderSizes = () => {
      list.innerHTML = '';
      error.hidden = true;
      const scoped = variants.filter((v) => !colourKey || v[colourKey] === colour);
      const sizes = singleVariant ? [null] : Array.from(new Set(scoped.map((v) => v[sizeKey]).filter((v) => v != null)));
      sizes.forEach((size) => {
        const variant = singleVariant ? variants[0] : scoped.find((v) => v[sizeKey] === size);
        const available = !!(variant && variant.available);
        const item = el('li', `gs-quick-add__row${available ? '' : ' gs-quick-add__row--soldout'}`);
        const label = el('span', 'gs-quick-add__size', singleVariant ? (this.dataset.gsProductTitle || '') : String(size));
        item.appendChild(label);
        const button = el('button', 'gs-quick-add__add');
        button.type = 'button';
        button.dataset.gsVariantId = variant ? variant.id : '';
        if (available) {
          button.innerHTML = `<span class="gs-quick-add__label">${escapeHtml(labels.add)}</span>${icon('bag-add', 18)}`;
          button.setAttribute('aria-label', `${labels.add}${singleVariant ? '' : ` - ${size}`}`);
          button.addEventListener('click', () => this._add(variant.id, button, labels, error, sheet));
        } else {
          button.textContent = labels.soldout;
          button.disabled = true;
        }
        item.appendChild(button);
        list.appendChild(item);
      });
    };
    renderSizes();

    fragment.appendChild(list);
    fragment.appendChild(error);
    return fragment;
  }

  async _add(variantId, button, labels, error, sheet) {
    if (button.disabled || button.dataset.gsState) return;
    error.hidden = true;
    const original = button.innerHTML;
    setButtonState(button, 'loading');
    button.innerHTML = `<span class="gs-quick-add__label">${escapeHtml(labels.adding)}</span>${icon('spinner', 18)}`;
    try {
      await cartAdd([{ id: Number(variantId), quantity: 1 }], { openDrawer: false });
      setButtonState(button, 'success');
      button.innerHTML = `<span class="gs-quick-add__label">${escapeHtml(labels.added)}</span>${icon('check', 18)}`;
      await wait(400);
      sheet.close('added');
      await wait(prefersReducedMotion() ? 0 : 320);
      if (!openCartDrawer()) toast(labels.added, { variant: 'success' });
      await wait(1200);
    } catch (err) {
      error.textContent = (err && err.message) || labels.error;
      error.hidden = false;
    } finally {
      setButtonState(button, '');
      button.innerHTML = original;
    }
  }
}

/* ------------------------------------------------------------------
   Register + namespace
   ------------------------------------------------------------------ */

const define = (name, ctor) => {
  if (!customElements.get(name)) customElements.define(name, ctor);
};

define('gs-sheet', GsSheet);
define('gs-tabs', GsTabs);
define('gs-accordion', GsAccordion);
define('gs-tooltip', GsTooltip);
define('gs-carousel', GsCarousel);
define('gs-wishlist-button', GsWishlistButton);
define('gs-quick-add', GsQuickAdd);

export const GS = {
  version: '1.0.0',
  $, $$, on, off, emit, debounce, wait,
  prefersReducedMotion, isFinePointer, isCoarsePointer,
  lockScroll, unlockScroll, trapFocus, releaseFocus, getFocusable,
  money, themeConfig, fetchSection,
  openSheet, closeSheet, getSheet, toast,
  cartAdd, cartSectionIds, openCartDrawer,
  setButtonState, updatePrice, wishlist, icon,
};

win.GS = Object.assign(win.GS || {}, GS);
doc.documentElement.classList.add('gs-ui-ready');
emit('gs:ui:ready', { GS });

export default GS;
