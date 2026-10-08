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
      this.addEventListener('change', (e) => {
        if (e.target.matches('[data-hl-protection]')) return this.toggleProtection(e.target);
        if (e.target.matches('[data-hl-pack-qty]')) return this.changePackQty(e.target);
        return undefined;
      });
      this.addEventListener('pointerdown', (e) => { if (e.target.closest('.hl-trust')) this.stopTrust(); });
      // Round 20 (PHASE 2): the [data-hl-claim] keydown bridge is DELETED with the control it served. It existed
      // only because the claim affordance was a role="button" span, which the browser gives no key activation of
      // its own. There is no such span left in the bag, so there is nothing to bridge.
      document.addEventListener('keydown', (e) => { if (e.key === 'Escape') this.closeAll(); });

      // ---------------------------------------------------------------------------------------
      // THE BAG REPAINTS WHEN SOMETHING ELSE CHANGES THE CART.
      //
      // assets/hl-quick.js adds straight to Shopify and then announces it with hl:cart-added and
      // hl:cart-changed. assets/hl-drawer.js listens for both, which is why a quick-shop add works
      // on a product or collection page. NOTHING on /cart was listening - and /cart is exactly
      // where BOTH quick-shop entry points live: the "+" on a COMPLETE YOUR LOOK card and the
      // "+ Add another" under every line. So the item really was in Shopify's cart and the page
      // simply never repainted; the shopper had to reload to see what they had just bought. That
      // is the whole defect, and it is one missing listener, not an add that failed.
      //
      // It goes through enqueue() rather than calling rerender() directly so the repaint is
      // SERIALISED with the bag's own mutations. A direct rerender() could land mid-flight of a
      // quantity change and paint a stale document over a fresh one. The task is empty because
      // the mutation already happened elsewhere - enqueue is being used purely for its lock and
      // its "then rerender" tail.
      //
      // hl-quick.js fires BOTH events for one add, so the guard collapses them into a single
      // repaint instead of two.
      // ---------------------------------------------------------------------------------------
      this.onExternalCartChange = () => {
        if (this.externalRepaintPending) return;
        this.externalRepaintPending = true;
        const clear = () => { this.externalRepaintPending = false; };
        this.enqueue(async () => {}, clear, clear);
      };
      document.addEventListener('hl:cart-added', this.onExternalCartChange);
      document.addEventListener('hl:cart-changed', this.onExternalCartChange);

      this.bindView();
      this.pendingRemove = null;
      // Round 12: neither helper releases the first-paint lock itself any more. autoProtect()'s old release fired
      // on EVERY page load once the add-on was retired (the id is always empty now), which would unmask a pre-gift
      // bag while the award mutation was still in flight. Whoever queues work owns the lock; nobody queues, we drop it.
      const queued = [this.autoProtect(), this.applyCartSet()].filter(Boolean).length > 0;
      if (!queued) this.classList.remove('is-loading');
      // Round 14 (BLOCKER 1 + 2): bootCode() / probeCode() / stripCode() are DELETED. The bag no longer removes a
      // discount code from the cart, no longer parks one in the _hl_code attribute and no longer asks the
      // Storefront API for anything. Whatever Shopify has on the cart is what the server rendered and what the
      // shopper will be charged. `is-booting` went with them: there is no wrong number left to hide, so the only
      // first-paint state is `is-loading`, which blocks taps while a queued mutation lands.
      // The first paint is not a shopper-visible change, so the live region stays quiet for the render that a
      // queued boot mutation triggers (see announce()).
      this.suppressAnnounce = queued;
      // Last-resort release of the first-paint lock, in case a queued mutation never returns.
      setTimeout(() => { if (!this.busy) this.classList.remove('is-loading'); }, 8000);
      // Round 21 (PHASE 1 coupon): evaluate the order coupon once on first paint, and again after every cart
      // change (see the end of rerender()). Deliberately NOT part of the `queued` first-paint lock: on the
      // ordinary sub-threshold cart it issues no request at all, and when it does act it goes through
      // enqueue() like every other mutation, which takes the lock for exactly as long as the call runs.
      this.bootCoupon();
      /* CHECKOUT MUST NOT HAND OVER WHILE THE COUPON IS STILL BEING DECIDED.

         RULE 2 prices a code by APPLYING it to the real cart, so every state the walk passes through
         is a real cart that Shopify checkout will honour. Measured live on a $239.70 basket, polling
         /cart.js: no code at all for the first 2.1s, the promised code at 2.9s, and a one-second
         window at 3.8s holding a lower band. A shopper pressing CHECKOUT inside any of those windows
         left with whatever happened to be attached.

         The button is never disabled - that would cost more conversions than it saved. An early
         press simply holds. */
      if (!this.__hlCheckoutGate) {
        this.__hlCheckoutGate = true;
        this.addEventListener('submit', (e) => this.gateCheckout(e), true);
      }
    }

    /* Resolves once the cart has stopped moving: the mutation queue drained AND no coupon pass
       outstanding. The second look after a short pause is the point of it - a follow-on pass is
       scheduled from inside rerender() and can appear a tick after the queue first looks idle.
       Capped, because nobody may be trapped behind a stuck evaluation: if the cap is reached the
       shopper goes through with whatever is attached, which is what they got before this existed. */
    async settleCart(maxMs) {
      const cap = maxMs || 8000;
      const t0 = Date.now();
      while (Date.now() - t0 < cap) {
        try { await (this.queue || Promise.resolve()); } catch (e) { /* a failed mutation still settles */ }
        if (!this.busy && !this.couponPending) {
          await new Promise((r) => setTimeout(r, 150));
          if (!this.busy && !this.couponPending) return;
        } else {
          /* ALWAYS HAND THE EVENT LOOP BACK. Without this sleep the loop spins on an already-settled
             promise, and `await` on a settled promise only drains MICROtasks - it never returns to
             the event loop at all. The coupon pass being waited for continues from fetch callbacks,
             which are MACROtasks, so the loop starved the very work whose completion would release
             it: couponPending could never reach zero and the page froze until the cap. Measured on
             the draft - CHECKOUT pressed 248ms after load did not reach Shopify for a full 8s. */
          await new Promise((r) => setTimeout(r, 100));
        }
      }
    }

    async gateCheckout(e) {
      const form = e.target;
      if (!form || form.tagName !== 'FORM') return;
      if (form.__hlGoing) { form.__hlGoing = false; return; }  // our own re-submit - let it through
      if (!this.busy && !this.couponPending) return;           // nothing in flight, go straight out
      /* The submitter carries name="checkout". WITHOUT it a POST to /cart is an ordinary cart update
         that redirects back to the bag, so it has to be carried into the re-submit or the shopper
         presses CHECKOUT and lands back where they started. */
      e.preventDefault();
      this.classList.add('is-loading');
      await this.settleCart();
      this.classList.remove('is-loading');
      /* RE-QUERY, NEVER REUSE. A coupon pass finishes with rerender(), which replaces this element's
         innerHTML - so the form and the button captured when the shopper pressed are DETACHED nodes
         by now, and requestSubmit() on a detached form does nothing at all: no navigation, no error.
         Measured on the draft: the cart settled correctly on CELESTE50 and the shopper simply stayed
         on the bag. button.form resolves the association even though the button sits outside the
         form and is tied to it by the form="" attribute. */
      /* A REAL SUBMIT BUTTON, not merely something called "checkout". This page carries more than
         one element with that name - the visible .hl-foot__checkout, and a hidden one left over from
         the old main-cart section - and requestSubmit() THROWS if what it is handed is not a submit
         button, or is not owned by the form. Inside an async handler that rejection is swallowed in
         silence, which is exactly how the draft sat on the bag with a correctly priced cart and no
         way forward. */
      const liveBtn = this.querySelector('button[name="checkout"]:not([disabled])')
        || this.querySelector('input[type="submit"][name="checkout"]:not([disabled])');
      const liveForm = (liveBtn && liveBtn.form) || this.querySelector('form[action$="/cart"]');
      try {
        if (liveBtn && liveForm && liveForm.requestSubmit) {
          liveForm.__hlGoing = true;
          liveForm.requestSubmit(liveBtn);
          return;
        }
      } catch (err) { /* deliberately swallowed - the navigation below is the better answer */ }
      /* NEVER STRAND THE SHOPPER. Whatever went wrong above, this is the most important button in
         the store and it must not quietly do nothing. A GET to /checkout is honoured by Shopify for
         the current cart, carrying whatever discount is attached - verified in this session, it
         lands on /checkouts/cn/... with the code intact. */
      window.location.assign('/checkout');
    }

    // Everything that has to be wired again after a re-render.
    bindView() {
      this.startTrust();
      this.bindRecs();
      this.measureFoot();
    }

    /* The footer is fixed, so the page needs exactly its height in clearance - no more.
       It changes with the cart (protection line, delivery row, opt-out link all come and
       go), which is why this is measured rather than a constant. */
    measureFoot() {
      const foot = this.querySelector('[data-hl-foot]');
      const h = foot ? Math.ceil(foot.getBoundingClientRect().height) : 0;
      this.style.setProperty('--hl-foot-h', (h > 0 ? h : 160) + 'px');
      if (!this._footRO && typeof ResizeObserver !== 'undefined' && foot) {
        this._footRO = new ResizeObserver(() => {
          const n = Math.ceil(foot.getBoundingClientRect().height);
          if (n > 0) this.style.setProperty('--hl-foot-h', n + 'px');
        });
        this._footRO.observe(foot);
      }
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
      this.giftChangedToast();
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

    // Round 13 (C27/C30) - the free-gift change notice. sections/hl-bag.liquid stamps
    //   data-hl-gift-changed  "swap" | "remove"   on <hl-bag>
    // when a gift line ALREADY on the cart is about to be exchanged for another tier's or swept away, and stamps
    // nothing at all on a first grant. That is the observed rule, not a guess: cartPrice.mysteryBoxMsg is populated
    // in 6 of 48 payloads and is "" both on first grant and on the B2G1 3->2 break (README §6.6). Fired here because
    // applyCartSet() is the one place the swap is actually set in motion, on first paint and after every re-render.
    // The flag is cleared the moment it fires so a second applyCartSet() in the same document cannot announce the
    // same change twice; rerender() re-syncs it from the fresh document (contract R4).
    giftChangedToast() {
      const flag = (this.dataset.hlGiftChanged || '').trim();
      if (flag !== 'swap' && flag !== 'remove') return;
      this.dataset.hlGiftChanged = '';
      const s = (this.cfg && this.cfg.strings) || {};
      // sic, both faults verbatim: no space after the full stop, and "items ... has". Do not "correct" either.
      this.toast(s.giftChanged || 'The free items in your order has been updated.Please update your cart again.', 2500);
    }

    /* ---------------- coupon claim ----------------
       Round 20 (PHASE 2). There is nothing here any more, and that is the fix.

       claimCoupon() wrote two cart attributes - _hl_coupon_claimed and _hl_coupon_expires (claim + 172800 s) -
       which sections/hl-bag.liquid then read back to band the coupon card and strip, and to render "Your $50 is
       expiring soon!". Every part of that loop was the theme talking to itself: no Shopify object gives an
       anonymous visitor a personal, expiring balance, so the countdown described nothing, and the two cart
       coupons are AUTOMATIC discounts, so there was never anything for a shopper to claim. The control moved no
       money and changed no price; it only made an unbacked promise feel earned.

       Phase 1 measured the cost of that on 2026-09-25: both order discounts were EXPIRED with 0 uses, and the
       bag still offered "Claim your $50 off  Coupon!" on a $323.64 cart. See
       docs/halara-cart-drawer/discount-governance/coupon-measured-behaviour.md.

       The coupon copy is now rendered in Liquid from cart.cart_level_discount_applications - the discount
       Shopify actually applied, at its own allocated amount - or not at all. Nothing in this file writes or
       reads _hl_coupon_claimed or _hl_coupon_expires, and no click handler touches the coupon. */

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
      if ((el = q('[data-hl-coupon-remove]'))) return this.removeCoupon(el);
      if ((el = q('[data-hl-coupon-claim]'))) return this.claimCoupon(el);
      if (q('[data-hl-protect-info]')) { return this.toggleProtectInfo(true); }
      if (q('[data-hl-protect-info-close]')) { return this.toggleProtectInfo(false); }
      if (q('[data-hl-protect-off]')) {
        /* This control is labelled "Checkout WITHOUT package protection". It used to remove
           the protection and stop, so the bag simply re-rendered under the shopper and they
           stayed on the cart - indistinguishable from the button doing nothing. Remove it,
           wait for that to actually land, then do the second half of what it promises.
           The checkout control is re-queried because rerender() replaces it. */
        const box = this.querySelector('[data-hl-protection]');
        if (!box) return undefined;
        box.checked = false;
        return this.toggleProtection(box).then(() => {
          const go = this.querySelector('[data-hl-checkout-review], [name="checkout"]');
          if (go) go.click();
        });
      }
      if ((el = q('[data-hl-sum-toggle]'))) return this.toggleSummary(el);
      if ((el = q('[data-hl-pack-remove]'))) return this.removePack(el);
      if ((el = q('[data-hl-recs-nav]'))) return this.scrollRecs(Number(el.dataset.hlRecsNav));
      return undefined;
    }

    /* Cart simplification 2026-10-05: True Classic's Remove clears the whole pack. A
       Celeste "pack" is several cart lines, so every key goes to zero in ONE
       /cart/update.js rather than N sequential /cart/change.js calls - one request, one
       re-render, and no intermediate state where half the product is gone. */
    /* Their toggle strips `is-collapsed` from the table, which reveals the rows marked
       collapsible, and swaps the button's own label. No height animation, no re-render. */
    toggleSummary(btn) {
      const table = this.querySelector('[data-hl-sum]');
      if (!table) return undefined;
      const open = table.classList.toggle('is-collapsed');
      btn.setAttribute('aria-expanded', open ? 'false' : 'true');
      const cfg = this.cfg.strings || {};
      btn.textContent = open ? (cfg.detailsShow || 'Show Details') : (cfg.detailsHide || 'Hide Details');
      return undefined;
    }

    /* Reuses the scroll lock the variant sheet already uses, so two open panels can never
       fight over documentElement. */
    toggleProtectInfo(open) {
      const sheet = this.querySelector('[data-hl-protect-sheet]');
      if (!sheet) return undefined;
      sheet.hidden = !open;
      this.lockScroll(open);
      if (open) { const c = sheet.querySelector('[data-hl-protect-info-close]'); if (c) c.focus(); }
      return undefined;
    }

    removePack(el) {
      const keys = (el.getAttribute('data-hl-pack-remove') || '').split(',').filter(Boolean);
      if (!keys.length) return undefined;
      const updates = {};
      keys.forEach((k) => { updates[k] = 0; });
      return this.enqueue(() => this.post('/cart/update.js', { updates }));
    }

    /* The qty <select> only renders when ONE line owns the card, which is the shape their
       design was drawn for; data-key names that line. */
    changePackQty(sel) {
      const key = sel.getAttribute('data-key');
      const qty = Number(sel.value);
      if (!key || !(qty >= 0)) return undefined;
      return this.enqueue(() => this.post('/cart/change.js', { id: key, quantity: qty }));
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
      // Round 13 (C31): the sheet used to print the raw variant price. Real Shopify data, but PRE-discount, so it
      // read "$59.95" behind a row reading "$47.96". For the variant this line is CURRENTLY on, Liquid hands the
      // line's own item.final_price through the data-hl-line-product JSON as `linePrice`; show that, and strike
      // whichever real figure sits above it (compare_at when there is one, otherwise the list price) - the same
      // cascade snippets/hl-bag-line.liquid uses. Every other variant keeps its list price: JS must never work out
      // what a discount would do to a variant Shopify has not priced (contract R5). No linePrice, no change.
      const onCurrent = !!(v && v.id === p.current);
      const lineNow = onCurrent && p.linePrice != null ? Number(p.linePrice) : null;
      const price = lineNow != null && !isNaN(lineNow) ? lineNow : (v ? v.price : null);
      const above = v ? (v.compare > v.price ? v.compare : v.price) : 0;
      const compare = v && price != null && above > price ? above : 0;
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
        }
      });
      return this.queue;
    }

    async rerender() {
      const id = this.cfg.sectionId;
      const base = `${this.cfg.cartUrl}?view=${encodeURIComponent(this.cfg.view)}`;
      let html = '';
      let throttled = false;
      /* section_id=, NOT sections= with Accept: application/json.

         That combination is sent to /cart, and Shopify reads /cart + Accept: application/json as the
         Cart AJAX API: the sections parameter is ignored and the response is the cart object. So
         json[id] was undefined on EVERY render, html stayed empty, and the full-page fallback below
         ran every single time - the cart was paying for both. Measured on the live theme:

             sections= + Accept: json    195ms    11622 bytes   {"token":"hWNH..."}  <- the cart
             full page (the fallback)    495ms   454600 bytes
             section_id=                 413ms   247370 bytes   <section id="shopify-section-

         section_id= (singular) returns that one section as raw HTML and wants no Accept header. One
         call instead of two, roughly 280ms and 220KB saved per render, and a mutation renders twice.

         The emptiness check is explicit now: the response is only accepted if it actually carries the
         bag, so the full-page fetch below stays a real fallback instead of the normal path. */
      try {
        let r = await fetch(`${base}&section_id=${encodeURIComponent(id)}`);
        if (r.status === 429) {
          // Round 8: a full-page GET would be throttled too. Wait once, then retry the cheap call.
          throttled = true;
          await new Promise((done) => setTimeout(done, 20000));
          r = await fetch(`${base}&section_id=${encodeURIComponent(id)}`);
        }
        html = await r.text();
        if (html.indexOf('data-hl-bag-root') === -1) html = '';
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
      // Cart simplification 2026-10-05: rerender() replaces innerHTML, so an expanded pack
      // would snap shut on every stepper tap - the one place a shopper is most likely to be
      // working. Capture which packs are open and re-open them below, as detailsOpen does.
      const packsOpen = Array.from(this.querySelectorAll('[data-hl-pack]'))
        .filter((d) => d.open)
        .map((d) => d.getAttribute('data-hl-pack'));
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
      // Round 13 (C29): the tier the ladder has currently awarded. Miss this one and the gift is granted once and
      // then never swapped, trimmed or swept again - while still looking perfectly correct on first paint.
      this.dataset.hlGiftTier = fresh.dataset.hlGiftTier || '';
      // Round 13 (C30): "swap" / "remove" / absent. Re-synced here so giftChangedToast() sees the SERVER's verdict
      // on this render rather than the one it already cleared on the last one.
      this.dataset.hlGiftChanged = fresh.dataset.hlGiftChanged || '';
      this.classList.toggle('is-gift-pending', fresh.classList.contains('is-gift-pending'));
      this.readConfig();
      window.scrollTo(0, scrollY);
      const track = this.querySelector('[data-hl-recs-track]');
      if (track) track.scrollLeft = recsX;
      if (focusSel) this.querySelector(focusSel)?.focus({ preventScroll: true });
      if (sheetOpen) { this.sheet = null; this.lockScroll(false); }
      if (detailsOpen) this.toggleDetails(true);
      packsOpen.forEach((id) => {
        const d = this.querySelector('[data-hl-pack="' + id + '"]');
        if (d) d.open = true;
      });
      this.bindView();
      // Round 12: the server has just recomputed cart_set from the real cart, so this is where a second pass
      // happens (a sweep that uncovered an award, a normalisation after a multi-add). It is a no-op in the
      // ordinary case because the attribute is empty; if a mutation is still in flight, cartSetBusy blocks it,
      // and enqueue() clears that flag BEFORE its own rerender() on the error path, which makes that a retry.
      this.applyCartSet();
      this.announce();
      const cart = await fetch('/cart.js').then((r) => r.json()).catch(() => null);
      if (cart) {
        document.dispatchEvent(new CustomEvent('cart:updated', { detail: { cart, source: 'hl-bag' } }));
        /* RE-DECIDE THE BAND, not just repaint it. Mory, 2026-09-30: "the customer would have to
           refresh their device as they cross over the threshold from Celeste30 to Celeste50".

           This spot used to call couponPaint() alone, under a comment claiming the coupon was
           re-evaluated "after every cart change". It was not. bootCoupon() - the only caller of
           autoCoupon() - had a single call site in this file, connectedCallback, and
           connectedCallback does not run again: rerender() replaces `this.innerHTML` only, so the
           <hl-bag> element survives every mutation and is never upgraded a second time. The band was
           therefore chosen once per page load. Raise the quantity past $199 inside the bag and the
           cart kept CELESTE30 until a reload - with every figure around it repainting correctly,
           which is what made it look fine.

           Gated exactly as bootCoupon() gates it, so a store that has not moved the attach into the
           bag is untouched.

           IT TERMINATES. couponAutoSeen is keyed on item_count, items_subtotal_price and the codes
           on the cart, so attaching a code gives one more pass, that pass re-decides the same band
           and leaves the cart identical, and the pass after it sees a signature it has already
           handled and returns at once.

           A cheaper short-circuit - "the attached code already matches the band implied by
           items_subtotal_price, so skip" - is deliberately NOT used: a code that has broken Buy 2
           Get 1 Free inflates items_subtotal_price to match itself, so that test would agree with
           the broken cart and never repair it. */
        this.couponPaint();
        // Hand over the cart just fetched above: autoCoupon() used to fetch /cart.js again a few
        // milliseconds later for the same answer.
        if (this.couponApplyInBag()) this.autoCoupon(cart);
      }
    }

    /* Round 9 (a11y): every mutation replaces the whole bag, so the new total was silent for a screen reader -
       a live region INSIDE the swapped subtree is destroyed and re-created, which browsers do not announce. This
       one lives on <body>, outside the swap, and is written after each re-render. The checkout step already had
       one (sections/hl-checkout.liquid [data-hl-live]); the two surfaces now behave the same way. */
    announce() {
      // Round 14: the guard used to be `is-booting`, the class the money mask rode on. That class is gone with the
      // discount-code strip, so the same thing is said directly: the re-render caused by a BOOT mutation (the
      // protection auto-add, the gift sweep) is not a change the shopper made, and is not announced. Every later
      // re-render is.
      if (this.suppressAnnounce) { this.suppressAnnounce = false; return; }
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
      // "+ Add another" opens the quick-view sheet rather than mutating the line, so it never
      // triggers a re-render itself - but keep its focus key so a re-render from elsewhere
      // (an add made INSIDE the sheet) restores focus to the button the shopper actually used.
      if (line && a.dataset.hlAgain !== undefined) return `[data-hl-line][data-key="${CSS.escape(line.dataset.key)}"] [data-hl-again]`;
      if (line && a.dataset.hlQty) return `[data-hl-line][data-key="${CSS.escape(line.dataset.key)}"] [data-hl-qty="${a.dataset.hlQty}"]`;
      return null;
    }

    // Round 13 (C27): ms is optional and defaults to the 2000 every existing caller relied on. The free-gift change
    // notice passes 2500 - Halara's own toast runs ~2.5 s (README §6.6).
    toast(text, ms) {
      const t = this.querySelector('[data-hl-toast]');
      if (!t || !text) return;
      t.textContent = text;
      t.hidden = false;
      clearTimeout(this.toastTimer);
      this.toastTimer = setTimeout(() => { t.hidden = true; }, ms || 2000);
    }

    /* ---------------- discount codes ----------------
       Round 14 (BLOCKER 1 + 2). There is nothing here any more, and that is the fix.

       bootCode(), probeCode() and stripCode() used to read the codes on the cart, copy them into the `_hl_code`
       cart attribute and then call cartDiscountCodesUpdate to take them off, so the bag could render a cart other
       than the one Shopify held; /cart?view=hl-checkout re-applied them on load. Measured consequence: a cart
       Shopify priced at $76.42 rendered as "Subtotal $80.92 / Saved $28.98", and a bag showing $76.42 and "Yay!
       You've earned free shipping!" became $72.17 - under the $75 bar - one click later. Two screens rendering
       different carts cannot be made to agree, so the mechanism is deleted rather than patched.

       The bag now renders cart.total_price, item.final_line_price and Shopify's own discount_allocations. An
       applied code is shown as its own Price Details row, named from the discount application, because Shopify
       will charge it. Nothing in this file writes or reads `_hl_code`, and nothing calls the Storefront API.
       If a code ever needs removing, that is the shopper's action at checkout, not the bag's. */

    /* ---------------- order coupon: auto-apply the best qualifying tier ----------------
       Round 21 (PHASE 1). Measured mechanism - docs/halara-cart-drawer/discount-governance/
       coupon-autoapply-mechanism.md, 2026-09-25:

         attach   POST /cart/update.js   {"discount": "<CODE>"}     no navigation, no checkout round-trip
         clear    POST /cart/update.js   {"discount": ""}

       /cart.js reflects the attach on the very next read - total_price drops, original_total_price keeps
       retail, cart_level_discount_applications gains the entry, discount_codes gains {code, applicable} - and
       CHECKOUT MATCHES /cart.js TO THE CENT. That agreement is the whole licence for this code to exist: the
       bag renders the reduced figure Shopify will really charge, so nothing is advertised that a later screen
       has to make true. Halara defers with "Apply Coupon code, Giftcard on the next step" because Halara's
       cart cannot see its coupon. Ours can, so we do not copy the deferral.

       MEASURED AND REJECTED - do not reintroduce any of these:
         GET /cart?discount=<CODE>            does not attach at all
         GET /discount/<CODE>                 attaches, but dumps the shopper on the homepage
         GET /discount/<CODE>?redirect=/cart  attaches, but STRIPS the query string, so it cannot come back
                                              to ?view=halara
         POST /cart (form-encoded, checkout=) attaches, but forces the shopper into checkout

       Three rules bound everything below, in order:
         RULE 1  never touch a code the bag did not put there (couponSync)
         RULE 2  never leave the shopper worse off  (couponApply - the safety rule)
         RULE 3  always offer a way out            (removeCoupon)
    */

    // The tier ladder, richest first, or null when the section has not authorised an attach. `auto` is false
    // unless the merchant ticked both boxes AND the campaign end date is still in the future, so a finished
    // campaign turns this off with no code change.
    couponCfg() {
      const c = (this.cfg && this.cfg.coupon) || null;
      // Round 22: gated on `live` (the campaign window), NOT on `auto` (the retired auto-apply
      // permission, now always false). Tiers are sorted richest-first below, so a claim on a big
      // cart takes the $50 before the $30.
      if (!c || c.live !== true || !Array.isArray(c.tiers)) return null;
      const tiers = c.tiers
        .filter((t) => t && t.code && Number(t.min) > 0)
        .map((t) => ({ code: String(t.code).toUpperCase(), min: Number(t.min) }))
        .sort((a, b) => b.min - a.min);
      if (!tiers.length) return null;
      // `replaceable` is every code the STORE owns: our tiers plus the fixed-amount ladder the
      // capture hands out. A code outside this set belongs to the shopper and is never disturbed.
      const codes = tiers.map((t) => t.code);
      const store = Array.isArray(c.storeCodes)
        ? c.storeCodes.map((s) => String(s).toUpperCase()).filter(Boolean) : [];
      return { tiers, codes, replaceable: codes.concat(store) };
    }

    cartJson() {
      return fetch('/cart.js', { headers: { Accept: 'application/json' } }).then((r) => r.json());
    }

    // The cart's MERCHANDISE, independent of any discount. Deliberately not keyed on item.key: a line's key is
    // rewritten whenever a code is applied or removed (see changeQty), so a key-based signature would change
    // on our own attach and re-arm the whole evaluation on every single render.
    couponSig(cart) {
      return (cart.items || []).map((i) => `${i.variant_id}x${i.quantity}`).sort().join(',');
    }

    couponCodesOn(cart, cfg) {
      return (cart.discount_codes || []).map((d) => String(d.code || '').toUpperCase())
        .filter((code) => cfg.codes.indexOf(code) !== -1);
    }

    /* ================= ROUND 22: CLAIM, NOT AUTO-APPLY =================
       Round 21 attached the best qualifying code on first paint and after every cart change. The parity
       walk of 2026-09-25 measured two costs that are not acceptable on a live store:

         1. couponApply() opened with POST /cart/update.js {"discount":""} to measure a clean baseline.
            {"discount":""} clears EVERY code on the cart, so a shopper who typed their own code, or who
            arrived on a /discount/<CODE> link, lost it on the next render. Measured: a durable CELESTE50
            survived an unrelated note update and a variant add, then was wiped by simply loading /cart.

         2. An order-level code is mutually exclusive with any automatic discount that is not combinable
            with it, and Shopify keeps only the larger. Attaching a code could therefore silently DELETE
            a bigger automatic discount the shopper already had.

       A claim removes both: nothing is posted until the shopper presses the control, so the bag never
       clears a code it did not attach and never trades one discount for another behind their back.

       WHAT IS STORED, AND WHERE. localStorage holds the claim instant only. It is per-browser and it
       drives nothing but chrome - which of two spans is visible, and the clock. Money is untouched: the
       code is attached by Shopify through /cart/update.js and every figure in the bag is still read back
       out of Shopify's own cart payload. A private window, blocked site data or a thrown accessor leaves
       the card in its unclaimed state, which is the correct fallback - it offers the coupon again.
       ==================================================================== */

    // Read off the section payload, so the merchant can move the attach point without a deploy.
    couponApplyInBag() {
      return !!(this.cfg && this.cfg.coupon && this.cfg.coupon.applyInBag === true);
    }

    couponClaimedAt() {
      try {
        var v = parseInt(localStorage.getItem('hl-coupon-claimed-at') || '', 10);
        return isFinite(v) && v > 0 ? v : 0;
      } catch (e) { return 0; }
    }

    couponMarkClaimed() {
      /* MIRRORED TO THE CART, because the Order Confirmation step is what enforces the claim.
         localStorage is per-browser and can be blocked outright - the shipping address needed the
         same treatment for the same reason. Without the mirror a shopper with site data blocked
         presses Claim here, walks to the next step, and is told the coupon is not theirs. The
         attribute also lands on the order, so a claim is visible in admin. */
      var now = Date.now();
      try { localStorage.setItem('hl-coupon-claimed-at', String(now)); } catch (e) { /* chrome only */ }
      this.post('/cart/update.js', { attributes: { _hl_coupon_claimed: String(now) } })
        .catch(function () { /* best effort - the claim is already true in this browser */ });
    }

    // Two spans and two controls ship in every render; this picks which pair the shopper sees. Called on
    // boot and after every re-render, because the section render replaces the markup wholesale.
    couponPaint() {
      /* A LAPSED COUPON IS NOT A CLAIMED ONE. Without this the card kept the timer row on screen
         after the deadline and rendered a frozen 00:00:00 - telling the shopper they hold something
         that has run out, while the code underneath still worked. Past the deadline the pitch and
         the Claim control come back instead. */
      var deadline = this.couponDeadline();
      var withinWindow = !deadline || deadline > Date.now();
      var claimed = this.couponClaimedAt() > 0 && !this.couponOptedOut() && withinWindow;
      var show = function (sel, on) {
        Array.prototype.forEach.call(document.querySelectorAll(sel), function (el) {
          if (on) el.removeAttribute('hidden'); else el.setAttribute('hidden', '');
        });
      };
      show('[data-hl-coupon-pitch]', !claimed);
      show('[data-hl-coupon-timer]', claimed);
      show('[data-hl-coupon-claim]', !claimed);
      show('[data-hl-coupon-addlink]', claimed);
      // The at/above-top-tier reminder row. Rendered by Liquid whenever the basket clears the top
      // minimum, but only shown to a shopper who actually holds the coupon.
      show('[data-hl-coupon-expiring]', claimed);
      this.couponClock();
    }

    /* WHAT THE CLOCK COUNTS TO, in one place because two callers need the same answer.

       It used to count 48 hours from the shopper's own tap on Claim. That deadline was fiction: this
       clock attaches nothing and removes nothing, so when it elapsed the coupon carried on working
       and the card simply froze at 00:00:00 - which is exactly how Mory found it, days after a claim
       recorded on 2026-09-29.

       So it counts to coupon_campaign_end instead: the moment the code genuinely stops applying, and
       the same timestamp that decides coupon_live. The claim window stays as the fallback for a card
       that has no campaign end configured, so older setups keep their old behaviour. */
    couponDeadline() {
      var card = document.querySelector('[data-hl-coupon-card]');
      if (!card) return 0;
      var ends = parseInt(card.getAttribute('data-hl-coupon-ends') || '0', 10);
      if (ends > 0) return ends * 1000;
      var at = this.couponClaimedAt();
      if (!at) return 0;
      var hours = parseFloat(card.getAttribute('data-hl-coupon-hours') || '48') || 48;
      return at + hours * 3600 * 1000;
    }

    /* The countdown itself. Display only: it attaches nothing and removes nothing - the code stays
       valid until its campaign end, which is now also what this clock counts to. */
    couponClock() {
      var card = document.querySelector('[data-hl-coupon-card]');
      var out = document.querySelector('[data-hl-coupon-clock]');
      if (this.couponTimer) { clearInterval(this.couponTimer); this.couponTimer = null; }
      if (!card || !out) return;
      var deadline = this.couponDeadline();
      /* Nothing to count to, or it has already passed: render no clock at all rather than zeros.
         couponPaint has already put the card back into its unclaimed state. */
      if (!deadline || deadline <= Date.now()) return;
      var self = this;
      var pad = function (n) { return (n < 10 ? '0' : '') + n; };
      var tick = function () {
        var left = Math.floor((deadline - Date.now()) / 1000);
        if (left < 0) left = 0;
        var d = Math.floor(left / 86400);
        var h = Math.floor((left % 86400) / 3600);
        var m = Math.floor((left % 3600) / 60);
        var s = left % 60;
        out.textContent = (d > 0 ? d + ' DAY ' : '') + pad(h) + ':' + pad(m) + ':' + pad(s);
        if (left === 0 && self.couponTimer) { clearInterval(self.couponTimer); self.couponTimer = null; }
      };
      tick();
      this.couponTimer = setInterval(tick, 1000);
    }

    /* THE BAG NEVER CARRIES THE COUPON WHEN THE REVIEW STEP OWNS IT.

       Measured: a shopper who reaches /cart?view=review has the code attached there, and Shopify keeps
       it on the cart. Walking BACK to the bag then showed "$189.70" and "CELESTE50 applied. Add another
       Coupon code, Giftcard on the next step" - the discounted total on the one screen that, in this
       model, is supposed to show the undiscounted one. The reference's bag never shows the coupon.

       So when the review step owns the attach (coupon_apply_in_bag off), the bag drops OUR code on
       load and the review step re-attaches it. RULE 1 is intact: only a code in our own tier list is
       ever removed, so a code the shopper typed or arrived with is untouched. The strip runs through
       enqueue(), so the re-render that follows repaints every figure from Shopify's fresh payload -
       the bag is never left showing a total the cart no longer holds. */
    bootCoupon() {
      this.couponPaint();
      if (this.couponApplyInBag()) { this.autoCoupon(); return; }
      var cfg = this.couponCfg();
      if (!cfg) return;
      var self = this;
      this.cartJson().then(function (cart) {
        var ours = self.couponCodesOn(cart, cfg);
        if (!ours.length) return;
        // Anything unfamiliar on the cart alongside ours is the shopper's; leave the whole cart alone.
        var all = (cart.discount_codes || []).map(function (d) { return String(d.code || '').toUpperCase(); });
        if (all.some(function (c) { return cfg.codes.indexOf(c) === -1; })) return;
        self.enqueue(function () { return self.post('/cart/update.js', { discount: '' }); },
          function () { self.couponPaint(); }, function () { self.couponPaint(); });
      }).catch(function () { /* the cart on screen is still Shopify's own */ });
    }

    /* AUTO-ATTACH. Mory, 2026-09-30: "it should apply automatically, they shouldn't have to worry about
       applying it." So boot runs the same claim the button runs, with the same RULE 2 tier pricing, and
       the shopper never presses anything.

       This is NOT the retired coupon_autoapply. That one attached a code without pricing the
       alternatives, which is why its own schema note says it "cleared codes the shopper brought
       themselves and could silently displace a larger automatic discount". Both faults are answered
       here rather than reintroduced: a cart that already carries ANY code is left untouched, so a code
       the shopper typed or arrived on a link with is never disturbed; and the attach goes through
       RULE 2, which prices every tier against the same baseline and keeps the cheapest outcome, so the
       CELESTE50-destroys-the-BXGY case cannot happen.

       The pre-check keeps the ordinary small cart silent. The bar is the LARGER of the two subtotals
       because Shopify measures a discount-code minimum on a different base than this bag measures its
       own ladders; over-shooting costs one round-trip, under-shooting would silently skip a cart that
       qualifies. */
    autoCoupon(known) {
      var self = this;
      /* PENDING IS A COUNTER, NOT A BOOLEAN, and it is what holds the CHECKOUT gate shut. The pass
         that follows an attach is scheduled from inside rerender(), which runs BEFORE the finishing
         callback of the pass that caused it - so a boolean would be raised by pass 2 and then
         cleared by pass 1, opening the gate while the cart was still being rewritten. Counting means
         the gate opens only when the last pass standing has finished. */
      self.couponPending = (self.couponPending || 0) + 1;
      var stop = function () { self.couponPending = Math.max(0, (self.couponPending || 1) - 1); };
      var cfg = this.couponCfg();
      if (!cfg || !cfg.tiers || !cfg.tiers.length) return stop();
      if (this.couponOptedOut()) return stop();
      /* `known` is the cart rerender() has already fetched. Only the cheap pre-checks below read it -
         whether a band is even reachable and whether this state has been handled - and claimCoupon()
         takes its own fresh read for the decision itself, because that one runs after the queue
         drains and must not trust anything measured before it. */
      Promise.resolve(known || this.cartJson()).then(function (cart) {
        /* A code we do not RECOGNISE is the shopper's own - a creator code, one they were given -
           and swapping it for a cheaper total would still be wrong, because it throws away the
           attribution the code exists to carry. Leave the whole cart alone.
           A code the STORE owns is a different thing: FRE100 is the $8 prize from the capture, and
           it must not stand in the way of the $50 the basket has earned. It stays a candidate, and
           RULE 2 below only swaps it out if the shopper really does pay less. */
        var codes = (cart.discount_codes || []).map(function (d) { return String(d.code || '').toUpperCase(); });
        if (codes.some(function (c) { return cfg.replaceable.indexOf(c) === -1; })) return stop();
        var bar = Math.max(cart.total_price || 0, cart.items_subtotal_price || 0);
        var reachable = cfg.tiers.some(function (t) { return bar >= (t.min || 0); });
        if (!reachable) return stop();
        /* ONCE PER CART STATE. Attaching a code is a cart write, a cart write re-renders, and a
           re-render calls this again, so something has to stop it - but the first answer is not
           always the right one and the guard must not freeze it.

           RULE 2 prices every tier against THE CART AS IT STANDS, so whatever code is already on
           the cart is part of the measurement. Measured live, 10 items, $239.70, holding FRE100:
           applying CELESTE50 re-cut the Buy 2 Get 1 Free allocation and came back not applicable,
           so CELESTE30 won at $209.70; run again from CELESTE30, CELESTE50 measured applicable and
           won at $189.70. The walk is sensitive to what it starts from, and it corrects itself as
           long as it is allowed to run again. An earlier key of item_count plus subtotal - chosen
           because an attach changes neither - did stop the loop, but it also froze that $209.70 and
           nothing re-evaluated until the shopper happened to reload.

           So the key carries the codes too, and every state seen is remembered rather than just the
           last one. Termination does not rest on reaching a fixed point: a state already in the set
           is never evaluated twice, so the passes are bounded by the number of distinct cart states,
           and a two-code oscillation stops on its second visit. */
        var sig = cart.item_count + ':' + cart.items_subtotal_price + ':' + codes.join(',');
        if (!self.couponAutoSeen) self.couponAutoSeen = {};
        if (self.couponAutoSeen[sig]) return stop();
        self.couponAutoSeen[sig] = 1;
        self.claimCoupon(null, true, stop);
      }).catch(function () { stop(); /* the cart on screen is still Shopify's own */ });
    }

    /* The claim. Walks the tiers best-first and keeps the FIRST one that genuinely leaves the shopper
       paying less than they were paying a moment ago - RULE 2, carried over from round 21 unchanged and
       for the same reason: `applicable` alone is not enough, because Shopify may accept a code and then
       discard a larger automatic discount to make room for it, leaving the shopper worse off. The baseline
       is the cart AS IT STANDS, not a cleared cart, so a code the shopper attached themselves is never
       disturbed. If no tier improves on it the claim is still recorded - the shopper has the coupon, the
       basket just is not big enough yet, which is precisely the state the bottom row describes. */
    // The value of every NON-CODE allocation on the cart: the product offers (Buy 2 Get 1 Free, the
    // volume breaks) that a code can displace. Used only to break a tie between two codes that cost
    // the shopper the same, so the one that leaves the offer card intact wins.
    couponProductDiscount(cart) {
      return (cart.items || []).reduce((sum, i) => sum
        + (i.line_level_discount_allocations || [])
          .filter((a) => a.discount_application && a.discount_application.type !== 'discount_code')
          .reduce((n, a) => n + (a.amount || 0), 0), 0);
    }

    claimCoupon(btn, auto, onSettled) {
      const cfg = this.couponCfg();
      if (btn) btn.disabled = true;
      // A PRESS clears the opt-out, because pressing is the shopper saying they want it. BOOT must not:
      // autoCoupon() already refused to run for a shopper who pressed REMOVE, and clearing the flag here
      // would hand it straight back to them on the next render.
      if (!auto) {
        this.couponOff = false;
        try { sessionStorage.removeItem('hl-coupon-optout'); } catch (e) { /* chrome only */ }
      }
      // The claim is recorded before any network call. The shopper pressed the control; that is true
      // whether or not a tier qualifies on this basket, and the countdown is about the coupon they now
      // hold, not about this cart.
      //
      // On the AUTO path it is recorded at the other end instead, once a tier has actually won. Writing
      // it here would POST an attribute on every boot, an attribute write is a cart change, a cart change
      // re-renders, and a re-render calls bootCoupon() again: an unbounded loop on every cart too small
      // to qualify. Recording it only on a win is also what it means - nobody claimed anything.
      if (!auto) this.couponMarkClaimed();
      this.couponPaint();
      const done = () => {
        if (btn) btn.disabled = false;
        // rerender() replaces innerHTML, so the control and both spans are NEW elements by now.
        this.couponPaint();
        // Releases this pass's hold on the CHECKOUT gate. See autoCoupon() on why it is counted.
        if (onSettled) onSettled();
      };
      /* DOES CLAIMING ATTACH THE CODE? Measured on halara.com: no. Their bag prints the UNDISCOUNTED
         subtotal ($249.75 on their own screenshot) and the coupon is applied one page later, on the
         Order Confirmation step, which opens with "We've automatically applied the best coupon for
         you!" and prints $199.75. Claiming is the shopper saying "that one is mine" - it starts the
         countdown and nothing else.

         So by default this control records the claim and stops. sections/hl-review.liquid attaches
         the code, against the REAL cart, and prints Shopify's own total. applyInBag flips it back to
         attaching here, which is what this build did before round 22. */
      if (!cfg || !this.couponApplyInBag()) { done(); return; }
      /* THROUGH enqueue(), NOT AROUND IT. enqueue() holds the mutation lock for the whole task and then
         awaits rerender() before onDone. Calling rerender() from inside the task returned a promise
         nobody awaited, so the bag kept painting the PRE-claim total: measured $159.80 on screen against
         a charged $149.75. That is the one defect this build may not ship. */
      this.enqueue(async () => {
        const before = await this.cartJson();
        const baseline = before.total_price;
        const baseOffers = this.couponProductDiscount(before);
        const already = this.couponCodesOn(before, cfg);
        /* RESTORE WHAT WAS ACTUALLY HELD, not just our own. This read `already[0] || ''`, and
           `already` is only ever OUR tier codes - so on a cart carrying FRE100 it was empty, and a
           walk that found no improvement restored to '', deleting the shopper's $8 prize as the
           price of discovering it was the best offer they had. */
        const heldAll = (before.discount_codes || []).map((d) => String(d.code || '').toUpperCase());
        const restore = () => this.post('/cart/update.js', { discount: heldAll.length ? heldAll[0] : '' });
        /* A PRESS stops here when one of ours is already on: there is nothing a press can add.
           The AUTO path must not, because this is exactly the upgrade case - the basket has grown
           past the next bar and CELESTE30 should become CELESTE50. RULE 2 prices the incumbent as
           the baseline, so it is only displaced if the shopper ends up paying less. */
        if (!auto && already.length) return null;

        /* ==========================================================================================
           RULE 2 - THE SAFETY RULE, and why it now PRICES EVERY TIER instead of taking the first win.

           The first cut walked the tiers richest-first and kept the first one that beat the baseline.
           That is wrong whenever a bigger coupon knocks out a product offer to qualify for itself.
           Measured on this store, 5 x variant 44385620656179 ($39.95), Buy 2 Get 1 Free live:

             no code      items_subtotal 15980   total 15980   1 free unit
             CELESTE30    items_subtotal 15980   total 12980   1 free unit   <- BXGY survives
             CELESTE50    items_subtotal 19975   total 14975   0 free units  <- BXGY destroyed

           CELESTE50 ($199 minimum) only reaches its own bar by dropping the BXGY, which puts the cart
           back to full retail; it then hands back $50 of the $39.95 it just took. CELESTE30 clears its
           $159 bar WITH the offer applied, so both stack. The richest-first loop stopped at CELESTE50
           and charged the shopper $19.95 MORE while making the offer card read "Unlock Buy 2, Get 1
           Free" over leggings they had already earned a free one for.

           So every tier is now priced against the same baseline and the CHEAPEST result wins. Ties go
           to the candidate that leaves the most product-offer money on the cart, so when two codes cost
           the shopper the same the offer card stays intact. A tier that cannot beat the baseline at all
           is discarded and the cart is restored exactly as it was.
           ========================================================================================== */
        /* ==========================================================================================
           THE BAND IS A PROMISE, NOT A SEARCH.  Mory, 2026-09-30:
           "my offer promises that if they spend $199+ they will receive $50 off (CELESTE50) and when
            they spend $159-199 they will receive $30 off (CELESTE30)."

           Everything above this line describes the previous policy: price every tier against the
           baseline, keep whichever comes out cheapest. That is the right answer to a different
           question, and it is how a $239.70 basket reached checkout holding CELESTE30. Measured
           directly against Shopify on that exact basket - no theme code involved:

               no code      $239.70    Buy 2 Get 1 Free intact, 3 free units
               CELESTE30    $209.70    intact
               CELESTE50    $189.70    intact

           CELESTE50 is $20 better and costs no free unit, so the walk was not choosing CELESTE30 on
           the merits: it measured differently depending on which code the cart happened to hold when
           it started. A promise cannot depend on that.

           Tiers arrive sorted richest-first, so the FIRST band the basket clears is the promised one,
           and the loop stops there. Two rails survive, and only two:

             * `applicable` - Shopify measures a code minimum on its own basis, so if it disagrees
               that the basket clears the bar, step down a band rather than attach a dead code.
             * the floor - if taking the band would cost MORE than the cart already costs, it is not
               taken. That is the Buy 2 Get 1 Free case recorded above, where a richer code reaches
               its own minimum only by destroying a free unit. Real on this catalogue; when it
               happens the band steps down and the shopper keeps the cheaper cart.
           ========================================================================================== */
        /* ==========================================================================================
           THE OFFER IS MEASURED FIRST, AND THE OFFER IS UNTOUCHABLE.

           Mory, 2026-09-30, with a screenshot of five leggings all charged and no free one: "there
           should never be a scenario where someone adds 5 of the same item that has offer Buy 2 Get 1
           Free and they have to pay for all and are not awarded the offer."

           Measured directly against Shopify, 5 x $39.95:

               no code      payable $159.80   1 free unit
               CELESTE30    payable $129.80   1 free unit     <- the band this basket has earned
               CELESTE50    payable $149.75   0 free units    <- buys its own $199 bar with the free one

           CELESTE50 cannot clear $199 on this basket honestly. It gets there by cancelling Buy 2 Get
           1 Free, which pushes the subtotal from $159.80 back up to $199.75 - and that is the trap the
           previous version walked into, because it read the band off the cart AS IT STOOD. Once
           CELESTE50 was on, the cart being measured was the one CELESTE50 had already inflated, so the
           wrong band justified itself again on every pass. Self-sustaining, and invisible unless you
           count the free units. The "never worse off" rail did not catch it either - its baseline was
           the inflated cart too.

             1. THE BAND IS READ OFF A CLEAN CART. Any code the STORE owns comes off first, so the
                figure the bands are compared against is the payable subtotal with the offer intact.
                A code we do not recognise is the shopper's and is never removed.

             2. A CANDIDATE THAT MOVES THE OFFER IS REJECTED OUTRIGHT - not preferred against, not
                weighed. Free units and line-level offer money must both come back identical to the
                clean cart, or the band steps down. No total is cheap enough to justify taking a free
                item away from someone who earned it.
           ========================================================================================== */
        const offerOf = (c) => ({
          money: this.couponProductDiscount(c),
          units: (c.items || []).reduce((n, i) => n + (i.final_price === 0 ? i.quantity : 0), 0)
        });
        const owned = cfg.replaceable || cfg.codes || [];
        const oursOnly = heldAll.length > 0 && heldAll.every((c) => owned.indexOf(c) !== -1);
        const clean = oursOnly ? await this.post('/cart/update.js', { discount: '' }) : before;
        const cleanOffer = offerOf(clean);
        const floor = clean.total_price;           // what they pay with the offer and no code at all
        const bar = clean.items_subtotal_price;    // payable subtotal, offer intact - the band figure
        let best = null;
        for (let i = 0; i < cfg.tiers.length; i += 1) {
          const t = cfg.tiers[i];
          if (bar < t.min) continue;                       // this basket has not earned this band
          const next = await this.post('/cart/update.js', { discount: t.code });
          const live = (next.discount_codes || [])
            .some((d) => String(d.code || '').toUpperCase() === t.code && d.applicable);
          if (!live) continue;                             // Shopify disagrees - try the band below
          const got = offerOf(next);
          if (got.units !== cleanOffer.units || got.money !== cleanOffer.money) continue;  // offer moved
          if (next.total_price > floor) continue;          // never worse than no code at all
          best = { code: t.code, total: next.total_price, cart: next };
          break;                                           // the promised band, taken
        }
        if (!best) {
          /* Nothing qualified. Leave the cart as the shopper would have had it WITHOUT us: the offer
             intact and no code of ours clinging on. restore() is only right when the code on the cart
             was genuinely theirs - putting one of ours back here is how a basket keeps an inflated
             subtotal and a missing free item. */
          await (oursOnly ? this.post('/cart/update.js', { discount: '' }) : restore());
          return null;
        }
        if (auto) {
          /* The claim is recorded HERE, not up front: a tier has won, so the shopper really does hold
             the coupon and the countdown the bag prints is now true.

             ONLY ONCE, THOUGH. This runs after every successful attach, which is every cart change,
             and couponMarkClaimed() POSTs the attribute with a fresh Date.now() - a round trip
             measured at 895-1024ms on the live theme, and a countdown that silently restarted every
             time the shopper touched the cart ("expires in 1 DAY 23:59", for ever). When the cart
             already carries a claim, the ORIGINAL timestamp is mirrored into localStorage instead:
             no network, and the clock keeps running from when the coupon was actually claimed. */
          const claimedAt = before.attributes && before.attributes._hl_coupon_claimed;
          if (claimedAt) {
            try { localStorage.setItem('hl-coupon-claimed-at', String(claimedAt)); } catch (e) { /* chrome only */ }
          } else {
            this.couponMarkClaimed();
          }
          /* AND THE RESULTING STATE IS RECORDED, so the pass rerender() fires next does not re-derive
             it. That pass is keyed on item count, subtotal and codes - all three known the moment the
             winning probe returned - and without this it ran the entire clear/probe/attach walk again
             only to choose the band this pass just chose. Measured at ~2.4s and 11 extra requests on a
             single quantity tap. It decides nothing differently; it stops re-deciding what is settled.
             couponMarkClaimed() writes a cart ATTRIBUTE, which moves none of the three figures. */
          if (!this.couponAutoSeen) this.couponAutoSeen = {};
          const fin = best.cart;
          const fcodes = (fin.discount_codes || []).map((d) => String(d.code || '').toUpperCase());
          this.couponAutoSeen[fin.item_count + ':' + fin.items_subtotal_price + ':' + fcodes.join(',')] = 1;
        }
        /* NO RE-ATTACH. The loop breaks the moment a band is accepted, so the winning probe was the
           last write this task made and the cart already holds best.code - posting it again was a
           second round trip that changed nothing. The note that used to sit here, about keeping the
           final state "independent of loop order", predates that break. */
        return best.cart;
      }, done, done);
    }

    // Per-viewer, per-session, and never read back as a promise: it records only that the shopper pressed
    // REMOVE, so the bag stops re-attaching. sessionStorage can throw or come back empty (private windows,
    // blocked site data), in which case the in-memory flag still holds for this page.
    couponOptedOut() {
      if (this.couponOff) return true;
      try { return sessionStorage.getItem('hl-coupon-optout') === '1'; } catch (e) { return false; }
    }

    // RULE 3 - the shopper can always take it off, with the same primitive that put it on.
    removeCoupon(btn) {
      if (btn) btn.disabled = true;
      this.couponOff = true;
      try { sessionStorage.setItem('hl-coupon-optout', '1'); } catch (e) { /* private window: in-memory only */ }
      this.couponLastSig = null;
      this.enqueue(() => this.post('/cart/update.js', { discount: '' }), null, (err) => {
        this.couponOff = false;
        try { sessionStorage.removeItem('hl-coupon-optout'); } catch (e) { /* nothing to undo */ }
        this.toast(err.message);
      });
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
      // RETURNED, so a caller can wait for the change to land. The opt-out link needs this:
      // it has to know protection is really gone before it sends the shopper to checkout.
      return this.enqueue(async () => {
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
        const max = Math.max(0, track.scrollWidth - track.clientWidth);
        const prev = this.querySelector('[data-hl-recs-nav="-1"]');
        const next = this.querySelector('[data-hl-recs-nav="1"]');
        // max === 0 means the whole rail already fits: both arrows are inert, so say so
        // rather than leaving two live controls that do nothing when pressed.
        if (prev) prev.disabled = max === 0 || track.scrollLeft < 4;
        if (next) next.disabled = max === 0 || track.scrollLeft >= max - 4;
      };
      track.addEventListener('scroll', update, { passive: true });
      // Whether the rail overflows depends on the viewport, so re-evaluate on resize.
      window.addEventListener('resize', update, { passive: true });
      update();
    }

    scrollRecs(dir) {
      const track = this.querySelector('[data-hl-recs-track]');
      if (!track) return;
      /* The card was `.hl-rec` before this rebuild renamed it to `.hl-cyf__item`, and the
         old selector was never updated - querySelector returned null, the step fell back to
         clientWidth * 0.8, and that was then doubled: a 566px jump on a rail with 27px of
         travel. Fall back to the first child rather than to a viewport fraction, so a future
         rename costs one card of accuracy instead of breaking the control. */
      const card = track.querySelector('.hl-cyf__item') || track.firstElementChild;
      const cs = getComputedStyle(track);
      const gap = parseFloat(cs.columnGap || cs.gap) || 0;
      const step = card ? card.getBoundingClientRect().width + gap : track.clientWidth;
      /* Clamp the DESTINATION rather than trusting the engine to clamp a delta. An
         out-of-range target is what leaves the rail parked past its last card showing an
         empty box, and it is also why Previous could not return to 0 from the end. */
      const max = Math.max(0, track.scrollWidth - track.clientWidth);
      const target = Math.min(max, Math.max(0, track.scrollLeft + dir * step));
      track.scrollTo({ left: target, behavior: 'smooth' });
    }
  }

  customElements.define('hl-bag', HlBag);
})();
