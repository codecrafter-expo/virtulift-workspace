/**
 * gs-gallery.js — <gs-gallery> (media grid / carousel / index rail / colour filter) and <gs-zoom-viewer>
 * (full-screen <dialog> zoom with pan, pinch, wheel, prev/next).
 * Owner: GALLERY (BUILD-CONTRACT §4).
 *
 * Events (all CustomEvents on `document`, via gs-ui `on`/`emit`):
 *   consumes  gs:variant:change  { variant, colour, size, productId, sectionId }
 *   emits     gs:gallery:index   { index }   — zero-based index of the visible media item currently in view
 *
 * Progressive enhancement: the Liquid snippet renders every media item; without this module the grid/carousel is
 * plain CSS, tiles are links to the 2000px rendition and a <noscript> style reveals colour-filtered items.
 *
 * Import assumption: theme assets are all served from the same /cdn/shop/t/<n>/assets/ folder, so the relative
 * `./gs-ui.js` resolves to the UI owner's module when both files are loaded through `asset_url`
 * (the `?v=` cache-busting query of the importing script is not carried over to the import, which is fine).
 *
 * Globals: window.GS.GsGallery, window.GS.GsZoomViewer (constructors). DOM hooks are data-gs-* attributes only.
 */
import { on, emit, lockScroll, unlockScroll, trapFocus, releaseFocus } from './gs-ui.js';

const MQ_DESKTOP = '(min-width: 990px)';
const MQ_REDUCED = '(prefers-reduced-motion: reduce)';
const mq = (q) => (typeof window.matchMedia === 'function' ? window.matchMedia(q) : { matches: false, addEventListener() {}, removeEventListener() {} });
const prefersReduced = () => mq(MQ_REDUCED).matches;
const scrollBehavior = () => (prefersReduced() ? 'auto' : 'smooth');
const clamp = (v, a, b) => Math.min(b, Math.max(a, v));
const norm = (s) => String(s == null ? '' : s).trim().toLowerCase();
const fill = (tpl, map) => String(tpl || '').replace(/\{(\w+)\}/g, (m, k) => (Object.prototype.hasOwnProperty.call(map, k) ? String(map[k]) : m));
const safe = (fn) => (...args) => {
  try { return fn(...args); } catch (err) { if (window.console && console.warn) console.warn('[gs-gallery]', err); return undefined; }
};

/**
 * Bring a grid tile into view below the sticky header. The offset comes from CSS (`scroll-margin-top` on
 * `.gs-gallery__item`, derived from --gs-header-offset) so the calc()-based token resolves in the browser, not here.
 */
function scrollTileIntoView(item, behavior) {
  if (!item || typeof item.scrollIntoView !== 'function') return;
  try {
    item.scrollIntoView({ block: 'start', inline: 'nearest', behavior });
  } catch (e) {
    item.scrollIntoView(true);
  }
}

/* ------------------------------------------------------------------------------------------------------------------
 * <gs-gallery>
 * ---------------------------------------------------------------------------------------------------------------- */
class GsGallery extends HTMLElement {
  constructor() {
    super();
    this._onVariantChange = safe(this._onVariantChange.bind(this));
    this._onModeChange = safe(this._onModeChange.bind(this));
    this._onGridClick = safe(this._onGridClick.bind(this));
    this._onGridKeydown = safe(this._onGridKeydown.bind(this));
    this._onGridScroll = this._onGridScroll.bind(this);
    this._onRailClick = safe(this._onRailClick.bind(this));
    this._onDotsClick = safe(this._onDotsClick.bind(this));
    this._onRailEnter = () => this._railActive(true);
    this._onRailLeave = () => this._railActive(false);
    this._onResize = this._onResize.bind(this);
    this._inView = new Set();
    this.index = 0;
    this.mode = 'carousel';
  }

