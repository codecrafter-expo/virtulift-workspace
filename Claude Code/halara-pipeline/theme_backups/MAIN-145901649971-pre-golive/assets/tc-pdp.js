/* True Classic product template - buy box, pack builder, gallery and size guide (P2 + P3).
   Markup: sections/tc-main-product.liquid. Styles: assets/tc-pdp.css.
   Cart: one POST to /cart/add.js with every pair of the pack (identical colour+size pairs merge into one line),
   all carrying the same `_celeste_bundle` id (the store's bundle-group key) and a visible `Bundle` label; then
   `cart:updated` + `cart-drawer:open` exactly like gs-purchase.js so the theme drawer refreshes and opens.
   State rules (plan section 2): preserve what fits, truncate what doesn't, never invent; sizes are kept; the
   preset survives a pack-size change; a pair follows the pack size unless the shopper sets its own.
   P5: sticky bar (moved to <body>; shown once the main button is fully above the viewport, a geometry check on
   scroll so fast jumps are not missed), dated delivery estimate in the store's time zone, free-shipping line,
   `tc:colour` event (the details section swaps its model note), size-guide links outside the buy box, and the
   "Style it with" fallback that loads Shopify recommendations into sections/tc-recommendations.liquid.
   P4: the same element runs inside the bag's quick-shop sheet (config.context 'quick': no URL state, presets only)
   and, with data-edit, replaces the cart lines it was opened from (old lines removed, new ones added with the
   same bundle id, old lines restored if the add fails); window.TrueClassic shares money + delivery helpers. */
