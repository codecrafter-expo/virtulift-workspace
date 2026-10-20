/* V4 review chooser: intentionally no cart requests, native form submission or checkout. */
(function () {
  'use strict';
  function init(root) {
    if (!root || root.dataset.v4Ready) return;
    root.dataset.v4Ready = 'true';
    var data;
    try { data = JSON.parse(root.querySelector('[data-v4-options]').textContent); }
    catch (_) { return; }
    var variants = Array.isArray(data.variants) ? data.variants : [];
    var sid = root.dataset.sectionId;
    var section = root.closest('.pp-section-' + sid) || root.closest('.shopify-section') || root.parentElement;
    var status = root.querySelector('[data-v4-status]');
    var cta = root.querySelector('[data-v4-review]');
    var sticky = root.nextElementSibling && root.nextElementSibling.matches('[data-v4-sticky]') ? root.nextElementSibling : null;
    var storeKey = 'celeste-v4-preview:' + root.dataset.productId;
    var fallbackColor = root.dataset.defaultColor || '';
    var state = [{ color: fallbackColor, size: '' }, { color: fallbackColor, size: '' }];
    var pairs = Array.from(root.querySelectorAll('[data-v4-pair]'));
    function measureHeader() {
      var header = document.querySelector('.hl-hdr');
      var bottom = header ? Math.max(0, Math.round(header.getBoundingClientRect().bottom)) : 0;
      document.documentElement.style.setProperty('--clx-hdr', bottom + 'px');
      var bar = document.querySelector('.clx-annc');
      document.documentElement.style.setProperty('--clx-annc', (bar ? Math.round(bar.getBoundingClientRect().height) : 0) + 'px');
    }
    measureHeader();
    window.addEventListener('scroll', measureHeader, { passive: true });
    window.addEventListener('resize', measureHeader, { passive: true });

    function exactVariants(pair) {
      if (!pair.color || !pair.size || data.colorPosition < 0 || data.sizePosition < 0) return [];
      return variants.filter(function (variant) {
        var options = variant.options || [variant.option1, variant.option2, variant.option3].filter(function (v) { return v != null; });
        if (options[data.colorPosition] !== pair.color || options[data.sizePosition] !== pair.size) return false;
        if (data.lengthPosition >= 0 && options[data.lengthPosition] !== 'Full Length') return false;
        return options.every(function (value, pos) {
          if (pos === data.colorPosition) return value === pair.color;
          if (pos === data.sizePosition) return value === pair.size;
          if (pos === data.lengthPosition) return value === 'Full Length';
          return false; // An unknown option must never be guessed.
        });
      });
    }
    function isValid(pair) { return exactVariants(pair).length === 1; }
    function save() {
      try { sessionStorage.setItem(storeKey, JSON.stringify(state)); } catch (_) {}
    }
    function message(text) { status.textContent = text || ''; }
    function update() {
      pairs.forEach(function (fieldset, i) {
        fieldset.querySelector('[data-v4-color-label]').textContent = state[i].color;
        fieldset.querySelectorAll('[data-v4-color]').forEach(function (button) {
          var selected = button.dataset.v4Color === state[i].color;
          button.classList.toggle('is-selected', selected);
          button.setAttribute('aria-pressed', String(selected));
        });
        fieldset.querySelector('[data-v4-size]').value = state[i].size;
        var error = fieldset.querySelector('[data-v4-pair-error]');
        var invalid = state[i].size && !isValid(state[i]);
        error.hidden = !invalid;
        error.textContent = invalid ? 'This combination is unavailable in the inherited V3 options. Choose another color or size.' : '';
      });
      var ready = state.every(isValid);
      cta.textContent = ready ? 'Add my two pairs — $49.95' : 'Choose both pairs to continue';
      cta.dataset.selectionReady = String(ready);
      if (sticky) sticky.querySelector('a').textContent = ready ? 'Review my two pairs' : 'Choose my two pairs';
      save();
    }
    function syncGallery(color) {
      if (!section) return;
      var swatch = Array.from(section.querySelectorAll('.pdp-color-swatch-grid .pdp-option-selector')).find(function (button) {
        return button.getAttribute('data-option-value') === color;
      });
      if (!swatch) return;
      // Draft products may mark every native color disabled. This only previews imagery;
      // no availability promise is made and the component never enables purchasing.
      var disabled = swatch.disabled;
      swatch.disabled = false;
      swatch.click();
      swatch.disabled = disabled;
      document.dispatchEvent(new CustomEvent('clx:colour', { detail: { color: color, previewOnly: true } }));
    }

    try {
      var saved = JSON.parse(sessionStorage.getItem(storeKey) || 'null');
      if (Array.isArray(saved) && saved.length === 2) {
        saved.forEach(function (pair, i) {
          if (!pair || typeof pair.color !== 'string' || typeof pair.size !== 'string') return;
          var colors = Array.from(pairs[i].querySelectorAll('[data-v4-color]')).map(function (button) { return button.dataset.v4Color; });
          var sizes = Array.from(pairs[i].querySelector('[data-v4-size]').options).map(function (option) { return option.value; });
          if (colors.indexOf(pair.color) !== -1 && sizes.indexOf(pair.size) !== -1) state[i] = { color: pair.color, size: pair.size };
        });
      }
    } catch (_) {}

    pairs.forEach(function (fieldset, i) {
      fieldset.querySelectorAll('[data-v4-color]').forEach(function (button) {
        button.addEventListener('click', function () {
          state[i].color = button.dataset.v4Color;
          message('');
          update();
          syncGallery(state[i].color);
        });
      });
      fieldset.querySelector('[data-v4-size]').addEventListener('change', function (event) {
        state[i].size = event.target.value;
        message('');
        update();
      });
    });
    cta.addEventListener('click', function (event) {
      event.preventDefault();
      if (!state.every(isValid)) {
        var missing = state.findIndex(function (pair) { return !isValid(pair); });
        message('Choose a valid color and size for both pairs to review your selection.');
        if (missing !== -1) pairs[missing].querySelector('[data-v4-size]').focus();
        return;
      }
      save();
      message('Draft preview only — your selection is saved for review. Nothing has been added to your bag.');
    });
    root.querySelectorAll('a[href="#v4-returns"]').forEach(function (link) {
      link.addEventListener('click', function () {
        var target = document.getElementById('v4-returns');
        if (target) target.open = true;
      });
    });
    document.querySelectorAll('a[href="#v4-chooser"]').forEach(function (link) {
      link.addEventListener('click', function () {
        root.focus({ preventScroll: true });
      });
    });
    if (sticky && 'IntersectionObserver' in window) {
      new IntersectionObserver(function (entries) {
        entries.forEach(function (entry) {
          sticky.hidden = entry.isIntersecting || entry.boundingClientRect.bottom > 0;
        });
      }, { threshold: 0 }).observe(root);
    }
    update();
    // Main section listeners attach independently; defer the initial color sync.
    window.setTimeout(function () { syncGallery(state[0].color); }, 200);
  }
  function boot() { document.querySelectorAll('[data-v4-chooser]').forEach(init); }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', boot);
  else boot();
  document.addEventListener('shopify:section:load', boot);
})();