  connectedCallback() {
    this.grid = this.querySelector('[data-gs-grid]');
    if (!this.grid) return;
    this.items = Array.from(this.querySelectorAll('[data-gs-media-item]'));
    this.live = this.querySelector('[data-gs-live]');
    this.railCol = this.querySelector('[data-gs-rail-col]');
    this.rail = this.querySelector('[data-gs-rail]');
    this.railUp = this.querySelector('[data-gs-rail-up]');
    this.railDown = this.querySelector('[data-gs-rail-down]');
    this.railPill = this.querySelector('[data-gs-rail-pill]');
    this.railCount = this.querySelector('[data-gs-rail-count]');
    this.dots = this.querySelector('[data-gs-dots]');
    this.proof = this.querySelector('[data-gs-social-proof]');
    this.viewer = this.querySelector('gs-zoom-viewer');
    this.sectionId = this.dataset.gsSectionId || '';
    this.colourOptionIndex = parseInt(this.dataset.gsColourOptionIndex, 10);
    if (!Number.isFinite(this.colourOptionIndex)) this.colourOptionIndex = -1;

    this.desktopMq = mq(MQ_DESKTOP);
    this.mode = this.desktopMq.matches ? 'grid' : 'carousel';
    this.setAttribute('data-gs-mode', this.mode);
    this.setAttribute('data-gs-ready', '');

    // Tiles become dialog triggers once JS is live.
    this.items.forEach((item) => {
      const tile = item.querySelector('[data-gs-tile]');
      if (tile && !tile.hasAttribute('data-gs-video')) tile.setAttribute('aria-haspopup', 'dialog');
    });

    // Confirm the server-side colour filter (same rule, same result) and lay out.
    this._applyFilter(this.dataset.gsInitialColour, this.dataset.gsInitialMedia, { announce: false });
    this._setIndex(0, { announce: false, force: true });

    this.grid.addEventListener('click', this._onGridClick);
    this.grid.addEventListener('keydown', this._onGridKeydown);
    this.grid.addEventListener('scroll', this._onGridScroll, { passive: true });
    if (this.rail) {
      this.rail.addEventListener('click', this._onRailClick);
      this.rail.addEventListener('pointerenter', this._onRailEnter);
      this.rail.addEventListener('pointerleave', this._onRailLeave);
    }
    if (this.dots) this.dots.addEventListener('click', this._onDotsClick);
    if (typeof this.desktopMq.addEventListener === 'function') this.desktopMq.addEventListener('change', this._onModeChange);
    window.addEventListener('resize', this._onResize, { passive: true });

    this._offVariant = typeof on === 'function' ? on('gs:variant:change', this._onVariantChange) : null;
    if (typeof this._offVariant !== 'function') document.addEventListener('gs:variant:change', this._onVariantChange);

    if (this.viewer && typeof this.viewer.setCallbacks === 'function') {
      this.viewer.setCallbacks({
        onClose: (viewedIndex, trigger) => this._afterViewerClose(viewedIndex, trigger),
      });
    }
    this._observe();
  }

  disconnectedCallback() {
    if (this.grid) {
      this.grid.removeEventListener('click', this._onGridClick);
      this.grid.removeEventListener('keydown', this._onGridKeydown);
      this.grid.removeEventListener('scroll', this._onGridScroll);
    }
    if (this.rail) {
      this.rail.removeEventListener('click', this._onRailClick);
      this.rail.removeEventListener('pointerenter', this._onRailEnter);
      this.rail.removeEventListener('pointerleave', this._onRailLeave);
    }
    if (this.dots) this.dots.removeEventListener('click', this._onDotsClick);
    if (this.desktopMq && typeof this.desktopMq.removeEventListener === 'function') this.desktopMq.removeEventListener('change', this._onModeChange);
    window.removeEventListener('resize', this._onResize);
    if (typeof this._offVariant === 'function') this._offVariant();
    else document.removeEventListener('gs:variant:change', this._onVariantChange);
    if (this.io) this.io.disconnect();
    clearTimeout(this._settleTimer);
    clearTimeout(this._railTimer);
  }

  /* ---------- state helpers ---------- */
  get visible() { return this.items.filter((item) => !item.hidden); }
  get visibleImages() { return this.visible.filter((item) => item.dataset.gsType !== 'video' && item.dataset.gsType !== 'placeholder'); }
  get count() { return this.visible.length; }

  /* ---------- colour filter ---------- */
  _colourFromVariant(variant) {
    if (!variant || this.colourOptionIndex < 0) return '';
    const byKey = variant['option' + (this.colourOptionIndex + 1)];
    if (byKey != null) return String(byKey);
    if (Array.isArray(variant.options)) return String(variant.options[this.colourOptionIndex] || '');
    return '';
  }

  _featuredIdFromVariant(variant) {
    if (!variant) return '';
    const fm = variant.featured_media != null ? variant.featured_media : variant.featured_image;
    if (fm == null) return '';
    if (typeof fm === 'object') return fm.id != null ? String(fm.id) : '';
    return String(fm);
  }

  _onVariantChange(event) {
    const d = (event && event.detail) || {};
    if (d.sectionId && this.sectionId && String(d.sectionId) !== String(this.sectionId)) return;
    const productId = this.dataset.gsProductId;
    if (d.productId && productId && String(d.productId) !== String(productId)) return;
    const colour = d.colour != null && d.colour !== '' ? d.colour : this._colourFromVariant(d.variant);
    const featuredId = this._featuredIdFromVariant(d.variant);
    this._applyFilter(colour, featuredId, { announce: true });
  }

  /**
   * Contract §4: keep media whose alt ends with " - {colour}" (case-insensitive) or whose id equals the variant's
   * featured media; fewer than 1 match → show all. Products without a colour option always show all media.
   */
  _applyFilter(colour, featuredId, { announce } = {}) {
    const c = norm(colour);
    const fid = featuredId != null ? String(featuredId).trim() : '';
    let matches;
    let matched = false;
    if (!c) {
      matches = this.items.slice();
    } else {
      matches = this.items.filter((item) => norm(item.dataset.gsColour) === c || (fid && String(item.dataset.gsMediaId) === fid));
      matched = matches.length > 0;
      if (!matched) matches = this.items.slice();
    }
    const keep = new Set(matches);
    let changed = false;
    this.items.forEach((item) => {
      const hide = !keep.has(item);
      if (item.hidden !== hide) {
        item.hidden = hide;
        changed = true;
        if (hide) this._pauseVideos(item);
      }
    });
    this.currentColour = c ? String(colour).trim() : '';
    this._layout();
    if (changed) {
      if (this.viewer && typeof this.viewer.close === 'function') this.viewer.close();
      this._markProgrammatic();
      if (this.mode === 'carousel') this.grid.scrollTo({ left: 0, top: 0, behavior: 'auto' });
      this._setIndex(0, { announce: false, force: true });
      this._observe();
      // Announce only when the colour actually narrowed the set (the all-media fallback is not "{colour} images").
      if (announce && matched && this.currentColour) this._announce(fill(this.dataset.gsTextShowing || 'Showing {colour} images', { colour: this.currentColour }));
    }
  }

