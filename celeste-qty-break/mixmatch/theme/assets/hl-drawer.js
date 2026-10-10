/* ==========================================================================================
   HL CART DRAWER controller.

   Opens on every add and fills itself with the REAL bag, so the drawer and the /cart page are the
   same thing rather than two carts that drift apart. The offer engine, the gift ladder, the coupon
   strip, the quantity steppers and the footer all come along because it is literally the same
   markup, upgraded by the same <hl-bag> custom element.

   WHY THE WHOLE PAGE IS FETCHED. Measured on this store:
       GET /cart?view=halara&sections=main  ->  {"main":null}
   Shopify will not render hl-bag through the Section Rendering API at all, so the cheap call is
   not available and anything built on it would silently show an empty drawer. The full page is
   ~374KB. hl-bag's own rerender() already falls back to exactly this on every cart mutation, so
   the drawer is not introducing a new cost, it is paying the one that was already there.

   HOW AN ADD IS NOTICED. Three ways, because a store this size adds to cart from more than one
   place and none of them can be assumed:
     1. `hl:cart-added` - dispatched by the quick-shop sheet.
     2. `cart-drawer:open` - the event name the True Classic bag already uses, so anything on the
        store that knows how to open that bag opens this one too.
     3. A fetch/XHR interception on /cart/add - which catches the theme's own product forms and
        any app that adds without telling anyone. This is the one that actually covers the PDP.
   The interception only LISTENS; it never changes the request or the response.

   NEVER ON THE CART PAGE ITSELF. /cart already is the bag, and a drawer containing a second copy
   of it would be two <hl-bag> instances fighting over the same cart.
   ========================================================================================== */
