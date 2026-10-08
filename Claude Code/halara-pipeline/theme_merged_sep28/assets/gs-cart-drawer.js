/**
 * gs-cart-drawer.js — <gs-cart-drawer> (sections/gs-cart-drawer.liquid), loaded on every page.
 *
 * Opens on: `cart-drawer:open` (theme.js header bag toggle, CartStore.add, gs-purchase/gs-ui add paths), clicks on
 * any link to the cart page (/cart), and window.GsCartDrawer.open().
 * Refreshes on: theme CartStore mutations (it swaps [data-cart-section] itself), and any other `cart:updated` that did
 * not come with a section swap (fetches ?sections=<id>).
 * Own mutations (quantity, remove, undo, discount codes, shipping protection, recommendation adds) go through one
 * promise queue, POST with `sections`, swap the drawer HTML, then emit `cart:updated {cart, action}` so the header
 * count and other listeners stay in sync. Errors never show a success state (reports/12-gaps-2).
 * Focus: moves into the panel on open, Tab is trapped, Escape closes (mobile too), focus returns to the opener.
 */
(() => {
  if (customElements.get('gs-cart-drawer')) return;

  const WISHLIST_KEY = 'gs-wishlist';
  const SNACK_MS = 5000;
  const FOCUSABLE = 'a[href], button:not([disabled]), input:not([disabled]):not([type="hidden"]), select, textarea, [tabindex]:not([tabindex="-1"])';

  const readWishlist = () => {
    try { const v = JSON.parse(localStorage.getItem(WISHLIST_KEY) || '[]'); return Array.isArray(v) ? v.map(String) : []; } catch (e) { return []; }
  };
  const writeWishlist = (list) => {
    try { localStorage.setItem(WISHLIST_KEY, JSON.stringify(list.map((id) => (/^\d+$/.test(id) ? Number(id) : id)))); } catch (e) { /* storage unavailable */ }
  };
  const money = (cents) => {
    const mt = window.MasterTheme;
    let text = '';
    try { text = mt && mt.formatMoney ? mt.formatMoney(cents) : `$${(cents / 100).toFixed(2)}`; } catch (e) { text = `$${(cents / 100).toFixed(2)}`; }
    return String(text).replace(/([.,])00(?=\D*$)/, '');
  };
  const MOBILE_TOP = 52;
  const PLUS = '<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" aria-hidden="true" focusable="false"><path d="M5 12h14M12 5v14"/></svg>';
  const imgUrl = (src, width) => {
    if (!src) return '';
    const url = String(src).startsWith('//') ? `https:${src}` : String(src);
    return `${url}${url.includes('?') ? '&' : '?'}width=${width}`;
  };
  const escapeHtml = (s) => String(s == null ? '' : s).replace(/[&<>"']/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
  const isCartLink = (a) => {
    const href = a.getAttribute('href');
    if (!href || href.startsWith('#')) return false;
    try {
      const url = new URL(href, location.href);
      return url.origin === location.origin && /\/cart\/?$/.test(url.pathname);
    } catch (e) { return false; }
  };

  class GsCartDrawer extends HTMLElement {
    connectedCallback() {
      if (this._init) return;
      this._init = true;
      this.sectionId = this.dataset.sectionId;
      this.root = (this.dataset.root || '/').replace(/\/?$/, '/');
      this.recsCache = new Map();
      // Tag-restricted recommendations: warm the tagged top-up while the page is idle so the drawer opens filled
      const warmTag = (this.dataset.recsOnlyTag || '').trim().toLowerCase();
      if (warmTag) {
        const warm = () => this.tagFill(warmTag, (p) => (p.tags || []).some((t) => String(t).trim().toLowerCase() === warmTag)).catch(() => []);
        if ('requestIdleCallback' in window) requestIdleCallback(warm, { timeout: 3000 }); else setTimeout(warm, 1500);
      }
      this.panel = this.querySelector('[data-gs-cd-panel]');
      this.dialog = this.querySelector('[data-gs-cd-dialog]');
      this.hidden = false;
      this.queue = Promise.resolve();
      this.lastSwap = 0;
      this.tab = 'bag';
      // Escape on a modal <dialog> fires `cancel`; run our animated close instead of the instant native one
      if (this.dialog) this.dialog.addEventListener('cancel', (e) => { e.preventDefault(); if (this.qaOpen) this.closeQuickAdd(); else this.close(); });

      document.addEventListener('cart-drawer:open', () => this.open());
      document.addEventListener('sections:rendered', () => { this.lastSwap = Date.now(); this.afterRender(); });
      document.addEventListener('cart:updated', (e) => this.onCartUpdated(e));
      document.addEventListener('gs:wishlist:change', () => this.syncWishlist());
      window.addEventListener('storage', (e) => { if (e.key === WISHLIST_KEY) this.syncWishlist(); });
      document.addEventListener('click', (e) => this.onDocumentClick(e), true);
      this.addEventListener('click', (e) => this.onClick(e));
      this.addEventListener('change', (e) => this.onChange(e));
      this.addEventListener('submit', (e) => this.onSubmit(e));
      this.addEventListener('input', (e) => { if (e.target.matches('[data-gs-cd-code]')) this.clearCodeError(); });
      this.addEventListener('keydown', (e) => this.onKeydown(e));
      // Escape must work even when focus fell back to <body> (e.g. the focused control was re-rendered)
      document.addEventListener('keydown', (e) => { if (this.isOpen && e.key === 'Escape' && !this.contains(e.target)) { e.preventDefault(); if (this.qaOpen) this.closeQuickAdd(); else this.close(); } });
      this.afterRender();
      this.syncBadge();
    }

    /* ---------------- open / close ---------------- */
    open() {
      if (this.isOpen) { this.refreshIfStale(); return; }
      this.isOpen = true;
      this.opener = document.activeElement;
      this.setTop();
      if (this.dialog && typeof this.dialog.showModal === 'function') {
        if (!this.dialog.open) this.dialog.showModal();
      } else if (this.dialog) {
        this.dialog.setAttribute('open', '');
      }
      if (this.dialog) { this.dialog.scrollTop = 0; this.dialog.scrollLeft = 0; }
      document.documentElement.classList.add('gs-cd-locked');
      requestAnimationFrame(() => requestAnimationFrame(() => this.classList.add('is-open')));
      this.panel.focus({ preventScroll: true });
      this.loadRecs();
      this.updateFooterShadow();
      this.autoProtection();
    }

    close() {
      if (!this.isOpen) return;
      this.isOpen = false;
      this.classList.remove('is-open');
      document.documentElement.classList.remove('gs-cd-locked');
      if (this.qaOpen) this.closeQuickAdd(true);
      const done = () => {
        if (this.isOpen || !this.dialog) return;
        if (typeof this.dialog.close === 'function' && this.dialog.open) this.dialog.close(); else this.dialog.removeAttribute('open');
      };
      const reduced = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
      setTimeout(done, reduced ? 0 : 420);
      if (this.opener && document.contains(this.opener) && typeof this.opener.focus === 'function') this.opener.focus({ preventScroll: true });
      this.opener = null;
    }

    setTop() {
      // Mobile: the reference mini-bag always starts 52px from the top of the viewport (792px tall at 390x844),
      // whatever the scroll position; the desktop panel is full height.
      const top = window.matchMedia('(max-width: 1023px)').matches ? MOBILE_TOP : 0;
      (this.dialog || this).style.setProperty('--cd-top', `${top}px`);
    }

    onKeydown(e) {
      if (!this.isOpen) return;
      if (e.key !== 'Tab') return;
      const scope = this.qaOpen ? this.querySelector('[data-gs-cd-qa-sheet]') : this.panel;
      const items = Array.from(scope.querySelectorAll(FOCUSABLE)).filter((el) => el.offsetParent !== null || el === document.activeElement);
      if (!items.length) { e.preventDefault(); return; }
      const first = items[0];
      const last = items[items.length - 1];
      if (e.shiftKey && (document.activeElement === first || document.activeElement === scope)) { e.preventDefault(); last.focus(); }
      else if (!e.shiftKey && document.activeElement === last) { e.preventDefault(); first.focus(); }
    }

    onDocumentClick(e) {
      if (e.defaultPrevented || e.button !== 0 || e.metaKey || e.ctrlKey || e.shiftKey) return;
      const a = e.target.closest && e.target.closest('a[href]');
      if (!a || this.contains(a) || !isCartLink(a)) return;
      e.preventDefault();
      this.open();
    }

    /* ---------------- rendering ---------------- */
    state() {
      const el = this.querySelector('[data-gs-cd-state]');
      try { return el ? JSON.parse(el.textContent) : {}; } catch (e) { return {}; }
    }

    afterRender() {
      this.showTab(this.tab);
      this.syncWishlist();
      this.syncBadge();
      const scroll = this.querySelector('[data-gs-cd-scroll]');
      if (scroll && !scroll._gsShadow) {
        scroll._gsShadow = true;
        scroll.addEventListener('scroll', () => this.updateFooterShadow(), { passive: true });
      }
      this.updateFooterShadow();
      const footer = this.querySelector('[data-gs-cd-footer]');
      this.style.setProperty('--cd-snack-bottom', `${(footer ? footer.offsetHeight : 0) + 16}px`);
      if (this.isOpen) this.loadRecs();
      this.autoProtection();
    }

    updateFooterShadow() {
      const scroll = this.querySelector('[data-gs-cd-scroll]');
      const footer = this.querySelector('[data-gs-cd-footer]');
      if (!scroll || !footer) return;
      footer.classList.toggle('has-shadow', scroll.scrollTop + scroll.clientHeight < scroll.scrollHeight - 1);
    }

    syncBadge() {
      // The header count excludes the shipping-protection line (it is shown in the summary, not as a bag item).
      const st = this.state();
      if (typeof st.itemCount !== 'number') return;
      document.querySelectorAll('[data-cart-count]').forEach((el) => {
        el.textContent = st.itemCount;
        el.classList.toggle('is-empty', st.itemCount === 0);
      });
      document.querySelectorAll('[data-cart-toggle]').forEach((el) => {
        const tpl = st.itemCount === 1 ? el.dataset.labelOne : el.dataset.labelOther;
        if (tpl) el.setAttribute('aria-label', tpl.replace('[]', String(st.itemCount)));
      });
    }

    swap(html) {
      if (!html) return false;
      const doc = new DOMParser().parseFromString(html, 'text/html');
      const source = doc.querySelector(`[data-cart-section="${this.sectionId}"]`);
      const target = this.querySelector(`[data-cart-section="${this.sectionId}"]`);
      if (!source || !target) return false;
      const scroll = this.querySelector('[data-gs-cd-scroll]');
      const top = scroll ? scroll.scrollTop : 0;
      const hadFocus = this.contains(document.activeElement) || document.activeElement === document.body;
      target.innerHTML = source.innerHTML;
      if (this.isOpen && hadFocus && !this.contains(document.activeElement)) this.panel.focus({ preventScroll: true });
      const next = this.querySelector('[data-gs-cd-scroll]');
      if (next) next.scrollTop = top;
      this.lastSwap = Date.now();
      this.afterRender();
      return true;
    }

    showErrorView(onReload) {
      const scroll = this.querySelector('[data-gs-cd-view="bag"]');
      if (!scroll) return;
      scroll.innerHTML = `<div class="gs-cd__error-view" role="alert"><p>${escapeHtml(this.dataset.labelLoadError || "We're sorry, we could not load your bag at this time. Please try again")}</p><button type="button" class="gs-cd__btn gs-cd__btn--secondary" data-gs-cd-reload>Reload</button></div>`;
      this._reload = onReload;
    }

    async refresh() {
      try {
        const url = new URL(location.href);
        url.hash = '';
        url.searchParams.set('sections', this.sectionId);
        url.searchParams.set('_gscd', String(Date.now()));
        // no Accept: application/json here: on product URLs Shopify would answer with the product JSON instead of the sections
        const res = await fetch(url.toString(), { credentials: 'same-origin' });
        const data = await res.json();
        if (!this.swap(data[this.sectionId])) throw new Error('render');
      } catch (e) {
        this.showErrorView(() => this.refresh());
      }
    }

    refreshIfStale() {
      if (Date.now() - this.lastSwap > 60000) this.refresh();
    }

    onCartUpdated(e) {
      const detail = (e && e.detail) || {};
      if (detail.source === 'gs-cart-drawer') { this.syncBadge(); return; }
      if (detail.action === 'init') { this.syncBadge(); return; }
      // another component (e.g. the Halara bag) changed the cart: the cart attribute is the truth for protection again
      this._declined = undefined;
      // theme CartStore swaps our section before emitting; anything else (apps, cart page) gets a fresh render
      const expected = detail.cart && typeof detail.cart.item_count === 'number' ? detail.cart.item_count : null;
      setTimeout(async () => {
        if (Date.now() - this.lastSwap > 400) await this.refresh(); else this.syncBadge();
        this.ensureCount(expected, 3);
      }, 50);
    }

    /* A render can land out of order (e.g. the theme swaps in a render from another template after ours):
       re-render until the drawer's line count matches the cart. */
    async ensureCount(expected, tries) {
      if (expected === null || tries <= 0) return;
      await new Promise((r) => setTimeout(r, 600));
      // our own later updates (e.g. auto shipping protection) refresh the theme store's cart: prefer that count
      const store = window.MasterTheme && window.MasterTheme.cart && window.MasterTheme.cart.state;
      const target = store && typeof store.item_count === 'number' ? store.item_count : expected;
      const st = this.state();
      if (st && Number(st.rawCount) === target) return;
      await this.refresh();
      this.ensureCount(expected, tries - 1);
    }

    /* ---------------- mutations ---------------- */
    enqueue(task) {
      const run = this.queue.then(task, task);
      this.queue = run.catch(() => {});
      return run;
    }

    async post(path, body, action) {
      this.classList.add('is-busy');
      try {
        const res = await fetch(`${this.root}${path}`, {
          method: 'POST',
          headers: { 'Content-Type': 'application/json', Accept: 'application/json' },
          body: JSON.stringify({ ...body, sections: [this.sectionId], sections_url: location.pathname + location.search }),
        });
        let data = null;
        try { data = await res.json(); } catch (e) { data = null; }
        if (!res.ok || !data || (typeof data.status === 'number' && data.status >= 400)) {
          const err = new Error((data && (data.description || data.message)) || this.dataset.labelError || 'Error');
          err.status = res.status;
          err.description = data && data.description;
          throw err;
        }
        // Cart API section renders ignore ?view= (template previews): fall back to a page-context GET render
        // the page-context fallback render and the cart broadcast run side by side (the fallback is slow)
        if (!data.sections || !this.swap(data.sections[this.sectionId])) await Promise.all([this.refresh(), this.emitCart(action, body)]);
        else await this.emitCart(action, body);
        return data;
      } finally {
        this.classList.remove('is-busy');
      }
    }

    async emitCart(action, extra) {
      let cart = null;
      try { cart = await (await fetch(`${this.root}cart.js`, { headers: { Accept: 'application/json' } })).json(); } catch (e) { cart = null; }
      const store = window.MasterTheme && window.MasterTheme.cart;
      if (store && cart) store.state = cart;
      document.dispatchEvent(new CustomEvent('cart:updated', { detail: { cart, action, source: 'gs-cart-drawer', ...(extra || {}) } }));
      this.syncBadge();
      return cart;
    }

    lineOf(el) { return el.closest('[data-gs-cd-line]'); }

    changeLine(line, quantity) {
      const key = line.dataset.key;
      const before = Number(line.dataset.qty) || 0;
      const max = Number(line.dataset.max) || 10;
      const snap = {
        id: Number(line.dataset.variantId), quantity: before,
        properties: (() => { try { return JSON.parse(line.dataset.properties || '{}'); } catch (e) { return {}; } })(),
        image: line.dataset.image, title: line.dataset.title,
      };
      return this.enqueue(async () => {
        const errorEl = line.querySelector('[data-gs-cd-line-error]');
        if (errorEl) errorEl.textContent = '';
        try {
          await this.post('cart/change.js', { id: key, quantity }, quantity === 0 ? 'remove' : 'change');
          if (quantity === 0) {
            this.snack(this.dataset.labelRemoved, { image: snap.image, action: this.dataset.labelUndo, onAction: () => this.undo(snap) });
          } else if (quantity > before && quantity >= max) {
            this.snack((this.dataset.labelMax || '').replace('[amount]', max), { image: snap.image });
          }
        } catch (err) {
          const fresh = this.querySelector(`[data-key="${CSS.escape(key)}"] [data-gs-cd-line-error]`) || errorEl;
          const message = err.status === 422 ? (err.description || this.dataset.labelStock) : this.dataset.labelError;
          if (fresh) fresh.textContent = message;
          if (err.status === 422) this.snack(this.dataset.labelStock, { image: snap.image });
        }
      });
    }

    undo(snap) {
      return this.enqueue(async () => {
        const item = { id: snap.id, quantity: snap.quantity };
        if (snap.properties && Object.keys(snap.properties).length) item.properties = snap.properties;
        try { await this.post('cart/add.js', { items: [item] }, 'add'); } catch (err) { this.snack(err.description || this.dataset.labelError); }
      });
    }

    addVariant(variantId, button) {
      return this.enqueue(async () => {
        if (button) { button.setAttribute('aria-busy', 'true'); button.dataset.label = button.textContent; button.textContent = this.dataset.labelAdding || 'Adding'; }
        try {
          await this.post('cart/add.js', { items: [{ id: Number(variantId), quantity: 1 }] }, 'add');
        } catch (err) {
          if (button && document.contains(button)) { button.removeAttribute('aria-busy'); button.textContent = button.dataset.label; }
          this.snack(err.status === 422 ? (err.description || this.dataset.labelStock) : this.dataset.labelError);
        }
      });
    }

    /* ---------------- discount codes ---------------- */
    clearCodeError() {
      const err = this.querySelector('[data-gs-cd-code-error]');
      const input = this.querySelector('[data-gs-cd-code]');
      if (err) err.hidden = true;
      if (input) input.removeAttribute('aria-invalid');
    }

    showCodeError(value) {
      const err = this.querySelector('[data-gs-cd-code-error]');
      const input = this.querySelector('[data-gs-cd-code]');
      if (input) { input.value = value; input.setAttribute('aria-invalid', 'true'); }
      if (err) err.hidden = false;
    }

    applyCode(input) {
      const code = input.value.trim();
      if (!code) return Promise.resolve(); // reference: empty submit does nothing, no request
      const current = (this.state().codes || []).filter(Boolean);
      if (current.some((c) => c.toLowerCase() === code.toLowerCase())) { input.value = ''; return Promise.resolve(); }
      const apply = this.querySelector('[data-gs-cd-code-apply]');
      if (apply) apply.setAttribute('aria-busy', 'true');
      input.setAttribute('aria-busy', 'true');
      const before = this.state();
      return this.enqueue(async () => {
        try {
          const data = await this.post('cart/update.js', { discount: [...current, code].join(',') }, 'discount');
          const entry = (data.discount_codes || []).find((c) => String(c.code).toLowerCase() === code.toLowerCase());
          const after = this.state();
          let applied;
          if (entry && typeof entry.applicable === 'boolean') applied = entry.applicable;
          else applied = (after.codes || []).some((c) => c.toLowerCase() === code.toLowerCase()) || after.totalDiscount > before.totalDiscount;
          if (applied) {
            const fresh = this.querySelector('[data-gs-cd-code]');
            if (fresh) fresh.value = '';
          } else {
            // drop the non-applicable code so it does not linger on the cart, keep the message until the input changes
            if (entry) await this.post('cart/update.js', { discount: current.join(',') }, 'discount');
            this.showCodeError(code);
          }
        } catch (err) {
          this.showCodeError(code);
        }
      });
    }

    removeCode(code) {
      const remaining = (this.state().codes || []).filter((c) => c && c.toLowerCase() !== String(code).toLowerCase());
      return this.enqueue(async () => {
        try { await this.post('cart/update.js', { discount: remaining.join(',') }, 'discount'); } catch (err) { this.snack(this.dataset.labelError); }
      });
    }

    /* ---------------- shipping protection ---------------- */
    declinedProtection() {
      // server truth (cart attribute rendered into the section) or the choice made on this page
      if (typeof this._declined === 'boolean') return this._declined;
      return this.state().protectionDeclined === true;
    }

    autoProtection() {
      const variant = this.dataset.protectionVariant;
      if (!variant || this.dataset.protectionDefault !== 'true' || this._autoProtecting) return;
      const st = this.state();
      if (!(st.itemCount > 0) || st.protectionQty > 0 || this.declinedProtection()) return;
      this._autoProtecting = true;
      this.enqueue(async () => {
        try {
          const now = this.state();
          if (now.itemCount > 0 && !now.protectionQty && !this.declinedProtection()) {
            await this.post('cart/add.js', { items: [{ id: Number(variant), quantity: 1 }] }, 'protection');
          }
        } catch (err) {
          this._declined = true; // unavailable: do not retry in a loop
        } finally {
          this._autoProtecting = false;
        }
      });
    }

    toggleProtection(input) {
      const st = this.state();
      const variant = this.dataset.protectionVariant;
      if (!variant) return;
      input.disabled = true;
      const on = input.checked;
      this._declined = !on;
      this.enqueue(async () => {
        try {
          await this.post('cart/update.js', { attributes: { _gs_protection_declined: on ? '' : '1' } }, 'protection');
          const now = this.state();
          if (on && !now.protectionQty) await this.post('cart/add.js', { items: [{ id: Number(variant), quantity: 1 }] }, 'protection');
          else if (!on && now.protectionKey) await this.post('cart/change.js', { id: now.protectionKey, quantity: 0 }, 'protection');
        } catch (err) {
          this._declined = !this._declined;
          input.checked = !input.checked;
          this.snack(this.dataset.labelError);
        } finally {
          if (document.contains(input)) input.disabled = false;
        }
      });
    }

    ensureProtectionConsistency() {
      // protection alone is not a bag: remove it when the last real item goes
      const st = this.state();
      if (st.itemCount === 0 && st.protectionQty > 0 && st.protectionKey) {
        this.enqueue(() => this.post('cart/change.js', { id: st.protectionKey, quantity: 0 }, 'protection').catch(() => {}));
      }
    }

    /* ---------------- recommendations ---------------- */
    async loadRecs() {
      const box = this.querySelector('[data-gs-cd-recs]');
      if (!box) return;
      const st = this.state();
      const pid = st.firstProductId;
      if (!pid) { box.hidden = true; return; }
      const limit = Number(box.dataset.limit) || 10;
      const intent = box.dataset.intent || 'complementary';
      // gs-pdp: only products carrying this tag (Gymshark demos) are recommended
      const onlyTag = (box.dataset.onlyTag || '').trim().toLowerCase();
      const allowed = (p) => !onlyTag || (Array.isArray(p.tags) ? p.tags : String(p.tags || '').split(',')).some((t) => String(t).trim().toLowerCase() === onlyTag);
      const inCart = new Set((st.productIds || []).map(String));
      // Seed from the first cart product; with a tag filter, try the other cart products until something qualifies
      const seeds = [String(pid), ...(st.productIds || []).map(String).filter((id) => id !== String(pid))].slice(0, onlyTag ? 4 : 1);
      const get = async (seed, i) => {
        const res = await fetch(`${this.root}recommendations/products.json?product_id=${seed}&limit=10&intent=${i}`, { headers: { Accept: 'application/json' } });
        if (!res.ok) return [];
        const json = await res.json();
        return json.products || [];
      };
      const fill = onlyTag ? this.tagFill(onlyTag, allowed) : null;
      const bySeed = (seed) => {
        const key = `${seed}:${intent}`;
        if (!this.recsCache.has(key)) {
          this.recsCache.set(key, (async () => {
            try {
              // with a tag filter both intents are requested at once (either may be all non-demo products)
              const [first, second] = await Promise.all([get(seed, intent), onlyTag && intent !== 'related' ? get(seed, 'related') : Promise.resolve(null)]);
              let products = first.filter(allowed);
              if (!products.length && intent !== 'related') products = (second || (await get(seed, 'related'))).filter(allowed);
              return products;
            } catch (e) { return []; }
          })());
        }
        return this.recsCache.get(key);
      };
      const usable = (p) => p.available && !inCart.has(String(p.id));
      // Show the tagged top-up as soon as it is ready; the API results replace it when they arrive
      let seedsDone = false;
      if (fill) fill.then((items) => { if (!seedsDone) this.renderRecs(items.filter(usable).slice(0, limit)); }).catch(() => {});
      const seedResults = await Promise.all(seeds.map(bySeed));
      seedsDone = true;
      const seen = new Set();
      let list = [];
      seedResults.forEach((products) => {
        products.forEach((p) => {
          const id = String(p.id);
          if (p.available && !inCart.has(id) && !seen.has(id)) { seen.add(id); list.push(p); }
        });
      });
      if (onlyTag && list.length < limit) {
        try {
          (await fill).forEach((p) => {
            const id = String(p.id);
            if (p.available && !inCart.has(id) && !seen.has(id)) { seen.add(id); list.push(p); }
          });
        } catch (e) { /* keep what we have */ }
      }
      this.renderRecs(list.slice(0, limit));
    }

    renderRecs(list) {
      const fresh = this.querySelector('[data-gs-cd-recs]');
      if (!fresh) return;
      const track = fresh.querySelector('[data-gs-cd-recs-track]');
      if (!list.length || !track) { fresh.hidden = true; return; }
      const ids = list.map((p) => p.id).join(',');
      if (!fresh.hidden && track.dataset.ids === ids && track.children.length) return;
      track.dataset.ids = ids;
      const addLabel = escapeHtml(this.dataset.labelAdd || 'Add');
      this.recProducts = new Map(list.map((p) => [String(p.id), p]));
      track.innerHTML = list.map((p) => {
        const img = imgUrl(p.featured_image, 124);
        const variants = (p.variants || []);
        const single = variants.length === 1;
        return `<article class="gs-cd-rec">
          <a class="gs-cd-rec__media" href="${escapeHtml(p.url)}" tabindex="-1" aria-hidden="true">${img ? `<img class="gs-cd-rec__img" src="${escapeHtml(img)}" alt="" width="62" height="79" loading="lazy">` : ''}</a>
          <div class="gs-cd-rec__content"><a class="gs-cd-rec__title" href="${escapeHtml(p.url)}">${escapeHtml(p.title)}</a><p class="gs-cd-rec__price">${money(p.price)}</p></div>
          <button type="button" class="gs-cd-rec__add" ${single ? `data-gs-cd-rec-variant="${variants[0].id}"` : `data-gs-cd-rec-open="${p.id}" aria-haspopup="dialog"`} aria-label="${addLabel}: ${escapeHtml(p.title)}">${PLUS} ${addLabel}</button>
        </article>`;
      }).join('');
      fresh.hidden = false;
    }

    /* ---------------- quick add sheet (reference "ADD TO BAG" dialog) ---------------- */
    /* Tag filter left the list short (the API only knows non-demo products): top up from predictive search,
       mapped to the API card shape; the full product (options) is loaded when its quick add opens. */
    tagFill(tag, allowed) {
      const key = `tag:${tag}`;
      if (!this.recsCache.has(key)) {
        const q = new URLSearchParams({ q: tag, 'resources[type]': 'product', 'resources[limit]': '10', 'resources[options][fields]': 'tag' });
        const promise = fetch(`${this.root}search/suggest.json?${q}`, { headers: { Accept: 'application/json' } })
          .then((res) => (res.ok ? res.json() : null))
          .then((json) => ((json && json.resources && json.resources.results && json.resources.results.products) || [])
            .filter((h) => h.available && allowed(h))
            .map((h) => ({
              id: h.id,
              handle: h.handle,
              title: h.title,
              url: String(h.url || `${this.root}products/${h.handle}`).split('?')[0],
              price: Math.round(parseFloat(h.price) * 100) || 0,
              featured_image: (h.featured_image && h.featured_image.url) || h.image || '',
              available: h.available,
              tags: h.tags || [],
              variants: (h.variants || []).map((v) => ({ id: v.id, available: v.available })),
              partial: true
            })))
          .catch(() => []);
        this.recsCache.set(key, promise);
      }
      return Promise.resolve(this.recsCache.get(key));
    }

    async openQuickAddFull(product, opener) {
      if (!product || !product.partial) { this.openQuickAdd(product, opener); return; }
      try {
        const res = await fetch(`${this.root}products/${encodeURIComponent(product.handle)}.js`, { headers: { Accept: 'application/json' } });
        if (res.ok) {
          const full = await res.json();
          if (this.recProducts) this.recProducts.set(String(full.id), full);
          this.openQuickAdd(full, opener);
          return;
        }
      } catch (e) { /* fall through */ }
      window.location.href = product.url;
    }

    openQuickAdd(product, opener) {
      const qa = this.querySelector('[data-gs-cd-qa]');
      const body = this.querySelector('[data-gs-cd-qa-body]');
      if (!qa || !body || !product) return;
      const options = (product.options || []).map((o) => (typeof o === 'string' ? o : o.name));
      const sizeIdx = options.findIndex((n) => /size|taille|talla/i.test(n));
      const colourIdx = options.findIndex((n) => /colou?r/i.test(n));
      const variants = product.variants || [];
      const colours = colourIdx >= 0 ? [...new Set(variants.map((v) => v.options[colourIdx]))] : [];
      const firstAvail = variants.find((v) => v.available) || variants[0];
      this.qa = { product, options, sizeIdx, colourIdx, colour: colourIdx >= 0 && firstAvail ? firstAvail.options[colourIdx] : null, opener };
      this.renderQuickAdd(colours);
      this.qaOpen = true;
      qa.hidden = false;
      requestAnimationFrame(() => requestAnimationFrame(() => qa.classList.add('is-open')));
      const sheet = this.querySelector('[data-gs-cd-qa-sheet]');
      if (sheet) sheet.focus({ preventScroll: true });
    }

    renderQuickAdd(colours) {
      const { product, sizeIdx, colourIdx, colour, options } = this.qa;
      const body = this.querySelector('[data-gs-cd-qa-body]');
      const variants = (product.variants || []).filter((v) => colourIdx < 0 || v.options[colourIdx] === colour);
      const current = variants.find((v) => v.available) || variants[0] || {};
      const img = imgUrl((current.featured_image && current.featured_image.src) || product.featured_image, 234);
      const label = (v) => (sizeIdx >= 0 ? v.options[sizeIdx] : v.title);
      const d = this.dataset;
      body.innerHTML = `
        <div class="gs-cd-qa__product">
          <a href="${escapeHtml(product.url)}" tabindex="-1" aria-hidden="true">${img ? `<img class="gs-cd-qa__img" src="${escapeHtml(img)}" alt="" width="117" height="146">` : '<span class="gs-cd-qa__img"></span>'}</a>
          <div class="gs-cd-qa__info">
            <a class="gs-cd-qa__name" href="${escapeHtml(product.url)}">${escapeHtml(product.title)}</a>
            ${colour ? `<p class="gs-cd-qa__colour">${escapeHtml(colour)}</p>` : ''}
            <p class="gs-cd-qa__price">${money(current.price != null ? current.price : product.price)}</p>
          </div>
        </div>
        ${colours && colours.length > 1 ? `<div class="gs-cd-qa__colours"><label for="GsCartDrawerQaColour">${escapeHtml(options[colourIdx] || 'Colour')}:</label><span class="gs-cd-qa__select-wrap"><select class="gs-cd-qa__select" id="GsCartDrawerQaColour" data-gs-cd-qa-colour-select>${colours.map((c) => `<option value="${escapeHtml(c)}"${c === colour ? ' selected' : ''}>${escapeHtml(c)}</option>`).join('')}</select><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><path d="m6 9 6 6 6-6"/></svg></span></div>` : ''}
        <h3 class="gs-cd-qa__heading">${escapeHtml(d.labelSelectHeading || 'Select size')}</h3>
        <ul class="gs-cd-qa__rows" role="list">
          ${variants.map((v) => `<li><button type="button" class="gs-cd-qa__row" data-gs-cd-qa-variant="${v.id}"${v.available ? '' : ' disabled'}>
            <span>${escapeHtml(label(v))}</span>
            <span class="gs-cd-qa__action" data-gs-cd-qa-action>${v.available ? `${escapeHtml(d.labelAddToBag || 'Add to bag')} ${PLUS}` : escapeHtml(d.labelOos || 'Out of stock')}</span>
          </button></li>`).join('')}
        </ul>
        <p class="gs-cd-qa__error" role="alert" data-gs-cd-qa-error></p>
        <div class="gs-cd-qa__safe"></div>`;
      this.qa.colours = colours;
    }

    closeQuickAdd(instant) {
      const qa = this.querySelector('[data-gs-cd-qa]');
      if (!qa) return;
      const opener = this.qa && this.qa.opener;
      this.qaOpen = false;
      qa.classList.remove('is-open');
      const hide = () => { if (!this.qaOpen) qa.hidden = true; };
      if (instant) hide(); else setTimeout(hide, 420);
      if (!instant) {
        const target = opener && document.contains(opener) ? opener : this.panel;
        target.focus({ preventScroll: true });
      }
    }

    quickAddVariant(row) {
      const action = row.querySelector('[data-gs-cd-qa-action]');
      const err = this.querySelector('[data-gs-cd-qa-error]');
      if (err) err.textContent = '';
      row.disabled = true;
      if (action) action.textContent = this.dataset.labelAddingRow || 'Adding';
      return this.enqueue(async () => {
        try {
          await this.post('cart/add.js', { items: [{ id: Number(row.dataset.gsCdQaVariant), quantity: 1 }] }, 'add');
          if (action) action.textContent = this.dataset.labelAddedRow || 'Added';
          setTimeout(() => this.closeQuickAdd(), 350);
        } catch (e) {
          row.disabled = false;
          if (action) action.innerHTML = `${escapeHtml(this.dataset.labelAddToBag || 'Add to bag')} ${PLUS}`;
          if (err) err.textContent = e.status === 422 ? (e.description || this.dataset.labelStock) : this.dataset.labelError;
        }
      });
    }

    /* ---------------- wishlist hearts ---------------- */
    syncWishlist() {
      const list = readWishlist();
      this.querySelectorAll('[data-gs-cd-wish]').forEach((btn) => {
        const saved = list.includes(String(btn.dataset.gsCdWish));
        btn.setAttribute('aria-pressed', saved ? 'true' : 'false');
        btn.setAttribute('aria-label', saved ? (this.dataset.labelWishlistRemove || 'Remove from wishlist') : (this.dataset.labelWishlistSave || 'Save to wishlist'));
      });
    }

    toggleWish(btn) {
      const id = String(btn.dataset.gsCdWish);
      const list = readWishlist();
      const saved = !list.includes(id);
      writeWishlist(saved ? [...list, id] : list.filter((x) => x !== id));
      document.dispatchEvent(new CustomEvent('gs:wishlist:change', { detail: { productId: /^\d+$/.test(id) ? Number(id) : id, saved } }));
    }

    /* ---------------- tabs ---------------- */
    showTab(name) {
      this.tab = name;
      const title = this.querySelector('[data-gs-cd-title]');
      if (title) title.textContent = name === 'wishlist' ? title.dataset.titleWishlist : title.dataset.titleBag;
      this.querySelectorAll('[data-gs-cd-tab]').forEach((b) => {
        const on = b.dataset.gsCdTab === name;
        b.setAttribute('aria-selected', on ? 'true' : 'false');
        b.tabIndex = on ? 0 : -1;
      });
      this.querySelectorAll('[data-gs-cd-view]').forEach((v) => { v.hidden = v.dataset.gsCdView !== name; });
      const footer = this.querySelector('[data-gs-cd-footer]');
      if (footer) footer.hidden = name !== 'bag';
    }

    /* ---------------- snackbox ---------------- */
    snack(message, { image, action, onAction } = {}) {
      const box = this.querySelector('[data-gs-cd-snack]');
      if (!box || !message) return;
      box.innerHTML = `${image ? `<img src="${escapeHtml(image)}" alt="">` : ''}<p>${escapeHtml(message)}</p>${action ? `<button type="button">${escapeHtml(action)}</button>` : ''}`;
      if (action && onAction) box.querySelector('button').addEventListener('click', () => { box.hidden = true; this.panel.focus({ preventScroll: true }); onAction(); }, { once: true });
      box.hidden = false;
      clearTimeout(this._snackTimer);
      this._snackTimer = setTimeout(() => { box.hidden = true; }, SNACK_MS);
    }

    /* ---------------- events ---------------- */
    onClick(e) {
      const t = e.target;
      if (t.closest('[data-gs-cd-close]')) { this.close(); return; }
      const tab = t.closest('[data-gs-cd-tab]');
      if (tab) { this.showTab(tab.dataset.gsCdTab); return; }
      const qty = t.closest('[data-gs-cd-qty]');
      if (qty) {
        const line = this.lineOf(qty);
        // Round 12 (C1-1 / C2-1): a free line is owned by the Halara bag, which adds and removes it from the
        // server-computed desired state. Neither button may mutate it here - "-" had no disabled state at all and
        // took a qty-1 line straight to 0, i.e. removed the gift from the drawer. Price-keyed, so it survives a
        // rollback that clears gift_product and covers any future free line.
        if (line && line.dataset.free === '1') return;
        const step = Number(qty.dataset.gsCdQty);
        const current = Number(line.dataset.qty) || 0;
        const max = Number(line.dataset.max) || 10;
        if (step > 0 && current >= max) { this.snack((this.dataset.labelMax || '').replace('[amount]', max), { image: line.dataset.image }); return; }
        this.changeLine(line, Math.max(0, current + step));
        return;
      }
      const remove = t.closest('[data-gs-cd-remove]');
      if (remove) { this.changeLine(this.lineOf(remove), 0); return; }
      const wish = t.closest('[data-gs-cd-wish]');
      if (wish) { this.toggleWish(wish); return; }
      const codeRemove = t.closest('[data-gs-cd-code-remove]');
      if (codeRemove) { this.removeCode(codeRemove.dataset.gsCdCodeRemove); return; }
      const toggle = t.closest('[data-gs-cd-toggle]');
      if (toggle) {
        const target = document.getElementById(toggle.dataset.gsCdToggle);
        const open = toggle.getAttribute('aria-expanded') !== 'true';
        toggle.setAttribute('aria-expanded', open ? 'true' : 'false');
        if (target) target.hidden = !open;
        return;
      }
      if (t.closest('[data-gs-cd-qa-close]')) { this.closeQuickAdd(); return; }
      const qaColour = t.closest('[data-gs-cd-qa-colour]');
      if (qaColour && this.qa) { this.qa.colour = qaColour.dataset.gsCdQaColour; this.renderQuickAdd(this.qa.colours); return; }
      const qaRow = t.closest('[data-gs-cd-qa-variant]');
      if (qaRow) { this.quickAddVariant(qaRow); return; }
      const recOpen = t.closest('[data-gs-cd-rec-open]');
      if (recOpen) {
        this.openQuickAddFull(this.recProducts && this.recProducts.get(String(recOpen.dataset.gsCdRecOpen)), recOpen);
        return;
      }
      const recVariant = t.closest('[data-gs-cd-rec-variant]');
      if (recVariant) { this.addVariant(recVariant.dataset.gsCdRecVariant, recVariant); return; }
      if (t.closest('[data-gs-cd-reload]')) { const fn = this._reload || (() => this.refresh()); fn(); return; }
      if (!t.closest('#GsCartDrawerDelivery, [data-gs-cd-toggle]')) {
        const d = this.querySelector('#GsCartDrawerDelivery');
        if (d && !d.hidden) { d.hidden = true; const b = this.querySelector('[data-gs-cd-toggle]'); if (b) b.setAttribute('aria-expanded', 'false'); }
      }
    }

    onChange(e) {
      if (e.target.matches('[data-gs-cd-protection]')) this.toggleProtection(e.target);
      if (e.target.matches('[data-gs-cd-qa-colour-select]') && this.qa) {
        this.qa.colour = e.target.value;
        this.renderQuickAdd(this.qa.colours);
        const sel = this.querySelector('[data-gs-cd-qa-colour-select]');
        if (sel) sel.focus();
      }
    }

    onSubmit(e) {
      const form = e.target.closest('[data-gs-cd-code-form]');
      if (!form) return;
      e.preventDefault();
      const input = form.querySelector('[data-gs-cd-code]');
      if (input) this.applyCode(input).finally(() => {
        const apply = this.querySelector('[data-gs-cd-code-apply]');
        if (apply) apply.removeAttribute('aria-busy');
        const i = this.querySelector('[data-gs-cd-code]');
        if (i) i.removeAttribute('aria-busy');
        this.ensureProtectionConsistency();
      });
    }
  }

  customElements.define('gs-cart-drawer', GsCartDrawer);

  // After quantity changes empty the bag, drop a lone shipping-protection line.
  document.addEventListener('cart:updated', (e) => {
    const d = e.detail || {};
    if (d.source !== 'gs-cart-drawer' || d.action !== 'remove') return;
    const el = document.querySelector('gs-cart-drawer');
    if (el) setTimeout(() => el.ensureProtectionConsistency(), 0);
  });

  window.GsCartDrawer = {
    open: () => document.dispatchEvent(new CustomEvent('cart-drawer:open')),
    close: () => { const el = document.querySelector('gs-cart-drawer'); if (el) el.close(); },
    refresh: () => { const el = document.querySelector('gs-cart-drawer'); if (el) return el.refresh(); return null; },
  };
})();