  /* ---------- layout (odd count → first item full width; sizes, eager hints, chip, dots, rail) ---------- */
  _layout() {
    const visible = this.visible;
    const odd = visible.length % 2 === 1;
    visible.forEach((item, i) => {
      const full = i === 0 && odd;
      item.classList.toggle('gs-gallery__item--full', full);
      const img = item.querySelector('img');
      if (img) {
        const sizes = full ? item.dataset.gsSizesFull : item.dataset.gsSizesHalf;
        if (sizes && img.getAttribute('sizes') !== sizes) img.setAttribute('sizes', sizes);
        if (i < 2 && img.getAttribute('loading') !== 'eager') img.setAttribute('loading', 'eager');
      }
    });
    if (this.proof && visible[0] && this.proof.parentElement !== visible[0]) visible[0].appendChild(this.proof);
    this.setAttribute('data-gs-count', String(visible.length));
    const multi = visible.length > 1;
    if (this.railCol) this.railCol.hidden = !multi;
    if (this.dots) {
      this.dots.hidden = !multi;
      this._buildDots(visible.length);
    }
    this._syncSlides();
    this._updateRail();
  }

  _buildDots(n) {
    if (!this.dots) return;
    const existing = this.dots.querySelectorAll('[data-gs-dot]');
    if (existing.length !== n) {
      const frag = document.createDocumentFragment();
      for (let i = 0; i < n; i += 1) {
        const b = document.createElement('button');
        b.type = 'button';
        b.className = 'gs-gallery__dot';
        b.setAttribute('data-gs-dot', String(i));
        b.tabIndex = -1;
        frag.appendChild(b);
      }
      this.dots.replaceChildren(frag);
    }
    this.dots.querySelectorAll('[data-gs-dot]').forEach((b, i) => {
      if (i === this.index) b.setAttribute('aria-current', 'true');
      else b.removeAttribute('aria-current');
    });
  }

  /** Carousel: only the snapped slide is exposed to AT / the tab order. Grid: every tile is reachable. */
  _syncSlides() {
    const visible = this.visible;
    visible.forEach((item, i) => {
      const tile = item.querySelector('[data-gs-tile]');
      if (this.mode === 'carousel') {
        const active = i === this.index;
        item.setAttribute('aria-hidden', active ? 'false' : 'true');
        if (tile) tile.tabIndex = active ? 0 : -1;
      } else {
        item.removeAttribute('aria-hidden');
        if (tile) tile.removeAttribute('tabindex');
      }
    });
  }

  /* ---------- index tracking ---------- */
  _observe() {
    if (this.io) this.io.disconnect();
    this._inView.clear();
    if (typeof IntersectionObserver !== 'function') return;
    const grid = this.mode === 'grid';
    this.io = new IntersectionObserver((entries) => {
      entries.forEach((e) => {
        if (e.isIntersecting) this._inView.add(e.target);
        else this._inView.delete(e.target);
      });
      const visible = this.visible;
      let best = -1;
      this._inView.forEach((el) => {
        const i = visible.indexOf(el);
        if (i > -1 && (best === -1 || i < best)) best = i;
      });
      if (best > -1) this._setIndex(best, { announce: false });
    }, grid
      ? { root: null, rootMargin: '-40% 0px -40% 0px', threshold: 0 }
      : { root: this.grid, rootMargin: '0px -49% 0px -49%', threshold: 0 });
    this.visible.forEach((item) => this.io.observe(item));
  }

  _onGridScroll() {
    if (this.mode !== 'carousel') return;
    if (this._scrollRaf) return;
    this._scrollRaf = requestAnimationFrame(() => {
      this._scrollRaf = 0;
      const w = this.grid.clientWidth || 1;
      const idx = clamp(Math.round(Math.abs(this.grid.scrollLeft) / w), 0, Math.max(0, this.count - 1));
      this._setIndex(idx, { announce: false });
      clearTimeout(this._settleTimer);
      this._settleTimer = setTimeout(() => {
        this._syncSlides();
        if (this._userScroll) {
          this._userScroll = false;
          this._announceIndex();
        }
      }, 140);
    });
    // Scroll events caused by our own scrollTo (filter reset, dot tap, keyboard) must not read as a user swipe,
    // otherwise the settle announcement would overwrite the "Showing {colour} images" text or double-announce.
    if (Date.now() >= (this._programmaticUntil || 0)) this._userScroll = true;
  }