(function () {
  'use strict';

  var root = document.querySelector('[data-hl-drawer]');
  if (!root) return;

  var cfg = {};
  try { cfg = JSON.parse(root.querySelector('[data-hl-drawer-config]').textContent || '{}'); }
  catch (e) { cfg = {}; }

  /* ----------------------------------------------------------------------------------------
     BSC 2026-09-29 - SCOPE GATE.

     This drawer used to open for every visitor on every add, everywhere but /cart, and it does
     that by monkey-patching window.fetch and XMLHttpRequest.prototype.open. That is a global
     side effect on every page of the store, and it is the THIRD fetch wrapper on this theme.

     The Best Seller Clone journey wants the drawer; nothing else does. Returning here - before
     any listener is bound and before either patch is installed - means unscoped traffic gets
     the behaviour it had before this drawer existed, and pays nothing for it.

     `scope: 'all'` in the section settings restores the previous site-wide behaviour.
     The flag itself is set in snippets/bsc-journey-flag.liquid, pre-paint.
  ---------------------------------------------------------------------------------------- */
  if ((cfg.scope || 'journey') !== 'all' &&
      !document.documentElement.classList.contains('bsc-on')) {
    return;
  }

  var dlg = root.querySelector('[data-hl-dw-dialog]');
  var scroll = root.querySelector('[data-hl-dw-scroll]');
  var countEl = root.querySelector('[data-hl-dw-count]');
  var snack = root.querySelector('[data-hl-dw-snack]');
  if (!dlg || !scroll) return;

  var busy = false;
  var snackTimer = null;

  function cartUrl() { return (cfg.cartUrl || '/cart') + '?view=' + (cfg.view || 'halara'); }

  // BSC 2026-09-29 FIX: this used to be evaluated on every open(), and it asks "is there a bag in
  // the document?". After the first fill() there always is - the drawer's OWN adopted copy - so
  // from the second add onwards open() returned early and the drawer silently never opened again.
  // Measured: add #1 opened, close, add #2 did not open and fired no fetch. Decide ONCE, at boot,
  // before any fill can plant a bag in the document.
  var IS_CART_PAGE = !!document.querySelector('[data-hl-bag-root]') ||
                     /\/cart(\/|$|\?)/.test(location.pathname + location.search);

  function isCartPage() { return IS_CART_PAGE; }

  function toast(msg) {
    if (!snack || !msg) return;
    snack.textContent = msg;
    snack.classList.add('is-on');
    clearTimeout(snackTimer);
    snackTimer = setTimeout(function () { snack.classList.remove('is-on'); }, 2600);
  }

  function setCount(n) {
    if (!countEl) return;
    countEl.textContent = n == null ? '' : '(' + n + ')';
  }

  /* ---------------- fill ---------------- */

  function fill() {
    if (busy) return Promise.resolve();
    busy = true;
    scroll.innerHTML = '<div class="hl-dw__loading"><span class="hl-dw__spin"></span></div>';
    return fetch(cartUrl(), { credentials: 'same-origin' })
      .then(function (r) {
        // A 429 here is Shopify throttling, and it serves a challenge page rather than the bag.
        if (r.status === 429) throw new Error('throttled');
        if (!r.ok) throw new Error('cart ' + r.status);
        return r.text();
      })
      .then(function (html) {
        var doc = new DOMParser().parseFromString(html, 'text/html');
        var bag = doc.querySelector('[data-hl-bag-root]');
        if (!bag) throw new Error('no bag');
        scroll.innerHTML = '';
        // Adopting rather than innerHTML: the node keeps its attributes, and appending upgrades
        // the custom element so hl-bag.js binds this copy exactly as it binds the page one.
        scroll.appendChild(document.importNode(bag, true));
        // BSC 2026-09-29 FIX: an imported <script> does not execute, so the checkout retarget that
        // lives inside <hl-bag> never ran in the drawer and every drawer checkout went to
        // ?view=address - the exact step this journey exists to skip. Do it here, where the markup
        // actually lands, rather than trusting a script that came along as inert text.
        if (document.documentElement.classList.contains('bsc-on')) {
          // Value-agnostic: the non-journey default is `hl-checkout` now, `address` before.
          scroll.querySelectorAll('a[data-hl-checkout-review]').forEach(function (a) {
            var h = a.getAttribute('href') || '';
            if (/[?&]view=/.test(h) && !/[?&]view=review\b/.test(h)) {
              a.setAttribute('href', h.replace(/([?&]view=)[^&#]*/, '$1review'));
            }
          });
        }
        var n = doc.querySelector('[data-hl-cart-count]');
        setCount(n ? n.textContent.replace(/\D+/g, '') : null);
        busy = false;
      })
      .catch(function () {
        busy = false;
        scroll.innerHTML = '<p class="hl-dw__err">' +
          (cfg.strings && cfg.strings.error ? cfg.strings.error : 'Your bag could not be loaded.') +
          ' <a href="' + (cfg.cartUrl || '/cart') + '">' +
          (cfg.strings && cfg.strings.view ? cfg.strings.view : 'Open your bag') + '</a></p>';
      });
  }

  /* ---------------- open / close ---------------- */

  function open(detail) {
    if (isCartPage()) return;
    if (!dlg.open) {
      if (typeof dlg.showModal === 'function') dlg.showModal();
      else dlg.setAttribute('open', '');
      // Next frame, so the transition has a start state to move away from.
      requestAnimationFrame(function () { dlg.classList.add('is-in'); });
    }
    fill().then(function () {
      if (detail && detail.message) toast(detail.message);
      else if (cfg.strings && cfg.strings.added) toast(cfg.strings.added);
    });
  }

  function close() {
    dlg.classList.remove('is-in');
    var done = function () { if (dlg.open) dlg.close(); };
    // Let the slide finish before the dialog disappears; reduced-motion has no transition to wait for.
    if (matchMedia('(prefers-reduced-motion: reduce)').matches) done();
    else setTimeout(done, 240);
  }

  dlg.addEventListener('click', function (e) { if (e.target === dlg) close(); });
  root.addEventListener('click', function (e) {
    if (e.target.closest && e.target.closest('[data-hl-dw-close]')) { e.preventDefault(); close(); }
  });
  dlg.addEventListener('close', function () { dlg.classList.remove('is-in'); });

  /* ---------------- what counts as an add ---------------- */

  /* Mory, 2026-09-30: AN ADD GOES TO THE BAG PAGE. It does not raise this sheet.

     Every add used to funnel into open(): the announced event below, and the fetch and XHR patches
     further down that catch the PDP's own form. They funnel into goToBag() now, so there is one
     place that decides and no add path can be left behind - measured on the live theme, the PDP's
     "+ ADD TO BAG" fires only `cart:updated`, which this file never listened for, and it opened the
     sheet purely through the fetch patch. Changing the listener alone would have missed it.

     cart-drawer:open keeps opening the sheet: that is the header bag button, and pressing the bag is
     a request to see the bag, not an add.

     THE ALREADY-OPEN CASE. The quick-shop "+" on a suggestion inside the open sheet is an add too,
     and navigating on it would throw the shopper out of the sheet they are shopping in. That case
     refills in place instead, which is exactly what hl:cart-changed already did. */
  function goToBag() {
    if (dlg && dlg.open) { fill(); return; }
    window.location.assign(cartUrl());
  }

  document.addEventListener('hl:cart-added', function () { goToBag(); });
  document.addEventListener('cart-drawer:open', function () { open({}); });
  document.addEventListener('hl:cart-changed', function () { if (dlg.open) fill(); });

  /* The catch-all. The PDP's own form posts to /cart/add without announcing it, and so do apps.
     Wrapping fetch and XHR is the only way to see those without editing every one of them.
     Both wrappers pass everything through untouched and only look at where the request went. */
  var ADD = /\/cart\/add(\.js)?(\?|$)/;
  function urlOf(x) {
    try { return typeof x === 'string' ? x : (x && x.url) || ''; } catch (e) { return ''; }
  }
  if (window.fetch) {
    var nativeFetch = window.fetch;
    window.fetch = function (input, init) {
      var target = urlOf(input);
      var p = nativeFetch.apply(this, arguments);
      if (ADD.test(target) && !(init && init.clxManagedCart)) {
        p.then(function (res) {
          if (res && res.ok) setTimeout(goToBag, 0);
        }).catch(function () { /* the caller owns the failure */ });
      }
      return p;
    };
  }
  var nativeOpen = XMLHttpRequest.prototype.open;
  XMLHttpRequest.prototype.open = function (method, url) {
    if (ADD.test(String(url || ''))) {
      this.addEventListener('load', function () {
        if (this.status >= 200 && this.status < 300) setTimeout(goToBag, 0);
      });
    }
    return nativeOpen.apply(this, arguments);
  };
})();
