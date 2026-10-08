/*
 * gs-buybox.js
 * Purpose: behaviour of the buy-box blocks owned by BUYBOX, wrapped in the <gs-buybox> custom element that
 *          gs-main-product.liquid renders around the blocks:
 *            - rating anchor: smooth scroll to the reviews section with the sticky-header offset, then focus
 *            - "Learn more": select the Designed For tab (gs:tabs:select) and scroll to #gs-product-tabs
 *            - Get The Look entry: scroll to #gs-get-the-look and focus its heading
 *            - info rows: open the Delivery & Returns gs-sheet
 *            - share: Web Share API on coarse pointers, otherwise copy the canonical URL + "Link copied" bubble (2 s)
 *            - USP rows: client-side {threshold} money formatting safety net
 *            - payment label: switch to the "no instalment banner" label when nothing renders in [data-gs-payment-terms]
 *            - sticky offset: when the buy box is taller than the viewport (>= 990px), set --gs-buybox-top so it
 *              pins to the viewport bottom instead of the top (keeps Add to bag reachable while the gallery scrolls)
 * Owner:   BUYBOX
 * Events:  emits gs:tabs:select {id}, gs:sheet:open {id} (when gs-ui has no openSheet), gs:sheet:close {id}
 *          consumes gs:variant:change (re-checks the payment label)
 * Globals: window.GS.buybox = { headerOffset, scrollToElement, resolveReviewsTarget }
 * Imports: ./gs-ui.js (UI owns). Every helper is read defensively so a missing export degrades gracefully.
 */

import * as GSUI from './gs-ui.js';

const SCROLL_FALLBACK_MS = 900;
const SHARE_BUBBLE_MS = 2000;
const PAYMENT_SETTLE_MS = 2500;
const STICKY_BOTTOM_GAP = 16; // px kept free under a bottom-pinned buy box
const DESKTOP_MQ = '(min-width: 990px)';

/* ---------------------------------------------------------------------------
   gs-ui bridges (namespace import so a missing export never breaks module linking)
   --------------------------------------------------------------------------- */
function emit(name, detail) {
  if (typeof GSUI.emit === 'function') return GSUI.emit(name, detail);
  return document.dispatchEvent(new CustomEvent(name, { detail, bubbles: true }));
}

function on(name, handler) {
  if (typeof GSUI.on === 'function') return GSUI.on(name, handler);
  document.addEventListener(name, handler);
  return () => document.removeEventListener(name, handler);
}

function money(cents) {
  if (typeof GSUI.money === 'function') return GSUI.money(cents);
  const theme = window.MasterTheme;
  if (theme && typeof theme.formatMoney === 'function') return theme.formatMoney(cents);
  const value = Number(cents) || 0;
  return (value / 100).toFixed(2);
}

function openSheet(id) {
  if (typeof GSUI.openSheet === 'function') return GSUI.openSheet(id);
  return emit('gs:sheet:open', { id });
}

function closeSheet(id) {
  if (typeof GSUI.closeSheet === 'function') return GSUI.closeSheet(id);
  return emit('gs:sheet:close', { id });
}

/* ---------------------------------------------------------------------------
   Scroll helpers
   --------------------------------------------------------------------------- */
function prefersReducedMotion() {
  return window.matchMedia('(prefers-reduced-motion: reduce)').matches;
}

/**
 * Height of whatever header chrome is pinned to the top of the viewport (0 when the header scrolls away, which
 * is the case on this store's product template: the live header is sticky on the home page only).
 */
function stickyHeaderHeight() {
  const candidates = [
    document.querySelector('[data-header]'),
    document.querySelector('[data-cl-header]'),
    document.querySelector('header[role="banner"]'),
  ];
  for (const candidate of candidates) {
    let node = candidate;
    for (let depth = 0; node && node !== document.body && depth < 4; depth += 1) {
      const position = window.getComputedStyle(node).position;
      if (position === 'fixed' || position === 'sticky') {
        return node.getBoundingClientRect().height;
      }
      node = node.parentElement;
    }
  }
  return 0;
}

/** Pixels to keep free above an anchored element: pinned header height + 16px breathing room. */
export function headerOffset() {
  return stickyHeaderHeight() + 16;
}

function afterScroll(callback) {
  let done = false;
  let timer = 0;
  const finish = () => {
    if (done) return;
    done = true;
    window.removeEventListener('scrollend', finish);
    window.clearTimeout(timer);
    callback();
  };
  window.addEventListener('scrollend', finish, { once: true });
  timer = window.setTimeout(finish, SCROLL_FALLBACK_MS);
}