  _markProgrammatic(ms = 700) {
    this._programmaticUntil = Date.now() + ms;
    this._userScroll = false;
  }

  _onResize() {
    if (this._resizeRaf) return;
    this._resizeRaf = requestAnimationFrame(() => {
      this._resizeRaf = 0;
      this._updateRail();
    });
  }

  _setIndex(i, { announce = false, force = false } = {}) {
    const n = this.count;
    const idx = clamp(i, 0, Math.max(0, n - 1));
    const changed = idx !== this.index;
    this.index = idx;
    if (changed || force) {
      this.setAttribute('data-gs-index', String(idx));
      this.style.setProperty('--gs-gallery-progress', n > 1 ? String(idx / (n - 1)) : '0');
      if (this.dots) this._buildDots(n);
      this._updateRail();
      if (changed) {
        this._railActive(true, true);
        if (typeof emit === 'function') emit('gs:gallery:index', { index: idx });
        else document.dispatchEvent(new CustomEvent('gs:gallery:index', { detail: { index: idx } }));
      }
    }
    if (announce) this._announceIndex();
  }

  _announceIndex() {
    this._announce(fill(this.dataset.gsTextImageOf || 'Image {n} of {m}', { n: this.index + 1, m: this.count }));
  }

  _announce(text) {
    if (!this.live) return;
    // Clear first so an identical string is re-announced.
    this.live.textContent = '';
    clearTimeout(this._liveTimer);
    this._liveTimer = setTimeout(() => { this.live.textContent = text; }, 30);
  }

  /* ---------- rail ---------- */
  _rowTarget(dir) {
    const v = this.visible;
    const cur = v[this.index];
    if (!cur) return null;
    if (this.mode !== 'grid') return v[this.index + dir] || null;
    const top = cur.offsetTop;
    if (dir > 0) return v.find((it) => it.offsetTop > top + 1) || null;
    let prevTop = null;
    v.forEach((it) => { if (it.offsetTop < top - 1) prevTop = it.offsetTop; });
    if (prevTop == null) return null;
    return v.find((it) => Math.abs(it.offsetTop - prevTop) <= 1) || null;
  }

  _updateRail() {
    if (!this.rail) return;
    const n = this.count;
    if (this.railCount) this.railCount.textContent = `${Math.min(this.index + 1, n)}/${n}`;
    const canUp = !!this._rowTarget(-1);
    const canDown = !!this._rowTarget(1);
    if (this.railUp) this.railUp.setAttribute('aria-disabled', canUp ? 'false' : 'true');
    if (this.railDown) this.railDown.setAttribute('aria-disabled', canDown ? 'false' : 'true');
  }

  _railActive(state, timed) {
    if (!this.rail) return;
    clearTimeout(this._railTimer);
    if (state) {
      this.rail.setAttribute('data-gs-active', '');
      if (timed) this._railTimer = setTimeout(() => this.rail.removeAttribute('data-gs-active'), 1500);
    } else {
      this.rail.removeAttribute('data-gs-active');
    }
  }

  _onRailClick(event) {
    const up = event.target.closest('[data-gs-rail-up]');
    const down = event.target.closest('[data-gs-rail-down]');
    if (!up && !down) return;
    event.preventDefault();
    const btn = up || down;
    if (btn.getAttribute('aria-disabled') === 'true') return;
    const target = this._rowTarget(up ? -1 : 1);
    if (!target) return;
    this._scrollToItem(target);
    this._setIndex(this.visible.indexOf(target), { announce: true });
  }

  _onDotsClick(event) {
    const dot = event.target.closest('[data-gs-dot]');
    if (!dot) return;
    const i = parseInt(dot.getAttribute('data-gs-dot'), 10);
    const target = this.visible[i];
    if (!target) return;
    this._markProgrammatic();
    this._scrollToItem(target);
    this._setIndex(i, { announce: true });
  }

  _scrollToItem(item) {
    if (!item) return;
    if (this.mode === 'carousel') {
      this.grid.scrollTo({ left: item.offsetLeft, top: 0, behavior: scrollBehavior() });
    } else {
      scrollTileIntoView(item, scrollBehavior());
    }
  }

  /* ---------- tile interaction ---------- */
  _onGridClick(event) {
    const tile = event.target.closest('[data-gs-tile]');
    if (!tile || !this.grid.contains(tile)) return;
    if (tile.hasAttribute('data-gs-video')) return;
    const item = tile.closest('[data-gs-media-item]');
    if (!item || item.dataset.gsType === 'placeholder') return;
    event.preventDefault();
    this.openViewer(item, tile);
  }

  _onGridKeydown(event) {
    if (this.mode !== 'carousel') return;
    if (event.key !== 'ArrowLeft' && event.key !== 'ArrowRight') return;
    if (!event.target.closest('[data-gs-tile]')) return;
    const target = this._rowTarget(event.key === 'ArrowRight' ? 1 : -1);
    if (!target) return;
    event.preventDefault();
    this._markProgrammatic();
    this._scrollToItem(target);
    const i = this.visible.indexOf(target);
    this._setIndex(i, { announce: true });
    this._syncSlides();
    const tile = target.querySelector('[data-gs-tile]');
    if (tile) tile.focus({ preventScroll: true });
  }

