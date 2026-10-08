/* =============================================================================
   Bundle builder runtime  (<bundle-builder>, <ugc-reel>)

   Companion to snippets/product-bundle-builder.liquid and
   snippets/product-ugc-reel.liquid. Vanilla JS, no build step, custom
   elements so they survive theme-editor re-renders like everything in theme.js.

   <bundle-builder> (rendered under the price) owns:
     1. Tier pricing from the live variant price (qty, free units).
     2. The countdown: a fixed offer end (data-offer-ends-at) or, when that is
        blank, a per-visitor reservation hold (data-hold-minutes) kept in
        sessionStorage. At zero the hold is released and re-armed by the next
        tier interaction; a fixed deadline just reads 00:00:00.
     3. The savings meter and its one-line nudge.
     4. The rotation: one tile per pair (rendered into [data-bundle-rest] in
        the info column), a colour/size sheet per tile, one-tap presets.
        Pair 1 follows the main variant picker so the two never disagree.
     5. Gallery sync: tapping a pair colour filters the gallery to that
        colourway via MediaGallery.applyColor / goTo.
     6. Checkout: the product form submit is intercepted for every tier and
        opens the pre-checkout sheet; Continue adds one line per pair through
        window.MasterTheme.cart and goes straight to /checkout.

   <ugc-reel> owns the proof strip and its one-clip-per-screen viewer.

   With JavaScript off the form posts the main variant at the tier quantity
   and the automatic discount still applies at checkout.
   ========================================================================== */

