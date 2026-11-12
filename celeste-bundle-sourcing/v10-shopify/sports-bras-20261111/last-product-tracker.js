/* CELESTE:LAST-PRODUCT:START
   Remember the product visited in this tab, across all product templates.
   No analytics request, cart mutation, or external redirect is made. */
(function () {
  'use strict';
  if (window.CelesteLastProduct) return;
  var key = 'clxLastProduct';
  var referrerEligible = true;
  try {
    var navigation = window.performance.getEntriesByType('navigation')[0];
    if (navigation && navigation.type === 'back_forward') referrerEligible = false;
  } catch (e) {}
  function productPath(value) {
    if (!value) return '';
    try {
      var url = new URL(value, window.location.origin);
      if (url.origin !== window.location.origin) return '';
      if (!/^(?:\/[a-z]{2}(?:-[a-z]{2})?)?(?:\/collections\/[^/]+)?\/products\/[^/]+\/?$/i.test(url.pathname)) return '';
      return url.pathname + url.search + url.hash;
    } catch (e) { return ''; }
  }
  function store(path) {
    if (path) { try { window.sessionStorage.setItem(key, path); } catch (e) {} }
    return path;
  }
  function remember() { return store(productPath(window.location.href)); }
  function resolve() {
    var current = productPath(window.location.href);
    if (current) return store(current);
    // A direct visit from another product is fresher than an old V10 record.
    var referring = referrerEligible ? productPath(document.referrer) : '';
    if (referring) return store(referring);
    try { return productPath(window.sessionStorage.getItem(key)); } catch (e) { return ''; }
  }
  window.CelesteLastProduct = { productPath: productPath, remember: remember, resolve: resolve };
  remember();
  window.addEventListener('pageshow', function (event) {
    if (event.persisted) referrerEligible = false;
    remember();
  });
  window.addEventListener('pagehide', remember);
  window.addEventListener('popstate', remember);
  // Capture the selected variant URL immediately before any navigation.
  document.addEventListener('click', remember, true);
  document.addEventListener('submit', remember, true);
})();
/* CELESTE:LAST-PRODUCT:END */
