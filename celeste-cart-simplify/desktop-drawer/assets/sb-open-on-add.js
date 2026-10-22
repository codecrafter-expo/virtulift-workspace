/* ==========================================================================================
   SB OPEN ON ADD - 2026-10-22

   The Simple BOGO bag is the store's only cart now, so it has to be what opens when anything
   is added, anywhere. assets/sb-cart.js already exposes the contract:

       document.addEventListener('sb:cart:open', open);
       document.addEventListener('sb:cart:changed', refresh);

   Nothing in the theme dispatched either outside the Simple BOGO pages. This file does, for
   every add path on the store, and does nothing else.

   WHY IT PATCHES fetch AND XHR, WHICH IS NOT A THING TO DO LIGHTLY.

   Adds happen here through at least five code paths - sb-pdp, clx-square-pdp, the quick-view
   sheet, collection quick-add and the theme's own product form - and only some announce
   themselves with an event. assets/hl-drawer.js solved exactly this by patching window.fetch
   and XMLHttpRequest.prototype.open, and it is being taken out of the layout by the same
   change that adds this file. So the number of things patching fetch on this store stays at
   one; it just points at the bag that is left.

   Both wrappers are transparent: the original is called with the original arguments, its
   return value is passed through untouched, and a rejection is re-thrown. A dispatch only
   happens after a response that actually succeeded.

   WHAT IT DELIBERATELY DOES NOT DO

   - It never opens on /cart, where the bag IS the page and sb-cart.js's own `asPage` branch
     has already opened it. Opening again there is at best a no-op and at worst a scroll jump.
   - It does not fire on /cart/update or /cart/change. Those are the bag's own writes, made
     while it is already open; re-opening on them would fight the shopper.
   - It does not add, remove or price anything. It announces.
   ========================================================================================== */
(function () {
  'use strict';
  if (window.__sbOpenOnAdd) return;
  window.__sbOpenOnAdd = true;

  var ADD = /\/cart\/add(\.js)?(\?|$)/;

  function isAdd(url) {
    try {
      return ADD.test(String(url || '').split('#')[0]);
    } catch (e) {
      return false;
    }
  }

  /* The bag is the page here, already open. Checked at dispatch time rather than at load,
     because the attribute is written by the section and this file may run first. */
  function bagIsThePage() {
    return !!document.querySelector('[data-sb-cart-page]');
  }

  function announce() {
    if (bagIsThePage()) return;
    if (!document.querySelector('[data-sb-cart]')) return;
    document.dispatchEvent(new CustomEvent('sb:cart:changed'));
    document.dispatchEvent(new CustomEvent('sb:cart:open'));
  }

  /* ---------------------------------------------------------------------- fetch */
  var nativeFetch = window.fetch;
  if (typeof nativeFetch === 'function') {
    window.fetch = function (input, init) {
      var url = (input && input.url) ? input.url : input;
      var out = nativeFetch.apply(this, arguments);
      if (!isAdd(url)) return out;
      return out.then(function (res) {
        /* res.ok is false for a 422 - a variant that is sold out or a quantity Shopify
           refused. Opening the bag on one of those would announce an add that did not
           happen, and the shopper would be looking for an item that is not there. */
        if (res && res.ok) announce();
        return res;
      });
    };
  }

  /* ------------------------------------------------------------------------ XHR */
  var nativeOpen = XMLHttpRequest.prototype.open;
  XMLHttpRequest.prototype.open = function (method, url) {
    if (isAdd(url)) {
      this.addEventListener('load', function () {
        if (this.status >= 200 && this.status < 300) announce();
      });
    }
    return nativeOpen.apply(this, arguments);
  };

  /* The event the quick-shop sheet already announces, kept working. */
  document.addEventListener('hl:cart-added', announce);
  document.addEventListener('hl:bag:added', announce);
})();
