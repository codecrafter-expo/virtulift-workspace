/* ==========================================================================
   pdp-quickview.js - quick view for Shop The Look + the two upsell rows
   (v2 spec 2.4, Agent B). Loaded only when template.suffix == 'vuori',
   deferred after theme.js, pdp-vuori.js and pdp-sheet.js (layout/theme.liquid).

   ONE <dialog class="pdp-sheet pdp-qv-dialog" id="PdpQuickView"> is built on
   first use from the shared shell contract (assets/pdp-sheet.css/js). A click
   on [data-pdp-quick-view-trigger] (the cards) reads data-product-url and the
   optional data-variant-id (a colour hint), opens the dialog with a loading
   state, fetches
       {url}?section_id=pdp-quick-view[&variant={id}]
   through the Section Rendering API (sections/pdp-quick-view.liquid; cached per
   url + variant, out-of-order responses dropped), injects the CHILDREN of the
   returned .shopify-section, and calls window.PdpVuori.init() so the PDP state
   machine runs the new [data-pdp-vuori] root (swatches, chips, price, label,
   add to cart through window.MasterTheme.cart.add - no cart fetch lives here).

   Closes on: the X and a backdrop click (shell), Escape (native dialog), and
   cart:updated {action:'add'} while open, so the Kaching cart drawer (not in
   the top layer) is visible. The page scroll never moves: [scroll-lock] lets
   base.css lock html overflow while the dialog is open. Focus returns to the
   card that opened it (shell).

   Desktop thumb rail (>=990, CSS hides it below): built here from the gallery
   slides, one 4:5 button per visible slide, click scrolls the track, the
   active one follows the track scroll position; rebuilt when the colour
   changes (variant:change is dispatched on the root, non-bubbling).

   API: window.PdpQuickView = { open(url, trigger, variantId), close(), dialog() }
   ========================================================================== */
