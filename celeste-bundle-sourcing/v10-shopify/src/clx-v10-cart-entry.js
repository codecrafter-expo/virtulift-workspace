    var cartPending = false;
    function addBothPairs(e) {
      if (e) { e.preventDefault(); e.stopImmediatePropagation(); }
      if (cartPending) return true;
      if (!window.CelesteV10Cart) {
        var error = section.querySelector('[data-v10-cart-error]');
        if (!error) {
          error = document.createElement('p');
          error.setAttribute('data-v10-cart-error', '');
          error.setAttribute('role', 'alert');
          section.querySelector('[data-clx-atc]').insertAdjacentElement('afterend', error);
        }
        error.textContent = 'Your bag could not load. Please refresh the page and try again.';
        return true;
      }
      var pairs = v10Roles.slice(0, v10Count * 2).map(function(role) {
        return {role: role, colour: state[role], variant: findVariant(state[role])};
      });
      cartPending = true;
      Promise.resolve(window.CelesteV10Cart.add({
        section: section, pairs: pairs, n: v10Count,
        selection: {length: chosen('2'), size: chosen('3')},
        fetcher: cleanFetch()
      })).finally(function() { cartPending = false; });
      return true;
    }

    // Own only this V10 section. Do not fall back to the native one-variant form.
    function atcClick(e) {
      var hit = e.target && e.target.closest && e.target.closest('[data-clx-atc]');
      if (!hit || !section.contains(hit)) return;
      addBothPairs(e);
    }
    document.addEventListener('click', atcClick, true);