  openViewer(item, trigger) {
    if (!this.viewer || typeof this.viewer.open !== 'function') {
      // No viewer element: fall back to the link's native behaviour.
      if (trigger && trigger.href) window.open(trigger.href, '_blank', 'noopener');
      return;
    }
    const images = this.visibleImages;
    const list = images.map((it) => {
      const tile = it.querySelector('[data-gs-tile]');
      const img = it.querySelector('img');
      return {
        src: (tile && tile.getAttribute('data-gs-zoom-src')) || (img && img.currentSrc) || (tile && tile.href) || '',
        srcset: (tile && tile.getAttribute('data-gs-zoom-srcset')) || '',
        alt: it.dataset.gsAlt || (img && img.alt) || '',
        width: parseInt(tile && tile.getAttribute('data-gs-width'), 10) || (img && img.naturalWidth) || 0,
        height: parseInt(tile && tile.getAttribute('data-gs-height'), 10) || (img && img.naturalHeight) || 0,
        item: it,
      };
    });
    const start = Math.max(0, images.indexOf(item));
    this._pauseVideos(this);
    this.viewer.open(list, start, trigger || (item && item.querySelector('[data-gs-tile]')));
  }

  _afterViewerClose(viewedIndex, trigger) {
    // Contract: focus returns to the clicked image. If the visitor navigated inside the viewer we also bring that
    // image into view in the gallery so the page reflects what they were looking at.
    const images = this.visibleImages;
    const viewed = images[viewedIndex];
    if (viewed && viewed !== (trigger && trigger.closest('[data-gs-media-item]'))) {
      const i = this.visible.indexOf(viewed);
      this._markProgrammatic();
      if (this.mode === 'carousel') {
        this.grid.scrollTo({ left: viewed.offsetLeft, top: 0, behavior: 'auto' });
      } else {
        scrollTileIntoView(viewed, 'auto');
      }
      this._setIndex(i, { announce: false });
      this._syncSlides();
    }
    if (trigger && typeof trigger.focus === 'function') {
      // The trigger may be tabindex -1 in carousel mode when another slide is active; make it focusable first.
      if (this.mode === 'carousel') {
        const item = trigger.closest('[data-gs-media-item]');
        const i = this.visible.indexOf(item);
        if (i > -1) {
          this._setIndex(i, { announce: false });
          this._syncSlides();
        }
      }
      trigger.focus({ preventScroll: this.mode === 'carousel' });
    }
  }

  _pauseVideos(root) {
    if (!root) return;
    root.querySelectorAll('video').forEach((v) => { try { if (!v.paused) v.pause(); } catch (e) { /* ignore */ } });
  }

  /* ---------- breakpoint changes ---------- */
  _onModeChange() {
    const next = this.desktopMq.matches ? 'grid' : 'carousel';
    if (next === this.mode) return;
    this.mode = next;
    this.setAttribute('data-gs-mode', next);
    if (this.viewer && typeof this.viewer.close === 'function') this.viewer.close();
    this._markProgrammatic();
    if (next === 'carousel') this.grid.scrollTo({ left: 0, top: 0, behavior: 'auto' });
    this._setIndex(0, { announce: false, force: true });
    this._syncSlides();
    this._observe();
  }
}

/* ------------------------------------------------------------------------------------------------------------------
 * <gs-zoom-viewer>
 * ---------------------------------------------------------------------------------------------------------------- */
class GsZoomViewer extends HTMLElement {
  constructor() {
    super();
    this.list = [];
    this.index = 0;
    this.trigger = null;
    this.scale = 1;
    this.tx = 0;
    this.ty = 0;
    this.baseW = 0;
    this.baseH = 0;
    this.pointers = new Map();
    this.pinch = null;
    this.drag = null;
    this.moved = false;
    this.lastTap = 0;
    this.callbacks = {};
    this._onPointerDown = this._onPointerDown.bind(this);
    this._onPointerMove = this._onPointerMove.bind(this);
    this._onPointerUp = this._onPointerUp.bind(this);
    this._onWheel = this._onWheel.bind(this);
    this._onDblClick = this._onDblClick.bind(this);
    this._onStageClick = this._onStageClick.bind(this);
    this._onKeydown = this._onKeydown.bind(this);
    this._onDialogClose = this._onDialogClose.bind(this);
    this._onDialogCancel = this._onDialogCancel.bind(this);
    this._onResize = this._onResize.bind(this);
    this._onImgLoad = this._onImgLoad.bind(this);
  }

