/* ==========================================================================
   pdp-vuori.js - Vuori-structure PDP template (templates/product.vuori.json)

   Loaded ONLY when template.suffix == 'vuori' (one gated line in
   layout/theme.liquid), deferred after theme.js so it can reuse the theme's
   cart handler (window.MasterTheme.cart.add) instead of a second cart fetch.

   Phase 7: variant state machine (spec 4.7) - one state, one render(), add to
   cart through window.MasterTheme.cart.add, sticky bar mirrored from the same
   pass, ?variant= kept in the URL.
   Phase 6: size-chart drawer opener memory (two toggles, one drawer).
   Phase 5: gallery behaviour - progress bar (scrollLeft / (scrollWidth -
   clientWidth)), "Image i of n" live text, Shop The Look pill (reveals itself
   only when the target section exists and has products), zoom <dialog>, and
   the applyColour() API the Phase 7 state machine calls to re-filter slides
   by data-colour and reset the track to slide 1 without a fetch.
   ========================================================================== */
(function () {
  'use strict';

  var $ = function (sel, root) { return (root || document).querySelector(sel); };
  var $$ = function (sel, root) { return Array.prototype.slice.call((root || document).querySelectorAll(sel)); };

  function initGallery(root) {
    var wrap = $('[data-pdp-gallery]', root);
    if (!wrap) return null;
    var track = $('[data-pdp-gallery-track]', wrap);
    var progress = $('[data-pdp-progress]', wrap);
    var drag = $('[data-pdp-progress-drag]', wrap);
    var liveText = $('[data-pdp-progress-text]', wrap);
    var pill = $('[data-pdp-look-pill]', wrap);
    var lightbox = $('[data-pdp-lightbox]', wrap);
    var raf = 0;
    var lastTrigger = null;

    function visibleSlides() {
      return $$('[data-pdp-slide]', track).filter(function (s) { return !s.hidden; });
    }

    function pitch(vis) {
      if (vis.length > 1) return vis[1].offsetLeft - vis[0].offsetLeft;
      return vis.length ? vis[0].offsetWidth : track.clientWidth;
    }

    // The 12-line scroll listener: drag width = visible fraction, drag offset = progress.
    function update() {
      raf = 0;
      var vis = visibleSlides();
      var max = track.scrollWidth - track.clientWidth;
      if (max <= 1 || vis.length < 2) {
        progress.hidden = true;
        if (liveText) liveText.textContent = 'Image 1 of ' + vis.length;
        return;
      }
      progress.hidden = false;
      var barW = progress.clientWidth;
      var dragW = Math.max(24, Math.round(barW * (track.clientWidth / track.scrollWidth)));
      var p = Math.min(1, Math.max(0, track.scrollLeft / max));
      drag.style.width = dragW + 'px';
      drag.style.transform = 'translateX(' + Math.round(p * (barW - dragW)) + 'px)';
      var idx = Math.min(vis.length, Math.round(track.scrollLeft / pitch(vis)) + 1);
      if (liveText) liveText.textContent = 'Image ' + idx + ' of ' + vis.length;
    }
    function queue() { if (!raf) raf = window.requestAnimationFrame(update); }
    track.addEventListener('scroll', queue, { passive: true });
    window.addEventListener('resize', queue);
    if ('ResizeObserver' in window) new ResizeObserver(queue).observe(track);
    update();

    // Shop The Look pill - one setting hides both: it only shows when the target section is on the page with products.
    if (pill) {
      var target = pill.dataset.lookTarget ? document.querySelector(pill.dataset.lookTarget) : null;
      var hasProducts = target && target.querySelector('a[href*="/products/"], [data-pdp-quick-view-trigger][data-product-url]');   // cards are buttons with the quick view on
      if (target && hasProducts) {
        pill.hidden = false;
        pill.addEventListener('click', function () {
          target.scrollIntoView({ behavior: 'smooth', block: 'start' });
        });
      }
    }

    // Zoom view - native <dialog>, built from the CURRENT colour's slides when opened.
    function counterUpdate() {
      var ltrack = $('[data-pdp-lightbox-track]', lightbox);
      var counter = $('[data-pdp-lightbox-counter]', lightbox);
      if (!ltrack || !counter) return;
      var n = ltrack.children.length;
      var i = Math.min(n, Math.round(ltrack.scrollLeft / Math.max(1, ltrack.clientWidth)) + 1);
      counter.textContent = n ? 'Image ' + i + ' of ' + n : '';
    }
    function openLightbox(slide, trigger) {
      if (!lightbox || typeof lightbox.showModal !== 'function') return;
      var ltrack = $('[data-pdp-lightbox-track]', lightbox);
      var vis = visibleSlides();
      var start = Math.max(0, vis.indexOf(slide));
      ltrack.innerHTML = '';
      vis.forEach(function (s, i) {
        var zoom = $('[data-pdp-zoom]', s);
        var img = $('img', s);
        var item = document.createElement('div');
        item.className = 'pdp-v-lightbox__item';
        var big = document.createElement('img');
        big.src = zoom && zoom.dataset.zoomSrc ? zoom.dataset.zoomSrc : img.currentSrc || img.src;
        big.alt = img.alt || '';
        big.width = parseInt(img.getAttribute('width'), 10) || 1600;
        big.height = parseInt(img.getAttribute('height'), 10) || 2000;
        big.loading = Math.abs(i - start) <= 1 ? 'eager' : 'lazy';
        big.decoding = 'async';
        item.appendChild(big);
        ltrack.appendChild(item);
      });
      lastTrigger = trigger || null;
      lightbox.showModal();
      ltrack.scrollLeft = start * ltrack.clientWidth;
      counterUpdate();
      window.requestAnimationFrame(function () { ltrack.scrollLeft = start * ltrack.clientWidth; counterUpdate(); });
    }
    if (lightbox) {
      var ltrack0 = $('[data-pdp-lightbox-track]', lightbox);
      if (ltrack0) ltrack0.addEventListener('scroll', function () { window.requestAnimationFrame(counterUpdate); }, { passive: true });
      var closeBtn = $('[data-pdp-lightbox-close]', lightbox);
      if (closeBtn) closeBtn.addEventListener('click', function () { lightbox.close(); });
      lightbox.addEventListener('click', function (e) { if (e.target === lightbox) lightbox.close(); });
      lightbox.addEventListener('close', function () {
        var lt = $('[data-pdp-lightbox-track]', lightbox);
        if (lt) lt.innerHTML = '';
        if (lastTrigger && typeof lastTrigger.focus === 'function') lastTrigger.focus({ preventScroll: true });
        lastTrigger = null;
      });
    }
    track.addEventListener('click', function (e) {
      var zoom = e.target.closest ? e.target.closest('[data-pdp-zoom]') : null;
      if (!zoom || !track.contains(zoom)) return;
      openLightbox(zoom.closest('[data-pdp-slide]'), zoom);
    });

    // API for the Phase 7 state machine: filter by colour, never leave the gallery empty, reset to slide 1.
    function applyColour(colour) {
      var all = $$('[data-pdp-slide]', track);
      var matched = all.filter(function (s) { return s.dataset.colour === colour; });
      all.forEach(function (s) {
        var show = s.dataset.colour === '' || s.dataset.colour === colour;
        if (!matched.length) show = true;                    // no media for this colour: show everything rather than nothing
        s.hidden = !show;
      });
      visibleSlides().slice(0, 2).forEach(function (s) { var img = $('img', s); if (img) img.loading = 'eager'; });
      track.scrollLeft = 0;
      wrap.dataset.selectedColour = colour;
      update();
    }

    return { applyColour: applyColour, update: update, visibleSlides: visibleSlides, openLightbox: openLightbox, track: track };
  }

  // Size chart drawer: the theme opens/closes it (drawer-toggle + Drawers), but Drawers.close()
  // hands focus back to the FIRST drawer-toggle for the drawer. This template has two (size head
  // and the Fit accordion), so remember the real opener and put focus and aria-expanded right.
  function initSizeDrawer(root) {
    var drawer = $('[data-pdp-size-drawer]', root);
    if (!drawer || !drawer.id) return null;
    var buttons = $$('drawer-toggle[data-target="#' + drawer.id + '"] button', root);
    if (buttons.length < 2) return null;
    var opener = null;
    buttons.forEach(function (b) {
      b.addEventListener('click', function () {
        if (drawer.getAttribute('aria-hidden') !== 'false') opener = b;   // runs before the theme opens it
      });
    });
    new MutationObserver(function () {
      if (drawer.getAttribute('aria-hidden') !== 'true' || !opener) return;
      var o = opener;
      opener = null;
      buttons.forEach(function (b) { b.setAttribute('aria-expanded', 'false'); });
      if (document.activeElement !== o) o.focus({ preventScroll: true });
    }).observe(drawer, { attributes: true, attributeFilter: ['aria-hidden'] });
    return { drawer: drawer, buttons: buttons };
  }

  // ------------------------------------------------------------------------
  // Phase 7: the variant state machine (build spec 4.7). ONE state object, ONE
  // render() - every visual is a subscriber, the sticky bar included. Add to
  // cart goes through the theme's window.MasterTheme.cart.add (no second
  // fetch). Rules: a colour change never clears the size, only re-validates
  // it; a colour with no media falls back inside gallery.applyColour; with JS
  // off the inline form still posts its <noscript> variant select.
  // ------------------------------------------------------------------------
  function initVariants(root, gallery) {
    var dataEl = $('[data-pdp-variants]', root);
    if (!dataEl) return null;
    var variants;
    try { variants = JSON.parse(dataEl.textContent); } catch (e) { return null; }
    var notesEl = $('[data-pdp-model-notes]', root);
    var notes = {};
    if (notesEl) { try { notes = JSON.parse(notesEl.textContent) || {}; } catch (e) { notes = {}; } }

    var colourPos = parseInt(root.dataset.colourPosition, 10) || 0;   // 1-based option positions, 0 = absent
    var sizePos = parseInt(root.dataset.sizePosition, 10) || 0;
    var extraEl = $('[data-pdp-extra]', root);
    var extraPos = extraEl ? parseInt(extraEl.dataset.optionPosition, 10) || 0 : 0;

    var swatches = $$('input.pdp-swatch', root);
    var colourLabel = $('[data-pdp-colour-label]', root);
    var chipInputs = $$('[data-pdp-sizes] input.pdp-chip-input', root);
    var extraInputs = extraEl ? $$('input.pdp-chip-input', extraEl) : [];
    var forms = $$('form[data-pdp-form], form[data-pdp-form-sticky]', root);
    var idInputs = forms.map(function (f) { return f.querySelector('input[name="id"]'); }).filter(Boolean);
    var labels = $$('[data-pdp-atc-label], [data-pdp-atc-label-sticky]', root);
    var buttons = $$('[data-pdp-atc], [data-pdp-atc-sticky]', root);
    var priceWrap = $('[data-pdp-price]', root);
    var priceBox = priceWrap ? $('.price', priceWrap) : null;
    var priceCur = priceWrap ? $('[data-price-current]', priceWrap) : null;
    var priceCmp = priceWrap ? $('[data-price-compare]', priceWrap) : null;
    var instalment = $('[data-pdp-instalment-amount]', root);
    var terms = $('shopify-payment-terms', root);
    var noteEls = $$('[data-pdp-model-note], [data-pdp-model-note-drawer]', root);
    var sepEls = $$('.pdp-size__helper-sep', root);
    var helperEls = $$('[data-pdp-helper]', root);
    var helperHasText = helperEls.some(function (p) { var t = p.querySelector('span:not([data-pdp-model-note]):not(.pdp-size__helper-sep)'); return !!(t && t.textContent.trim()); });
    var chartRows = $$('[data-pdp-size-drawer] tbody tr', root);
    var status = $('[data-pdp-status]', root);

    var checkedSwatch = swatches.filter(function (s) { return s.checked; })[0];
    var checkedChip = chipInputs.filter(function (c) { return c.checked; })[0];
    var checkedExtra = extraInputs.filter(function (c) { return c.checked; })[0];
    var state = {
      colour: checkedSwatch ? checkedSwatch.value : (root.dataset.selectedColour || null),
      size: checkedChip ? checkedChip.value : null,
      extra: checkedExtra ? checkedExtra.value : null
    };
    var lastColour = state.colour;
    var busy = false;

    function opt(v, pos) { return pos ? v.options[pos - 1] : null; }
    function colourOk(v) { return !colourPos || opt(v, colourPos) === state.colour; }
    function extraOk(v) { return !extraPos || !state.extra || opt(v, extraPos) === state.extra; }
    function sizeChosen() { return !sizePos || !!state.size; }
    function match() {
      for (var i = 0; i < variants.length; i++) {
        var v = variants[i];
        if (colourOk(v) && (!sizePos || opt(v, sizePos) === state.size) && (!extraPos || opt(v, extraPos) === state.extra)) return v;
      }
      return null;
    }
    function availableFor(size) {
      return variants.some(function (v) { return v.available && colourOk(v) && opt(v, sizePos) === size && extraOk(v); });
    }
    function priceVariant(v) {
      if (v) return v;
      for (var i = 0; i < variants.length; i++) { if (colourOk(variants[i])) return variants[i]; }
      return variants[0] || null;
    }
    function money(cents) {
      if (window.MasterTheme && typeof window.MasterTheme.formatMoney === 'function') return window.MasterTheme.formatMoney(cents);
      return '$' + (cents / 100).toFixed(2);
    }
    function setText(el, text) {
      if (!el) return;
      Array.prototype.slice.call(el.childNodes).forEach(function (n) { if (n.nodeType === 3) el.removeChild(n); });
      el.appendChild(document.createTextNode(text));
    }
    function shortSize(full) { return (full || '').split('(')[0].trim(); }
    function announce(msg) {
      if (!status) return;
      status.textContent = '';
      window.setTimeout(function () { status.textContent = msg; }, 30);
    }
    function labelFor(v) {
      var b = buttons[0];
      var d = b ? b.dataset : {};
      if (!sizeChosen()) return d.labelSelect || 'Select Size';
      if (!v) return 'Unavailable';
      if (!v.available) return d.labelSoldout || 'Sold out';
      return d.labelAdd || 'Add to Bag';
    }
    function pickerShape(v) {
      return { id: v.id, available: v.available, options: v.options.slice(), price: v.price, compare_at_price: v.compare_at_price || 0, sku: v.sku || '', featured_media: v.featured_media || null };
    }

    function render() {
      var v = match();
      var pv = priceVariant(v);

      // 1 gallery: only the colour's media, back to slide 1 - only when the colour actually changed
      if (gallery && colourPos && state.colour !== lastColour) {
        gallery.applyColour(state.colour);
        lastColour = state.colour;
      }

      // 2 swatches + "Color: X"
      swatches.forEach(function (s) { s.checked = s.value === state.colour; });
      if (colourLabel) colourLabel.textContent = state.colour || '';
      root.dataset.selectedColour = state.colour || '';
      root.dataset.selectedSize = state.size || '';

      // 3 size chips: availability in THIS colour; the selected size stays selected even when sold out
      chipInputs.forEach(function (inp) {
        var ok = availableFor(inp.value);
        inp.setAttribute('aria-disabled', ok ? 'false' : 'true');
        var lab = inp.id ? root.querySelector('label[for="' + inp.id + '"]') : null;
        if (lab) lab.setAttribute('data-unavailable', ok ? 'false' : 'true');
        inp.checked = inp.value === state.size;
      });
      extraInputs.forEach(function (inp) { inp.checked = inp.value === state.extra; });

      // 4 price + compare-at (+ instalment amount and the Shop Pay element)
      if (pv) {
        var onSale = pv.compare_at_price && pv.compare_at_price > pv.price;
        setText(priceCur, money(pv.price));
        if (priceCmp) { priceCmp.hidden = !onSale; if (onSale) setText(priceCmp, money(pv.compare_at_price)); }
        if (priceBox) priceBox.classList.toggle('price--on-sale', !!onSale);
        if (instalment) instalment.textContent = money(Math.floor((pv.price + 3) / 4));
        if (terms) terms.setAttribute('variant-id', String(pv.id));
      }

      // 5 + 8 the label - inline and sticky from the same pass, never disabled
      var label = busy ? (buttons[0] && buttons[0].dataset.labelAdding) || 'Adding…' : labelFor(v);
      labels.forEach(function (l) { l.textContent = label; });
      buttons.forEach(function (b) { b.removeAttribute('disabled'); b.setAttribute('aria-busy', busy ? 'true' : 'false'); b.dataset.pdpState = !sizeChosen() ? 'select-size' : (v && v.available ? 'ready' : 'unavailable'); });

      // 6 + 8 the variant id into BOTH hidden inputs
      idInputs.forEach(function (i) { i.value = v ? String(v.id) : ''; });

      // 7 URL - never for a quick-view root: the PDP's address must not change when a size is picked in the dialog
      if (!root.hasAttribute('data-pdp-quick-view') && window.history && typeof window.history.replaceState === 'function') {
        try {
          var url = new URL(window.location.href);
          if (v) url.searchParams.set('variant', String(v.id)); else url.searchParams.delete('variant');
          window.history.replaceState(window.history.state, '', url.toString());
        } catch (e) { /* URL API unavailable: leave the address bar alone */ }
      }

      // model note for the colour (size helper, Fit row, drawer note), size-chart row highlight
      var note = (state.colour && notes && typeof notes === 'object') ? (notes[state.colour] || '') : '';
      noteEls.forEach(function (n) { n.textContent = note; n.hidden = !note; });
      sepEls.forEach(function (s) { s.hidden = !(note && helperHasText); });
      helperEls.forEach(function (p) { p.hidden = !(note || helperHasText); });
      var short = shortSize(state.size);
      chartRows.forEach(function (tr) { var on = !!short && tr.dataset.size === short; tr.classList.toggle('is-selected', on); if (on) tr.setAttribute('aria-current', 'true'); else tr.removeAttribute('aria-current'); });

      // downstream sections (Shop The Look follows the COLOUR, even before a size is chosen, so the
      // colour's first variant is broadcast when nothing is matched yet, flagged matched:false). The root
      // carries data-product-root so the theme's PriceSync scopes itself here and finds nothing to rewrite.
      // A quick-view root dispatches it non-bubbling: the page-level listeners (Shop The Look, PriceSync) must not follow it.
      var broadcast = v || pv;
      root.dispatchEvent(new CustomEvent('variant:change', { bubbles: !root.hasAttribute('data-pdp-quick-view'), detail: { variant: broadcast ? pickerShape(broadcast) : null, matched: !!v, colour: state.colour, size: state.size } }));
    }

    swatches.forEach(function (s) {
      s.addEventListener('change', function () { if (!s.checked) return; state.colour = s.value; render(); });
    });
    chipInputs.forEach(function (c) {
      c.addEventListener('change', function () { if (!c.checked) return; state.size = c.value; render(); });
    });
    extraInputs.forEach(function (c) {
      c.addEventListener('change', function () { if (!c.checked) return; state.extra = c.value; render(); });
    });

    function setBusy(on) { busy = on; render(); }

    forms.forEach(function (form) {
      form.addEventListener('submit', function (event) {
        event.preventDefault();
        if (busy) return;
        if (!sizeChosen()) {
          announce('Please select a size.');
          var first = chipInputs.filter(function (c) { return c.getAttribute('aria-disabled') !== 'true'; })[0] || chipInputs[0];
          if (first) first.focus();
          return;
        }
        var v = match();
        if (!v) { announce('This combination is not available.'); return; }
        if (!v.available) { announce((buttons[0] && buttons[0].dataset.labelSoldout) || 'Sold out'); return; }
        var cart = window.MasterTheme && window.MasterTheme.cart;
        if (!cart || typeof cart.add !== 'function') { HTMLFormElement.prototype.submit.call(form); return; }   // theme.js missing: native post
        setBusy(true);
        cart.add({ id: v.id, quantity: 1 })
          .then(function () { announce('Added to bag.'); })
          .catch(function () { /* the theme's Toast already shows cart:error */ })
          .then(function () { setBusy(false); });
      });
    });

    render();
    return { state: state, render: render, match: match, variants: variants };
  }

  function init() {
    $$('[data-pdp-vuori]').forEach(function (root) {
      if (root.__pdpVuori) return;
      var gallery = initGallery(root);
      root.__pdpVuori = { gallery: gallery, sizeDrawer: initSizeDrawer(root), variants: initVariants(root, gallery) };
    });
  }

  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init);
  else init();
  document.addEventListener('shopify:section:load', init);
  window.PdpVuori = { init: init };
})();