(() => {
  'use strict';

  const MT = window.MasterTheme || {};
  const $ = (selector, scope = document) => scope.querySelector(selector);
  const $$ = (selector, scope = document) => Array.from(scope.querySelectorAll(selector));
  const formatMoney =
    typeof MT.formatMoney === 'function'
      ? MT.formatMoney
      : (cents) => '$' + (Number(cents || 0) / 100).toFixed(2);
  const fill = (template, value) =>
    template && template.includes('[]') ? template.replace('[]', value) : String(value);
  const readJson = (el, fallback) => {
    if (!el) return fallback;
    try {
      return JSON.parse(el.textContent) || fallback;
    } catch (error) {
      console.error('[bundle-builder] bad JSON in', el.dataset, error);
      return fallback;
    }
  };
  const norm = (s) => String(s || '').trim().toLowerCase();
  const pad = (n) => String(n).padStart(2, '0');
  const escapeHtml = (s) =>
    String(s).replace(/[&<>"']/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
  // Unlock only when nothing else still needs the page held: another open
  // <dialog> (the image lightbox, a sheet) or the theme's own drawer.
  const lockScroll = (locked) => {
    if (locked) {
      document.documentElement.classList.add('scroll-locked');
      return;
    }
    const stillOpen = document.querySelector('dialog[open]') || document.querySelector('.drawer.is-open');
    if (!stillOpen) document.documentElement.classList.remove('scroll-locked');
  };

  /* ==========================================================================
     Bundle builder
     ========================================================================== */

  class BundleBuilder extends HTMLElement {
    connectedCallback() {
      if (this._booted) return;
      this._booted = true;

      this.sectionId = this.dataset.section;
      this.root = this.closest('[data-product-root]') || document;
      this.basePrice = Number(this.dataset.basePrice) || 0;
      this.comparePrice = Number(this.dataset.comparePrice) || 0;
      this.freeShip = Number(this.dataset.freeShip) || 0;
      this.colorIndex = Number(this.dataset.colorIndex);
      this.sizeIndex = Number(this.dataset.sizeIndex);
      this.anchor = this.dataset.anchor === 'compare' ? 'compare' : 'singles';
      this.labels = {
        pair: this.dataset.pairLabel || 'Pair []',
        pairOf: this.dataset.pairOfLabel || 'Pair [i] of [n]',
        pairs: this.dataset.pairsLabel || '[] pairs',
        free: this.dataset.freeLabel || 'Free',
        each: this.dataset.eachTemplate || '[] each',
        ends: this.dataset.endsLabel || 'Offer ends in',
        hold: this.dataset.holdLabel || 'Reserved for',
        released: this.dataset.releasedLabel || 'Reservation released',
        // data-meter-1 / data-preset-1: a hyphen before a digit is not
        // camel-cased into dataset, so these are read by attribute.
        meter1: this.getAttribute('data-meter-1') || '',
        meter2: this.getAttribute('data-meter-2') || '',
        meter3: this.getAttribute('data-meter-3') || '',
        checkout: this.dataset.checkoutLabel || 'Checkout',
      };

      this.colors = readJson($('[data-bundle-colors]', this), {});
      this.colorNames = Object.keys(this.colors);
      this.colorByKey = this.colorNames.reduce((map, name) => {
        map[this.colors[name].key || norm(name)] = name;
        return map;
      }, {});
      const media = readJson($('[data-bundle-media]', this), {});
      delete media.__end;
      this.media = media;
      this.sizes = readJson($('[data-bundle-sizes]', this), []);
      this.variants = readJson($('[data-bundle-variants]', this), []);

      // Rest part (rotation, sheets) lives in the info column.
      this.rest = $('[data-bundle-rest]', this.root);
      this.rotationEl = $('[data-rotation]', this.root);
      this.presetsEl = $('[data-presets]', this.root);
      this.sheet = $('[data-sheet]', this.root);
      this.checkoutSheet = $('[data-checkout-sheet]', this.root);
      this.form = $('#ProductForm-' + this.sectionId);
      this.gallery = $('media-gallery', this.root);
      this.sticky = $('[data-sticky-bundle]');
      this.stickyButtonLabel = $('sticky-atc [data-sticky-label]') || $('sticky-atc [data-sticky-submit]');
      this.formButtonLabel = this.form ? $('[type="submit"] .button__text', this.form) || $('[type="submit"]', this.form) : null;
      this.timerEl = $('[data-timer]', this);
      this.meterEl = $('[data-meter]', this);
      this.detailLine = $('[data-tier-detail]', this);

      this.presets = [1, 2, 3, 4].map((i) =>
        (this.getAttribute('data-preset-' + i) || '').split(',').map((s) => this.resolveColor(s.trim())).filter(Boolean)
      );
      this.defaults = (this.dataset.defaultColors || '')
        .split(',')
        .map((s) => this.resolveColor(s.trim()))
        .filter(Boolean);

      this.mainColor = this.resolveColor(this.dataset.selectedColor) || this.colorNames[0] || '';
      this.mainSize = this.dataset.selectedSize || this.sizes[0] || '';
      this.choices = [];
      this.activeSlot = 0;
      this.sameSize = true;
      this.galleryRandom = this.dataset.galleryRandom !== 'false';
      this.primaryFirst = (this.dataset.galleryPrimaryFirst || '')
        .split(',')
        .map((s) => this.colorKey(this.resolveColor(s.trim()) || s.trim()))
        .filter(Boolean);
      this.storageKey = 'celeste-rotation-' + this.sectionId;
      this.restoreRotation();

      this._onChange = (event) => {
        const t = event.target;
        if (t.matches('input[name$="-bundle-tier"]')) this.applyTier(true);
        else if (t.matches('[data-sheet-color]')) this.onSheetColor(t.value);
        else if (t.matches('[data-sheet-size]')) this.onSheetSize(t.value);
        else if (t.matches('[data-sheet-same]')) this.onSheetSame(t.checked);
      };
      this.root.addEventListener('change', this._onChange);

      this._onClick = (event) => {
        const coTile = event.target.closest('[data-co-tile]');
        if (coTile) return this.openSheet(Number(coTile.dataset.coTile), { fromCheckout: true });
        const tile = event.target.closest('[data-rotation-tile]');
        if (tile) return this.openSheet(Number(tile.dataset.rotationTile));
        const preset = event.target.closest('[data-preset]');
        if (preset) return this.applyPreset(Number(preset.dataset.preset) - 1, preset);
        if (event.target.closest('[data-sheet-done], [data-sheet-close]')) return this.closeSheet();
        if (event.target.closest('[data-co-close], [data-co-back]')) return this.closeCheckout();
        if (event.target.closest('[data-co-continue]')) return this.continueToCheckout();
        if (event.target.closest('[data-watch-reel]')) {
          const reel = $('ugc-reel', this.root);
          if (reel && typeof reel.open === 'function') reel.open(0);
          else if (reel) reel.scrollIntoView({ behavior: 'smooth', block: 'center' });
        }
      };
      this.root.addEventListener('click', this._onClick);

      if (this.sheet) this.sheet.addEventListener('close', () => lockScroll(false));
      if (this.checkoutSheet) this.checkoutSheet.addEventListener('close', () => lockScroll(false));

      this._onVariantChange = (event) => {
        const variant = event.detail && event.detail.variant;
        if (!variant) return;
        this.basePrice = Number(variant.price) || this.basePrice;
        if (variant.compare_at_price) this.comparePrice = Number(variant.compare_at_price) || 0;
        if (Array.isArray(variant.options)) {
          const color = this.resolveColor(variant.options[this.colorIndex]);
          const size = variant.options[this.sizeIndex];
          if (color) this.mainColor = color;
          if (size) this.mainSize = size;
          // Pair 1 IS the main picker, so the two can never disagree.
          if (this.choices[0]) {
            if (color) this.choices[0].color = color;
            if (size) this.choices[0].size = size;
          }
          if (size && this.sameSize) this.choices = this.choices.map((c) => ({ ...c, size }));
          // The gallery's own listener runs after this one (it sits later in
          // the DOM); pick the photograph once it has filtered the colourway.
          if (color) setTimeout(() => this.pickGalleryImage(color), 0);
        }
        this.renderTiers();
        this.renderRotation();
        this.updateButtons();
        this.saveRotation();
      };
      this.root.addEventListener('variant:change', this._onVariantChange);

      if (this.form) {
        this._onSubmit = (event) => this.onSubmit(event);
        this.form.addEventListener('submit', this._onSubmit, true); // before theme.js's ProductForm
      }

      this.renderTiers();
      this.applyTier(false);
      this.startTimer();
    }

    disconnectedCallback() {
      this.root.removeEventListener('variant:change', this._onVariantChange);
      this.root.removeEventListener('change', this._onChange);
      this.root.removeEventListener('click', this._onClick);
      if (this.form && this._onSubmit) this.form.removeEventListener('submit', this._onSubmit, true);
      clearInterval(this._timer);
    }

    /* ---------- state ---------- */

    get checked() {
      return $('input[name$="-bundle-tier"]:checked', this);
    }

    get qty() {
      const input = this.checked;
      return input ? Number(input.value) || 1 : 1;
    }

    get free() {
      const input = this.checked;
      return input ? Number(input.dataset.free) || 0 : 0;
    }

    get tierIndex() {
      const input = this.checked;
      return input ? Number(input.dataset.tierIndex) || 1 : 1;
    }

    resolveColor(name) {
      if (!name) return '';
      if (this.colors[name]) return name;
      return this.colorByKey[norm(name)] || '';
    }

    colorKey(name) {
      const entry = this.colors[name];
      return (entry && entry.key) || norm(name);
    }

    hexFor(name) {
      return (this.colors[name] && this.colors[name].hex) || '';
    }

    imageFor(name) {
      const m = this.media[this.colorKey(name)];
      return m && m.src ? m.src : '';
    }

    findVariant(color, size) {
      return this.variants.find((v) => {
        const opts = v.options || [];
        const colorOk = this.colorIndex < 0 || opts[this.colorIndex] === color;
        const sizeOk = this.sizeIndex < 0 || opts[this.sizeIndex] === size;
        return colorOk && sizeOk;
      });
    }

    isAvailable(color, size) {
      const v = this.findVariant(color, size);
      return Boolean(v && v.available);
    }

    get quantityInput() {
      const existing = $('[data-product-quantity] input', this.root);
      if (existing) return existing;
      if (!this.form) return null;
      if (!this._ownInput) {
        const input = document.createElement('input');
        input.type = 'hidden';
        input.name = 'quantity';
        input.value = '1';
        this.form.appendChild(input);
        this._ownInput = input;
      }
      return this._ownInput;
    }

    /* ---------- pricing ---------- */

    priceFor(qty, free) {
      const paid = Math.max(1, qty - Math.min(free, qty - 1));
      const total = this.basePrice * paid;
      const anchorUnit =
        this.anchor === 'compare' && this.comparePrice > this.basePrice ? this.comparePrice : this.basePrice;
      const anchorTotal = anchorUnit * qty;
      const saved = Math.max(0, anchorTotal - total);
      const pct = anchorTotal > 0 ? Math.round((saved * 100) / anchorTotal) : 0;
      const perUnit = Math.round(total / qty);
      return { paid, total, anchorTotal, saved, pct, perUnit };
    }

    renderTiers() {
      $$('label.bundle-tier', this).forEach((label) => {
        const input = $('input[type="radio"]', label);
        if (!input) return;
        const p = this.priceFor(Number(input.value) || 1, Number(input.dataset.free) || 0);
        const totalEl = $('[data-tier-total]', label);
        const compareEl = $('[data-tier-compare]', label);
        const unitEl = $('[data-tier-unit]', label);
        const pctEl = $('[data-tier-pct]', label);
        const shipEl = $('[data-tier-ship]', label);
        if (totalEl) totalEl.textContent = formatMoney(p.total);
        if (compareEl) {
          compareEl.textContent = formatMoney(p.anchorTotal);
          compareEl.hidden = p.saved <= 0;
        }
        if (unitEl) unitEl.textContent = fill(this.labels.each, formatMoney(p.perUnit));
        if (pctEl) {
          pctEl.textContent = pctEl.textContent.replace(/\d+%/, p.pct + '%');
          pctEl.hidden = p.pct <= 0;
        }
        if (shipEl) shipEl.hidden = !(this.freeShip > 0 && p.total >= this.freeShip);
      });
      this.renderDetail();
      this.renderMeter(false);
    }

    renderDetail() {
      if (!this.detailLine) return;
      const input = this.checked;
      const label = input && input.closest('label');
      if (!label) {
        this.detailLine.hidden = true;
        return;
      }
      const p = this.priceFor(this.qty, this.free);
      const parts = [];
      const name = $('.bundle-tier__label', label);
      const ship = $('[data-tier-ship]', label);
      if (name && name.textContent.trim()) parts.push('<strong>' + escapeHtml(name.textContent.trim()) + '</strong>');
      parts.push(escapeHtml(fill(this.labels.each, formatMoney(p.perUnit))));
      if (p.pct > 0) parts.push('<span class="is-sale">' + escapeHtml(($('[data-tier-pct]', label) || {}).textContent || '') + '</span>');
      if (ship && !ship.hidden) parts.push(escapeHtml(ship.textContent.trim()));
      this.detailLine.innerHTML = parts.filter(Boolean).join(' · ');
      this.detailLine.hidden = parts.length === 0;
    }

    /* ---------- meter ---------- */

    renderMeter(animate) {
      if (!this.meterEl) return;
      const level = this.tierIndex; // 1..3
      const fillEl = $('[data-meter-fill]', this.meterEl);
      const text = $('[data-meter-text]', this.meterEl);
      this.meterEl.dataset.level = String(level);
      if (fillEl) fillEl.style.width = level === 1 ? '2%' : level === 2 ? '50%' : '98%';
      if (text) {
        const p = this.priceFor(this.qty, this.free);
        let html = '';
        if (level === 1) html = escapeHtml(this.labels.meter1);
        else if (level === 2) html = escapeHtml(this.labels.meter2);
        else html = escapeHtml(fill(this.labels.meter3, formatMoney(p.saved)));
        html = html.replace(/\*\*(.+?)\*\*/g, '<strong>$1</strong>');
        text.innerHTML = html;
        text.classList.remove('is-pulse');
        if (animate && level > (this._lastLevel || 0)) {
          void text.offsetWidth;
          text.classList.add('is-pulse');
        }
      }
      this._lastLevel = level;
    }

    /* ---------- tiers ---------- */

    applyTier(fromUser) {
      const qty = this.qty;
      const free = this.free;

      const input = this.quantityInput;
      if (input) {
        this._writing = true;
        input.value = String(qty);
        input.dispatchEvent(new Event('change', { bubbles: true }));
        this._writing = false;
      }

      // Grow or shrink choices, keeping what the shopper already picked
      // (including a rotation restored from this session).
      if (this._restored && !this.choices.length) {
        this.choices = this._restored;
        this._restored = null;
      }
      const next = this.choices.slice(0, qty);
      while (next.length < qty) {
        const i = next.length;
        next.push({ color: i === 0 ? this.mainColor : this.defaultColorFor(i), size: this.mainSize });
      }
      this.choices = next;
      if (this.activeSlot >= qty) this.activeSlot = 0;

      if (this.rest) this.rest.hidden = qty <= 1;
      this.renderDetail();
      this.renderMeter(Boolean(fromUser));
      this.renderRotation();
      this.updateButtons();
      if (fromUser) this.saveRotation();
      if (fromUser && this.timerMode === 'hold' && this._holdReleased) this.armHold(true);

      this.dispatchEvent(
        new CustomEvent('bundle:change', {
          bubbles: true,
          detail: { qty, free, total: this.priceFor(qty, free).total, items: this.cartItems() },
        })
      );
    }

    defaultColorFor(index) {
      if (this.defaults[index]) return this.defaults[index];
      const start = Math.max(0, this.colorNames.indexOf(this.mainColor));
      return this.colorNames[(start + index) % Math.max(1, this.colorNames.length)] || this.mainColor;
    }

    /* ---------- persistence (refresh, back from checkout) ---------- */

    saveRotation() {
      try {
        sessionStorage.setItem(
          this.storageKey,
          JSON.stringify({ tier: this.tierIndex, choices: this.choices, sameSize: this.sameSize })
        );
      } catch (error) {
        /* storage unavailable: nothing to persist */
      }
    }

    restoreRotation() {
      let saved = null;
      try {
        saved = JSON.parse(sessionStorage.getItem(this.storageKey) || 'null');
      } catch (error) {
        saved = null;
      }
      if (!saved || !Array.isArray(saved.choices)) return;
      const radio = $(`input[name$="-bundle-tier"][data-tier-index="${saved.tier}"]`, this);
      if (radio) radio.checked = true;
      this.sameSize = saved.sameSize !== false;
      this._restored = saved.choices
        .map((c) => ({ color: this.resolveColor(c && c.color), size: c && c.size }))
        .filter((c) => c.color && this.sizes.includes(c.size));
    }

    /* ---------- rotation tiles ---------- */

    renderRotation() {
      if (!this.rotationEl) return;
      const qty = this.choices.length;
      if (qty <= 1) {
        this.rotationEl.innerHTML = '';
        return;
      }
      const free = this.free;
      this.rotationEl.innerHTML = this.choices
        .map((choice, i) => {
          const src = this.imageFor(choice.color);
          const hex = this.hexFor(choice.color);
          const isFree = i >= qty - free;
          const img = src
            ? `<img class="bundle-rotation__img" src="${src}" alt="" loading="lazy" width="180" height="240">`
            : `<span class="bundle-rotation__img" style="--swatch:${escapeHtml(hex)}" aria-hidden="true"></span>`;
          return (
            `<button type="button" class="bundle-rotation__tile${i === this.activeSlot ? ' is-active' : ''}" data-rotation-tile="${i}" aria-label="${escapeHtml(fill(this.labels.pair, i + 1))}: ${escapeHtml(choice.color)}, ${escapeHtml(choice.size)}">` +
            (isFree ? `<span class="bundle-rotation__free">${escapeHtml(this.labels.free)}</span>` : '') +
            img +
            `<span class="bundle-rotation__edit" aria-hidden="true"><svg width="11" height="11" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><path d="M12 20h9"/><path d="M16.5 3.5a2.1 2.1 0 0 1 3 3L7 19l-4 1 1-4Z"/></svg></span>` +
            `<span class="bundle-rotation__name">${escapeHtml(choice.color)}</span>` +
            `<span class="bundle-rotation__size">${escapeHtml(choice.size)}</span>` +
            `</button>`
          );
        })
        .join('');
      this.updatePresetState();
    }

    updatePresetState() {
      if (!this.presetsEl) return;
      $$('[data-preset]', this.presetsEl).forEach((btn) => {
        const list = this.presets[Number(btn.dataset.preset) - 1] || [];
        const matches = list.length && this.choices.every((c, idx) => c.color === list[idx % list.length]);
        btn.classList.toggle('is-active', Boolean(matches));
      });
    }

    applyPreset(index, button) {
      const list = this.presets[index];
      if (!list || !list.length) return;
      this.choices = this.choices.map((c, i) => ({ ...c, color: list[i % list.length] }));
      this.setMainFromPairOne();
      this.renderRotation();
      this.showColor(this.choices[0].color);
      this.updateButtons();
      if (button) button.blur();
    }

    /** Keep the main picker on Pair 1's colour, so the hidden form id and the gallery agree. */
    setMainFromPairOne() {
      const first = this.choices[0];
      if (!first) return;
      const picker = $('variant-picker', this.root);
      if (!picker) return;
      const fieldsets = $$('fieldset', picker);
      const colorField = fieldsets[this.colorIndex];
      if (!colorField) return;
      const radio = $$('input[type="radio"]', colorField).find((r) => r.value === first.color);
      if (radio && !radio.checked) {
        radio.checked = true;
        radio.dispatchEvent(new Event('change', { bubbles: true }));
      }
    }

    /* ---------- colour/size sheet ---------- */

    openSheet(index, options = {}) {
      if (!this.sheet || !this.choices[index]) return;
      this._sheetFromCheckout = Boolean(options.fromCheckout);
      this.activeSlot = index;
      $$('[data-rotation-tile]', this.rotationEl).forEach((t, i) => t.classList.toggle('is-active', i === index));
      const choice = this.choices[index];
      const title = $('[data-sheet-title]', this.sheet);
      if (title) title.textContent = this.labels.pairOf.replace('[i]', String(index + 1)).replace('[n]', String(this.choices.length));
      const freeBadge = $('[data-sheet-free]', this.sheet);
      if (freeBadge) freeBadge.hidden = !(index >= this.choices.length - this.free);
      const same = $('[data-sheet-same]', this.sheet);
      if (same) same.checked = this.sameSize;
      this.buildSheetSwatches(choice);
      this.buildSheetSizes(choice);
      this.syncSheetPreview(choice);
      this.showColor(choice.color);
      if (!this.sheet.open) {
        this.sheet.showModal();
        lockScroll(true);
      }
    }

    buildSheetSwatches(choice) {
      const wrap = $('[data-sheet-swatches]', this.sheet);
      if (!wrap) return;
      const name = `${this.sectionId}-sheet-color`;
      wrap.innerHTML = this.colorNames
        .map((color, ci) => {
          const id = `${name}-${ci}`;
          const hex = this.hexFor(color);
          const unavailable = !this.isAvailable(color, choice.size);
          return (
            `<label class="bundle-sheet__swatch${unavailable ? ' is-unavailable' : ''}" for="${id}" title="${escapeHtml(color)}"${hex ? ` style="--swatch:${escapeHtml(hex)}"` : ''}>` +
            `<input type="radio" class="visually-hidden" id="${id}" name="${name}" value="${escapeHtml(color)}" data-sheet-color${color === choice.color ? ' checked' : ''}>` +
            `<span class="bundle-sheet__dot" aria-hidden="true"></span><span class="visually-hidden">${escapeHtml(color)}</span></label>`
          );
        })
        .join('');
    }

    buildSheetSizes(choice) {
      const wrap = $('[data-sheet-sizes]', this.sheet);
      if (!wrap) return;
      const name = `${this.sectionId}-sheet-size`;
      wrap.innerHTML = this.sizes
        .map((size, si) => {
          const id = `${name}-${si}`;
          const unavailable = !this.isAvailable(choice.color, size);
          return (
            `<label class="bundle-sheet__size-pill${unavailable ? ' is-unavailable' : ''}" for="${id}">` +
            `<input type="radio" class="visually-hidden" id="${id}" name="${name}" value="${escapeHtml(size)}" data-sheet-size${size === choice.size ? ' checked' : ''}${unavailable ? ' disabled' : ''}>` +
            `<span>${escapeHtml(size)}</span></label>`
          );
        })
        .join('');
    }

    syncSheetPreview(choice) {
      const img = $('[data-sheet-img]', this.sheet);
      const colorEl = $('[data-sheet-color]', this.sheet);
      const sizeEl = $('[data-sheet-size-text]', this.sheet);
      const src = this.imageFor(choice.color);
      if (img) {
        img.src = src || '';
        img.style.setProperty('--swatch', this.hexFor(choice.color));
        img.hidden = !src;
      }
      if (colorEl) colorEl.textContent = choice.color;
      if (sizeEl) sizeEl.textContent = choice.size;
    }

    onSheetColor(color) {
      const choice = this.choices[this.activeSlot];
      if (!choice) return;
      choice.color = color;
      this.buildSheetSizes(choice);
      this.syncSheetPreview(choice);
      if (this.activeSlot === 0) this.setMainFromPairOne();
      this.renderRotation();
      this.showColor(color);
      this.updateButtons();
    }

    onSheetSize(size) {
      if (this.sameSize) {
        this.choices = this.choices.map((c) => ({ ...c, size }));
        this.mainSize = size;
      } else if (this.choices[this.activeSlot]) {
        this.choices[this.activeSlot].size = size;
      }
      const choice = this.choices[this.activeSlot];
      this.buildSheetSwatches(choice);
      this.syncSheetPreview(choice);
      this.renderRotation();
      this.updateButtons();
    }

    onSheetSame(checked) {
      this.sameSize = checked;
      if (checked) {
        const size = (this.choices[this.activeSlot] || {}).size || this.mainSize;
        this.choices = this.choices.map((c) => ({ ...c, size }));
        this.renderRotation();
      }
    }

    closeSheet() {
      if (this.sheet && this.sheet.open) this.sheet.close();
      lockScroll(false);
      this.saveRotation();
      if (this._sheetFromCheckout && this.checkoutSheet && this.checkoutSheet.open) {
        // Edited from the pre-checkout sheet: refresh it in place and return there.
        this._sheetFromCheckout = false;
        this.renderCheckout(this.cartItems());
        const back = $$('[data-co-tile]', this.checkoutSheet)[this.activeSlot] || $('[data-co-continue]', this.checkoutSheet);
        if (back) back.focus({ preventScroll: true });
        return;
      }
      const tile = $$('[data-rotation-tile]', this.rotationEl)[this.activeSlot];
      if (tile) tile.focus({ preventScroll: true });
    }

    /* ---------- gallery ---------- */

    showColor(color) {
      if (!color || !this.gallery) return;
      const key = this.colorKey(color);
      try {
        if (typeof this.gallery.applyColor === 'function') this.gallery.applyColor(key);
        this.pickGalleryImage(color);
      } catch (error) {
        console.error('[bundle-builder] gallery sync failed', error);
      }
    }

    /**
     * Which photograph of a colourway to land on. Colours listed in
     * data-gallery-primary-first (Black, Carbon) open on their primary
     * image; every other colour opens on a random one of its photographs, so
     * repeat visits and swatch browsing show the range rather than the same
     * first frame each time.
     */
    pickGalleryImage(color) {
      if (!this.gallery || typeof this.gallery.goTo !== 'function') return;
      const key = this.colorKey(color);
      const slides = $$('[data-gallery-slide]', this.gallery).filter(
        (s) => !s.hidden && (s.dataset.mediaColor || '').trim().toLowerCase() === key
      );
      if (!slides.length) return;
      let target;
      if (!this.galleryRandom || this.primaryFirst.includes(key) || slides.length < 2) {
        // "Primary" = the image the variant itself points at (the studio
        // render), which may carry no colour tag; fall back to the first
        // tagged photograph of the colour.
        const picker = $('variant-picker', this.root);
        const variant =
          picker && Array.isArray(picker.variants)
            ? picker.variants.find((v) => v.options && v.options[this.colorIndex] === color && v.featured_media)
            : null;
        const featuredId = variant && variant.featured_media && String(variant.featured_media.id);
        const featuredSlide = featuredId && $$('[data-gallery-slide]', this.gallery).find((s) => !s.hidden && s.dataset.mediaId === featuredId);
        const media = this.media[key];
        target = featuredSlide || (media && slides.find((s) => s.dataset.mediaId === String(media.id))) || slides[0];
      } else {
        const activeId = (this.gallery.activeThumb && this.gallery.activeThumb() || {}).dataset;
        const pool = slides.filter((s) => !activeId || s.dataset.mediaId !== activeId.galleryThumb);
        target = pool[Math.floor(Math.random() * pool.length)] || slides[0];
      }
      this.gallery.goTo(String(target.dataset.mediaId));
    }

    /* ---------- countdown ---------- */

    startTimer() {
      if (!this.timerEl) return;
      const fixed = (this.dataset.offerEndsAt || '').trim();
      const fixedDate = fixed ? new Date(fixed) : null;
      if (fixedDate && !Number.isNaN(fixedDate.getTime()) && fixedDate > new Date()) {
        this.timerMode = 'fixed';
        this.deadline = fixedDate;
      } else {
        this.timerMode = 'hold';
        this.armHold(false);
      }
      const label = $('[data-timer-label]', this.timerEl);
      if (label) label.textContent = this.timerMode === 'fixed' ? this.labels.ends : this.labels.hold;
      this.timerEl.hidden = false;
      this.tick();
      this._timer = setInterval(() => this.tick(), 1000);
    }

    armHold(reset) {
      const minutes = Number(this.dataset.holdMinutes) || 15;
      const key = 'celeste-bundle-hold-' + this.sectionId;
      let until = 0;
      try {
        until = reset ? 0 : Number(sessionStorage.getItem(key)) || 0;
      } catch (error) {
        until = 0;
      }
      if (!until || until < Date.now()) {
        until = Date.now() + minutes * 60000;
        try {
          sessionStorage.setItem(key, String(until));
        } catch (error) {
          /* private mode: the hold just lives in memory */
        }
      }
      this.deadline = new Date(until);
      this._holdReleased = false;
      const label = $('[data-timer-label]', this.timerEl);
      if (label) label.textContent = this.labels.hold;
      this.timerEl.classList.remove('is-urgent');
    }

    tick() {
      if (!this.deadline) return;
      const diff = this.deadline - new Date();
      const value = $('[data-timer-value]', this.timerEl);
      const coValue = this.checkoutSheet && $('[data-co-timer-value]', this.checkoutSheet);
      if (diff <= 0) {
        if (value) value.textContent = this.timerMode === 'fixed' ? '00:00:00' : '00:00';
        if (this.timerMode === 'hold' && !this._holdReleased) {
          this._holdReleased = true;
          const label = $('[data-timer-label]', this.timerEl);
          if (label) label.textContent = this.labels.released;
          if (value) value.textContent = '';
        }
        this._timerText = '';
        this.updateSticky();
        return;
      }
      const h = Math.floor(diff / 3600000);
      const m = Math.floor((diff % 3600000) / 60000);
      const s = Math.floor((diff % 60000) / 1000);
      const text = h > 0 ? `${pad(h)}:${pad(m)}:${pad(s)}` : `${pad(m)}:${pad(s)}`;
      if (value) value.textContent = text;
      if (coValue) coValue.textContent = text;
      this.timerEl.classList.toggle('is-urgent', diff < 5 * 60000);
      this._timerText = text;
      this.updateSticky();
    }

    /* ---------- buttons / sticky ---------- */

    updateButtons() {
      const p = this.priceFor(this.qty, this.free);
      const label = `${this.labels.checkout} · ${formatMoney(p.total)}`;
      if (this.formButtonLabel) {
        this.formButtonLabel.textContent = label;
        const btn = this.formButtonLabel.closest('button');
        if (btn) btn.dataset.defaultLabel = label;
      }
      if (this.stickyButtonLabel) this.stickyButtonLabel.textContent = label;
      const stickyEl = this.stickyButtonLabel && this.stickyButtonLabel.closest('sticky-atc');
      if (stickyEl) stickyEl._defaultLabel = label;
      this.updateSticky();
    }

    updateSticky() {
      if (!this.sticky) return;
      const free = this.free;
      const parts = [];
      if (free > 0) parts.push(`${free} ${this.labels.free.toUpperCase()}`);
      if (this._timerText && !this._holdReleased) parts.push(`${this.timerMode === 'fixed' ? this.labels.ends : this.labels.hold} ${this._timerText}`);
      this.sticky.textContent = parts.join(' · ');
      this.sticky.hidden = parts.length === 0;
    }

    /* ---------- checkout ---------- */

    cartItems() {
      if (this.choices.length <= 1) {
        const idInput = this.form && $('input[name="id"]', this.form);
        const id = idInput ? Number(idInput.value) : null;
        return id ? [{ id, quantity: 1 }] : null;
      }
      const merged = new Map();
      for (const choice of this.choices) {
        const variant = this.findVariant(choice.color, choice.size);
        if (!variant) return null;
        merged.set(variant.id, (merged.get(variant.id) || 0) + 1);
      }
      return Array.from(merged, ([id, quantity]) => ({ id, quantity }));
    }

    onSubmit(event) {
      const items = this.cartItems();
      if (!items || !items.length) return; // let the native flow report the problem
      event.preventDefault();
      event.stopImmediatePropagation();
      this.openCheckout(items);
    }

    openCheckout(items) {
      if (!this.checkoutSheet) return this.addAndGo(items);
      this.renderCheckout(items);
      const err = $('[data-co-error]', this.checkoutSheet);
      if (err) err.hidden = true;
      if (!this.checkoutSheet.open) {
        this.checkoutSheet.showModal();
        lockScroll(true);
      }
      const cta = $('[data-co-continue]', this.checkoutSheet);
      if (cta) cta.focus({ preventScroll: true });
      this.noteExistingCart();
      this.dispatchEvent(
        new CustomEvent('bundle:checkout-open', { bubbles: true, detail: { items, total: this.priceFor(this.qty, this.free).total } })
      );
    }

    /** "2 items already in your bag will be included" — so the sheet total never surprises at checkout. */
    async noteExistingCart() {
      const note = $('[data-co-cart-note]', this.checkoutSheet);
      if (!note) return;
      note.hidden = true;
      try {
        const cart = await (await fetch('/cart.js', { headers: { Accept: 'application/json' } })).json();
        const count = Number(cart && cart.item_count) || 0;
        if (count > 0 && this.checkoutSheet.open) {
          note.textContent = fill(this.dataset.cartNote || '[] item(s) already in your bag will be included at checkout', String(count));
          note.hidden = false;
        }
      } catch (error) {
        /* offline or blocked: skip the note */
      }
    }

    /** Fills the pre-checkout sheet from the current rotation. Tiles are buttons: tap one to edit that pair without leaving. */
    renderCheckout(items) {
      const qty = this.qty;
      const free = this.free;
      const p = this.priceFor(qty, free);
      const tiles = $('[data-co-tiles]', this.checkoutSheet);
      if (tiles) {
        const list = this.choices.length ? this.choices : [{ color: this.mainColor, size: this.mainSize }];
        const editable = this.choices.length > 1;
        tiles.innerHTML = list
          .map((c, i) => {
            const src = this.imageFor(c.color);
            const isFree = free > 0 && i >= list.length - free;
            const inner =
              (isFree ? `<span class="bundle-rotation__free">${escapeHtml(this.labels.free)}</span>` : '') +
              (src
                ? `<img class="bundle-rotation__img" src="${src}" alt="" width="120" height="160">`
                : `<span class="bundle-rotation__img" style="--swatch:${escapeHtml(this.hexFor(c.color))}"></span>`) +
              (editable ? `<span class="bundle-rotation__edit" aria-hidden="true"><svg width="11" height="11" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><path d="M12 20h9"/><path d="M16.5 3.5a2.1 2.1 0 0 1 3 3L7 19l-4 1 1-4Z"/></svg></span>` : '') +
              `<span class="bundle-rotation__name">${escapeHtml(c.color)}</span><span class="bundle-rotation__size">${escapeHtml(c.size)}</span>`;
            return editable
              ? `<button type="button" class="bundle-rotation__tile" data-co-tile="${i}" aria-label="${escapeHtml(fill(this.labels.pair, i + 1))}: ${escapeHtml(c.color)}, ${escapeHtml(c.size)}">${inner}</button>`
              : `<span class="bundle-rotation__tile" aria-hidden="true">${inner}</span>`;
          })
          .join('');
      }
      const set = (sel, text) => {
        const el = $(sel, this.checkoutSheet);
        if (el) el.textContent = text;
      };
      set('[data-co-qty]', fill(this.labels.pairs, qty));
      set('[data-co-compare]', formatMoney(p.anchorTotal));
      set('[data-co-free]', `${free} ${this.labels.free.toUpperCase()}`);
      set('[data-co-off]', '−' + formatMoney(p.saved));
      set('[data-co-total]', formatMoney(p.total));
      const freeRow = $('[data-co-free-row]', this.checkoutSheet);
      if (freeRow) freeRow.hidden = free <= 0;
      const shipRow = $('[data-co-ship-row]', this.checkoutSheet);
      if (shipRow) shipRow.hidden = !(this.freeShip > 0 && p.total >= this.freeShip);
      const timer = $('[data-co-timer]', this.checkoutSheet);
      if (timer) {
        timer.hidden = !this._timerText || Boolean(this._holdReleased);
        const label = $('[data-co-timer-label]', timer);
        if (label) label.textContent = this.timerMode === 'fixed' ? this.labels.ends : this.labels.hold;
        const value = $('[data-co-timer-value]', timer);
        if (value) value.textContent = this._timerText || '';
      }
      this._pendingItems = items;
    }

    closeCheckout() {
      if (this.checkoutSheet && this.checkoutSheet.open) this.checkoutSheet.close();
      lockScroll(false);
    }

    async continueToCheckout() {
      const items = this._pendingItems || this.cartItems();
      if (!items) return;
      const cta = this.checkoutSheet && $('[data-co-continue]', this.checkoutSheet);
      const err = this.checkoutSheet && $('[data-co-error]', this.checkoutSheet);
      if (cta) {
        if (cta.getAttribute('aria-busy') === 'true') return;
        cta.setAttribute('aria-busy', 'true');
        cta.disabled = true;
      }
      try {
        await this.addAndGo(items);
      } catch (error) {
        if (err) {
          err.textContent = error.message || String(error);
          err.hidden = false;
        }
        if (cta) {
          cta.removeAttribute('aria-busy');
          cta.disabled = false;
        }
      }
    }

    async addAndGo(items) {
      if (MT.cart && typeof MT.cart.add === 'function') {
        await MT.cart.add(items, { openDrawer: false });
      } else {
        const response = await fetch('/cart/add.js', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json', Accept: 'application/json' },
          body: JSON.stringify({ items }),
        });
        const data = await response.json();
        if (!response.ok) throw new Error(data.description || data.message || 'Could not add to cart');
      }
      this.dispatchEvent(new CustomEvent('bundle:checkout', { bubbles: true, detail: { items } }));
      window.location.href = '/checkout';
    }
  }

  if (!customElements.get('bundle-builder')) customElements.define('bundle-builder', BundleBuilder);

  /* ==========================================================================
     UGC reel
     ========================================================================== */

  class UgcReel extends HTMLElement {
    connectedCallback() {
      if (this._booted) return;
      this._booted = true;
      this.lightbox = $('[data-reel-lightbox]', this);
      this.scroller = $('[data-reel-scroller]', this);
      this.items = $$('[data-reel-item]', this);
      this.videos = $$('[data-reel-video]', this);
      this.counter = $('[data-reel-counter]', this);
      this.soundOn = false;

      this.addEventListener('click', (event) => {
        const card = event.target.closest('[data-reel-card]');
        if (card) return this.open(Number(card.dataset.reelCard));
        if (event.target.closest('[data-reel-close]')) return this.close();
        if (event.target.closest('[data-reel-sound]')) return this.toggleSound();
      });

      if (this.lightbox) {
        this.lightbox.addEventListener('close', () => this.onClose());
        this.lightbox.addEventListener('click', (event) => {
          if (event.target === this.lightbox) this.close();
        });
      }
      if (this.scroller) {
        this.scroller.addEventListener('scroll', () => this.queue(), { passive: true });
      }
      if ('IntersectionObserver' in window && this.scroller) {
        this.observer = new IntersectionObserver(
          (entries) => entries.forEach((entry) => this.onVisible(entry)),
          { root: this.scroller, threshold: 0.6 }
        );
        this.items.forEach((item) => this.observer.observe(item));
      }
    }

    open(index) {
      if (!this.lightbox || typeof this.lightbox.showModal !== 'function') return;
      if (!this.lightbox.open) {
        this.lightbox.showModal();
        lockScroll(true);
      }
      const item = this.items[index] || this.items[0];
      if (item && this.scroller) this.scroller.scrollTop = item.offsetTop;
      this.updateCounter();
      this.playVisible();
      this.dispatchEvent(new CustomEvent('reel:open', { bubbles: true, detail: { index } }));
    }

    close() {
      if (this.lightbox && this.lightbox.open) this.lightbox.close();
      this.videos.forEach((v) => v.pause());
      // The dialog's own close event also runs onClose(); calling it here as
      // well means the page is never left held if that event is swallowed.
      setTimeout(() => lockScroll(false), 0);
    }

    onClose() {
      this.videos.forEach((v) => v.pause());
      lockScroll(false);
    }

    onVisible(entry) {
      const video = $('[data-reel-video]', entry.target);
      if (!video) return;
      if (entry.isIntersecting && this.lightbox && this.lightbox.open) {
        if (!video.src && video.dataset.src) video.src = video.dataset.src;
        video.muted = !this.soundOn;
        const p = video.play();
        if (p && p.catch) p.catch(() => {});
      } else {
        video.pause();
      }
    }

    playVisible() {
      if (!this.scroller) return;
      const mid = this.scroller.scrollTop + this.scroller.clientHeight / 2;
      this.items.forEach((item) => {
        const video = $('[data-reel-video]', item);
        if (!video) return;
        const on = item.offsetTop <= mid && item.offsetTop + item.offsetHeight > mid;
        if (on) {
          if (!video.src && video.dataset.src) video.src = video.dataset.src;
          video.muted = !this.soundOn;
          const p = video.play();
          if (p && p.catch) p.catch(() => {});
        } else {
          video.pause();
        }
      });
    }

    toggleSound() {
      this.soundOn = !this.soundOn;
      this.videos.forEach((v) => {
        v.muted = !this.soundOn;
      });
      $$('[data-reel-sound]', this).forEach((btn) => btn.setAttribute('aria-pressed', String(this.soundOn)));
      $$('[data-reel-sound-label]', this).forEach((el) => {
        if (!el.dataset.off) el.dataset.off = el.textContent;
        el.textContent = this.soundOn ? 'Sound on' : el.dataset.off;
      });
      this.playVisible();
    }

    queue() {
      if (this._frame) return;
      this._frame = requestAnimationFrame(() => {
        this._frame = null;
        this.updateCounter();
      });
    }

    updateCounter() {
      if (!this.counter || !this.scroller) return;
      const mid = this.scroller.scrollTop + this.scroller.clientHeight / 2;
      let index = this.items.findIndex((item) => item.offsetTop <= mid && item.offsetTop + item.offsetHeight > mid);
      if (index < 0) index = 0;
      const name = $('.ugc-lightbox__name', this.items[index]);
      this.counter.textContent = `${index + 1} / ${this.items.length}${name ? ' · ' + name.textContent.trim() : ''}`;
    }
  }

  if (!customElements.get('ugc-reel')) customElements.define('ugc-reel', UgcReel);
})();
