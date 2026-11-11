    var cartPending = false;
    function addBothPairs(e) {
      if (e) { e.preventDefault(); e.stopImmediatePropagation(); }
      if (cartPending) return true;
      if (!window.CelesteV10PackCart || !window.CelesteV10Presets) {
        var error = section.querySelector('[data-v10-cart-error]');
        if (!error) {
          error = document.createElement('p'); error.dataset.v10CartError = '';
          error.setAttribute('role', 'alert');
          section.querySelector('[data-clx-atc]').insertAdjacentElement('afterend', error);
        }
        error.textContent = 'Your bundle could not load. Please refresh and try again.';
        return true;
      }
      cartPending = true;
      Promise.resolve(window.CelesteV10PackCart.add({
        section: section,
        selection: window.CelesteV10Presets.getSelection(root),
        catalog: window.CelesteV10PackConfig && window.CelesteV10PackConfig.catalog,
        fetcher: cleanFetch()
      })).finally(function() { cartPending = false; });
      return true;
    }
    function atcClick(e) {
      var hit = e.target && e.target.closest && e.target.closest('[data-clx-atc]');
      if (!hit || !section.contains(hit)) return;
      addBothPairs(e);
    }
    document.addEventListener('click', atcClick, true);