  connectedCallback() {
    this.dialog = this.querySelector('[data-gs-zoom-dialog]');
    this.stage = this.querySelector('[data-gs-zoom-stage]');
    this.img = this.querySelector('[data-gs-zoom-img]');
    this.closeBtn = this.querySelector('[data-gs-zoom-close]');
    this.prevBtn = this.querySelector('[data-gs-zoom-prev]');
    this.nextBtn = this.querySelector('[data-gs-zoom-next]');
    this.countEl = this.querySelector('[data-gs-zoom-count]');
    this.liveEl = this.querySelector('[data-gs-zoom-live]');
    this.initialScale = parseFloat(this.dataset.gsScale) || 2;
    this.maxScale = parseFloat(this.dataset.gsMaxScale) || 4;
    if (!this.dialog || !this.stage || !this.img) return;
    this.supported = typeof this.dialog.showModal === 'function';

    if (this.closeBtn) this.closeBtn.addEventListener('click', () => this.close());
    if (this.prevBtn) this.prevBtn.addEventListener('click', () => this.step(-1));
    if (this.nextBtn) this.nextBtn.addEventListener('click', () => this.step(1));
    this.stage.addEventListener('pointerdown', this._onPointerDown);
    this.stage.addEventListener('pointermove', this._onPointerMove);
    this.stage.addEventListener('pointerup', this._onPointerUp);
    this.stage.addEventListener('pointercancel', this._onPointerUp);
    this.stage.addEventListener('wheel', this._onWheel, { passive: false });
    this.stage.addEventListener('dblclick', this._onDblClick);
    this.stage.addEventListener('click', this._onStageClick);
    this.dialog.addEventListener('keydown', this._onKeydown);
    this.dialog.addEventListener('close', this._onDialogClose);
    this.dialog.addEventListener('cancel', this._onDialogCancel);
    this.img.addEventListener('load', this._onImgLoad);
  }

  disconnectedCallback() {
    window.removeEventListener('resize', this._onResize);
    if (this.dialog && this.dialog.open) this.close();
  }

  setCallbacks(cb) { this.callbacks = cb || {}; }

  get isOpen() { return !!(this.dialog && this.dialog.open); }

  /**
   * @param {Array<{src:string, srcset?:string, alt?:string, width?:number, height?:number}>} list
   * @param {number} index
   * @param {HTMLElement|null} trigger element that receives focus on close
   */
  open(list, index, trigger) {
    if (!Array.isArray(list) || !list.length) return;
    if (!this.supported) {
      const m = list[clamp(index, 0, list.length - 1)];
      if (m && m.src) window.open(m.src, '_blank', 'noopener');
      return;
    }
    this.list = list;
    this.trigger = trigger || null;
    this.viewedIndex = -1;
    this._show(clamp(index, 0, list.length - 1));
    if (!this.dialog.open) this.dialog.showModal();
    this._active = true;
    this.setAttribute('data-gs-open', '');
    try { if (typeof lockScroll === 'function') lockScroll(); } catch (e) { /* ignore */ }
    try { if (typeof trapFocus === 'function') trapFocus(this.dialog); } catch (e) { /* ignore */ }
    window.addEventListener('resize', this._onResize, { passive: true });
    if (this.closeBtn) this.closeBtn.focus({ preventScroll: true });
    requestAnimationFrame(() => { this._fit(); this._render(); });
  }

  /**
   * Closes the dialog and runs the cleanup synchronously. The native `close` event (async) is kept as a fallback
   * for closes we did not initiate (e.g. the browser's close-watcher bypass), guarded so cleanup runs once.
   */
  close() {
    if (!this.dialog) return;
    if (this.dialog.open) this.dialog.close();
    this._cleanup();
  }

  step(dir) {
    if (!this.list.length) return;
    const next = this.index + dir;
    if (next < 0 || next >= this.list.length) return;
    this._show(next);
    this._announce();
  }

  /* ---------- rendering ---------- */
  _show(i) {
    this.index = clamp(i, 0, this.list.length - 1);
    this.viewedIndex = this.index;
    const m = this.list[this.index];
    this.img.removeAttribute('data-gs-loaded');
    this.img.alt = m.alt || '';
    if (m.width && m.height) {
      this.img.width = m.width;
      this.img.height = m.height;
    } else {
      this.img.removeAttribute('width');
      this.img.removeAttribute('height');
    }
    if (m.srcset) {
      this.img.sizes = '200vw';
      this.img.srcset = m.srcset;
    } else {
      this.img.removeAttribute('srcset');
      this.img.removeAttribute('sizes');
    }
    this.img.src = m.src || '';
    if (this.img.complete && this.img.naturalWidth) this.img.setAttribute('data-gs-loaded', '');
    this.scale = this.initialScale;
    this.tx = 0;
    this.ty = 0;
    this._fit();
    this._render();
    const n = this.list.length;
    if (this.countEl) this.countEl.textContent = `${this.index + 1} / ${n}`;
    const multi = n > 1;
    if (this.prevBtn) {
      this.prevBtn.hidden = !multi;
      this.prevBtn.setAttribute('aria-disabled', this.index === 0 ? 'true' : 'false');
    }
    if (this.nextBtn) {
      this.nextBtn.hidden = !multi;
      this.nextBtn.setAttribute('aria-disabled', this.index === n - 1 ? 'true' : 'false');
    }
  }

  _announce() {
    if (!this.liveEl) return;
    const gallery = this.closest('gs-gallery');
    const tpl = (gallery && gallery.dataset.gsTextImageOf) || 'Image {n} of {m}';
    this.liveEl.textContent = '';
    clearTimeout(this._liveTimer);
    this._liveTimer = setTimeout(() => { this.liveEl.textContent = fill(tpl, { n: this.index + 1, m: this.list.length }); }, 30);
  }