function focusElement(target) {
  const el = typeof target === 'function' ? target() : target;
  if (!el || typeof el.focus !== 'function') return;
  if (!el.hasAttribute('tabindex')) el.setAttribute('tabindex', '-1');
  try {
    el.focus({ preventScroll: true });
  } catch (error) {
    el.focus();
  }
}

/**
 * Smooth-scroll `el` under the pinned header; optionally move focus once the scroll settles.
 * @param {Element} el
 * @param {{focus?: Element|(() => Element|null)}} [options]
 */
export function scrollToElement(el, options = {}) {
  if (!el) return;
  const top = el.getBoundingClientRect().top + window.scrollY - headerOffset();
  window.scrollTo({ top: Math.max(0, top), behavior: prefersReducedMotion() ? 'auto' : 'smooth' });
  if (options.focus) afterScroll(() => focusElement(options.focus));
}

function safeQuery(selector, root = document) {
  if (!selector) return null;
  try {
    return root.querySelector(selector);
  } catch (error) {
    return null;
  }
}

/** Reviews scroll target: #gs-reviews-anchor > [data-gs-reviews] > section setting selector > #reviews. */
export function resolveReviewsTarget(settingSelector) {
  const selectors = ['#gs-reviews-anchor', '[data-gs-reviews]', settingSelector, '#reviews'];
  for (const selector of selectors) {
    const el = safeQuery(selector);
    if (el) return el;
  }
  return null;
}

function headingIn(el) {
  return el.querySelector('h1, h2, h3, [role="heading"]') || el;
}

/* ---------------------------------------------------------------------------
   Clipboard
   --------------------------------------------------------------------------- */
async function copyText(text) {
  if (navigator.clipboard && typeof navigator.clipboard.writeText === 'function') {
    try {
      await navigator.clipboard.writeText(text);
      return true;
    } catch (error) {
      /* fall through to the legacy path */
    }
  }
  try {
    const area = document.createElement('textarea');
    area.value = text;
    area.setAttribute('readonly', '');
    area.style.position = 'fixed';
    area.style.top = '-1000px';
    area.style.opacity = '0';
    document.body.appendChild(area);
    area.select();
    const ok = document.execCommand('copy');
    area.remove();
    return ok;
  } catch (error) {
    return false;
  }
}

/* ---------------------------------------------------------------------------
   <gs-buybox>
   --------------------------------------------------------------------------- */
class GSBuybox extends HTMLElement {
  constructor() {
    super();
    this.onClick = this.onClick.bind(this);
    this.checkPaymentLabel = this.checkPaymentLabel.bind(this);
    this.cleanups = [];
    this.shareTimer = 0;
    this.wired = false;
  }

  connectedCallback() {
    if (this.wired) return;
    this.wired = true;
    this.addEventListener('click', this.onClick);
    this.cleanups.push(() => this.removeEventListener('click', this.onClick));
    this.hideDeadAnchors();
    this.formatUspThresholds();
    this.watchPaymentTerms();
    this.watchStickyOffset();
    const onVariantChange = () => window.setTimeout(this.checkPaymentLabel, 300);
    const unsubscribe = on('gs:variant:change', onVariantChange);
    this.cleanups.push(
      typeof unsubscribe === 'function'
        ? unsubscribe
        : () => document.removeEventListener('gs:variant:change', onVariantChange)
    );
  }

  disconnectedCallback() {
    this.cleanups.forEach((fn) => {
      try {
        fn();
      } catch (error) {
        /* ignore */
      }
    });
    this.cleanups = [];
    window.clearTimeout(this.shareTimer);
    this.wired = false;
  }

  /* --- click delegation --------------------------------------------------- */
  onClick(event) {
    const target = event.target instanceof Element ? event.target : null;
    if (!target) return;

    const rating = target.closest('[data-gs-rating-anchor]');
    if (rating) return this.onRating(event, rating);

    const learnMore = target.closest('[data-gs-learn-more]');
    if (learnMore) return this.onLearnMore(event, learnMore);

    const gtl = target.closest('[data-gs-gtl-entry]');
    if (gtl) return this.onGetTheLook(event, gtl);

    const sheetOpener = target.closest('[data-gs-sheet-open]');
    if (sheetOpener) return this.onOpenSheet(event, sheetOpener);

    const share = target.closest('[data-gs-share]');
    if (share) return this.onShare(event, share);

    return undefined;
  }

