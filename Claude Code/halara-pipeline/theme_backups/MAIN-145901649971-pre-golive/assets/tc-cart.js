/* True Classic bag - <tc-cart-drawer> (sections/tc-cart-drawer.liquid, P4; study AUDIT-3 closed-loop cart).
   Opens on `cart-drawer:open` (theme.js fires it for the header bag button; every True Classic add fires it too).
   Every change goes through one queue: POST to the Ajax Cart API, re-render [data-tc-cart-body] with the Section
   Rendering API (page context, so ?view= previews render this template), then emit `cart:updated` with the fresh cart
   (source 'tc-cart') so the header count and other listeners stay in sync. Other components' `cart:updated` events
   trigger a re-render.
   - Pack cards: Edit opens the quick-shop sheet in edit mode (assets/tc-pdp.js replaces the lines, same bundle id);
     Remove zeroes every line of the pack in one /cart/update.js call; Undo re-adds the exact lines.
   - Lines: quantity stepper (/cart/change.js by key), Remove with Undo, Edit (quick shop, quantity kept).
   - Suggestions: complementary products for the most recently added item (related as fallback), excluding what is in
     the bag; + opens the quick-shop sheet over the bag (the sheet is sections/tc-quick-shop.liquid, fetched by
     file name for the chosen product).
   - Shipping protection is an opt-in switch; a bag holding only the protection fee is emptied.
   - Checkout shows a busy state and ignores repeated taps (reset when the page is shown again from history). */