  _onImgLoad() {
    this.img.setAttribute('data-gs-loaded', '');
    this._fit();
    this._render();
  }

  /** Contain-fit the image inside the stage at scale 1; transforms scale from there. */
  _fit() {
    const sw = this.stage.clientWidth || window.innerWidth;
    const sh = this.stage.clientHeight || window.innerHeight;
    const m = this.list[this.index] || {};
    const iw = this.img.naturalWidth || m.width || 4;
    const ih = this.img.naturalHeight || m.height || 5;
    const ratio = Math.min(sw / iw, sh / ih);
    this.baseW = Math.max(1, Math.round(iw * ratio));
    this.baseH = Math.max(1, Math.round(ih * ratio));
    this.stageW = sw;
    this.stageH = sh;
    this.img.style.width = `${this.baseW}px`;
    this.img.style.height = `${this.baseH}px`;
    this._clampPan();
  }

  _clampPan() {
    const maxX = Math.max(0, (this.baseW * this.scale - this.stageW) / 2);
    const maxY = Math.max(0, (this.baseH * this.scale - this.stageH) / 2);
    this.tx = clamp(this.tx, -maxX, maxX);
    this.ty = clamp(this.ty, -maxY, maxY);
  }

  _render() {
    this.img.style.transform = `translate(-50%, -50%) translate(${this.tx}px, ${this.ty}px) scale(${this.scale})`;
    this.stage.setAttribute('data-gs-scale', this.scale <= 1.001 ? '1' : this.scale.toFixed(2));
  }

  /** Zoom to `next` keeping the stage point (px, py — relative to the stage centre) fixed under the pointer. */
  _zoomTo(next, px, py) {
    const s0 = this.scale;
    const s1 = clamp(next, 1, this.maxScale);
    if (s1 === s0) return;
    const k = s1 / s0;
    this.tx = px - (px - this.tx) * k;
    this.ty = py - (py - this.ty) * k;
    this.scale = s1;
    this._clampPan();
    this._render();
  }

  _stagePoint(clientX, clientY) {
    const r = this.stage.getBoundingClientRect();
    return { x: clientX - r.left - r.width / 2, y: clientY - r.top - r.height / 2 };
  }

  /* ---------- pointer gestures: drag pan, 2-pointer pinch, tap / double tap ---------- */
  _onPointerDown(event) {
    if (event.button != null && event.button !== 0) return;
    try { this.stage.setPointerCapture(event.pointerId); } catch (e) { /* ignore */ }
    this.pointers.set(event.pointerId, { x: event.clientX, y: event.clientY, type: event.pointerType, t: Date.now() });
    this.moved = false;
    if (this.pointers.size === 2) {
      const [a, b] = Array.from(this.pointers.values());
      this.pinch = { dist: Math.hypot(a.x - b.x, a.y - b.y) || 1, scale: this.scale, mid: { x: (a.x + b.x) / 2, y: (a.y + b.y) / 2 } };
      this.drag = null;
    } else if (this.pointers.size === 1) {
      this.drag = { x: event.clientX, y: event.clientY, tx: this.tx, ty: this.ty, t: Date.now() };
      this.stage.setAttribute('data-gs-dragging', '');
    }
  }

  _onPointerMove(event) {
    if (!this.pointers.has(event.pointerId)) return;
    this.pointers.set(event.pointerId, { x: event.clientX, y: event.clientY, type: event.pointerType, t: Date.now() });
    if (this.pointers.size === 2 && this.pinch) {
      const [a, b] = Array.from(this.pointers.values());
      const dist = Math.hypot(a.x - b.x, a.y - b.y) || 1;
      const mid = { x: (a.x + b.x) / 2, y: (a.y + b.y) / 2 };
      const p = this._stagePoint(mid.x, mid.y);
      // Pan by the midpoint movement, then scale around the midpoint.
      this.tx += mid.x - this.pinch.mid.x;
      this.ty += mid.y - this.pinch.mid.y;
      this.pinch.mid = mid;
      const target = this.pinch.scale * (dist / this.pinch.dist);
      this._zoomTo(target, p.x, p.y);
      this._clampPan();
      this._render();
      this.moved = true;
      return;
    }
    if (this.pointers.size === 1 && this.drag) {
      const dx = event.clientX - this.drag.x;
      const dy = event.clientY - this.drag.y;
      if (Math.abs(dx) + Math.abs(dy) > 4) this.moved = true;
      this.tx = this.drag.tx + dx;
      this.ty = this.drag.ty + dy;
      this._clampPan();
      this._render();
    }
  }

