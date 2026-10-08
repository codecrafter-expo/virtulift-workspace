/* =========================================================================
   pill-header.js — Grüns-style floating pill header for Celeste L'Amour
   Defines two custom elements:
     <pill-header>   sticky pill header + nav panel + cart hand-off
     <pill-marquee>  seamless scrolling announcement ticker
   No dependencies. Safe to load with `defer`.
   ========================================================================= */
(function () {
  'use strict';

  var FOCUSABLE =
    'a[href],button:not([disabled]),input:not([disabled]),select:not([disabled]),textarea:not([disabled]),[tabindex]:not([tabindex="-1"])';

  var reduceMotion =
    window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;

  /* -----------------------------------------------------------------------
     Body scroll lock — reference counted so the nav panel and the cart
     drawer can never unlock each other.
     -------------------------------------------------------------------- */
  var lockCount = 0;

  function lockBody() {
    if (lockCount++ > 0) return;
    var sbw = window.innerWidth - document.documentElement.clientWidth;
    document.documentElement.style.setProperty('--ph-sbw', sbw + 'px');
    document.documentElement.classList.add('ph-locked');
  }

  function unlockBody() {
    if (lockCount === 0) return;
    if (--lockCount > 0) return;
    document.documentElement.classList.remove('ph-locked');
    document.documentElement.style.removeProperty('--ph-sbw');
  }

  /* =======================================================================
     <pill-header>
     ==================================================================== */
  class PillHeader extends HTMLElement {
    connectedCallback() {
      this.shell = this.querySelector('[data-ph-shell]');
      this.panel = this.querySelector('[data-ph-panel]');
      this.burger = this.querySelector('[data-ph-burger]');
      this.overlay = this.querySelector('[data-ph-overlay]');
      this.cartBtn = this.querySelector('[data-ph-cart]');
      this.badge = this.querySelector('[data-ph-badge]');

      this.condenseAt = parseInt(this.dataset.condenseAt || '120', 10);
      this.hideOnScroll = this.dataset.hideOnScroll === 'true';

      this.onKeydown = this.onKeydown.bind(this);
      this.onDocClick = this.onDocClick.bind(this);
      this.onScroll = this.onScroll.bind(this);

      if (this.burger) this.burger.addEventListener('click', this.togglePanel.bind(this));
      if (this.overlay) this.overlay.addEventListener('click', this.closePanel.bind(this));
      if (this.cartBtn) this.cartBtn.addEventListener('click', this.onCartClick.bind(this));

      this.bindAccordions();
      this.bindScroll();
      this.syncCartCount();
      this.watchCart();

      // Theme editor: re-init cleanly when the section is re-rendered.
      document.addEventListener('shopify:section:load', this.syncCartCount.bind(this));
    }

    disconnectedCallback() {
      document.removeEventListener('keydown', this.onKeydown);
      document.removeEventListener('click', this.onDocClick);
      window.removeEventListener('scroll', this.onScroll);
      if (this.dataset.panelOpen === 'true') unlockBody();
    }

    /* ---------------------------- nav panel ---------------------------- */
    togglePanel(event) {
      if (event) event.preventDefault();
      this.dataset.panelOpen === 'true' ? this.closePanel() : this.openPanel();
    }

    openPanel() {
      this.dataset.panelOpen = 'true';
      if (this.burger) this.burger.setAttribute('aria-expanded', 'true');
      if (this.panel) this.panel.removeAttribute('inert');
      lockBody();
      document.addEventListener('keydown', this.onKeydown);
      document.addEventListener('click', this.onDocClick, true);

      // Move focus into the panel so keyboard and screen-reader users land there.
      var first = this.panel && this.panel.querySelector(FOCUSABLE);
      if (first) window.requestAnimationFrame(function () { first.focus(); });
    }

    closePanel(event) {
      if (event) event.preventDefault();
      if (this.dataset.panelOpen !== 'true') return;
      this.dataset.panelOpen = 'false';
      if (this.burger) {
        this.burger.setAttribute('aria-expanded', 'false');
        this.burger.focus();
      }
      if (this.panel) this.panel.setAttribute('inert', '');
      unlockBody();
      document.removeEventListener('keydown', this.onKeydown);
      document.removeEventListener('click', this.onDocClick, true);
    }

    onKeydown(event) {
      if (event.key === 'Escape') {
        this.closePanel();
        return;
      }
      if (event.key !== 'Tab' || !this.panel) return;

      // Focus trap
      var items = Array.prototype.filter.call(
        this.panel.querySelectorAll(FOCUSABLE),
        function (el) { return el.offsetParent !== null; }
      );
      if (this.burger) items.unshift(this.burger);
      if (!items.length) return;

      var first = items[0];
      var last = items[items.length - 1];
      if (event.shiftKey && document.activeElement === first) {
        event.preventDefault();
        last.focus();
      } else if (!event.shiftKey && document.activeElement === last) {
        event.preventDefault();
        first.focus();
      }
    }

    onDocClick(event) {
      if (this.dataset.panelOpen !== 'true') return;
      if (this.contains(event.target)) return;
      this.closePanel();
    }

    /* --------------------------- accordions ---------------------------- */
    bindAccordions() {
      var self = this;
      this.querySelectorAll('[data-ph-acc-btn]').forEach(function (btn) {
        // The button lives inside an <h3>, so it is NOT a sibling of the
        // panel — the open state has to live on the .ph__acc container.
        var acc = btn.closest('.ph__acc');
        if (acc && !acc.dataset.open) {
          acc.dataset.open = btn.getAttribute('aria-expanded') === 'true' ? 'true' : 'false';
        }
        btn.addEventListener('click', function () {
          var open = btn.getAttribute('aria-expanded') === 'true';
          if (self.dataset.accordionSingle === 'true' && !open) {
            self.querySelectorAll('[data-ph-acc-btn]').forEach(function (other) {
              other.setAttribute('aria-expanded', 'false');
              var oacc = other.closest('.ph__acc');
              if (oacc) oacc.dataset.open = 'false';
            });
          }
          btn.setAttribute('aria-expanded', String(!open));
          if (acc) acc.dataset.open = String(!open);
        });
      });
    }

    /* ------------------------- scroll behaviour ------------------------ */
    bindScroll() {
      this.lastY = window.scrollY;
      this.ticking = false;
      window.addEventListener('scroll', this.onScroll, { passive: true });
      this.applyScrollState(window.scrollY);
    }

    onScroll() {
      if (this.ticking) return;
      this.ticking = true;
      var self = this;
      window.requestAnimationFrame(function () {
        self.applyScrollState(window.scrollY);
        self.ticking = false;
      });
    }

    applyScrollState(y) {
      this.dataset.condensed = String(y > this.condenseAt);

      if (!this.hideOnScroll || this.dataset.panelOpen === 'true') {
        this.dataset.hidden = 'false';
        this.lastY = y;
        return;
      }
      var delta = y - this.lastY;
      if (Math.abs(delta) < 6) return;
      // Hide only once well past the fold, so the header never flickers at the top.
      this.dataset.hidden = String(delta > 0 && y > this.condenseAt * 2);
      this.lastY = y;
    }

    /* ------------------------------ cart ------------------------------- */
    /* Hand off to the theme's own <cart-drawer> when one exists. The
       fallback chain below degrades to /cart so the button is never dead. */
    onCartClick(event) {
      var drawer =
        document.querySelector('#CartDrawer') ||
        document.querySelector('cart-drawer') ||
        document.querySelector('.cart-drawer');

      if (!drawer) return; // let the <a href="/cart"> navigate

      event.preventDefault();
      this.closePanel();
      drawer.classList.add('ph-cart-fullscreen');

      /*
       * Adapted for THIS theme. assets/theme.js defines <cart-drawer> as a
       * custom element that listens for a document-level 'cart-drawer:open'
       * event, and its own [data-cart-toggle] handler opens the drawer by
       * dispatching exactly that. So the event is the theme's real mechanism
       * and goes first. drawer.open() is kept as a direct fallback because the
       * element genuinely exposes that method.
       *
       * The reference's other two branches were removed: this theme has no
       * <drawer-toggle data-target="#CartDrawer">, and the generic open-state
       * attributes would fight <cart-drawer>'s own lifecycle, which manages
       * aria-hidden, the focus trap and the scroll lock itself.
       */
      document.dispatchEvent(new CustomEvent('cart-drawer:open', { bubbles: true }));
      if (!drawer.classList.contains('is-open') && typeof drawer.open === 'function') {
        drawer.open();
      }

      this.bindDrawerClose(drawer);
    }

    bindDrawerClose(drawer) {
      if (drawer.dataset.phCloseBound === 'true') return;
      drawer.dataset.phCloseBound = 'true';
      var close = function () {
        drawer.removeAttribute('open');
        drawer.classList.remove('is-open', 'active');
        document.documentElement.classList.remove('cart-drawer-open');
        unlockBody();
      };
      drawer.querySelectorAll('[data-drawer-close],[data-cart-close]').forEach(function (el) {
        el.addEventListener('click', close);
      });
      document.addEventListener('keydown', function (e) {
        if (e.key === 'Escape') close();
      });
    }

    /* Keeps the badge in sync with the theme's own count element and with
       any fetch to a /cart/* endpoint (add, change, update). */
    syncCartCount() {
      if (!this.badge) return;
      var src = document.querySelector('.header__cart-count,[data-cart-count],.cart-count-bubble');
      if (src) {
        var n = parseInt((src.getAttribute('data-cart-count') || src.textContent || '0').replace(/\D/g, ''), 10) || 0;
        this.setCartCount(n);
        return;
      }
      /*
       * .header__cart-count belonged to the header this one replaces, so on a
       * first paint there is nothing to read from. Ask the cart directly rather
       * than defaulting to zero, which would hide a real badge until the
       * shopper's next cart change.
       */
      var self = this;
      // Only meaningful on a real storefront. Opened from disk (the package's own
      // standalone preview) a relative fetch resolves to file:///C:/cart.js and
      // the browser logs a CORS error for it, which is noise, not a cart.
      if (!/^https?:$/.test(location.protocol)) return;
      fetch('/cart.js', { headers: { Accept: 'application/json' } })
        .then(function (r) { return r.json(); })
        .then(function (c) { self.setCartCount(c.item_count || 0); })
        .catch(function () {});
    }

    setCartCount(n) {
      if (!this.badge) return;
      var num = this.badge.querySelector('[data-ph-badge-num]');
      if (num) num.textContent = n > 99 ? '99+' : String(n);
      this.badge.classList.toggle('is-visible', n > 0);
      this.badge.setAttribute('aria-label', n === 1 ? '1 item in cart' : n + ' items in cart');
    }

    watchCart() {
      var self = this;
      /*
       * The reference monkey-patched window.fetch to notice cart mutations.
       * This theme does not need it: assets/theme.js routes every cart change
       * through CartStore, which dispatches 'cart:updated' with the new cart on
       * the event detail. Patching fetch on top of that would double-count and
       * would wrap a global the theme also relies on, so it is removed.
       */
      document.addEventListener('cart:updated', function (event) {
        var cart = event && event.detail && event.detail.cart;
        if (cart && typeof cart.item_count === 'number') {
          self.setCartCount(cart.item_count);
        } else {
          self.syncCartCount();
        }
      });
    }
  }

  /* =======================================================================
     <pill-marquee>
     Clones the item list until the track is at least 2x the viewport, then
     animates -50% so the loop is seamless at any message count.
     ==================================================================== */
  class PillMarquee extends HTMLElement {
    connectedCallback() {
      this.viewport = this.querySelector('[data-pm-viewport]');
      this.track = this.querySelector('[data-pm-track]');
      if (!this.track || !this.viewport) return;

      if (reduceMotion) {
        this.dataset.ready = 'false';
        return;
      }

      this.originals = Array.prototype.slice.call(this.track.children);
      if (!this.originals.length) return;

      this.build();
      this.dataset.ready = 'true';

      if ('ResizeObserver' in window) {
        this.ro = new ResizeObserver(this.debounce(this.build.bind(this), 200));
        this.ro.observe(this.viewport);
      }

      // Pause when off-screen so the animation costs nothing while scrolled past.
      if ('IntersectionObserver' in window) {
        var self = this;
        this.io = new IntersectionObserver(function (entries) {
          self.dataset.paused = String(!entries[0].isIntersecting);
        });
        this.io.observe(this);
      }
    }

    disconnectedCallback() {
      if (this.ro) this.ro.disconnect();
      if (this.io) this.io.disconnect();
    }

    build() {
      // Reset to the original set before measuring.
      this.track.innerHTML = '';
      var self = this;
      this.originals.forEach(function (n) { self.track.appendChild(n.cloneNode(true)); });

      var need = this.viewport.offsetWidth;
      var guard = 0;
      while (this.track.scrollWidth < need && guard++ < 20) {
        this.originals.forEach(function (n) { self.track.appendChild(n.cloneNode(true)); });
      }

      // Duplicate the whole run once more — the -50% keyframe needs an exact
      // two-copy track for the loop to be invisible.
      var run = Array.prototype.slice.call(this.track.children);
      run.forEach(function (n) {
        var c = n.cloneNode(true);
        c.setAttribute('aria-hidden', 'true');
        self.track.appendChild(c);
      });

      // Constant pixel speed regardless of how many messages are set.
      var pxPerSecond = parseFloat(this.dataset.speed || '60');
      var distance = this.track.scrollWidth / 2;
      this.style.setProperty('--pm-speed', distance / pxPerSecond + 's');
    }

    debounce(fn, wait) {
      var t;
      return function () {
        clearTimeout(t);
        t = setTimeout(fn, wait);
      };
    }
  }

  if (!customElements.get('pill-header')) customElements.define('pill-header', PillHeader);
  if (!customElements.get('pill-marquee')) customElements.define('pill-marquee', PillMarquee);
})();
