  /* Return to the last product, retaining its selected variant and preview URL.
     The global theme tracker covers product pages without this cart section. */
  (function () {
    var back = root.querySelector('.sb-cart__back');
    if (!back) return;
    function safeProductPath(value) {
      if (!value) return '';
      try {
        var url = new URL(value, window.location.origin);
        if (url.origin !== window.location.origin) return '';
        if (!/^(?:\/[a-z]{2}(?:-[a-z]{2})?)?(?:\/collections\/[^/]+)?\/products\/[^/]+\/?$/i.test(url.pathname)) return '';
        return url.pathname + url.search + url.hash;
      } catch (e) { return ''; }
    }
    function updateReturnLink() {
      var destination = '';
      if (window.CelesteLastProduct) {
        destination = window.CelesteLastProduct.resolve();
      } else {
        destination = safeProductPath(document.referrer);
        if (!destination) {
          try { destination = safeProductPath(window.sessionStorage.getItem('clxLastProduct')); } catch (e) {}
        }
      }
      // Direct cart visits without product history have a neutral browse fallback.
      back.setAttribute('href', destination || '/collections/all');
    }
    updateReturnLink();
    window.addEventListener('pageshow', updateReturnLink);
    back.addEventListener('click', updateReturnLink);
  })();