  _onPointerUp(event) {
    const start = this.pointers.get(event.pointerId);
    this.pointers.delete(event.pointerId);
    try { this.stage.releasePointerCapture(event.pointerId); } catch (e) { /* ignore */ }
    if (this.pointers.size < 2) this.pinch = null;
    if (this.pointers.size === 1) {
      const [rest] = Array.from(this.pointers.values());
      this.drag = { x: rest.x, y: rest.y, tx: this.tx, ty: this.ty, t: Date.now() };
      return;
    }
    if (this.pointers.size === 0) {
      this.stage.removeAttribute('data-gs-dragging');
      const drag = this.drag;
      this.drag = null;
      if (!start) return;
      const dx = event.clientX - (drag ? drag.x : event.clientX);
      const dy = event.clientY - (drag ? drag.y : event.clientY);
      // Horizontal swipe between images when not zoomed in.
      if (this.moved && this.scale <= 1.05 && Math.abs(dx) > 60 && Math.abs(dx) > Math.abs(dy) * 1.5) {
        this.step(dx < 0 ? 1 : -1);
        return;
      }
      if (!this.moved && event.pointerType === 'touch') {
        const now = Date.now();
        if (now - this.lastTap < 300) {
          this.lastTap = 0;
          this._toggleZoom(event.clientX, event.clientY);
        } else {
          this.lastTap = now;
        }
      }
    }
  }

  _toggleZoom(clientX, clientY) {
    const p = this._stagePoint(clientX, clientY);
    if (this.scale > 1.05) {
      this.scale = 1;
      this.tx = 0;
      this.ty = 0;
      this._clampPan();
      this._render();
    } else {
      this._zoomTo(Math.max(this.initialScale, 2), p.x, p.y);
    }
  }

  _onDblClick(event) {
    if (event.pointerType === 'touch') return;
    event.preventDefault();
    this._toggleZoom(event.clientX, event.clientY);
  }

  /** Tap on the stage outside the image (the "backdrop" of a full-screen dialog) closes; drags never close. */
  _onStageClick(event) {
    if (this.moved) { this.moved = false; return; }
    if (event.target !== this.stage) return;
    const r = this.img.getBoundingClientRect();
    const inside = event.clientX >= r.left && event.clientX <= r.right && event.clientY >= r.top && event.clientY <= r.bottom;
    if (!inside) this.close();
  }

  _onWheel(event) {
    if (!this.isOpen) return;
    event.preventDefault();
    if (event.ctrlKey || event.metaKey) {
      const p = this._stagePoint(event.clientX, event.clientY);
      this._zoomTo(this.scale * Math.exp(-event.deltaY * 0.002), p.x, p.y);
      return;
    }
    const unit = event.deltaMode === 1 ? 16 : event.deltaMode === 2 ? this.stageH : 1;
    this.tx -= event.deltaX * unit;
    this.ty -= event.deltaY * unit;
    this._clampPan();
    this._render();
  }

  _onKeydown(event) {
    if (event.key === 'ArrowLeft') { event.preventDefault(); this.step(-1); }
    else if (event.key === 'ArrowRight') { event.preventDefault(); this.step(1); }
    else if (event.key === 'ArrowUp' || event.key === 'ArrowDown') {
      if (event.target === this.stage || event.target === this.dialog) {
        event.preventDefault();
        this.ty += event.key === 'ArrowUp' ? 40 : -40;
        this._clampPan();
        this._render();
      }
    } else if (event.key === '+' || event.key === '=') { this._zoomTo(this.scale * 1.25, 0, 0); }
    else if (event.key === '-' || event.key === '_') { this._zoomTo(this.scale / 1.25, 0, 0); }
  }

  _onDialogCancel(event) {
    // Escape: let the native close run, but through our close() so cleanup is uniform.
    event.preventDefault();
    this.close();
  }

  _onDialogClose() {
    this._cleanup();
  }

  _cleanup() {
    if (!this._active) return;
    this._active = false;
    this.removeAttribute('data-gs-open');
    window.removeEventListener('resize', this._onResize);
    this.pointers.clear();
    this.pinch = null;
    this.drag = null;
    this.moved = false;
    this.stage.removeAttribute('data-gs-dragging');
    try { if (typeof releaseFocus === 'function') releaseFocus(); } catch (e) { /* ignore */ }
    try { if (typeof unlockScroll === 'function') unlockScroll(); } catch (e) { /* ignore */ }
    const trigger = this.trigger;
    const viewed = this.viewedIndex;
    this.trigger = null;
    if (typeof this.callbacks.onClose === 'function') {
      safe(this.callbacks.onClose)(viewed, trigger);
    } else if (trigger && typeof trigger.focus === 'function') {
      trigger.focus();
    }
  }

  _onResize() {
    if (!this.isOpen) return;
    if (this._resizeRaf) return;
    this._resizeRaf = requestAnimationFrame(() => {
      this._resizeRaf = 0;
      this._fit();
      this._render();
    });
  }
}

/* ------------------------------------------------------------------------------------------------------------------
 * registration
 * ---------------------------------------------------------------------------------------------------------------- */
if (!customElements.get('gs-zoom-viewer')) customElements.define('gs-zoom-viewer', GsZoomViewer);
if (!customElements.get('gs-gallery')) customElements.define('gs-gallery', GsGallery);

window.GS = window.GS || {};
window.GS.GsGallery = GsGallery;
window.GS.GsZoomViewer = GsZoomViewer;

export { GsGallery, GsZoomViewer };