(function () {
  'use strict';
  if (window.PdpQuickView) return;

  var SECTION_ID = 'pdp-quick-view';
  var dialog = null;
  var body = null;
  var cache = new Map();
  var seq = 0;

  function ensureDialog() {
    if (dialog) return dialog;
    dialog = document.createElement('dialog');
    dialog.className = 'pdp-sheet pdp-qv-dialog';
    dialog.id = 'PdpQuickView';
    dialog.setAttribute('scroll-lock', '');
    dialog.setAttribute('aria-label', 'Product details');
    dialog.setAttribute('data-pdp-quick-view-dialog', '');
    dialog.style.setProperty('--pdp-sheet-max-w', '1063px');

    var panel = document.createElement('div');
    panel.className = 'pdp-sheet__panel';

    var close = document.createElement('button');
    close.type = 'button';
    close.className = 'pdp-sheet__close';
    close.setAttribute('data-pdp-sheet-close', '');
    close.setAttribute('aria-label', 'Close product details');
    close.innerHTML = '<svg viewBox="0 0 24 24" width="24" height="24" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" aria-hidden="true" focusable="false"><path d="M6 6l12 12M18 6L6 18"/></svg>';

    body = document.createElement('div');
    body.className = 'pdp-sheet__scroll';
    body.setAttribute('data-pdp-quick-view-body', '');

    panel.appendChild(close);
    panel.appendChild(body);
    dialog.appendChild(panel);
    document.body.appendChild(dialog);

    // Emptied on close: a late payload can never land in a closed dialog (seq moves on),
    // and the injected form / nested zoom dialog do not linger in the DOM.
    dialog.addEventListener('close', function () {
      seq += 1;
      body.innerHTML = '';
      dialog.removeAttribute('data-state');
      dialog.removeAttribute('data-product-url');
    });
    return dialog;
  }

  function payloadUrl(url, variantId) {
    var base = String(url || '').split('#')[0].split('?')[0];
    var q = '?section_id=' + SECTION_ID;
    if (variantId) q += '&variant=' + encodeURIComponent(String(variantId));
    return base + q;
  }

  // Resolves to the inner HTML of the rendered section; one request per url + variant.
  function fetchPayload(url, variantId) {
    var key = payloadUrl(url, variantId);
    if (cache.has(key)) return cache.get(key);
    var p = fetch(key, { credentials: 'same-origin', headers: { Accept: 'text/html' } })
      .then(function (r) {
        if (!r.ok) throw new Error('quick view: HTTP ' + r.status);
        return r.text();
      })
      .then(function (html) {
        var doc = new DOMParser().parseFromString(html, 'text/html');
        var section = doc.querySelector('.shopify-section') || doc.body;
        if (!section.querySelector('[data-pdp-quick-view]')) throw new Error('quick view: payload missing');
        return section.innerHTML;
      });
    cache.set(key, p);
    p.catch(function () { cache.delete(key); });
    return p;
  }

  function setLoading() {
    body.innerHTML = '';
    var box = document.createElement('div');
    box.className = 'pdp-sheet__loading';
    box.setAttribute('role', 'status');
    box.textContent = 'Loading...';
    body.appendChild(box);
  }

  function setError(url) {
    body.innerHTML = '';
    var box = document.createElement('div');
    box.className = 'pdp-sheet__error';
    var p = document.createElement('p');
    p.textContent = 'Sorry, this product could not be loaded.';
    var a = document.createElement('a');
    a.href = url;
    a.textContent = 'View the product page';
    box.appendChild(p);
    box.appendChild(a);
    body.appendChild(box);
  }

  // ---- desktop thumb rail --------------------------------------------------
  function buildThumbs(root) {
    var media = root.querySelector('[data-pdp-qv-media]');
    var wrap = root.querySelector('[data-pdp-gallery]');
    var track = root.querySelector('[data-pdp-gallery-track]');
    if (!media || !wrap || !track || root.querySelector('[data-pdp-qv-thumbs]')) return;

    var rail = document.createElement('div');
    rail.className = 'pdp-qv__thumbs';
    rail.setAttribute('data-pdp-qv-thumbs', '');
    rail.setAttribute('role', 'group');
    rail.setAttribute('aria-label', 'Product images');
    media.insertBefore(rail, wrap);

    var buttons = [];
    var raf = 0;
    var lastSig = '';

    function slides() {
      return Array.prototype.filter.call(track.querySelectorAll('[data-pdp-slide]'), function (s) { return !s.hidden; });
    }
    function thumbSrc(img) {
      var set = img.getAttribute('srcset');
      if (set) {
        var first = set.split(',')[0].trim().split(/\s+/)[0];
        if (first) return first;
      }
      return img.currentSrc || img.src;
    }
    function offsetOf(slide) {
      return slide.getBoundingClientRect().left - track.getBoundingClientRect().left + track.scrollLeft;
    }
    function mark() {
      raf = 0;
      var vis = slides();
      if (!vis.length || !buttons.length) return;
      var pitch = vis.length > 1 ? offsetOf(vis[1]) - offsetOf(vis[0]) : track.clientWidth;
      var idx = Math.round(track.scrollLeft / Math.max(1, pitch));
      idx = Math.max(0, Math.min(buttons.length - 1, idx));
      buttons.forEach(function (b, i) { b.setAttribute('aria-current', i === idx ? 'true' : 'false'); });
    }
    function queue() { if (!raf) raf = window.requestAnimationFrame(mark); }
    function rebuild() {
      var vis = slides();
      var sig = vis.map(function (s) { return s.dataset.mediaId || ''; }).join('|');
      if (sig === lastSig) { mark(); return; }
      lastSig = sig;
      rail.innerHTML = '';
      buttons = vis.map(function (s, i) {
        var img = s.querySelector('img');
        var b = document.createElement('button');
        b.type = 'button';
        b.className = 'pdp-qv__thumb';
        b.setAttribute('aria-label', 'Show image ' + (i + 1) + ' of ' + vis.length);
        b.setAttribute('aria-current', 'false');
        b.setAttribute('data-pdp-qv-thumb', String(i));
        if (img) {
          var t = document.createElement('img');
          t.src = thumbSrc(img);
          t.alt = '';
          t.width = 100;
          t.height = 125;
          t.loading = i < 6 ? 'eager' : 'lazy';
          t.decoding = 'async';
          t.draggable = false;
          b.appendChild(t);
        }
        b.addEventListener('click', function () {
          var left = offsetOf(s);
          if (typeof track.scrollTo === 'function') track.scrollTo({ left: left, behavior: 'smooth' });
          else track.scrollLeft = left;
        });
        rail.appendChild(b);
        return b;
      });
      mark();
    }

    track.addEventListener('scroll', queue, { passive: true });
    root.addEventListener('variant:change', function () { window.requestAnimationFrame(rebuild); });
    rebuild();
  }

  function mount(root) {
    if (window.PdpVuori && typeof window.PdpVuori.init === 'function') window.PdpVuori.init();
    if (root) buildThumbs(root);
  }

  // ---- open / close ---------------------------------------------------------
  function open(url, trigger, variantId) {
    if (!url) return false;
    ensureDialog();
    var my = ++seq;
    var trig = trigger && trigger.setAttribute ? trigger : null;
    if (trig) trig.setAttribute('aria-busy', 'true');

    dialog.setAttribute('data-state', 'loading');
    dialog.setAttribute('data-product-url', String(url));
    setLoading();
    if (!dialog.open) {
      if (window.PdpSheet && typeof window.PdpSheet.open === 'function') window.PdpSheet.open(dialog, trig);
      else if (typeof dialog.showModal === 'function') dialog.showModal();
    }

    fetchPayload(url, variantId)
      .then(function (html) {
        if (my !== seq) return;
        body.innerHTML = html;
        dialog.setAttribute('data-state', 'ready');
        mount(body.querySelector('[data-pdp-quick-view]'));
      })
      .catch(function () {
        if (my !== seq) return;
        dialog.setAttribute('data-state', 'error');
        setError(String(url).split('?')[0]);
      })
      .then(function () {
        if (trig) trig.removeAttribute('aria-busy');
      });
    return true;
  }

  function close() {
    if (!dialog || !dialog.open) return;
    if (window.PdpSheet && typeof window.PdpSheet.close === 'function') window.PdpSheet.close(dialog);
    else dialog.close();
  }

  // The cards.
  document.addEventListener('click', function (e) {
    var t = e.target && e.target.closest ? e.target.closest('[data-pdp-quick-view-trigger]') : null;
    if (!t) return;
    var url = t.getAttribute('data-product-url') || t.getAttribute('href');
    if (!url) return;
    e.preventDefault();
    open(url, t, t.getAttribute('data-variant-id') || '');
  });

  // Added to the bag from the quick view: close so the cart drawer (Kaching, not in the top layer) shows.
  document.addEventListener('cart:updated', function (e) {
    if (!dialog || !dialog.open) return;
    var d = e.detail || {};
    if (d.action === 'add') close();
  });

  window.PdpQuickView = {
    open: open,
    close: close,
    dialog: function () { return dialog; }
  };
})();
