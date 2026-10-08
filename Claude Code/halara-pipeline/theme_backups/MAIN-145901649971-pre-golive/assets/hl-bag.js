/**
 * hl-bag.js: <hl-bag> for sections/hl-bag.liquid (Halara-style full-page bag, /cart?view=halara).
 * Mutations go through the Ajax Cart API one at a time. After each one the section is re-rendered
 * (Section Rendering API on /cart?view=halara, falling back to the full page) and `cart:updated {cart}` is emitted,
 * so header counts elsewhere stay in sync. While a call runs, a transparent layer blocks every tap.
 * UI: stepper (−/＋), delete confirm, change-variant sheet (mobile) / modal (desktop), price-details sheet (mobile),
 * Customer Support sheet, trust rotator, "More To Love" arrows (desktop). The header is snippets/hl-header.liquid.
 */
(() => {
  if (customElements.get('hl-bag')) return;

  const money = (cents, format) => {
    const value = (cents / 100).toFixed(2);
    const withCommas = value.replace(/\B(?=(\d{3})+(?!\d))/g, ',');
    const out = (format || '${{amount}}').replace(/\{\{\s*(\w+)\s*\}\}/, (m, key) =>
      key === 'amount_no_decimals' ? withCommas.split('.')[0] : key === 'amount_with_comma_separator' ? withCommas.replace('.', ',') : withCommas);
    // Round 8: one money rule across the bag. Liquid prints money_without_trailing_zeros, so the change-variant
    // sheet must not read "$45.00" behind a row that reads "$45".
    return out.replace(/([.,])00(?=\D*$)/, '');
  };
  const esc = (s) => String(s == null ? '' : s).replace(/[&<>"']/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
  const desktop = matchMedia('(min-width: 990px)');
  const chevron = (w, h) => `<svg width="${w}" height="${h}" viewBox="0 0 8 13" aria-hidden="true"><path d="m1 1 5.5 5.5L1 12" fill="none" stroke="currentColor" stroke-width="1.4"/></svg>`;

  class HlBag extends HTMLElement {
    connectedCallback() {
      if (this.ready) return;
      this.ready = true;
      this.queue = Promise.resolve();
      this.readConfig();
      this.addEventListener('click', (e) => this.onClick(e));
      this.addEventListener('change', (e) => { if (e.target.matches('[data-hl-protection]')) this.toggleProtection(e.target); });
      this.addEventListener('pointerdown', (e) => { if (e.target.closest('.hl-trust')) this.stopTrust(); });
      document.addEventListener('keydown', (e) => { if (e.key === 'Escape') this.closeAll(); });
      this.bindView();
      this.pendingRemove = null;
      // Round 12: neither helper releases the first-paint lock itself any more. autoProtect()'s old release fired
      // on EVERY page load once the add-on was retired (the id is always empty now), which would unmask a pre-gift
      // bag while the award mutation was still in flight. Whoever queues work owns the lock; nobody queues, we drop it.
      const queued = [this.autoProtect(), this.applyCartSet()].filter(Boolean).length > 0;
      if (!queued && !this.dataset.hlCode) this.classList.remove('is-loading', 'is-booting');
      this.bootCode();
      // Round 7: last-resort release of the first-paint lock (a strip that never returns, or a script that stalls).
      // Round 8: last-resort release of the first-paint loader. The money underneath is already code-free.
      setTimeout(() => { this.codePending = false; this.classList.remove('is-booting'); if (!this.busy) this.classList.remove('is-loading'); }, 8000);
    }

    // Everything that has to be wired again after a re-render.
    bindView() {
      this.startTrust();
      this.bindRecs();
    }

    // Same default as gs-cart-drawer: shipping protection joins the first item unless the shopper switched it off.
    // Round 12: returns whether it queued anything instead of releasing the first-paint lock (see connectedCallback).
    autoProtect() {
      const id = Number(this.dataset.protectionAuto || 0);
      if (!id || this.autoProtected) return false;
      this.autoProtected = true;
      this.enqueue(() => this.post('/cart/add.js', { items: [{ id, quantity: 1 }] }));
      return true;
    }

    // Round 12 - apply the server's DESIRED CART STATE, once.
    //   data-hl-cart-set  "<variantId>:<qty>,..."  the quantity each variant must end up at
    //   data-hl-cart-add  "<variantId>"            that variant is not in the cart yet, so it is ADDED
    // Liquid computes both and leaves them empty when the cart is already right, so re-running this is a no-op.
    // Keyed on VARIANT ids, never on line keys: a key changes on every mutation, which is what made the old
    // add/remove/trim path fail silently after one re-render. One award, one trim, one drop and the sweep of the
    // retired non-shipping add-on are all the same single call, so there is no ordering to get wrong.
    // cartSetBusy only keeps two mutations off the queue at once; the EMPTY attribute is the ordinary reason
    // nothing is queued, and enqueue() runs onDone AFTER rerender(), so the nested call here is already blocked.
    applyCartSet() {
      const spec = (this.dataset.hlCartSet || '').trim();
      if (!spec || this.cartSetBusy) return false;
      const updates = {};
      spec.split(',').forEach((p) => {
        const [id, q] = p.split(':');
        if (id && id.trim()) updates[id.trim()] = Number(q) || 0;
      });
      if (!Object.keys(updates).length) return false;
      const add = Number(this.dataset.hlCartAdd || 0);
      this.cartSetBusy = true;
      this.enqueue(async () => {
        if (add) await this.post('/cart/add.js', { items: [{ id: add, quantity: 1 }] });
        const rest = {};
        Object.keys(updates).forEach((k) => { if (Number(k) !== add) rest[k] = updates[k]; });
        if (Object.keys(rest).length) await this.post('/cart/update.js', { updates: rest });
      }, () => { this.cartSetBusy = false; },
         (err) => { this.cartSetBusy = false; this.toast(err.message); });
      return true;
    }

    readConfig() {
      const el = this.querySelector('[data-hl-bag-config]');
      try { this.cfg = JSON.parse(el.textContent); } catch (e) { this.cfg = { strings: {} }; }
    }

    /* ---------------- events ---------------- */
    onClick(e) {
      const t = e.target;
      const q = (sel) => t.closest(sel);
      let el;
      if (this.busy && q('.hl-foot, .hl-groups')) { e.preventDefault(); return undefined; }
      if (q('[data-hl-details-toggle]')) return this.toggleDetails();
      if (q('[data-hl-mask]')) return this.toggleDetails(false);
      if ((el = q('[data-hl-qty]'))) {
        if (el.getAttribute('aria-disabled') === 'true') return undefined;
        const line = el.closest('[data-hl-line]');
        return this.changeQty(line, Number(line.dataset.qty) + Number(el.dataset.hlQty));
      }
      if ((el = q('[data-hl-remove]'))) return this.askRemove(el.closest('[data-hl-line]'), el);
      if ((el = q('[data-hl-remove-now]'))) return this.changeQty(el.closest('[data-hl-line]'), 0);
      if (q('[data-hl-confirm-cancel]')) return this.closeConfirm();
      if (q('[data-hl-confirm-ok]')) { const line = this.pendingRemove; this.closeConfirm(); return line && this.changeQty(line, 0); }
      if ((el = q('[data-hl-change]'))) return this.openVariantSheet(el.closest('[data-hl-line]'), el);
      if (q('[data-hl-sheet-close]')) return this.closeSheet();
      if ((el = q('[data-hl-opt-value]'))) return this.pickOption(el);
      if (q('[data-hl-sheet-update]')) return this.applyVariant();
      if ((el = q('[data-hl-support-open]'))) return this.openSupport(el);
      if (q('[data-hl-support-close]')) return this.closeSupport();
      if ((el = q('[data-hl-recs-nav]'))) return this.scrollRecs(Number(el.dataset.hlRecsNav));
      return undefined;
    }

    closeAll() {
      this.toggleDetails(false);
      this.closeSheet();
      this.closeConfirm();
      this.closeSupport();
    }

    lockScroll(on) { document.documentElement.classList.toggle('hl-lock', on); }

    /* ---------------- price details (mobile sheet; always open on desktop) ---------------- */
    toggleDetails(force) {
      if (desktop.matches) return;
      const d = this.querySelector('[data-hl-details]');
      if (!d) return;
      const open = typeof force === 'boolean' ? force : d.hidden;
      if (!open && d.hidden) return;
      d.hidden = !open;
      const mask = this.querySelector('[data-hl-mask]');
      if (mask) mask.hidden = !open;
      this.querySelector('[data-hl-foot]')?.classList.toggle('is-open', open);
      this.querySelectorAll('.hl-foot__subtotal').forEach((b) => b.setAttribute('aria-expanded', String(open)));
      this.lockScroll(open);
    }

    /* ---------------- Customer Support sheet ---------------- */
    openSupport(opener) {
      const m = this.querySelector('[data-hl-support]');
      if (!m) return;
      this.supportOpener = opener;
      m.hidden = false;
      this.lockScroll(true);
      m.querySelector('.hl-support__close')?.focus();
    }

    closeSupport() {
      const m = this.querySelector('[data-hl-support]');
      if (!m || m.hidden) return;
      m.hidden = true;
      this.lockScroll(false);
      if (this.supportOpener && document.contains(this.supportOpener)) this.supportOpener.focus();
    }

    /* ---------------- delete confirm ---------------- */
    askRemove(line, opener) {
      this.pendingRemove = line;
      this.opener = opener;
      const c = this.querySelector('[data-hl-confirm]');
      c.hidden = false;
      this.lockScroll(true);
      c.querySelector('[data-hl-confirm-cancel]').focus();
    }

    closeConfirm() {
      const c = this.querySelector('[data-hl-confirm]');
      if (!c || c.hidden) return;
      c.hidden = true;
      this.pendingRemove = null;
      this.lockScroll(false);
      if (this.opener && document.contains(this.opener)) this.opener.focus();
    }

    /* ---------------- variant sheet ---------------- */
    openVariantSheet(line, opener) {
      const dataEl = line.querySelector('[data-hl-line-product]');
      if (!dataEl) return;
      let p;
      try { p = JSON.parse(dataEl.textContent); } catch (e) { return; }
      this.sheet = { line, product: p, opener };
      const current = p.variants.find((v) => v.id === p.current) || p.variants[0];
      this.sheet.selected = current.options.slice();
      this.renderSheet();
      const sheet = this.querySelector('[data-hl-variant-sheet]');
      sheet.hidden = false;
      this.lockScroll(true);
      requestAnimationFrame(() => sheet.classList.add('is-open'));
      sheet.querySelector('.hl-sheet__close')?.focus();
    }

    matchVariant() {
      const { product, selected } = this.sheet;
      return product.variants.find((v) => v.options.every((o, i) => o === selected[i]));
    }

    optionAvailable(index, value) {
      const { product, selected } = this.sheet;
      return product.variants.some((v) => v.available && v.options[index] === value
        && v.options.every((o, i) => i === index || i > index || o === selected[i]));
    }

    renderSheet() {
      const { product: p, selected } = this.sheet;
      const s = this.cfg.strings || {};
      const v = this.matchVariant();
      const img = (v && v.image) || p.image;
      const price = v ? v.price : null;
      const compare = v && v.compare > v.price ? v.compare : 0;
      const colorIdx = p.options.findIndex((o) => /^colou?r$/i.test(o.name));
      const html = [];
      html.push('<button type="button" class="hl-sheet__close" data-hl-sheet-close aria-label="Close"><svg width="14" height="14" viewBox="0 0 14 14" aria-hidden="true"><path d="m1 1 12 12M13 1 1 13" stroke="currentColor" stroke-width="1.3"/></svg></button>');
      html.push('<div class="hl-vs">');
      html.push(img ? `<img class="hl-vs__img" src="${esc(img)}" alt="">` : '<span class="hl-vs__img"></span>');
      html.push(`<div class="hl-vs__meta"><p class="hl-vs__title">${esc(p.title)}</p>`);
      if (p.offer) html.push(`<a class="hl-vs__offer" href="${esc(p.offerUrl || '#')}"><span>${esc(p.offer)}</span><svg width="10" height="10" viewBox="0 0 10 10" aria-hidden="true"><path d="m3 1 4 4-4 4" fill="none" stroke="currentColor" stroke-width="1.3"/></svg></a>`);
      html.push(`<p class="hl-vs__price">${price === 0 ? `<b>${esc(s.free || 'Free')}</b>` : (price != null ? `<b>${esc(money(price, this.cfg.moneyFormat))}</b>` : '')}${compare ? `<s>${esc(money(compare, this.cfg.moneyFormat))}</s>` : ''}</p></div>`);
      html.push('<div class="hl-vs__scroll">');
      p.options.forEach((opt, i) => {
        const isColor = i === colorIdx;
        const name = /^size$/i.test(opt.name) ? `${opt.name}${s.sizeSuffix || ''}` : opt.name;
        html.push(`<div class="hl-vs__opt"><div class="hl-vs__opt-head"><span class="hl-vs__opt-name">${esc(name)}</span><span class="hl-vs__opt-val">${esc(selected[i])}</span>`);
        if (isColor) html.push(`<a class="hl-vs__details" href="${esc(p.url)}">${esc(s.details || 'Details')}${chevron(7, 12)}</a>`);
        html.push(`</div><div class="hl-vs__values${isColor ? ' is-color' : ''}" role="radiogroup" aria-label="${esc(opt.name)}">`);
        opt.values.forEach((val) => {
          const on = selected[i] === val.value;
          const avail = this.optionAvailable(i, val.value);
          if (isColor) {
            const style = val.image ? `background-image:url('${esc(val.image)}')` : val.color ? `background-color:${esc(val.color)}` : '';
            html.push(`<button type="button" role="radio" aria-checked="${on}" aria-label="${esc(val.value)}" class="hl-vs__swatch${on ? ' is-on' : ''}${avail ? '' : ' is-na'}" data-hl-opt-value="${esc(val.value)}" data-index="${i}"><span style="${style}"></span></button>`);
          } else {
            html.push(`<button type="button" role="radio" aria-checked="${on}" class="hl-vs__btn${on ? ' is-on' : ''}${avail ? '' : ' is-na'}" data-hl-opt-value="${esc(val.value)}" data-index="${i}">${esc(val.value)}</button>`);
          }
        });
        html.push('</div></div>');
      });
      html.push('</div>');
      const can = v && v.available;
      html.push(`<div class="hl-vs__bar"><button type="button" class="hl-vs__update" data-hl-sheet-update${can ? '' : ' disabled'}>${esc(can ? (s.update || 'UPDATE') : (s.soldOut || 'Sold out'))}</button>`);
      html.push('<p class="hl-vs__msg" role="alert" data-hl-sheet-msg></p></div>');
      html.push('</div>');
      this.querySelector('[data-hl-sheet-panel]').innerHTML = html.join('');
    }

    pickOption(btn) {
      if (!this.sheet) return;
      const i = Number(btn.dataset.index);
      this.sheet.selected[i] = btn.dataset.hlOptValue;
      // Keep the selection valid: if no variant matches, choose the first available one with this value.
      if (!this.matchVariant()) {
        const alt = this.sheet.product.variants.find((v) => v.options[i] === btn.dataset.hlOptValue && v.available)
          || this.sheet.product.variants.find((v) => v.options[i] === btn.dataset.hlOptValue);
        if (alt) this.sheet.selected = alt.options.slice();
      }
      const scroller = this.querySelector('.hl-vs__scroll');
      const top = scroller ? scroller.scrollTop : 0;
      this.renderSheet();
      const next = this.querySelector('.hl-vs__scroll');
      if (next) next.scrollTop = top;
      this.querySelector(`[data-hl-opt-value="${CSS.escape(btn.dataset.hlOptValue)}"][data-index="${i}"]`)?.focus({ preventScroll: true });
    }

    applyVariant() {
      const { line, product } = this.sheet;
      const v = this.matchVariant();
      if (!v || !v.available) return;
      if (v.id === product.current) { this.closeSheet(); return; }
      const btn = this.querySelector('[data-hl-sheet-update]');
      btn.disabled = true;
      const props = product.properties && typeof product.properties === 'object' && !Array.isArray(product.properties) ? product.properties : {};
      this.enqueue(async () => {
        // Add the new variant first so the shopper never loses the item if the second call fails.
        await this.post('/cart/add.js', { items: [{ id: v.id, quantity: product.quantity, properties: props }] });
        // Re-read for a fresh key, exactly as toggleProtection does: a stale key here would 422 AFTER the add landed
        // and leave the shopper with both variants in the bag.
        const cart = await fetch('/cart.js', { headers: { Accept: 'application/json' } }).then((r) => r.json());
        const old = (cart.items || []).find((i) => i.key === line.dataset.key)
          || (cart.items || []).find((i) => String(i.variant_id) === String(line.dataset.variantId));
        await this.post('/cart/change.js', { id: (old && old.key) || line.dataset.key, quantity: 0 });
      }, () => this.closeSheet(), (err) => {
        const msg = this.querySelector('[data-hl-sheet-msg]');
        if (msg) msg.textContent = err.message || this.cfg.strings.error;
        const b = this.querySelector('[data-hl-sheet-update]');
        if (b) b.disabled = false;
      });
    }

    closeSheet() {
      const sheet = this.querySelector('[data-hl-variant-sheet]');
      if (!sheet || sheet.hidden) return;
      sheet.classList.remove('is-open');
      sheet.hidden = true;
      this.lockScroll(false);
      const opener = this.sheet && this.sheet.opener;
      this.sheet = null;
      if (opener && document.contains(opener)) opener.focus();
    }

    /* ---------------- cart mutations ---------------- */
    changeQty(line, qty) {
      if (!line) return;
      const max = line.dataset.max;
      if (max !== '' && max != null && qty > Number(max)) {
        this.toast((this.cfg.strings.maxQty || '').replace('[amount]', max));
        return;
      }
      if (qty < 0 || qty === Number(line.dataset.qty)) return;
      line.classList.add('is-busy');
      // A line's key is rewritten when a code is applied or removed, so the key can go stale for exactly one render.
      // The key is still the identifier - a stale key 422s and nothing happens. A stale line NUMBER would silently
      // change someone else's line, so the index is never sent: on a failure the line is re-found by variant.
      const want = String(line.dataset.variantId || '');
      this.enqueue(async () => {
        try {
          await this.post('/cart/change.js', { id: line.dataset.key, quantity: qty });
        } catch (err) {
          const cart = await fetch('/cart.js', { headers: { Accept: 'application/json' } }).then((r) => r.json()).catch(() => null);
          const fresh = cart && (cart.items || []).find((i) => String(i.variant_id) === want);
          if (!fresh) throw err;
          await this.post('/cart/change.js', { id: fresh.key, quantity: qty });
        }
      }, null, (err) => { line.classList.remove('is-busy'); this.toast(err.message); });
    }

    async post(url, body, signal) {
      const res = await fetch(url, { method: 'POST', headers: { 'Content-Type': 'application/json', Accept: 'application/json' }, body: JSON.stringify(body), signal });
      const data = await res.json().catch(() => ({}));
      if (!res.ok || data.status) throw new Error(data.description || data.message || this.cfg.strings.error);
      return data;
    }

    enqueue(task, onDone, onError) {
      this.queue = this.queue.then(async () => {
        this.busy = true;
        this.classList.add('is-loading');
        try {
          await task();
          await this.rerender();
          if (onDone) onDone();
        } catch (err) {
          if (onError) onError(err); else this.toast(err.message);
          await this.rerender().catch(() => {});
        } finally {
          this.busy = false;
          this.classList.remove('is-loading');
          // is-booting (money hidden) is kept only while the FIRST strip attempt is still queued behind this task
          if (!this.codePending) this.classList.remove('is-booting');
        }
      });
      return this.queue;
    }

    async rerender() {
      const id = this.cfg.sectionId;
      const base = `${this.cfg.cartUrl}?view=${encodeURIComponent(this.cfg.view)}`;
      let html = '';
      let throttled = false;
      try {
        let r = await fetch(`${base}&sections=${encodeURIComponent(id)}`, { headers: { Accept: 'application/json' } });
        if (r.status === 429) {
          // Round 8: a full-page GET would be throttled too. Wait once, then retry the cheap call.
          throttled = true;
          await new Promise((done) => setTimeout(done, 20000));
          r = await fetch(`${base}&sections=${encodeURIComponent(id)}`, { headers: { Accept: 'application/json' } });
        }
        const json = await r.json();
        html = json[id] || '';
      } catch (e) { html = ''; }
      if (!html && !throttled) {
        const r = await fetch(base);
        html = await r.text();
      }
      if (!html) { this.setAttribute('data-hl-stale', '1'); throw new Error(this.cfg.strings.error); }
      const doc = new DOMParser().parseFromString(html, 'text/html');
      const fresh = doc.querySelector('[data-hl-bag-root]');
      if (!fresh) throw new Error(this.cfg.strings.error);
      const scrollY = window.scrollY;
      const recsX = this.querySelector('[data-hl-recs-track]')?.scrollLeft || 0;
      const focusSel = this.focusSelector();
      const sheetOpen = this.querySelector('[data-hl-variant-sheet]') && !this.querySelector('[data-hl-variant-sheet]').hidden;
      const detailsOpen = !desktop.matches && !!this.querySelector('[data-hl-details]') && !this.querySelector('[data-hl-details]').hidden;
      this.removeAttribute('data-hl-stale');
      this.innerHTML = fresh.innerHTML;
      this.classList.toggle('is-empty', fresh.classList.contains('is-empty'));
      this.dataset.protectionAuto = fresh.dataset.protectionAuto || '';
      // Round 12 - THE most dangerous line in this feature. rerender() replaces innerHTML ONLY: attributes on
      // <hl-bag> itself are not copied from the fresh document. Anything the server stamps here goes permanently
      // stale after the first mutation while still looking correct on first paint, so the gift would be awarded
      // once and then never trimmed, dropped or swept again. Re-sync every server-computed attribute.
      this.dataset.hlCartSet = fresh.dataset.hlCartSet || '';
      this.dataset.hlCartAdd = fresh.dataset.hlCartAdd || '';
      this.dataset.hlGiftProduct = fresh.dataset.hlGiftProduct || '';
      this.classList.toggle('is-gift-pending', fresh.classList.contains('is-gift-pending'));
      this.dataset.hlCode = fresh.dataset.hlCode || '';
      this.readConfig();
      window.scrollTo(0, scrollY);
      const track = this.querySelector('[data-hl-recs-track]');
      if (track) track.scrollLeft = recsX;
      if (focusSel) this.querySelector(focusSel)?.focus({ preventScroll: true });
      if (sheetOpen) { this.sheet = null; this.lockScroll(false); }
      if (detailsOpen) this.toggleDetails(true);
      this.bindView();
      // Round 12: the server has just recomputed cart_set from the real cart, so this is where a second pass
      // happens (a sweep that uncovered an award, a normalisation after a multi-add). It is a no-op in the
      // ordinary case because the attribute is empty; if a mutation is still in flight, cartSetBusy blocks it,
      // and enqueue() clears that flag BEFORE its own rerender() on the error path, which makes that a retry.
      this.applyCartSet();
      this.bootCode();
      this.announce();
      const cart = await fetch('/cart.js').then((r) => r.json()).catch(() => null);
      if (cart) {
        document.dispatchEvent(new CustomEvent('cart:updated', { detail: { cart, source: 'hl-bag' } }));
      }
    }

    /* Round 9 (a11y): every mutation replaces the whole bag, so the new total was silent for a screen reader -
       a live region INSIDE the swapped subtree is destroyed and re-created, which browsers do not announce. This
       one lives on <body>, outside the swap, and is written after each re-render. The checkout step already had
       one (sections/hl-checkout.liquid [data-hl-live]); the two surfaces now behave the same way. */
    announce() {
      if (this.classList.contains('is-booting')) return;   // first paint is not a change
      let live = document.getElementById('hl-bag-live');
      if (!live) {
        live = document.createElement('p');
        live.id = 'hl-bag-live';
        live.className = 'hl-vh';
        live.setAttribute('role', 'status');
        live.setAttribute('aria-live', 'polite');
        document.body.appendChild(live);
      }
      const txt = (sel) => { const e = this.querySelector(sel); return e ? e.textContent.trim() : ''; };
      const label = txt('.hl-foot__subtotal span').replace(/\s*:\s*$/, '');
      const amount = txt('[data-hl-bag-amount]');
      const saved = txt('[data-hl-bag-saved]');
      const savedLabel = txt('.hl-foot__saved > span:first-child').replace(/\s*:\s*$/, '');
      const lead = (this.cfg && this.cfg.strings && this.cfg.strings.bagUpdated) || '';
      live.textContent = [lead, amount ? `${label} ${amount}.` : '', saved ? `${savedLabel} ${saved}.` : ''].filter(Boolean).join(' ');
    }

    focusSelector() {
      const a = document.activeElement;
      if (!a || !this.contains(a)) return null;
      const line = a.closest('[data-hl-line]');
      if (line && a.dataset.hlQty) return `[data-hl-line][data-key="${CSS.escape(line.dataset.key)}"] [data-hl-qty="${a.dataset.hlQty}"]`;
      return null;
    }

    toast(text) {
      const t = this.querySelector('[data-hl-toast]');
      if (!t || !text) return;
      t.textContent = text;
      t.hidden = false;
      clearTimeout(this.toastTimer);
      this.toastTimer = setTimeout(() => { t.hidden = true; }, 2000);
    }

    /* ---------------- discount codes never affect the bag: stash in _hl_code, strip, re-render (round 7) ---------------- */
    bootCode() {
      // Round 11 (2026-09-22) (codes case 4): sections/hl-bag.liquid can only build data-hl-code from the discount
      // applications Shopify APPLIED. A refused code - WELCOME15 on a three-item bag, where the automatic
      // "Buy 3, Save 20%" wins - leaves the attribute empty, so this method used to return on its first line: the
      // code was never stripped, never parked, and rode to the checkout step and on to Shopify. The bag now asks
      // /cart.js itself (probeCode below) and treats ANY code the cart is carrying, applicable or not, as a code
      // to strip and park, through exactly the stripCode() path an applied code already took.
      const codes = (this.dataset.hlCode || '').trim() || (this.codeFound || '');
      if (!codes) { this.codeTries = 0; this.probeCode(); return; }
      if (this.codeBusy || (this.codeTries || 0) >= 3) return;
      const wait = this.codeTries ? 20000 * this.codeTries : 0;
      this.codeBusy = true;
      // Round 8: codePending means "a code is still on the cart and I have tries left", not "first attempt in flight".
      // It only governs the loader now - the figures are code-free in Liquid either way (sections/hl-bag.liquid code_adj).
      this.codePending = true;
      const settle = (retryable, done) => {
        this.codeBusy = false;
        this.codeTries = (this.codeTries || 0) + 1;
        // Round 11 (2026-09-22): a probed code lives in codeFound, not in the attribute, so it is the thing that has
        // to be cleared once the strip has landed (or is not worth retrying) - otherwise every re-render would
        // queue the same strip again. A failure keeps it, which is what gives the probed code the same three tries.
        if (done || retryable === false) this.codeFound = '';
        this.codePending = retryable !== false && this.codeTries < 3
          && !!((this.dataset.hlCode || '').trim() || this.codeFound);
      };
      setTimeout(() => this.enqueue(() => this.stripCode(codes), () => settle(true, true),
        (err) => { settle(err && err.retryable); if (!err || err.retryable !== false) this.toast(err.message); }), wait);
    }

    // Round 11 (2026-09-22): one /cart.js read per page view, the only way the bag can learn it is carrying a code
    // Liquid cannot see. `applicable` is deliberately ignored: a refused code is still a code the shopper would
    // otherwise hand to Shopify's own checkout, and parking it is what lets the step explain it. Silent and
    // cheap - a failed read leaves the bag exactly as Liquid drew it, and the figures under it are code-free
    // either way (sections/hl-bag.liquid code_adj). The 3-try / 12-s abort behaviour is stripCode()'s, unchanged.
    probeCode() {
      if (this.codeProbed) return;
      this.codeProbed = true;
      fetch('/cart.js', { headers: { Accept: 'application/json' }, credentials: 'same-origin' })
        .then((r) => r.json())
        .then((cart) => {
          const found = ((cart && cart.discount_codes) || [])
            .map((d) => String((d && d.code) || '').trim()).filter(Boolean);
          if (!found.length) return;
          this.codeFound = found.join(',');
          this.bootCode();
        })
        .catch(() => {});
    }

    // Stash first (a throttled strip never loses the code), then strip, then the caller re-renders (fresh keys).
    async stripCode(codes) {
      const signal = HlBag.timeout(12000);
      try {
        const cart = await fetch('/cart.js', { headers: { Accept: 'application/json' }, signal }).then((r) => r.json());
        if (!cart || !cart.token) throw new Error(this.cfg.strings.error);
        const seen = [];
        const add = (c) => { const v = String(c || '').trim(); if (v && !seen.some((h) => h.toLowerCase() === v.toLowerCase())) seen.push(v); };
        String((cart.attributes || {})._hl_code || '').split(',').forEach(add);
        codes.split(',').forEach(add);
        (cart.discount_codes || []).forEach((d) => add(d && d.code));   // refused codes too: Liquid cannot see them
        // Round 10: a code the shopper took OFF on the checkout step is listed in _hl_code_off. It is still
        // stripped from the cart here - a /discount cookie can re-attach it at any time - but it is never parked
        // again, so the step does not re-apply it and the shopper's removal survives the hop back and forward.
        const off = String((cart.attributes || {})._hl_code_off || '').split(',').map((v) => v.trim().toLowerCase()).filter(Boolean);
        const keep = seen.filter((v) => off.indexOf(v.toLowerCase()) === -1);
        await this.post('/cart/update.js', { attributes: { _hl_code: keep.join(',') } }, signal);
        const res = await fetch(`/api/${this.cfg.apiVersion || '2026-07'}/graphql.json`, { method: 'POST', headers: { 'Content-Type': 'application/json' }, signal,
          body: JSON.stringify({ query: 'mutation($id: ID!) { cartDiscountCodesUpdate(cartId: $id, discountCodes: []) { cart { id } userErrors { message } } }',
            variables: { id: `gid://shopify/Cart/${cart.token}` } }) });
        const json = await res.json().catch(() => null);
        const out = json && json.data && json.data.cartDiscountCodesUpdate;
        // Round 8: cartDiscountCodesUpdate answers { cart: null, userErrors: [] } for an unknown or expired cart id
        // (an api_version drift, a cart-id form mismatch). That is a FAILURE, not a quiet success.
        if (!res.ok || !out || !out.cart || (out.userErrors && out.userErrors.length)) {
          const e = new Error(this.cfg.strings.error);
          e.status = res.status;
          e.detail = out && out.userErrors && out.userErrors.length ? out.userErrors.map((u) => u.message).join('; ')
            : (out && !out.cart ? 'cart not found' : 'http ' + res.status);
          throw e;
        }
        // and confirm against the cart itself: the only proof that matters
        const after = await fetch('/cart.js', { headers: { Accept: 'application/json' }, signal }).then((r) => r.json()).catch(() => null);
        if (after && Array.isArray(after.discount_codes) && after.discount_codes.length) {
          const e = new Error(this.cfg.strings.error);
          e.detail = 'code still on cart';
          e.retryable = true;
          throw e;
        }
      } catch (err) {
        const e = new Error(this.cfg.strings.error);   // never a browser AbortError string in the toast
        e.status = err && err.status;
        e.detail = (err && (err.detail || err.name || err.message)) || 'error';
        e.retryable = err && err.retryable !== undefined ? err.retryable
          : (e.status === 429 || e.detail === 'AbortError' || e.detail === 'TimeoutError' || e.detail === 'TypeError');
        this.setAttribute('data-hl-code-why', String(e.detail).slice(0, 60));
        throw e;
      }
    }

    static timeout(ms) {
      if (typeof AbortSignal !== 'undefined' && AbortSignal.timeout) return AbortSignal.timeout(ms);
      const c = new AbortController(); setTimeout(() => c.abort(), ms); return c.signal;
    }

    /* ---------------- shipping protection (shared with gs-cart-drawer via the _gs_protection_declined attribute) ---------------- */
    toggleProtection(input) {
      const on = input.checked;
      const variant = Number(input.dataset.variant);
      input.disabled = true;
      // Round 9: re-enable the control whether the mutation lands or not. Until now only a SUCCESSFUL rerender()
      // put a fresh (enabled) checkbox on screen, and rerender swallows its own failure - so a throttled toggle
      // left the shopper charged for protection, looking at a stale total, with a control they could not touch
      // again until they reloaded. Re-queried because rerender() replaces the element.
      const free = () => { const el = this.querySelector('[data-hl-protection]'); if (el) el.disabled = false; };
      this.enqueue(async () => {
        await this.post('/cart/update.js', { attributes: { _gs_protection_declined: on ? '' : '1' } });
        const cart = await fetch('/cart.js').then((r) => r.json());
        const line = cart.items.find((i) => i.variant_id === variant);
        if (on && !line) await this.post('/cart/add.js', { items: [{ id: variant, quantity: 1 }] });
        if (!on && line) await this.post('/cart/change.js', { id: line.key, quantity: 0 });
      }, free, (err) => { free(); this.toast(err.message); });
    }

    /* ---------------- trust rotator (Halara: 3s per message, 300ms slide, stops once touched) ---------------- */
    startTrust() {
      clearInterval(this.trustTimer);
      if (this.trustStopped) return;
      const track = this.querySelector('.hl-trust__track');
      if (!track || track.children.length < 2 || matchMedia('(prefers-reduced-motion: reduce)').matches) return;
      const n = track.children.length;
      this.trustIndex = this.trustIndex || 0;
      track.style.transform = `translateY(${-35 * this.trustIndex}px)`;
      this.trustTimer = setInterval(() => {
        this.trustIndex = (this.trustIndex + 1) % n;
        track.style.transform = `translateY(${-35 * this.trustIndex}px)`;
      }, 3000);
    }

    stopTrust() {
      this.trustStopped = true;
      clearInterval(this.trustTimer);
    }

    /* ---------------- More To Love arrows (desktop) ---------------- */
    bindRecs() {
      const track = this.querySelector('[data-hl-recs-track]');
      if (!track) return;
      const update = () => {
        const prev = this.querySelector('[data-hl-recs-nav="-1"]');
        const next = this.querySelector('[data-hl-recs-nav="1"]');
        if (prev) prev.disabled = track.scrollLeft < 4;
        if (next) next.disabled = track.scrollLeft + track.clientWidth >= track.scrollWidth - 4;
      };
      track.addEventListener('scroll', update, { passive: true });
      update();
    }

    scrollRecs(dir) {
      const track = this.querySelector('[data-hl-recs-track]');
      if (!track) return;
      const card = track.querySelector('.hl-rec');
      const step = card ? card.getBoundingClientRect().width + 10 : track.clientWidth * 0.8;
      track.scrollBy({ left: dir * step * 2, behavior: 'smooth' });
    }
  }

  customElements.define('hl-bag', HlBag);
})();