(() => {
  if (customElements.get('tc-cart-drawer')) return;

  const root = (window.Shopify && window.Shopify.routes && window.Shopify.routes.root) || '/';
  const esc = (s) => String(s == null ? '' : s).replace(/[&<>"']/g, (ch) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[ch]));
  const imgUrl = (src, width) => {
    if (!src) return '';
    const url = String(src).startsWith('//') ? `https:${src}` : String(src);
    return `${url}${url.includes('?') ? '&' : '?'}width=${width}`;
  };
  const SNACK_MS = 6000;

  class TcCartDrawer extends HTMLElement {
    connectedCallback() {
      if (this.ready) return;
      this.ready = true;
      this.sid = this.dataset.sectionId;
      this.dialog = this.querySelector('[data-tc-cart-dialog]');
      this.quick = this.querySelector('[data-tc-quick]');
      this.quickBody = this.querySelector('[data-tc-quick-body]');
      this.snack = this.querySelector('[data-tc-snack]');
      this.queue = Promise.resolve();
      this.lastSwap = Date.now();
      this.recsCache = new Map();

      document.addEventListener('cart-drawer:open', () => this.open());
      document.addEventListener('cart:updated', (e) => this.onCartUpdated(e));
      document.addEventListener('tc:quick-shop', (e) => this.openQuick(e.detail || {}));
      document.addEventListener('click', (e) => {
        const b = e.target.closest('[data-tc-quick-shop]');
        if (b && !this.contains(b)) { e.preventDefault(); this.openQuick({ handle: b.dataset.tcQuickShop, opener: b }); }
      });
      this.addEventListener('click', (e) => this.onClick(e));
      this.addEventListener('change', (e) => this.onChange(e));
      this.addEventListener('submit', (e) => this.onSubmit(e));
      this.addEventListener('tc:quick-done', () => { if (this.quick.open) this.quick.close(); });
      this.dialog.addEventListener('click', (e) => { if (e.target === this.dialog) this.close(); });
      this.dialog.addEventListener('close', () => {
        if (this.opener && document.contains(this.opener)) this.opener.focus({ preventScroll: true });
      });
      this.quick.addEventListener('click', (e) => { if (e.target === this.quick) this.quick.close(); });
      this.quick.addEventListener('close', () => {
        this.quickBody.innerHTML = '';
        const back = this.quickOpener;
        if (back && document.contains(back)) back.focus({ preventScroll: true });
        else if (this.dialog.open) {
          const close = this.$('[data-tc-cart-close]');
          if (close) close.focus({ preventScroll: true });
        }
      });
      window.addEventListener('pageshow', () => this.resetCheckout());
      this.afterRender();
    }

    $(sel) { return this.querySelector(sel); }

    state() {
      try { return JSON.parse(this.$('[data-tc-cart-state]').textContent); } catch (e) { return {}; }
    }

    /* ---------------- open / close / render ---------------- */
    open() {
      if (!this.dialog.open) {
        this.opener = document.activeElement;
        this.dialog.showModal();
        const close = this.$('[data-tc-cart-close]');
        if (close) close.focus({ preventScroll: true });
      }
      if (Date.now() - this.lastSwap > 30000) this.refresh();
      else this.loadRecs();
    }

    close() {
      if (this.quick.open) this.quick.close();
      if (this.dialog.open) this.dialog.close();
    }

    async refresh() {
      const url = new URL(location.href);
      url.hash = '';
      url.searchParams.set('sections', this.sid);
      url.searchParams.set('_tcc', String(Date.now()));
      try {
        // no Accept: application/json here: on product URLs Shopify would answer with the product JSON
        const res = await fetch(url.toString(), { credentials: 'same-origin' });
        const data = await res.json();
        if (!this.swap(data[this.sid])) throw new Error('render');
      } catch (e) {
        this.alert('We could not refresh your bag. Please try again.');
      }
    }

    swap(html) {
      if (!html) return false;
      const doc = new DOMParser().parseFromString(html, 'text/html');
      const source = doc.querySelector('[data-tc-cart-body]');
      const target = this.$('[data-tc-cart-body]');
      if (!source || !target) return false;
      const scroll = target.querySelector('[data-tc-cart-scroll]');
      const top = scroll ? scroll.scrollTop : 0;
      const openPacks = [...target.querySelectorAll('[data-tc-pack-items][open]')].map((d) => d.closest('[data-tc-pack]').dataset.bundle);
      const totalsOpen = !!target.querySelector('.tc-totals[open]');
      const focusInside = target.contains(document.activeElement);
      target.innerHTML = source.innerHTML;
      openPacks.forEach((id) => {
        const card = [...target.querySelectorAll('[data-tc-pack]')].find((el) => el.dataset.bundle === id);
        const d = card && card.querySelector('[data-tc-pack-items]');
        if (d) d.open = true;
      });
      const totals = target.querySelector('.tc-totals');
      if (totals && totalsOpen) totals.open = true;
      const next = target.querySelector('[data-tc-cart-scroll]');
      if (next) next.scrollTop = top;
      if (focusInside && this.dialog.open && !target.contains(document.activeElement)) {
        const close = target.querySelector('[data-tc-cart-close]');
        if (close) close.focus({ preventScroll: true });
      }
      this.lastSwap = Date.now();
      this.afterRender();
      return true;
    }

    afterRender() {
      const est = this.$('[data-tc-delivery]');
      if (est && window.TrueClassic && window.TrueClassic.renderDelivery) window.TrueClassic.renderDelivery(est);
      if (this.dialog.open) this.loadRecs();
      const st = this.state();
      // the protection fee alone is not a bag
      if (st.units === 0 && st.protection && st.protection.key) {
        this.mutate('cart/change.js', { id: st.protection.key, quantity: 0 }, 'protection').catch(() => {});
      }
    }

    onCartUpdated(e) {
      const d = (e && e.detail) || {};
      if (d.source === 'tc-cart' || d.action === 'init') return;
      clearTimeout(this.refreshTimer);
      this.refreshTimer = setTimeout(() => this.refresh(), 60);
    }

    alert(text) {
      const box = this.$('[data-tc-cart-alert]');
      if (!box) return;
      box.textContent = text || '';
      box.hidden = !text;
    }

    /* ---------------- mutations ---------------- */
    enqueue(task) {
      const run = this.queue.then(task, task);
      this.queue = run.catch(() => {});
      return run;
    }

    mutate(path, body, action) {
      return this.enqueue(async () => {
        this.dialog.classList.add('is-busy');
        this.alert('');
        try {
          const res = await fetch(`${root}${path}`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json', Accept: 'application/json' },
            body: JSON.stringify(body),
          });
          let data = null;
          try { data = await res.json(); } catch (x) { data = null; }
          if (!res.ok || !data || (typeof data.status === 'number' && data.status >= 400)) {
            throw new Error((data && (data.description || data.message)) || 'Something went wrong. Please try again.');
          }
          await this.refresh();
          const cart = await fetch(`${root}cart.js`, { headers: { Accept: 'application/json' } }).then((r) => r.json()).catch(() => null);
          document.dispatchEvent(new CustomEvent('cart:updated', { detail: { cart, action, source: 'tc-cart' } }));
          return data;
        } finally {
          this.dialog.classList.remove('is-busy');
        }
      });
    }

    lineError(host, message) {
      const box = host && host.querySelector('[data-tc-line-error]');
      if (box) { box.textContent = message; box.hidden = false; } else this.alert(message);
    }

    linesOf(host) {
      try { return (JSON.parse(host.dataset.edit).lines || []); } catch (e) { return []; }
    }

    async changeLine(line, quantity) {
      const lines = this.linesOf(line);
      try {
        await this.mutate('cart/change.js', { id: line.dataset.key, quantity }, quantity ? 'change' : 'remove');
        if (!quantity) this.offerUndo(`Removed ${line.dataset.title}.`, lines);
      } catch (e) {
        this.lineError(this.findLine(line.dataset.key) || line, e.message);
      }
    }

    async removePack(card) {
      const lines = this.linesOf(card);
      const updates = Object.fromEntries(lines.map((l) => [l.key, 0]));
      try {
        await this.mutate('cart/update.js', { updates }, 'remove');
        this.offerUndo(`Removed ${card.dataset.title} pack.`, lines);
      } catch (e) {
        this.lineError(card, e.message);
      }
    }

    findLine(key) {
      return [...this.querySelectorAll('[data-key]')].find((el) => el.dataset.key === key);
    }

    offerUndo(text, lines) {
      const items = lines.map((l) => ({ id: Number(l.variantId), quantity: Number(l.qty) || 1, properties: l.properties || {} }));
      clearTimeout(this.snackTimer);
      this.snack.innerHTML = `<span>${esc(text)}</span><button type="button" class="tc-link" data-tc-undo>Undo</button>`;
      this.snack.hidden = false;
      this.undoItems = items;
      this.snackTimer = setTimeout(() => { this.snack.hidden = true; this.undoItems = null; }, SNACK_MS);
    }

    async undo() {
      const items = this.undoItems;
      this.snack.hidden = true;
      this.undoItems = null;
      if (!items || !items.length) return;
      try {
        await this.mutate('cart/add.js', { items }, 'undo');
      } catch (e) {
        this.alert(e.message);
      }
    }

    async toggleProtection(input) {
      const st = this.state();
      const p = st.protection || {};
      input.disabled = true;
      try {
        if (input.checked && !p.key && p.variantId) await this.mutate('cart/add.js', { items: [{ id: p.variantId, quantity: 1 }] }, 'protection');
        else if (!input.checked && p.key) await this.mutate('cart/change.js', { id: p.key, quantity: 0 }, 'protection');
      } catch (e) {
        input.checked = !input.checked;
        this.alert(e.message);
      } finally {
        input.disabled = false;
      }
    }

    /* ---------------- events ---------------- */
    onClick(e) {
      const t = e.target;
      if (t.closest('[data-tc-cart-close]')) { this.close(); return; }
      if (t.closest('[data-tc-quick-close]')) { this.quick.close(); return; }
      if (t.closest('[data-tc-undo]')) { this.undo(); return; }
      const step = t.closest('[data-tc-qty]');
      if (step) {
        const line = step.closest('[data-key]');
        const next = Math.max(0, (Number(line.dataset.qty) || 0) + Number(step.dataset.tcQty));
        this.changeLine(line, next);
        return;
      }
      const rm = t.closest('[data-tc-line-remove]');
      if (rm) { this.changeLine(rm.closest('[data-key]'), 0); return; }
      const rp = t.closest('[data-tc-pack-remove]');
      if (rp) { this.removePack(rp.closest('[data-tc-pack]')); return; }
      const ed = t.closest('[data-tc-edit]');
      if (ed) {
        const host = ed.closest('[data-edit]');
        let edit = null;
        try { edit = JSON.parse(host.dataset.edit); } catch (x) { edit = null; }
        this.openQuick({ handle: host.dataset.handle, edit, opener: ed });
        return;
      }
      const qs = t.closest('[data-tc-quick-shop]');
      if (qs) { e.preventDefault(); this.openQuick({ handle: qs.dataset.tcQuickShop, opener: qs }); return; }
      const nav = t.closest('[data-tc-recs-step]');
      if (nav) {
        const track = this.$('[data-tc-recs-track]');
        const card = track && track.firstElementChild;
        if (card) track.scrollBy({ left: Number(nav.dataset.tcRecsStep) * (card.getBoundingClientRect().width + 10), behavior: 'smooth' });
      }
    }

    onChange(e) {
      if (e.target.matches('[data-tc-protection]')) this.toggleProtection(e.target);
    }

    onSubmit(e) {
      const form = e.target.closest('[data-tc-checkout-form]');
      if (!form) return;
      const btn = form.querySelector('[data-tc-checkout]');
      if (btn.getAttribute('aria-busy') === 'true') { e.preventDefault(); return; }
      btn.setAttribute('aria-busy', 'true');
      btn.classList.add('is-loading');
    }

    resetCheckout() {
      const btn = this.$('[data-tc-checkout]');
      if (btn) { btn.removeAttribute('aria-busy'); btn.classList.remove('is-loading'); }
    }

    /* ---------------- suggestions (rotation: anchored on the newest bag item) ---------------- */
    async loadRecs() {
      const box = this.$('[data-tc-cart-recs]');
      if (!box) return;
      const anchor = box.dataset.anchor;
      if (!anchor || anchor === '0') { box.hidden = true; return; }
      const exclude = new Set((box.dataset.exclude || '').split(',').filter(Boolean));
      const limit = Number(this.dataset.recsLimit) || 6;
      const key = `${anchor}|${[...exclude].sort().join(',')}`;
      let list = this.recsCache.get(key);
      if (!list) {
        const get = async (intent) => {
          const res = await fetch(`${root}recommendations/products.json?product_id=${anchor}&limit=10&intent=${intent}`, { headers: { Accept: 'application/json' } });
          if (!res.ok) return [];
          const json = await res.json();
          return (json.products || []).filter((p) => p.available && !exclude.has(String(p.id)) && String(p.id) !== String(anchor));
        };
        list = (async () => {
          try {
            const first = await get('complementary');
            return (first.length ? first : await get('related')).slice(0, limit);
          } catch (e) {
            return [];
          }
        })();
        this.recsCache.set(key, list);
      }
      const products = await list;
      const fresh = this.$('[data-tc-cart-recs]');
      if (!fresh || fresh.dataset.anchor !== anchor) return;
      const track = fresh.querySelector('[data-tc-recs-track]');
      if (!products.length) { fresh.hidden = true; return; }
      const ids = products.map((p) => p.id).join(',');
      if (track.dataset.ids === ids && track.children.length) { fresh.hidden = false; return; }
      track.dataset.ids = ids;
      const closed = this.dataset.closedLoop === 'true';
      track.innerHTML = products.map((p) => {
        const img = imgUrl(p.featured_image, 300);
        const from = p.price_varies ? 'From ' : '';
        const title = closed
          ? `<button type="button" class="tc-rec__title" data-tc-quick-shop="${esc(p.handle)}">${esc(p.title)}</button>`
          : `<a class="tc-rec__title" href="${esc(p.url)}">${esc(p.title)}</a>`;
        return `<li class="tc-rec">
          <div class="tc-rec__media">
            ${img ? `<img src="${esc(img)}" alt="" width="150" height="188" loading="lazy">` : ''}
            <button type="button" class="tc-rec__add" data-tc-quick-shop="${esc(p.handle)}" aria-label="Quick shop ${esc(p.title)}">
              <svg viewBox="0 0 24 24" width="18" height="18" aria-hidden="true" focusable="false"><path d="M12 5v14M5 12h14" stroke="currentColor" stroke-width="1.8" stroke-linecap="round"/></svg>
            </button>
          </div>
          ${title}
          <p class="tc-rec__price">${from}${esc(this.money(p.price))}</p>
        </li>`;
      }).join('');
      fresh.hidden = false;
    }

    money(cents) {
      const tc = window.TrueClassic;
      return tc && tc.formatMoney ? tc.formatMoney(cents, this.dataset.moneyFormat) : `$${(cents / 100).toFixed(2)}`;
    }

    /* ---------------- quick shop (study C1 / C4) ---------------- */
    async openQuick({ handle, edit, opener }) {
      if (!handle) return;
      this.quickOpener = opener || document.activeElement;
      this.quickBody.innerHTML = '<p class="tc-quick__loading" role="status"><span class="tc-spinner" aria-hidden="true"></span><span class="tc-visually-hidden">Loading</span></p>';
      if (!this.quick.open) this.quick.showModal();
      const token = Symbol('quick');
      this.quickToken = token;
      try {
        const res = await fetch(`${root}products/${encodeURIComponent(handle)}?section_id=tc-quick-shop`, { credentials: 'same-origin' });
        if (!res.ok) throw new Error(String(res.status));
        const doc = new DOMParser().parseFromString(await res.text(), 'text/html');
        const pdp = doc.querySelector('tc-pdp');
        if (!pdp) throw new Error('markup');
        if (this.quickToken !== token) return;
        if (edit) pdp.setAttribute('data-edit', JSON.stringify(edit));
        this.quickBody.innerHTML = '';
        this.quickBody.appendChild(document.importNode(pdp, true));
        const heading = this.quickBody.querySelector('.tc-title');
        if (heading) { heading.setAttribute('tabindex', '-1'); heading.focus({ preventScroll: true }); }
      } catch (e) {
        if (this.quickToken !== token) return;
        this.quickBody.innerHTML = `<p class="tc-inline-error" role="alert">We could not load this product.</p><p><a class="tc-link" href="${root}products/${encodeURIComponent(handle)}">Open the product page</a></p>`;
      }
    }
  }

  customElements.define('tc-cart-drawer', TcCartDrawer);
})();