  /* --- rating anchor ------------------------------------------------------ */
  onRating(event, button) {
    event.preventDefault();
    const target = resolveReviewsTarget(this.dataset.gsReviewsSelector);
    if (!target) return;
    scrollToElement(target, { focus: () => headingIn(target) });
  }

  /* --- designed-for blurb ------------------------------------------------- */
  onLearnMore(event, link) {
    const target = safeQuery(link.dataset.gsTarget || '#gs-product-tabs');
    if (!target) return; // no tabs section on the page: let the plain anchor behave natively
    event.preventDefault();
    const tabId = link.dataset.gsTab || 'designed-for';
    if (link.dataset.gsSelectTab !== 'false') {
      emit('gs:tabs:select', { id: tabId });
    }
    scrollToElement(target, {
      focus: () => target.querySelector('[role="tab"][aria-selected="true"]') || headingIn(target),
    });
  }

  /* --- get the look entry ------------------------------------------------- */
  onGetTheLook(event, link) {
    const target = safeQuery(link.dataset.gsTarget || '#gs-get-the-look');
    if (!target) return;
    event.preventDefault();
    scrollToElement(target, { focus: () => headingIn(target) });
  }

  /* --- info rows ---------------------------------------------------------- */
  onOpenSheet(event, button) {
    // gs-ui.js owns the delegated click for [data-gs-sheet-open]; only step in when it is not loaded,
    // otherwise the sheet would receive two open calls.
    if (typeof GSUI.openSheet === 'function') return;
    event.preventDefault();
    const id = button.dataset.gsSheetOpen;
    if (!id) return;
    openSheet(id);
  }

  /* --- share -------------------------------------------------------------- */
  async onShare(event, button) {
    event.preventDefault();
    const canonical = document.querySelector('link[rel="canonical"]');
    const url = button.dataset.gsShareUrl || (canonical && canonical.href) || window.location.href;
    const title = button.dataset.gsShareTitle || document.title;
    const shareData = { url, title };
    const coarse = window.matchMedia('(pointer: coarse)').matches;
    const canNative =
      coarse &&
      typeof navigator.share === 'function' &&
      (typeof navigator.canShare !== 'function' || navigator.canShare(shareData));

    if (canNative) {
      try {
        await navigator.share(shareData);
        return;
      } catch (error) {
        if (error && error.name === 'AbortError') return; // user dismissed the OS sheet: do nothing
        /* any other failure falls back to copying */
      }
    }

    const copied = await copyText(url);
    this.showShareBubble(button, copied ? button.dataset.gsCopiedLabel : button.dataset.gsFailedLabel, copied);
  }

  showShareBubble(button, message, success) {
    const row = button.closest('[data-gs-share-row]') || this;
    const bubble = row.querySelector('[data-gs-share-bubble]');
    const text = row.querySelector('[data-gs-share-bubble-text]');
    const status = row.querySelector('[data-gs-share-status]');
    const label = message || (success ? 'Link copied' : 'Could not copy the link');

    if (text) text.textContent = label;
    if (bubble) {
      bubble.classList.remove('is-visible');
      bubble.classList.toggle('is-error', !success);
      void bubble.offsetWidth; // restart the fade on repeat clicks
      bubble.classList.add('is-visible');
    }
    if (status) {
      status.textContent = '';
      window.requestAnimationFrame(() => {
        status.textContent = label;
      });
    }
    window.clearTimeout(this.shareTimer);
    this.shareTimer = window.setTimeout(() => {
      if (bubble) bubble.classList.remove('is-visible');
    }, SHARE_BUBBLE_MS);
  }

  /* --- dead anchors ------------------------------------------------------- */
  hideDeadAnchors() {
    this.querySelectorAll('[data-gs-learn-more], [data-gs-gtl-entry]').forEach((link) => {
      const target = safeQuery(link.dataset.gsTarget || link.getAttribute('href'));
      if (!target) link.hidden = true;
    });
  }

  /* --- USP threshold formatting ------------------------------------------ */
  formatUspThresholds() {
    this.querySelectorAll('[data-gs-usps]').forEach((list) => {
      const cents = Number(list.dataset.gsThreshold);
      if (!Number.isFinite(cents)) return;
      const formatted = money(cents);
      list.querySelectorAll('[data-gs-usp-text]').forEach((node) => {
        if (!node.textContent.includes('{threshold}')) return;
        const walker = document.createTreeWalker(node, NodeFilter.SHOW_TEXT);
        let textNode = walker.nextNode();
        while (textNode) {
          if (textNode.nodeValue.includes('{threshold}')) {
            textNode.nodeValue = textNode.nodeValue.split('{threshold}').join(formatted);
          }
          textNode = walker.nextNode();
        }
      });
    });
  }

