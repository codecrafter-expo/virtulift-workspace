/* ==========================================================================
   Justuno Cart Tracking bridge
   Sends Justuno's cartSync payload (portal > Embed Code > Cart Tracking) with
   the live cart, on page load and after every cart mutation. Justuno's spec:
     items[]: productID, variationID, sku (strings), price, qty, discount
              (integers, money in cents), name
     cart: currency, cartID, subTotal, totalPrice (cents)
   Shopify's /cart.js already reports money in cents, so values pass straight
   through. Mutations are detected three ways so no cart UI is missed: the
   theme's own cart:updated event, and fetch / XMLHttpRequest calls to the
   Ajax cart endpoints (the Kaching Cart drawer and other apps use those).
   ========================================================================== */
(function () {
  'use strict';
  if (window.__celesteJustunoCartSync) return;
  window.__celesteJustunoCartSync = true;

  var script = document.currentScript;
  var cartUrl = (script && script.getAttribute('data-cart-url')) || '/cart.js';
  var MUTATION = /\/cart\/(add|change|update|clear)(\.js)?(\?|$)/;
  var timer = null;
  var lastSignature = '';

  function queue() {
    // Justuno's loader defines ju4app as a queue until the vendor script
    // arrives, and the vendor keeps the same global; calling it is always safe.
    window.ju4app =
      window.ju4app ||
      function () {
        (window.ju4app.q = window.ju4app.q || []).push(arguments);
      };
    return window.ju4app;
  }

  function payloadFor(cart) {
    var items = (cart.items || []).map(function (item) {
      return {
        productID: String(item.product_id),
        variationID: String(item.variant_id),
        sku: item.sku || '',
        price: Number(item.price) || 0,
        qty: Number(item.quantity) || 0,
        name: item.product_title || item.title || '',
        discount: Number(item.total_discount) || 0,
      };
    });
    return {
      items: items,
      cart: {
        currency: cart.currency || '',
        cartID: cart.token || '',
        subTotal: Number(cart.items_subtotal_price) || 0,
        totalPrice: Number(cart.total_price) || 0,
      },
    };
  }

  function send(cart) {
    if (!cart || !Array.isArray(cart.items)) return;
    var payload = payloadFor(cart);
    var signature = JSON.stringify(payload);
    if (signature === lastSignature) return; // nothing changed since the last sync
    lastSignature = signature;
    queue()('cartSync', payload);
    // For QA and other scripts: the exact payload that went to Justuno.
    document.dispatchEvent(new CustomEvent('justuno:cartsync', { detail: payload }));
  }

  function refresh() {
    window.clearTimeout(timer);
    timer = window.setTimeout(function () {
      fetch(cartUrl, { headers: { Accept: 'application/json' }, credentials: 'same-origin' })
        .then(function (response) {
          return response.ok ? response.json() : null;
        })
        .then(send)
        .catch(function () {});
    }, 350);
  }

  // 1. The theme's own cart store broadcasts the cart JSON it already has.
  document.addEventListener('cart:updated', function (event) {
    var cart = event && event.detail && event.detail.cart;
    if (cart && Array.isArray(cart.items)) send(cart);
    else refresh();
  });

  // 2. Any fetch() to a cart mutation endpoint (theme, Kaching, other apps).
  if (typeof window.fetch === 'function') {
    var originalFetch = window.fetch;
    window.fetch = function (input, init) {
      var url = typeof input === 'string' ? input : input && input.url ? input.url : '';
      var result = originalFetch.apply(this, arguments);
      if (MUTATION.test(url)) result.then(refresh, function () {});
      return result;
    };
  }

  // 3. Any XMLHttpRequest to a cart mutation endpoint.
  if (window.XMLHttpRequest) {
    var originalOpen = XMLHttpRequest.prototype.open;
    XMLHttpRequest.prototype.open = function (method, url) {
      if (typeof url === 'string' && MUTATION.test(url)) {
        this.addEventListener('loadend', refresh);
      }
      return originalOpen.apply(this, arguments);
    };
  }

  // 4. Initial sync, and again when a page is restored from the back/forward cache.
  refresh();
  window.addEventListener('pageshow', function (event) {
    if (event.persisted) refresh();
  });
})();
