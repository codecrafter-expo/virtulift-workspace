/* ==========================================================================
   Celeste L'Amour header - behaviour
   Only what the theme does not already do. Drawers (focus trap, Escape,
   scroll lock, focus return, aria-expanded), predictive search and the cart
   badge all come from assets/theme.js; this file wires nothing parallel.
   Spec: _header-kit/HEADER_SPEC.md §2.1 (wordmark fit) and §2 (sticky).
   ========================================================================== */
(function () {
  'use strict';

  var header = document.querySelector('[data-cl-header]');
  if (!header) return;

  /* The element that actually sticks. Shopify renders header-group sections
     as direct children of <body>; a sticky <header> inside a wrapper exactly
     its own height has zero travel and simply scrolls away with the page. */
  var section = header.closest('.shopify-section') || header.parentElement;

  /* ----------------------------------------------------------------------
     1. Wordmark fit
     LV's wordmark: 227px wide, cap height 23px, stem 4px (stem/cap 0.174).
     We match the CAP HEIGHT and the WEIGHT and let the width grow - CELESTE
     L'AMOUR is 15 characters to LOUIS VUITTON's 13. Jost Medium at 33px gives
     cap 23.1px and stem/cap 0.171. Width is then trimmed into the target
     band with letter-spacing:
       renderedWidth = baseWidth + (charCount * letterSpacingPx)
     -------------------------------------------------------------------- */
  var BANDS = [
    { min: 1200, lo: 300, hi: 325 },   /* 33px, cap 23px - LV's exact cap height */
    { min: 1024, lo: 255, hi: 275 },   /* 28px, cap 19.6px */
    { min: 768,  lo: 200, hi: 215 }    /* 22px, cap 15.4px */
  ];
  var TRACK_MIN = 0.02; // em
  var TRACK_MAX = 0.12; // em

  function bandFor(w) {
    for (var i = 0; i < BANDS.length; i++) if (w >= BANDS[i].min) return BANDS[i];
    return null; // below 768px the wordmark is not rendered
  }

  function fitWordmark() {
    var el = header.querySelector('[data-cl-wordmark]');
    if (!el) return null;
    var band = bandFor(window.innerWidth);
    if (!band || getComputedStyle(el).display === 'none') return null;

    var chars = (el.textContent || '').trim().length;
    if (!chars) return null;

    var fontSize = parseFloat(getComputedStyle(el).fontSize) || 16;
    var target = (band.lo + band.hi) / 2;

    el.style.letterSpacing = '0px';
    var base = el.getBoundingClientRect().width;

    var lsPx = (target - base) / chars;
    var lsEm = Math.min(TRACK_MAX, Math.max(TRACK_MIN, lsPx / fontSize));
    el.style.letterSpacing = lsEm.toFixed(4) + 'em';

    var measured = el.getBoundingClientRect().width;
    el.setAttribute('data-measured-width', Math.round(measured));
    if (measured < band.lo - 1 || measured > band.hi + 1) {
      // Tracking hit its clamp - the font-size for this breakpoint needs adjusting.
      console.warn('[celeste-header] wordmark ' + Math.round(measured) +
        'px is outside target band ' + band.lo + '-' + band.hi +
        'px at ' + window.innerWidth + 'px. Adjust --cl-wordmark-size.');
    }
    return { viewport: window.innerWidth, width: Math.round(measured), tracking: lsEm.toFixed(4) + 'em', band: band };
  }

  if (document.fonts && document.fonts.ready) document.fonts.ready.then(fitWordmark);
  fitWordmark();
  window.CelesteHeader = { fitWordmark: fitWordmark };

  /* ----------------------------------------------------------------------
     2. Sticky / transparent-over-hero
     Modes (section setting): none | always | scroll-up.
     Scope (section setting): home | all. The header is sticky on THIS page
     only when mode != none AND (scope == all OR this is the home page).
     Everywhere else it is a plain in-flow block that scrolls away: no
     is-sticky / is-stuck / is-transparent / is-hidden, and no scroll
     listener at all (the owner's call: "sticky only on the home page").
       - sticky lives on the section wrapper (.is-sticky), see above
       - transparent-over-hero puts the wrapper out of flow over the hero
         (.is-transparent) and switches it to fixed once scrolled past
         (.is-stuck) so there is no jump between the two - desktop only
       - phone home page: the ICON ROW alone sticks (.is-mobile-home on the
         wrapper, then .is-stuck once the wrapper's top passes the viewport
         top). The CSS fixes .cl-header__row at top:0 and pads the wrapper by
         --cl-row-h so the search pill below it does not jump; the pill
         scrolls away with the page (the owner asked that the mobile search
         bar is NOT sticky). data-sticky-pill="true" opts back into the whole
         wrapper (row + pill) being sticky.
       - scroll-up hides the bar by transforming <header> (or, on the phone
         home page, the fixed row), never the wrapper, so the drawers
         (position:fixed siblings of <header>) keep a clean containing block
       - the bar never hides while any drawer is open
     -------------------------------------------------------------------- */
  var mode = header.getAttribute('data-sticky') || 'scroll-up';
  var scope = header.getAttribute('data-sticky-scope') || 'home';
  var stickyPill = header.getAttribute('data-sticky-pill') === 'true';
  var transparent = header.classList.contains('cl-header--transparent');
  var isIndex = header.getAttribute('data-template') === 'index';
  var desk = window.matchMedia('(min-width: 768px)');
  var row = header.querySelector('.cl-header__row');
  var stickyHere = mode !== 'none' && (scope === 'all' || isIndex);

  /* Phone-sized home page with the pill left free: row-only sticky. */
  function mobileHome() { return isIndex && !desk.matches && !stickyPill; }

  function measureRow() {
    if (row && mobileHome()) section.style.setProperty('--cl-row-h', row.offsetHeight + 'px');
    else section.style.removeProperty('--cl-row-h');
  }

  if (!stickyHere) {
    /* Belt and braces: nothing else adds these, but a cached class list from
       the editor's section re-render must not leave the header pinned. */
    section.classList.remove('is-sticky', 'is-stuck', 'is-transparent', 'is-mobile-home');
    section.style.removeProperty('--cl-row-h');
    header.classList.remove('is-hidden');
  } else {
    var lastY = window.pageYOffset;
    var ticking = false;

    /* The scroll position at which the bar pins. Desktop / whole-wrapper
       sticky: the header's own height (the wrapper is already sticky or
       absolute at top 0, so is-stuck only swaps the paint). Phone home page:
       the wrapper's document top, i.e. the moment the in-flow row reaches
       the viewport top - fixing it there is a no-op visually, so there is no
       jump either way. The wrapper's document top is stable in both states
       because the --cl-row-h padding keeps its box the same height. */
    function stuckAt() {
      if (mobileHome()) return Math.max(0, Math.round(section.getBoundingClientRect().top + window.pageYOffset));
      return header.offsetHeight || 88;
    }

    var onScroll = function () {
      var y = window.pageYOffset;
      var drawerOpen = !!document.querySelector('.drawer.is-open');

      if (y > stuckAt()) {
        section.classList.add('is-stuck');
        if (mode === 'scroll-up') {
          /*
           * Decide only on a decisive move, and leave the state alone otherwise.
           * The obvious toggle(hidden, delta > 4) flips the bar back to visible
           * on the last 1-2px step of every smooth scroll or trackpad tail, so
           * it never stayed hidden. lastY only advances on a decision, so a slow
           * 2px-per-event scroll still accumulates into one.
           */
          if (drawerOpen) {
            header.classList.remove('is-hidden');
            lastY = y;
          } else if (y - lastY > 4) {
            header.classList.add('is-hidden');
            lastY = y;
          } else if (lastY - y > 4) {
            header.classList.remove('is-hidden');
            lastY = y;
          }
        } else {
          lastY = y;
        }
      } else {
        section.classList.remove('is-stuck');
        header.classList.remove('is-hidden');
        lastY = y;
      }
      ticking = false;
    };

    /* Re-applied on load and whenever the viewport crosses 768px (a tablet
       rotating), so the right mode is always in place for the current width. */
    function applyBands() {
      var mh = mobileHome();
      section.classList.toggle('is-transparent', transparent && desk.matches);
      section.classList.toggle('is-sticky', !mh);
      section.classList.toggle('is-mobile-home', mh);
      measureRow();
      /* reset, then re-derive the stuck/hidden state for the current scroll */
      section.classList.remove('is-stuck');
      header.classList.remove('is-hidden');
      lastY = window.pageYOffset;
      onScroll();
    }
    applyBands();
    if (desk.addEventListener) desk.addEventListener('change', applyBands);
    else if (desk.addListener) desk.addListener(applyBands);

    window.addEventListener('scroll', function () {
      if (!ticking) { ticking = true; window.requestAnimationFrame(onScroll); }
    }, { passive: true });
  }

  /* ----------------------------------------------------------------------
     3. Bag label keeps its count
     theme.js CartBadge updates the visible count text; the accessible name
     on the bag link has to follow it (spec §6: "Cart, 3 items"). The two
     pluralised templates come from the locale via data attributes, with the
     count as a [] sentinel, so no English lives in this file.
     -------------------------------------------------------------------- */
  var bag = header.querySelector('[data-cl-bag]');
  if (bag) {
    document.addEventListener('cart:updated', function (event) {
      var cart = event && event.detail && event.detail.cart;
      if (!cart || typeof cart.item_count !== 'number') return;
      var tpl = cart.item_count === 1 ? bag.getAttribute('data-label-one') : bag.getAttribute('data-label-other');
      if (tpl) bag.setAttribute('aria-label', tpl.replace('[]', String(cart.item_count)));
    });
  }

  /* ----------------------------------------------------------------------
     4. Re-fit on resize (wordmark tracking, and the row height the phone
        home page's spacer reads from --cl-row-h)
     -------------------------------------------------------------------- */
  var rt = null;
  window.addEventListener('resize', function () {
    window.clearTimeout(rt);
    rt = window.setTimeout(function () { fitWordmark(); if (stickyHere) measureRow(); }, 150);
  });
})();