  /* --- payment label ----------------------------------------------------- */
  watchPaymentTerms() {
    const terms = this.querySelector('[data-gs-payment-terms]');
    const label = this.querySelector('[data-gs-payment-label]');
    if (!label) return;
    if (!terms) {
      this.checkPaymentLabel();
      return;
    }
    const observer = new MutationObserver(() => this.checkPaymentLabel());
    observer.observe(terms, { childList: true, subtree: true, attributes: true });
    this.cleanups.push(() => observer.disconnect());
    const timer = window.setTimeout(this.checkPaymentLabel, PAYMENT_SETTLE_MS);
    this.cleanups.push(() => window.clearTimeout(timer));
  }

  /* --- sticky offset ------------------------------------------------------ */
  watchStickyOffset() {
    this.updateStickyOffset = this.updateStickyOffset.bind(this);
    let frame = 0;
    const schedule = () => {
      window.cancelAnimationFrame(frame);
      frame = window.requestAnimationFrame(this.updateStickyOffset);
    };
    this.updateStickyOffset();
    window.addEventListener('resize', schedule);
    this.cleanups.push(() => window.removeEventListener('resize', schedule));
    if ('ResizeObserver' in window) {
      const observer = new ResizeObserver(schedule);
      observer.observe(this);
      this.cleanups.push(() => observer.disconnect());
    }
    const onVariantChange = () => window.setTimeout(schedule, 50);
    const unsubscribe = on('gs:variant:change', onVariantChange);
    this.cleanups.push(
      typeof unsubscribe === 'function'
        ? unsubscribe
        : () => document.removeEventListener('gs:variant:change', onVariantChange)
    );
    if (document.fonts && document.fonts.ready) document.fonts.ready.then(schedule).catch(() => {});
    window.addEventListener('load', schedule, { once: true });
  }

  /**
   * A top-pinned sticky box taller than the viewport hides everything below the fold until the gallery column
   * ends. When that happens, pin the box by its bottom edge instead: top = viewport height - box height - gap
   * (negative). Cleared again when the box fits, below 990px, or when the section is not sticky.
   */
  updateStickyOffset() {
    const section = this.closest('.gs-pdp');
    const sticky = !!section && section.classList.contains('gs-pdp--sticky') && window.matchMedia(DESKTOP_MQ).matches;
    this.style.removeProperty('--gs-buybox-top');
    if (!sticky) return;
    const base = parseFloat(window.getComputedStyle(this).top) || 0;
    const height = this.offsetHeight;
    const room = window.innerHeight - STICKY_BOTTOM_GAP;
    if (height + base > room) {
      this.style.setProperty('--gs-buybox-top', `${Math.round(room - height)}px`);
    }
  }

  checkPaymentLabel() {
    const terms = this.querySelector('[data-gs-payment-terms]');
    const label = this.querySelector('[data-gs-payment-label]');
    if (!label) return;
    let hasBanner = false;
    if (terms && terms.childElementCount > 0) {
      terms.dataset.gsEmpty = 'false';
      hasBanner = terms.getBoundingClientRect().height > 8;
    } else if (terms) {
      terms.dataset.gsEmpty = 'true';
    }
    const next = hasBanner ? label.dataset.gsLabelTerms : label.dataset.gsLabelNoTerms;
    if (next && label.textContent !== next) label.textContent = next;
  }
}

if (!customElements.get('gs-buybox')) {
  customElements.define('gs-buybox', GSBuybox);
}

/* ---------------------------------------------------------------------------
   Theme editor: selecting the info rows block previews the Delivery & Returns sheet.
   --------------------------------------------------------------------------- */
document.addEventListener('shopify:block:select', (event) => {
  const block = event.target instanceof Element ? event.target : null;
  if (!block || !block.closest('gs-buybox')) return;
  const opener = block.querySelector('[data-gs-sheet-open]');
  if (opener) openSheet(opener.dataset.gsSheetOpen);
});

document.addEventListener('shopify:block:deselect', (event) => {
  const block = event.target instanceof Element ? event.target : null;
  if (!block || !block.closest('gs-buybox')) return;
  const opener = block.querySelector('[data-gs-sheet-open]');
  if (opener) closeSheet(opener.dataset.gsSheetOpen);
});

/* ---------------------------------------------------------------------------
   Namespace
   --------------------------------------------------------------------------- */
window.GS = window.GS || {};
window.GS.buybox = { headerOffset, scrollToElement, resolveReviewsTarget };