(() => {
  if (customElements.get('tc-pdp')) return;

  const root = (window.Shopify && window.Shopify.routes && window.Shopify.routes.root) || '/';
  const slugify = (s) => String(s || '').toLowerCase().replace(/[^a-z0-9]+/g, '-').replace(/^-+|-+$/g, '');
  const esc = (s) => String(s == null ? '' : s).replace(/[&<>"']/g, (ch) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[ch]));
  const cycle = (list, n) => Array.from({ length: n }, (_, i) => list[i % list.length]);
  const imgWidth = (u, w) => {
    if (!u) return '';
    try { const x = new URL(u, location.href); x.searchParams.set('width', w); return x.toString(); } catch (e) { return u; }
  };

  function formatMoney(cents, format) {
    const fmt = format || '${{amount}}';
    const value = Number(cents) || 0;
    const withDelims = (n, d, thousands, decimal) => {
      const parts = (n / 100).toFixed(d).split('.');
      parts[0] = parts[0].replace(/\B(?=(\d{3})+(?!\d))/g, thousands);
      return parts.join(decimal);
    };
    return fmt.replace(/\{\{\s*(\w+)\s*\}\}/, (_, key) => {
      switch (key) {
        case 'amount_no_decimals': return withDelims(value, 0, ',', '.');
        case 'amount_with_comma_separator': return withDelims(value, 2, '.', ',');
        case 'amount_no_decimals_with_comma_separator': return withDelims(value, 0, '.', ',');
        default: return withDelims(value, 2, ',', '.');
      }
    }).replace(/<[^>]*>/g, '');
  }

  /* Dated delivery estimate for any [data-tc-delivery] block (buy box and bag): business days from today in the
     store's time zone; after the cutoff hour or on a weekend the order counts from the next business day. Holidays
     are not modelled (the shipping sheet says so). */
  function renderDelivery(el) {
    const d = el.dataset;
    const out = el.querySelector('[data-tc-delivery-range]');
    if (!out) return;
    const parts = {};
    try {
      new Intl.DateTimeFormat('en-US', {
        timeZone: d.tz || undefined, year: 'numeric', month: 'numeric', day: 'numeric', hour: 'numeric', hourCycle: 'h23',
      }).formatToParts(new Date()).forEach((x) => { parts[x.type] = x.value; });
    } catch (e) {
      return;
    }
    const isBiz = (x) => x.getDay() !== 0 && x.getDay() !== 6;
    const addBiz = (from, n) => {
      const x = new Date(from);
      let k = 0;
      while (k < n) { x.setDate(x.getDate() + 1); if (isBiz(x)) k += 1; }
      return x;
    };
    let base = new Date(Number(parts.year), Number(parts.month) - 1, Number(parts.day), 12);
    if (!isBiz(base) || Number(parts.hour) >= Number(d.cutoff)) base = addBiz(base, 1);
    const fmt = (x) => x.toLocaleDateString('en-US', { weekday: 'short', month: 'short', day: 'numeric' });
    const from = addBiz(base, Number(d.min));
    const to = addBiz(base, Number(d.max));
    out.textContent = d.min === d.max ? fmt(from) : `${fmt(from)} – ${fmt(to)}`;
  }
  window.TrueClassic = Object.assign(window.TrueClassic || {}, { formatMoney, renderDelivery });

  /* ---------------- gallery ---------------- */
  class Gallery {
    constructor(el, handle, announce) {
      this.el = el;
      this.handle = handle;
      this.announce = announce !== false;
      this.track = el.querySelector('[data-tc-track]');
      this.thumbs = el.querySelector('[data-tc-thumbs]');
      this.progress = el.querySelector('[data-tc-progress]');
      this.index = 0;
      this.colour = null;
      el.querySelector('[data-tc-prev]').addEventListener('click', () => this.go(this.index - 1));
      el.querySelector('[data-tc-next]').addEventListener('click', () => this.go(this.index + 1));
      this.thumbs.addEventListener('click', (e) => {
        const b = e.target.closest('[data-tc-thumb]');
        if (b) this.go(Number(b.dataset.tcThumb));
      });
      this.track.addEventListener('keydown', (e) => {
        if (e.key === 'ArrowRight') { e.preventDefault(); this.go(this.index + 1); }
        if (e.key === 'ArrowLeft') { e.preventDefault(); this.go(this.index - 1); }
      });
      let raf = 0;
      this.track.addEventListener('scroll', () => {
        cancelAnimationFrame(raf);
        raf = requestAnimationFrame(() => this.sync());
      }, { passive: true });
      this.sync();
    }
    count() { return this.track.children.length; }
    go(i) {
      const n = this.count();
      if (!n) return;
      const target = (i + n) % n;
      this.track.scrollTo({ left: target * this.track.clientWidth, behavior: 'smooth' });
    }
    sync() {
      const n = this.count();
      const w = this.track.clientWidth || 1;
      this.index = Math.max(0, Math.min(n - 1, Math.round(this.track.scrollLeft / w)));
      if (this.progress) this.progress.style.width = `${((this.index + 1) / Math.max(n, 1)) * 100}%`;
      this.thumbs.querySelectorAll('[data-tc-thumb]').forEach((t, k) => t.classList.toggle('is-active', k === this.index));
    }
    productJson() {
      if (!this._product) {
        this._product = fetch(`${root}products/${this.handle}.js`, { headers: { Accept: 'application/json' } })
          .then((r) => (r.ok ? r.json() : null)).catch(() => null);
      }
      return this._product;
    }
    /* Gallery follows the configuration: show the media whose alt text is the colour. */
    async showColour(colour) {
      if (!colour || colour === this.colour) return;
      this.colour = colour;
      if (this.announce) document.dispatchEvent(new CustomEvent('tc:colour', { detail: { colour } }));
      const product = await this.productJson();
      if (!product || !product.media || this.colour !== colour) return;
      const key = String(colour).trim().toLowerCase();
      let media = (product.media || []).filter((m) => m.media_type === 'image' && String(m.alt || '').trim().toLowerCase() === key);
      if (!media.length) {
        /* products whose photos are not named after the colour (imported alt text) still have a photo per variant */
        const seen = new Set();
        media = (product.variants || [])
          .filter((v) => (v.options || []).some((o) => String(o).trim().toLowerCase() === key) && v.featured_image)
          .map((v) => v.featured_image)
          .filter((img) => (seen.has(img.src) ? false : seen.add(img.src)));
      }
      media = media.slice(0, 12);
      if (!media.length) return;
      this.track.innerHTML = media.map((m, i) => `
        <div class="tc-gallery__slide" data-tc-slide="${i}" aria-roledescription="slide">
          <img src="${imgWidth(m.src, 900)}" srcset="${imgWidth(m.src, 600)} 600w, ${imgWidth(m.src, 900)} 900w, ${imgWidth(m.src, 1200)} 1200w"
               sizes="(min-width: 990px) 55vw, 100vw" alt="${esc(m.alt)}"
               width="${m.width || 1200}" height="${m.height || 1400}" ${i ? 'loading="lazy"' : ''}>
        </div>`).join('');
      this.thumbs.innerHTML = media.map((m, i) => `
        <button type="button" class="tc-gallery__thumb${i ? '' : ' is-active'}" data-tc-thumb="${i}" tabindex="-1">
          <img src="${imgWidth(m.src, 160)}" alt="" width="80" height="96" loading="lazy">
        </button>`).join('');
      this.track.scrollLeft = 0;
      this.sync();
    }
  }

  /* ---------------- buy box + pack builder ---------------- */
  class TcPdp extends HTMLElement {
    connectedCallback() {
      if (this.ready) return;
      this.ready = true;
      const cfgNode = this.querySelector('[data-tc-config]');
      try { this.cfg = JSON.parse(cfgNode.textContent); } catch (e) { return; }
      const c = this.cfg;
      this.tiers = (c.ladder && c.ladder.tiers) || [];
      this.colours = c.colours || [];
      this.colourBySlug = new Map(this.colours.map((x) => [slugify(x.value), x.value]));
      this.sizeValues = [...new Set(c.variants.map((v) => (c.sizeIndex > -1 ? v.options[c.sizeIndex] : null)).filter(Boolean))];
      this.sizeBySlug = new Map(this.sizeValues.map((v) => [slugify(v), v]));
      this.presets = this.normPresets();
      /* quick = the quick-shop sheet of the True Classic bag (no URL state, presets only unless editing);
         edit = cart lines this sheet replaces ({kind, bundleId, keys, lines:[{key, variantId, qty, properties}]}) */
      this.quick = c.context === 'quick';
      this.edit = null;
      if (this.dataset.edit) {
        try { this.edit = JSON.parse(this.dataset.edit); } catch (e) { this.edit = null; }
      }

      this.state = {
        colour: c.initialColour || null,
        size: c.sizeIndex > -1 ? c.initialSize : 'n/a',
        qty: this.checkedTierQty() || 1,
        preset: this.presets.length ? this.presets[0].id : 'custom',
        slots: [],
      };

      if (!this.quick) this.readUrl(new URL(location.href).searchParams);
      if (this.edit) this.applyEdit(this.edit);

      this.gallery = new Gallery(this.querySelector('[data-tc-gallery]'), c.handle, !this.quick);
      this.sheet = this.querySelector('[data-tc-slot-sheet]');
      this.initSticky();
      this.initDelivery();
      this.renderPresets();
      this.bind();
      this.render();
      if (this.isPack()) this.gallery.showColour(this.effectiveSlots().find((s) => s.colour)?.colour);
      /* the sheet is short-lived: show the choices straight away (size first while it is unanswered) */
      if (c.sizeIndex > -1 && !this.state.size) this.openRow('size');
      else if (this.quick) this.openRow('pack');
      (window.requestIdleCallback || setTimeout)(() => this.gallery.productJson());
    }

    $(sel) { return this.querySelector(sel); }
    $$(sel) { return Array.from(this.querySelectorAll(sel)); }

    /* ---- data helpers ---- */
    normPresets() {
      const c = this.cfg;
      if (!c.builder) return [];
      const valid = new Set(this.colours.map((x) => x.value));
      let list = (Array.isArray(c.presets) ? c.presets : []).map((p, i) => ({
        id: slugify(p.id || p.name || p.label || `pack-${i + 1}`),
        name: p.name || p.label || `Pack ${i + 1}`,
        badge: p.badge || '',
        colours: (p.colors || p.colours || []).filter((v) => valid.has(v)),
      })).filter((p) => p.colours.length && p.id !== 'custom');
      if (!list.length) {
        const avail = this.colours.filter((col) => c.variants.some((v) => v.options[c.colourIndex] === col.value && v.available));
        if (avail.length) list = [{ id: 'best-sellers', name: 'Best sellers', badge: '', colours: avail.slice(0, 4).map((x) => x.value) }];
      }
      return list;
    }
    preset(id) { return this.presets.find((p) => p.id === id); }
    colourImage(colour, width) {
      if (!colour) return '';
      const col = this.colours.find((x) => x.value === colour);
      if (col && col.image) return imgWidth(col.image, width || 120);
      const c = this.cfg;
      const v = c.variants.find((x) => x.options[c.colourIndex] === colour && x.image);
      return v ? imgWidth(v.image, width || 120) : '';
    }
    variantFor(colour, size) {
      const c = this.cfg;
      return c.variants.find((v) =>
        (c.colourIndex < 0 || v.options[c.colourIndex] === colour) &&
        (c.sizeIndex < 0 || v.options[c.sizeIndex] === size));
    }
    variant() { return this.variantFor(this.state.colour, this.state.size); }
    isPack() { return !!this.cfg.builder && this.state.qty > 1; }

    padSlots(slots, n) {
      const out = slots.slice(0, n).map((s) => ({ colour: s.colour || null, size: s.size || null }));
      while (out.length < n) out.push({ colour: null, size: null });
      return out;
    }
    effectiveSlots() {
      const n = this.state.qty;
      if (this.state.preset === 'custom') return this.padSlots(this.state.slots, n);
      const p = this.preset(this.state.preset) || this.presets[0];
      return p ? cycle(p.colours, n).map((colour) => ({ colour, size: null })) : this.padSlots([], n);
    }
    toCustom() {
      if (this.state.preset !== 'custom') {
        this.state.slots = this.effectiveSlots();
        this.state.preset = 'custom';
        const r = this.$('[data-tc-preset][value="custom"]');
        if (r) r.checked = true;
      }
    }
    colourSummary(slots) {
      const names = [...new Set(slots.map((s) => s.colour).filter(Boolean))];
      return { names, short: names.length > 2 ? `${names.slice(0, 2).join(', ')} +${names.length - 2}` : names.join(', ') };
    }

    /* ---- edit mode: prefill from the cart lines being replaced ---- */
    applyEdit(edit) {
      const c = this.cfg;
      const units = [];
      (edit.lines || []).forEach((l) => {
        const v = c.variants.find((x) => x.id === Number(l.variantId));
        if (!v) return;
        for (let i = 0; i < (Number(l.qty) || 1); i += 1) {
          units.push({ colour: c.colourIndex > -1 ? v.options[c.colourIndex] : null, size: c.sizeIndex > -1 ? v.options[c.sizeIndex] : null });
        }
      });
      if (!units.length) return;
      const counts = (list) => list.reduce((m, x) => m.set(x, (m.get(x) || 0) + 1), new Map());
      const sizeCounts = counts(units.map((u) => u.size).filter(Boolean));
      const common = [...sizeCounts].sort((a, b) => b[1] - a[1]).map((e) => e[0])[0] || null;
      if (common) this.setRadio('[data-tc-size]', common, 'size');
      if (edit.kind !== 'pack' || !c.builder) {
        if (units[0].colour) this.setRadio('[data-tc-colour]', units[0].colour, 'colour');
        if (this.tiers.length) this.selectTier(1);
        return;
      }
      const n = units.length;
      const tier = this.tiers.some((t) => t.qty === n) ? n : (this.tiers.filter((t) => t.qty <= n).pop() || this.tiers[0] || {}).qty;
      if (tier) this.selectTier(tier);
      const same = (a, b) => {
        const ca = counts(a);
        const cb = counts(b);
        return ca.size === cb.size && [...ca].every(([k, v]) => cb.get(k) === v);
      };
      const colours = units.map((u) => u.colour);
      const mixed = units.some((u) => u.size && u.size !== common);
      const match = !mixed && tier === n && this.presets.find((p) => same(cycle(p.colours, n), colours));
      if (match) {
        this.state.preset = match.id;
      } else {
        this.state.preset = 'custom';
        this.state.slots = units.map((u) => ({ colour: u.colour, size: u.size && u.size !== common ? u.size : null }));
      }
    }

    /* ---- URL ---- */
    readUrl(params) {
      const pack = Number(params.get('pack'));
      if (pack && this.tiers.some((t) => t.qty === pack)) this.selectTier(pack);
      const pr = params.get('preset');
      if (pr === 'custom') {
        this.state.preset = 'custom';
        const raw = params.get('slots');
        this.state.slots = raw ? raw.split(',').map((tok) => {
          const [cs, ss] = tok.split(':');
          return { colour: this.colourBySlug.get(cs) || null, size: (ss && this.sizeBySlug.get(ss)) || null };
        }) : [];
      } else if (pr && this.preset(pr)) {
        this.state.preset = pr;
      }
    }
    pushUrl(replace) {
      if (this.quick) return;
      const url = new URL(location.href);
      const v = this.variant();
      if (v) url.searchParams.set('variant', v.id); else url.searchParams.delete('variant');
      if (this.tiers.length) url.searchParams.set('pack', String(this.state.qty)); else url.searchParams.delete('pack');
      if (this.isPack()) {
        url.searchParams.set('preset', this.state.preset);
        if (this.state.preset === 'custom') {
          url.searchParams.set('slots', this.padSlots(this.state.slots, this.state.qty)
            .map((s) => (s.colour ? slugify(s.colour) : '_') + (s.size ? `:${slugify(s.size)}` : '')).join(','));
        } else {
          url.searchParams.delete('slots');
        }
      } else {
        url.searchParams.delete('preset');
        url.searchParams.delete('slots');
      }
      if (url.toString() === location.href) return;
      if (replace) history.replaceState({ tc: true }, '', url.toString());
      else history.pushState({ tc: true }, '', url.toString());
    }

    checkedTierQty() {
      const r = this.$('[data-tc-tier]:checked');
      return r ? Number(r.value) : 0;
    }
    selectTier(qty) {
      const r = this.$(`[data-tc-tier][value="${qty}"]`);
      if (r) r.checked = true;
      this.state.qty = qty;
    }

    /* ---- one-time markup ---- */
    renderPresets() {
      const box = this.$('[data-tc-presets]');
      if (!box) return;
      const name = `tc-preset-${this.cfg.sectionId}`;
      const card = (p) => {
        const uniq = [...new Set(p.colours)].slice(0, 4);
        const stack = uniq.map((col) => {
          const src = this.colourImage(col, 120);
          return src ? `<img src="${esc(src)}" alt="" width="40" height="48" loading="lazy">` : `<span class="tc-dot" style="--tc-swatch:${esc((this.colours.find((x) => x.value === col) || {}).hex || '#ccc')}"></span>`;
        }).join('');
        return `<label class="tc-preset">
          <input type="radio" name="${name}" value="${esc(p.id)}" data-tc-preset${this.state.preset === p.id ? ' checked' : ''}>
          <span class="tc-preset__card">
            ${p.badge ? `<span class="tc-preset__badge">${esc(p.badge)}</span>` : ''}
            <span class="tc-preset__stack" data-count="${uniq.length}">${stack}</span>
            <span class="tc-preset__name">${esc(p.name)}</span>
            <span class="tc-visually-hidden">: ${esc(uniq.join(', '))}</span>
          </span>
        </label>`;
      };
      const custom = this.quick && !this.edit ? '' : `<label class="tc-preset tc-preset--custom">
          <input type="radio" name="${name}" value="custom" data-tc-preset${this.state.preset === 'custom' ? ' checked' : ''}>
          <span class="tc-preset__card">
            <span class="tc-preset__stack tc-preset__stack--plus" aria-hidden="true">+</span>
            <span class="tc-preset__name">Custom Pack</span>
          </span>
        </label>`;
      box.innerHTML = this.presets.map(card).join('') + custom;
    }

    /* ---- events ---- */
    bind() {
      this.$$('[data-tc-row-toggle]').forEach((btn) => btn.addEventListener('click', () => {
        const row = btn.closest('[data-tc-row]');
        const open = btn.getAttribute('aria-expanded') === 'true';
        if (open) this.closeRows(); else this.openRow(row.dataset.tcRow);
      }));

      this.addEventListener('change', (e) => {
        const t = e.target;
        if (t.matches('[data-tc-size]')) {
          this.state.size = t.value;
          this.$('[data-tc-size-error]').hidden = true;
        } else if (t.matches('[data-tc-colour]')) {
          this.state.colour = t.value;
          this.gallery.showColour(t.value);
        } else if (t.matches('[data-tc-tier]')) {
          const prevCustom = this.state.preset === 'custom' ? this.padSlots(this.state.slots, this.state.qty) : null;
          this.state.qty = Number(t.value);
          if (prevCustom) this.state.slots = this.padSlots(prevCustom, this.state.qty);
          if (this.isPack()) this.gallery.showColour(this.effectiveSlots().find((s) => s.colour)?.colour);
          else this.gallery.showColour(this.state.colour);
        } else if (t.matches('[data-tc-preset]')) {
          if (t.value === 'custom') {
            if (this.state.preset !== 'custom') this.state.slots = this.effectiveSlots();
            this.state.preset = 'custom';
          } else {
            this.state.preset = t.value;
            this.gallery.showColour((this.preset(t.value) || {}).colours?.[0]);
          }
        } else {
          return;
        }
        this.render();
        this.pushUrl();
      });

      this.addEventListener('click', (e) => {
        const slot = e.target.closest('[data-tc-slot]');
        if (slot) { this.openSlot(Number(slot.dataset.tcSlot)); return; }
        const more = e.target.closest('[data-tc-more]');
        if (more) {
          const open = more.getAttribute('aria-expanded') !== 'true';
          more.setAttribute('aria-expanded', String(open));
          this.render();
        }
      });

      this.$('[data-tc-atc]').addEventListener('click', () => this.add());

      if (this.sheet) {
        this.sheet.addEventListener('change', (e) => {
          const t = e.target;
          if (t.matches('[data-tc-slot-colour]')) this.draft.colour = t.value;
          if (t.matches('[data-tc-slot-size]')) this.draft.size = t.value === this.state.size ? null : t.value;
          this.renderSheet();
        });
        this.sheet.querySelector('[data-tc-slot-save]').addEventListener('click', () => this.saveSlot());
        this.sheet.querySelector('[data-tc-slot-remove]').addEventListener('click', () => this.removeSlot());
        this.sheet.addEventListener('close', () => {
          const back = this.$(`[data-tc-slot="${this.editing}"]`);
          if (back) back.focus();
        });
      }

      if (!this.quick) window.addEventListener('popstate', () => {
        const p = new URL(location.href).searchParams;
        const pack = Number(p.get('pack'));
        if (this.tiers.length) this.selectTier(this.tiers.some((t) => t.qty === pack) ? pack : (this.cfg.ladder.defaultQty || 1));
        this.state.preset = this.presets.length ? this.presets[0].id : 'custom';
        this.state.slots = [];
        this.readUrl(p);
        const vid = Number(p.get('variant'));
        const v = this.cfg.variants.find((x) => x.id === vid);
        if (v) {
          if (this.cfg.colourIndex > -1) this.setRadio('[data-tc-colour]', v.options[this.cfg.colourIndex], 'colour');
          if (this.cfg.sizeIndex > -1) this.setRadio('[data-tc-size]', v.options[this.cfg.sizeIndex], 'size');
        }
        this.$$('[data-tc-preset]').forEach((r) => { r.checked = r.value === this.state.preset; });
        this.render();
      });
    }

    setRadio(sel, value, key) {
      this.$$(sel).forEach((r) => { r.checked = r.value === value; });
      this.state[key] = value;
    }

    openRow(name) {
      this.$$('[data-tc-row]').forEach((row) => {
        const on = row.dataset.tcRow === name;
        const head = row.querySelector('[data-tc-row-toggle]');
        head.setAttribute('aria-expanded', String(on));
        row.querySelector('[data-tc-panel]').hidden = !on;
        row.querySelector('[data-tc-action]').textContent = on ? 'Done' : 'Edit';
      });
      /* the tier row scrolls: nudge it the smallest amount that shows the chosen pack whole, so the cheaper packs
         stay where the shopper left them */
      const tier = this.$('[data-tc-tier]:checked');
      const card = tier && tier.closest('.tc-tier');
      const rail = card && card.parentElement;
      if (card && rail && rail.scrollWidth > rail.clientWidth) {
        const left = card.offsetLeft - rail.offsetLeft;
        const right = left + card.offsetWidth;
        if (left < rail.scrollLeft + 6) rail.scrollLeft = Math.max(0, left - 6);
        else if (right > rail.scrollLeft + rail.clientWidth - 6) rail.scrollLeft = right - rail.clientWidth + 6;
      }
    }
    closeRows() { this.openRow(null); }

    /* ---- per-pair sheet ---- */
    openSlot(i) {
      if (this.quick && !this.edit) return;
      if (!this.sheet) return;
      const slot = this.effectiveSlots()[i] || { colour: null, size: null };
      this.editing = i;
      this.draft = { colour: slot.colour, size: slot.size, wasEmpty: !slot.colour };
      const c = this.cfg;
      const sid = c.sectionId;
      this.sheet.querySelector('[data-tc-slot-title]').textContent = `Pair ${i + 1} of ${this.state.qty}`;
      this.sheet.querySelector('[data-tc-slot-colours]').innerHTML = this.colours.map((col) => `
        <label class="tc-swatch" title="${esc(col.value)}">
          <input type="radio" name="tc-slot-colour-${sid}" value="${esc(col.value)}" data-tc-slot-colour${col.value === slot.colour ? ' checked' : ''}>
          <span class="tc-swatch__dot" style="--tc-swatch:${esc(col.hex)}"></span>
          <span class="tc-visually-hidden">${esc(col.value)}</span>
        </label>`).join('');
      const sizes = this.sheet.querySelector('[data-tc-slot-sizes]');
      if (sizes) {
        const current = slot.size || this.state.size;
        sizes.innerHTML = this.sizeValues.map((sv) => `
          <label class="tc-chip">
            <input type="radio" name="tc-slot-size-${sid}" value="${esc(sv)}" data-tc-slot-size${sv === current ? ' checked' : ''}>
            <span>${esc(sv)}</span>
          </label>`).join('');
      }
      this.renderSheet();
      this.sheet.showModal();
      const first = this.sheet.querySelector('[data-tc-slot-colour]:checked') || this.sheet.querySelector('[data-tc-slot-colour]');
      if (first) first.focus();
    }
    renderSheet() {
      const d = this.draft;
      const size = d.size || this.state.size;
      this.sheet.querySelector('[data-tc-slot-colour-name]').textContent = d.colour || 'choose one';
      const sizeName = this.sheet.querySelector('[data-tc-slot-size-name]');
      if (sizeName) sizeName.textContent = size ? `${size}${d.size ? '' : ' (pack size)'}` : 'pick a pack size first';
      const src = this.colourImage(d.colour, 400);
      this.sheet.querySelector('[data-tc-slot-preview]').innerHTML = src ? `<img src="${esc(src)}" alt="" width="200" height="240">` : '';
      this.sheet.querySelectorAll('[data-tc-slot-colour]').forEach((r) => {
        const v = size ? this.variantFor(r.value, size) : null;
        const off = size && (!v || !v.available);
        r.disabled = !!off;
        r.closest('.tc-swatch').classList.toggle('is-unavailable', !!off);
      });
      const save = this.sheet.querySelector('[data-tc-slot-save]');
      save.setAttribute('aria-disabled', String(!d.colour));
      save.textContent = d.colour ? (d.wasEmpty ? 'Add to bundle' : 'Save pair') : 'Choose a colour';
      this.sheet.querySelector('[data-tc-slot-remove]').hidden = d.wasEmpty;
    }
    saveSlot() {
      if (!this.draft.colour) return;
      this.toCustom();
      const slots = this.padSlots(this.state.slots, this.state.qty);
      slots[this.editing] = { colour: this.draft.colour, size: this.draft.size };
      this.state.slots = slots;
      this.sheet.close();
      this.gallery.showColour(this.draft.colour);
      this.render();
      this.pushUrl();
    }
    removeSlot() {
      this.toCustom();
      const slots = this.padSlots(this.state.slots, this.state.qty);
      slots[this.editing] = { colour: null, size: null };
      this.state.slots = slots;
      this.sheet.close();
      this.render();
      this.pushUrl();
    }

    /* ---- sticky bar + delivery (P5) ---- */
    initSticky() {
      const bar = this.$('[data-tc-sticky]');
      if (!bar) return;
      this.sticky = bar;
      document.body.appendChild(bar);
      bar.querySelector('[data-tc-sticky-atc]').addEventListener('click', () => this.add());
      const atc = this.$('[data-tc-atc]');
      const check = () => {
        const show = atc.getBoundingClientRect().bottom < 0;
        if (show === this.stickyShown) return;
        this.stickyShown = show;
        bar.classList.toggle('is-visible', show);
        bar.setAttribute('aria-hidden', String(!show));
        bar.inert = !show;
      };
      window.addEventListener('scroll', check, { passive: true });
      window.addEventListener('resize', check, { passive: true });
      check();
    }
    renderSticky(p, pack, slots) {
      const bar = this.sticky;
      if (!bar) return;
      const c = this.cfg;
      const bits = [];
      if (p.qty > 1) bits.push(p.label);
      if (c.sizeIndex > -1) bits.push(this.state.size || 'Choose size');
      if (pack) bits.push(this.state.preset === 'custom' ? 'Custom Pack' : (this.preset(this.state.preset) || {}).name);
      else if (this.state.colour) bits.push(this.state.colour);
      bar.querySelector('[data-tc-sticky-summary]').textContent = bits.filter(Boolean).join(' · ');
      bar.querySelector('[data-tc-sticky-price]').textContent = formatMoney(p.price, c.moneyFormat);
      const colour = pack ? (slots.find((s) => s.colour) || {}).colour : this.state.colour;
      const src = this.colourImage(colour, 120) || c.featuredImage || '';
      const thumb = bar.querySelector('[data-tc-sticky-thumb]');
      if (thumb.dataset.src !== src) {
        thumb.dataset.src = src;
        thumb.innerHTML = src ? `<img src="${esc(src)}" alt="" width="36" height="44">` : '';
      }
    }
    setAtcText(text) {
      this.$('[data-tc-atc]').textContent = text;
      if (this.sticky) this.sticky.querySelector('[data-tc-sticky-atc]').textContent = text;
    }

    initDelivery() {
      const el = this.$('[data-tc-delivery]');
      if (el) renderDelivery(el);
    }
    renderShipping(p) {
      const ship = this.$('[data-tc-freeship]');
      if (!ship) return;
      const free = p.price >= Number(ship.dataset.threshold);
      ship.classList.toggle('is-free', free);
      ship.querySelector('[data-tc-freeship-text]').textContent = free ? ship.dataset.freeText : ship.dataset.overText;
    }

    /* ---- render ---- */
    pricing() {
      const c = this.cfg;
      const v = this.variant() || c.variants.find((x) => c.colourIndex < 0 || x.options[c.colourIndex] === this.state.colour) || c.variants[0];
      const unit = v ? v.price : c.ladder.unit;
      const tier = this.tiers.find((t) => t.qty === this.state.qty);
      const qty = tier ? tier.qty : 1;
      const price = tier ? tier.price : unit;
      const compare = unit * qty;
      return { qty, price, compare, each: Math.round(price / qty), save: compare - price, label: tier ? tier.label : '' };
    }

    render() {
      const c = this.cfg;
      const m = (x) => formatMoney(x, c.moneyFormat);
      const p = this.pricing();
      const pack = this.isPack();
      const slots = pack ? this.effectiveSlots() : [];
      const missing = slots.filter((s) => !s.colour).length;
      this.dataset.mode = pack ? 'pack' : 'single';

      const builder = this.$('[data-tc-builder]');
      if (builder) builder.hidden = !pack;
      const single = this.$('[data-tc-single]');
      if (single) single.hidden = pack;

      /* summary rows */
      const sizeSummary = this.$('[data-tc-summary="size"]');
      if (sizeSummary) sizeSummary.textContent = this.state.size || 'Select';
      const packLabel = this.$('[data-tc-summary="pack-label"]');
      if (packLabel) packLabel.textContent = p.qty > 1 ? p.label : (this.tiers.length ? 'Single' : c.colourLabel);
      const colourSummary = this.$('[data-tc-summary="colour"]');
      const thumb = this.$('[data-tc-summary-thumb]');
      if (pack) {
        const sum = this.colourSummary(slots);
        const presetName = this.state.preset === 'custom' ? 'Custom Pack' : (this.preset(this.state.preset) || {}).name;
        if (colourSummary) colourSummary.textContent = missing ? `${presetName}: ${slots.length - missing} of ${slots.length} chosen` : sum.short;
        if (thumb) {
          const imgs = sum.names.slice(0, 3).map((col) => this.colourImage(col, 120)).filter(Boolean);
          thumb.innerHTML = imgs.map((src, i) => `<img src="${esc(src)}" alt="" width="44" height="52" style="--i:${i}">`).join('');
          thumb.dataset.count = String(imgs.length);
        }
      } else {
        if (colourSummary) colourSummary.textContent = this.state.colour || '';
        const colourName = this.$('[data-tc-colour-name]');
        if (colourName) colourName.textContent = this.state.colour || '';
        if (thumb) {
          const src = this.colourImage(this.state.colour, 120);
          thumb.innerHTML = src ? `<img src="${esc(src)}" alt="" width="44" height="52">` : '';
          thumb.dataset.count = src ? '1' : '0';
        }
      }

      /* builder */
      if (pack) {
        this.$$('[data-tc-preset]').forEach((r) => { r.checked = r.value === this.state.preset; });
        const sum = this.colourSummary(slots);
        const more = this.$('[data-tc-more]');
        const expanded = more && more.getAttribute('aria-expanded') === 'true';
        const line = this.$('[data-tc-pack-colours]');
        if (line) line.textContent = sum.names.length ? (expanded ? sum.names.join(', ') : sum.names.slice(0, 2).join(', ')) : 'none chosen yet';
        if (more) {
          more.hidden = sum.names.length <= 2;
          more.textContent = expanded ? 'Show less' : `+${sum.names.length - 2} more`;
        }
        this.$('[data-tc-count]').textContent = `${slots.length - missing} / ${slots.length}`;
        this.$('[data-tc-slots]').innerHTML = slots.map((s, i) => {
          const size = s.size || this.state.size || '';
          const src = s.colour ? this.colourImage(s.colour, 160) : '';
          const label = s.colour ? `Pair ${i + 1}: ${s.colour}${size ? `, ${size}` : ''}. Change` : `Pair ${i + 1}: no colour yet. Choose one`;
          return `<button type="button" class="tc-slot${s.colour ? '' : ' is-empty'}" data-tc-slot="${i}" aria-label="${esc(label)}">
            <span class="tc-slot__img" aria-hidden="true">${src ? `<img src="${esc(src)}" alt="" width="64" height="76" loading="lazy">` : '+'}</span>
            <span class="tc-slot__name" aria-hidden="true">${esc(s.colour || 'Add colour')}</span>
            <span class="tc-slot__size${s.size ? ' is-own' : ''}" aria-hidden="true">${esc(size)}</span>
          </button>`;
        }).join('');
        const berr = this.$('[data-tc-bundle-error]');
        berr.hidden = !missing;
        berr.textContent = missing ? `${missing} of ${slots.length} pairs still need a colour. Tap an empty pair to choose.` : '';
      }

      /* price */
      this.$('[data-tc-compare]').hidden = !(p.save > 0);
      this.$('[data-tc-compare-value]').textContent = m(p.compare);
      this.$('[data-tc-now]').textContent = m(p.price);
      const each = this.$('[data-tc-each]');
      each.hidden = !(p.qty > 1);
      each.textContent = `${m(p.each)} each`;
      const save = this.$('[data-tc-save]');
      save.hidden = !(p.save > 0);
      save.textContent = `You save ${m(p.save)}`;
      this.$('[data-tc-live]').textContent = p.qty > 1
        ? `${p.label}: ${m(p.price)}, ${m(p.each)} each, you save ${m(p.save)}. Regular price ${m(p.compare)}.`
        : `${m(p.price)}.`;
      this.renderShipping(p);
      this.renderSticky(p, pack, slots);

      /* call to action */
      const btn = this.$('[data-tc-atc]');
      if (btn.getAttribute('aria-busy') === 'true') return;
      const err = this.$('[data-tc-atc-error]');
      let label = p.qty > 1 ? `${c.atcLabel} - ${p.label}` : c.atcLabel;
      if (this.edit) label = p.qty > 1 ? `Update bag - ${p.label}` : 'Update bag';
      if (this.quick && c.sizeIndex > -1 && !this.state.size) label = 'Select a size';
      let blocked = false;
      if (pack && missing) {
        blocked = true;
        label = `Choose ${missing} More Colour${missing > 1 ? 's' : ''}`;
        this.showError(err, `${missing} of ${slots.length} pairs still need a colour.`);
      } else if (!pack) {
        const v = this.variant();
        if (v && !v.available) { blocked = true; label = 'Sold out'; }
        if (err.dataset.kind === 'underfilled') this.showError(err, '');
      } else if (err.dataset.kind === 'underfilled') {
        this.showError(err, '');
      }
      if (pack && missing) err.dataset.kind = 'underfilled'; else if (err.dataset.kind === 'underfilled') delete err.dataset.kind;
      btn.setAttribute('aria-disabled', String(blocked));
      btn.textContent = label;
      if (this.sticky) {
        const sb = this.sticky.querySelector('[data-tc-sticky-atc]');
        sb.setAttribute('aria-disabled', String(blocked));
        sb.textContent = pack && missing ? `Choose ${missing} more` : (blocked ? label : c.atcLabel);
      }
    }

    showError(el, text) {
      el.textContent = text;
      el.hidden = !text;
      if (!text) delete el.dataset.kind;
    }

    /* ---- add to bag ---- */
    async add() {
      const c = this.cfg;
      const btn = this.$('[data-tc-atc]');
      const err = this.$('[data-tc-atc-error]');
      if (btn.getAttribute('aria-busy') === 'true') return;

      const pack = this.isPack();
      const slots = pack ? this.effectiveSlots() : [];
      if (pack && slots.some((s) => !s.colour)) {
        this.openRow('pack');
        const empty = this.$('.tc-slot.is-empty');
        if (empty) { empty.scrollIntoView({ behavior: 'smooth', block: 'center' }); empty.focus({ preventScroll: true }); }
        return;
      }
      this.showError(err, '');
      if (c.sizeIndex > -1 && !this.state.size) {
        this.openRow('size');
        this.$('[data-tc-size-error]').hidden = false;
        const first = this.$('[data-tc-size]:checked') || this.$('[data-tc-size]');
        this.$('[data-tc-row="size"]').scrollIntoView({ behavior: 'smooth', block: 'center' });
        if (first) first.focus({ preventScroll: true });
        return;
      }

      const p = this.pricing();
      let items;
      if (pack) {
        const byId = new Map();
        for (let i = 0; i < slots.length; i += 1) {
          const s = slots[i];
          const size = s.size || this.state.size;
          const v = this.variantFor(s.colour, size);
          if (!v || !v.available) {
            this.showError(err, `Pair ${i + 1}: ${s.colour}${size && size !== 'n/a' ? ` in ${size}` : ''} is not available. Tap it to choose another.`);
            return;
          }
          byId.set(v.id, (byId.get(v.id) || 0) + 1);
        }
        const presetName = this.state.preset === 'custom' ? 'Custom' : (this.preset(this.state.preset) || {}).name;
        const properties = {
          _celeste_bundle: (this.edit && this.edit.kind === 'pack' && this.edit.bundleId) || `${c.productId}-${Date.now().toString(36)}`,
          Bundle: `${p.label}${presetName ? ` - ${presetName}` : ''}`,
        };
        items = [...byId].map(([id, quantity]) => ({ id, quantity, properties }));
      } else {
        const v = this.variant();
        if (!v) { this.showError(err, 'This combination is not available. Try another colour or size.'); return; }
        if (!v.available) { this.showError(err, 'This size is sold out in this colour.'); return; }
        items = [{ id: v.id, quantity: 1 }];
        if (this.edit && this.edit.kind !== 'pack' && this.edit.lines && this.edit.lines[0]) {
          const old = this.edit.lines[0];
          items[0].quantity = Number(old.qty) || 1;
          const props = Object.fromEntries(Object.entries(old.properties || {}).filter(([k]) => k !== '_celeste_bundle' && k !== 'Bundle'));
          if (Object.keys(props).length) items[0].properties = props;
        }
      }
      if (c.sellingPlan) items.forEach((it) => { it.selling_plan = c.sellingPlan; });

      btn.setAttribute('aria-busy', 'true');
      if (this.sticky) this.sticky.querySelector('[data-tc-sticky-atc]').setAttribute('aria-busy', 'true');
      const edit = this.edit;
      this.setAtcText(edit ? 'Updating...' : 'Adding...');
      const post = async (path, body) => {
        const res = await fetch(`${root}${path}`, {
          method: 'POST',
          headers: { 'Content-Type': 'application/json', Accept: 'application/json' },
          body: JSON.stringify(body),
        });
        const data = await res.json().catch(() => ({}));
        if (!res.ok) throw new Error(data.description || data.message || 'Could not update your bag.');
        return data;
      };
      try {
        let data;
        if (edit) {
          await post('cart/update.js', { updates: Object.fromEntries((edit.keys || []).map((k) => [k, 0])) });
          try {
            data = await post('cart/add.js', { items });
          } catch (addError) {
            const back = (edit.lines || []).map((l) => ({ id: Number(l.variantId), quantity: Number(l.qty) || 1, properties: l.properties || {} }));
            await post('cart/add.js', { items: back }).catch(() => {});
            document.dispatchEvent(new CustomEvent('cart:updated', { bubbles: true, detail: { action: 'restore', source: 'tc-pdp' } }));
            throw addError;
          }
        } else {
          data = await post('cart/add.js', { items });
        }
        const cart = await fetch(`${root}cart.js`, { headers: { Accept: 'application/json' } }).then((r) => r.json()).catch(() => null);
        document.dispatchEvent(new CustomEvent('cart:updated', {
          bubbles: true, detail: { cart, action: edit ? 'edit' : 'add', added: (data && data.items) || items, source: 'tc-pdp' },
        }));
        document.dispatchEvent(new CustomEvent('cart-drawer:open', { bubbles: true }));
        this.setAtcText(edit ? 'Updated' : 'Added');
        if (this.quick) this.dispatchEvent(new CustomEvent('tc:quick-done', { bubbles: true, detail: { action: edit ? 'edit' : 'add' } }));
        setTimeout(() => { this.clearBusy(); this.render(); }, 1400);
      } catch (e) {
        this.clearBusy();
        this.render();
        this.showError(err, e.message);
      }
    }
    clearBusy() {
      this.$('[data-tc-atc]').removeAttribute('aria-busy');
      if (this.sticky) this.sticky.querySelector('[data-tc-sticky-atc]').removeAttribute('aria-busy');
    }
  }
  customElements.define('tc-pdp', TcPdp);

  /* ---------------- dialogs (size guide, trust sheets, pair sheet) ---------------- */
  const sizeGuide = () => document.querySelector('dialog[data-tc-size-guide]');
  document.addEventListener('click', (e) => {
    const opener = e.target.closest('[data-tc-open]');
    if (opener) {
      const id = opener.dataset.tcOpen;
      const d = id === 'size-guide' ? sizeGuide() : document.getElementById(id);
      if (d && typeof d.showModal === 'function' && !d.open) d.showModal();
      return;
    }
    const closer = e.target.closest('[data-tc-close]');
    if (closer) { closer.closest('dialog').close(); return; }
    if (e.target.matches('dialog.tc-sheet')) { e.target.close(); return; }

    const unitBtn = e.target.closest('[data-tc-unit]');
    if (unitBtn) {
      const d = unitBtn.closest('[data-tc-sheet]');
      const unit = unitBtn.dataset.tcUnit;
      d.dataset.unit = unit;
      d.querySelectorAll('[data-tc-unit]').forEach((b) => b.setAttribute('aria-pressed', String(b === unitBtn)));
      d.querySelectorAll('td[data-in]').forEach((td) => { td.textContent = td.dataset[unit] || ''; });
      return;
    }
    const lenBtn = e.target.closest('[data-tc-length]');
    if (lenBtn) {
      const d = lenBtn.closest('[data-tc-sheet]');
      d.querySelectorAll('[data-tc-length]').forEach((b) => b.setAttribute('aria-pressed', String(b === lenBtn)));
      d.querySelectorAll('[data-tc-length-table]').forEach((t) => { t.hidden = t.dataset.tcLengthTable !== lenBtn.dataset.tcLength; });
    }
  });

  /* ---------------- details section: model note follows the colour on screen ---------------- */
  document.addEventListener('tc:colour', (e) => {
    document.querySelectorAll('[data-tc-model-note]').forEach((el) => {
      let notes = {};
      try { notes = JSON.parse(el.dataset.notes || '{}'); } catch (err) { return; }
      const note = notes[e.detail.colour];
      el.hidden = !note;
      if (note) el.textContent = note;
    });
  });

  const ready = (fn) => (document.readyState === 'loading' ? document.addEventListener('DOMContentLoaded', fn) : fn());
  ready(() => {
    /* size-guide links outside the buy box only make sense when the buy box rendered the guide */
    if (!sizeGuide()) document.querySelectorAll('[data-tc-open="size-guide"]').forEach((b) => { b.hidden = true; });

    /* "Style it with": no hand-picked products -> Shopify complementary products -> related products */
    const rails = document.querySelectorAll('[data-tc-recs][data-url]:not([data-loaded])');
    if (!rails.length) return;
    const load = async (el) => {
      el.dataset.loaded = 'true';
      const get = async (intent) => {
        const res = await fetch(`${el.dataset.url}&intent=${intent}`, { headers: { Accept: 'text/html' } });
        if (!res.ok) return null;
        const doc = new DOMParser().parseFromString(await res.text(), 'text/html');
        const fresh = doc.querySelector('[data-tc-recs]');
        return fresh && fresh.querySelector('.tc-card') ? fresh : null;
      };
      let fresh = null;
      try {
        fresh = (await get('complementary')) || (await get('related'));
      } catch (err) {
        fresh = null;
      }
      if (fresh) {
        el.innerHTML = fresh.innerHTML;
        el.dataset.source = fresh.dataset.source || '';
        el.hidden = false;
      }
      el.dataset.state = fresh ? 'filled' : 'empty';
    };
    const idle = window.requestIdleCallback ? (fn) => window.requestIdleCallback(fn, { timeout: 2000 }) : (fn) => setTimeout(fn, 200);
    rails.forEach((el) => idle(() => load(el)));
  });
})();
