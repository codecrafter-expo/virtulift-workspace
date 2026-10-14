/* ==========================================================================
   SIMPLE BOGO PDP  -  assets/sb-pdp.js
   The buy box, the gallery and the sticky bar.

   Everything priced on the page is derived from the variant that is actually
   selected - pair 1 from its price, pair 2 and the saving from its compare-at -
   so the deal box, the sticky bar and the button all move together the moment
   a price changes in Shopify, instead of carrying four hard-coded copies of
   the same number.

   It never touches the bag directly: an add dispatches sb:cart:open, which
   assets/sb-cart.js is listening for.
   ========================================================================== */
(function () {
  'use strict';

  var root = document.querySelector('[data-sb-pdp]');
  if (!root) return;

  var CFG = {};
  try { CFG = JSON.parse(root.querySelector('[data-sb-pdp-config]').textContent); } catch (e) { return; }

  var S = CFG.strings || {};
  var MONEY = CFG.moneyFormat || '${{amount}}';

  var state = {
    color: CFG.defaultColor || (CFG.colors[0] && CFG.colors[0].name),
    freeColor: null,                      // null = both pairs match
    size: '',
    length: CFG.defaultLength || (CFG.lengths[0] || '')
  };

  // Both color choices are exposed on first entry; they remain independent.
  state.freeColor = state.color;

  var el = {
    stamp: root.querySelector('[data-sb-stamp]'),
    track: root.querySelector('[data-sb-track]'),
    heroImg: root.querySelector('[data-sb-hero-img]'),
    dots: root.querySelectorAll('[data-sb-dot]'),
    tabs: root.querySelectorAll('[data-sb-tab]'),
    next: root.querySelector('[data-sb-next]'),

    off: root.querySelector('[data-sb-off]'),
    p1img: root.querySelector('[data-sb-p1-img]'),
    p1now: root.querySelector('[data-sb-p1-now]'),
    p2img: root.querySelector('[data-sb-p2-img]'),
    p2was: root.querySelector('[data-sb-p2-was]'),
    dealNow: root.querySelector('[data-sb-deal-now]'),
    dealWas: root.querySelector('[data-sb-deal-was]'),
    dealSave: root.querySelector('[data-sb-deal-save]'),
    sumNow: root.querySelector('[data-sb-sum-now]'),
    sumSave: root.querySelector('[data-sb-sum-save]'),

    colorName: root.querySelector('[data-sb-color-name]'),
    swatches: root.querySelectorAll('[data-sb-swatch]'),
    freeToggle: root.querySelector('[data-sb-free-toggle]'),
    freeBlock: root.querySelector('[data-sb-free-block]'),
    // Two of these on a phone: the panel's own heading and the step label that
    // replaces "1. Colour:" while the free pair is being picked.
    freeName: root.querySelectorAll('[data-sb-free-name]'),
    freeSwatches: root.querySelectorAll('[data-sb-free-swatch]'),

    size: root.querySelector('[data-sb-size]'),
    length: root.querySelector('[data-sb-length]'),
    atc: root.querySelector('[data-sb-atc]'),
    atcPrice: root.querySelectorAll('[data-sb-atc-price]'),
    err: root.querySelector('[data-sb-err]')
  };

  // The bar at the bottom owns its own wording in sections/sb-sticky.liquid;
  // only the two money values are written from here.
  var sticky = document.querySelector('[data-sb-sticky]');
  var stickyBits = sticky ? {
    money: sticky.querySelectorAll('[data-sb-sticky-money]'),
    save: sticky.querySelectorAll('[data-sb-sticky-saved]'),
    btn: sticky.querySelector('[data-sb-sticky-btn]')
  } : null;

  /* ------------------------------------------------------------ helpers */

  function money(cents) {
    var n = (Math.round(cents) / 100).toFixed(2).split('.');
    n[0] = n[0].replace(/\B(?=(\d{3})+(?!\d))/g, ',');
    return MONEY.replace(/\{\{\s*amount[^}]*\}\}/, n.join('.'));
  }

  function px(src, w) {
    if (!src) return '';
    return src.indexOf('cdn.shopify.com') === -1 ? src
      : src.replace(/(\.(?:png|jpe?g|webp|gif))(\?|$)/i, '_' + w + 'x$1$2');
  }

  function colorOf(name) {
    for (var i = 0; i < CFG.colors.length; i++) if (CFG.colors[i].name === name) return CFG.colors[i];
    return CFG.colors[0] || { name: '', image: '' };
  }

  function findVariant(color, length, size) {
    var v = CFG.variants;
    for (var i = 0; i < v.length; i++) {
      if (v[i].color === color && v[i].length === length && v[i].size === size) return v[i];
    }
    return null;
  }

  /* WHAT EXISTS FOR A GIVEN COLOUR.

     Shopify stops serving a product's variants at 250, so a colour can arrive
     with one of its two lengths missing - on this product Fusion Coral is full
     length only while Majolica Blue is 7/8 only. Offering the dropdown's whole
     list regardless would let a shopper assemble a combination that cannot be
     added, and find that out at the button. Both dropdowns are therefore built
     from the variants that are really there, every time the colour changes. */
  function lengthsFor(color) {
    var out = [];
    CFG.variants.forEach(function (v) {
      if (v.color === color && out.indexOf(v.length) === -1) out.push(v.length);
    });
    return out;
  }

  function sizesFor(color, length) {
    var out = [];
    CFG.variants.forEach(function (v) {
      if (v.color === color && v.length === length && out.indexOf(v.size) === -1) out.push(v.size);
    });
    return out;
  }

  function fillSelect(sel, values, keep, order, placeholder) {
    var chosen = values.indexOf(keep) !== -1 ? keep : (placeholder ? '' : values[0]);
    var html = placeholder ? '<option value="">' + placeholder + '</option>' : '';
    (order || values).forEach(function (val) {
      if (values.indexOf(val) === -1) return;
      var label = sel === el.length ? String(val).toLowerCase() : val;
      html += '<option value="' + val.replace(/"/g, '&quot;') + '"' +
        (val === chosen ? ' selected' : '') + '>' + label + '</option>';
    });
    sel.innerHTML = html;
    sel.value = chosen;
    return chosen;
  }

  function rebuildSelects() {
    if (!el.length || !el.size) return;
    var lengths = lengthsFor(state.color);
    state.length = fillSelect(el.length, lengths, state.length, CFG.lengths, null);
    var sizes = sizesFor(state.color, state.length);
    state.size = fillSelect(el.size, sizes, state.size, CFG.sizes, CFG.sizePlaceholder);
  }

  /* The price shown before a size is picked. Any variant in the chosen colour
     and length will do - this product is one price across the grid - but it is
     read rather than assumed, so a future per-size price still renders. */
  function referenceVariant() {
    return findVariant(state.color, state.length, state.size)
      || CFG.variants.filter(function (v) { return v.color === state.color && v.length === state.length; })[0]
      || CFG.variants.filter(function (v) { return v.color === state.color; })[0]
      || CFG.variants[0];
  }

  /* ------------------------------------------------------------- pricing */

  function pricing() {
    var v = referenceVariant() || { price: 0, compare: 0 };
    var unit = v.price;
    var cmp = v.compare && v.compare > unit ? v.compare : unit;
    var pairs = CFG.offer && CFG.offer.pairs ? CFG.offer.pairs : 2;
    var compareTotal = cmp * pairs;      // what two pairs are worth
    var pay = unit;                      // buy one, get one: you pay for one
    return {
      unit: unit,
      compare: cmp,
      pairs: pairs,
      compareTotal: compareTotal,
      pay: pay,
      saved: Math.max(0, compareTotal - pay),
      off: compareTotal > 0 ? Math.round((compareTotal - pay) / compareTotal * 100) : 0
    };
  }


  // Each color owns its full gallery; size/free-pair changes keep the current slide.
  var galleryColor = null;
  var galleryIndex = 0;
  function paintGallery(c) {
    if (!el.track || galleryColor === c.name) return;
    var imgs = c.images && c.images.length ? c.images : (c.image ? [c.image] : []);
    if (!imgs.length) return;
    var dots = root.querySelector('.sb-gal__dots');
    var tabs = root.querySelector('.sb-gal__tabs');
    var fragment = document.createDocumentFragment();
    dots.replaceChildren();
    tabs.replaceChildren();
    imgs.forEach(function (src, i) {
      var label = c.labels && c.labels[i] || 'Product photo ' + (i + 1);
      var slide = document.createElement('div');
      slide.className = 'sb-gal__slide';
      slide.setAttribute('role', 'group');
      slide.setAttribute('aria-label', (i + 1) + ' of ' + imgs.length);
      var picture = document.createElement('picture');
      var mobile = document.createElement('source');
      mobile.media = '(max-width: 989px)';
      mobile.setAttribute('data-sb-mobile-source', '');
      mobile.srcset = c.mobileImages && c.mobileImages[i] || src;
      var img = document.createElement('img');
      img.src = src;
      img.alt = CFG.productTitle + ' - ' + c.name + ' - ' + label;
      img.width = 1164;
      img.height = 1351;
      img.setAttribute('data-sb-gallery-index', i);
      if (i === 0) {
        img.setAttribute('data-sb-hero-img', '');
        img.fetchPriority = 'high';
      } else img.loading = 'lazy';
      picture.append(mobile, img);
      slide.append(picture);
      fragment.append(slide);
      var dot = document.createElement('button');
      dot.type = 'button';
      dot.className = 'sb-gal__dot';
      dot.setAttribute('data-sb-dot', i);
      dot.setAttribute('aria-label', label + ', photo ' + (i + 1) + ' of ' + imgs.length);
      dot.addEventListener('click', function () { slideTo(i); });
      dots.append(dot);
      var tab = document.createElement('button');
      tab.type = 'button';
      tab.className = 'sb-gal__tab';
      tab.setAttribute('data-sb-tab', i);
      tab.setAttribute('aria-label', label + ', photo ' + (i + 1) + ' of ' + imgs.length);
      tab.addEventListener('click', function () { slideTo(i); });
      var thumb = document.createElement('img');
      thumb.src = px(src, 160);
      thumb.alt = '';
      thumb.width = 64;
      thumb.height = 74;
      thumb.loading = 'lazy';
      tab.append(thumb);
      tabs.append(tab);
    });
    el.track.replaceChildren(fragment);
    el.heroImg = el.track.querySelector('[data-sb-hero-img]');
    el.dots = dots.querySelectorAll('[data-sb-dot]');
    el.tabs = tabs.querySelectorAll('[data-sb-tab]');
    galleryColor = c.name;
    galleryIndex = 0;
    clearTimeout(tick);
    el.track.scrollTo({ left: 0, behavior: 'instant' });
    mark(0);
  }


  /* --------------------------------------------------------------- paint */

  function paint() {
    var p = pricing();
    var c1 = colorOf(state.color);
    var c2 = colorOf(state.freeColor || state.color);

    paintGallery(c1);
    if (el.p1img && c1.image) el.p1img.src = px(c1.image, 120);
    if (el.p2img && c2.image) el.p2img.src = px(c2.image, 120);

    if (el.off) el.off.textContent = p.off + '% ' + (S.off || 'OFF');
    if (el.p1now) el.p1now.textContent = money(p.pay);
    if (el.p2was) el.p2was.textContent = money(p.compare);
    if (el.dealNow) el.dealNow.textContent = money(p.pay);
    if (el.dealWas) el.dealWas.textContent = money(p.compareTotal);
    if (el.dealSave) el.dealSave.textContent = money(p.saved);
    if (el.sumNow) el.sumNow.textContent = money(p.pay);
    if (el.sumSave) el.sumSave.textContent = (S.save || 'SAVE') + ' ' + money(p.saved);

    if (el.colorName) el.colorName.textContent = state.color;
    el.freeName.forEach(function (n) { n.textContent = state.freeColor || state.color; });

    el.swatches.forEach(function (b) {
      b.classList.toggle('is-on', b.getAttribute('data-sb-swatch') === state.color);
      b.setAttribute('aria-pressed', b.getAttribute('data-sb-swatch') === state.color ? 'true' : 'false');
    });
    el.freeSwatches.forEach(function (b) {
      var on = b.getAttribute('data-sb-free-swatch') === (state.freeColor || state.color);
      b.classList.toggle('is-on', on);
      b.setAttribute('aria-pressed', on ? 'true' : 'false');
    });

    el.atcPrice.forEach(function (n) { n.textContent = money(p.pay); });
    if (stickyBits) {
      stickyBits.money.forEach(function (n) { n.textContent = money(p.pay); });
      stickyBits.save.forEach(function (n) { n.textContent = money(p.saved); });
    }
  }

  /* -------------------------------------------------------------- gallery */

  /* Every slide fills the visible gallery frame. */
  function slideW() {
    var first = el.track && el.track.firstElementChild;
    var w = first ? first.getBoundingClientRect().width : 0;
    return w > 1 ? w : (el.track ? el.track.clientWidth : 1);
  }

  function maxScroll() {
    return el.track ? Math.max(0, el.track.scrollWidth - el.track.clientWidth) : 0;
  }

  /* Clamp the final frame to account for fractional browser widths. */
  function indexAt(x) {
    var m = maxScroll();
    var last = Math.max(0, (el.dots.length || 1) - 1);
    if (m > 0 && x >= m - 1) return last;
    return Math.min(last, Math.round(x / slideW()));
  }

  function slideTo(i) {
    if (!el.track) return;
    el.track.scrollTo({ left: Math.min(slideW() * i, maxScroll()), behavior: 'smooth' });
    mark(i);
  }

  function mark(i) {
    galleryIndex = i;
    el.dots.forEach(function (d, n) { d.classList.toggle('is-on', n === i); d.setAttribute('aria-pressed', n === i ? 'true' : 'false'); });
    el.tabs.forEach(function (t, n) {
      t.classList.toggle('is-on', n === i);
      t.setAttribute('aria-pressed', n === i ? 'true' : 'false');
    });
  }

  if (el.track) {
    var tick;
    el.track.addEventListener('scroll', function () {
      clearTimeout(tick);
      tick = setTimeout(function () {
        mark(indexAt(el.track.scrollLeft));
      }, 90);
    }, { passive: true });
  }
  el.tabs.forEach(function (t, n) { t.addEventListener('click', function () { slideTo(n); }); });
  el.dots.forEach(function (d, n) { d.addEventListener('click', function () { slideTo(n); }); });
  if (el.next) {
    el.next.addEventListener('click', function () {
      var n = indexAt(el.track.scrollLeft);
      slideTo((n + 1) % Math.max(1, el.dots.length || 1));
    });
  }

  // Retain the active photo across orientation and mobile/desktop changes.
  if (el.track && window.ResizeObserver) {
    var galleryWidth = el.track.clientWidth;
    new ResizeObserver(function () {
      var width = el.track.clientWidth;
      if (width === galleryWidth) return;
      galleryWidth = width;
      clearTimeout(tick);
      el.track.scrollTo({ left: Math.min(slideW() * galleryIndex, maxScroll()), behavior: 'instant' });
    }).observe(el.track);
  }

  /* --------------------------------------------------------------- picker */

  el.swatches.forEach(function (b) {
    b.addEventListener('click', function () {
      state.color = b.getAttribute('data-sb-swatch');
      clearError();
      rebuildSelects();
      paint();
    });
  });

  el.freeSwatches.forEach(function (b) {
    b.addEventListener('click', function () {
      state.freeColor = b.getAttribute('data-sb-free-swatch');
      paint();
    });
  });

  if (el.freeToggle) {
    el.freeToggle.addEventListener('click', function () {
      var open = el.freeBlock.classList.toggle('is-open');
      // Closing the row is what makes both pairs match again; it is the only
      // way back, so the state has to follow the panel rather than the swatch.
      state.freeColor = open ? (state.freeColor || state.color) : null;
      el.freeToggle.textContent = open
        ? (S.same_colour || 'Same colour for both')
        : (S.different_colour || 'Different colour for the free pair?');
      el.freeBlock.hidden = !open;
      el.freeToggle.setAttribute('aria-expanded', open ? 'true' : 'false');
      /* The second row of circles costs about 44px, which a short phone does not
         have spare. The flag lets the stylesheet take those 44px back out of the
         layout around it for as long as the row is open - see the note at the
         foot of the phone tier. Scoped there, so desktop never sees it. */
      root.classList.toggle('is-free-open', open);
      paint();
    });
  }

  if (el.size) el.size.addEventListener('change', function () { state.size = el.size.value; clearError(); paint(); });
  if (el.length) el.length.addEventListener('change', function () {
    state.length = el.length.value;
    clearError();
    // A length change can take sizes off the table as well as put them on.
    state.size = fillSelect(el.size, sizesFor(state.color, state.length), state.size, CFG.sizes, CFG.sizePlaceholder);
    paint();
  });

  /* ----------------------------------------------------------------- add */

  function clearError() {
    if (el.err) el.err.textContent = '';
    if (el.size) el.size.classList.remove('is-bad');
  }

  function fail(msg) {
    if (el.err) el.err.textContent = msg;
  }

  var adding = false;

  function add() {
    if (adding) return;
    clearError();

    if (!state.size) {
      fail(S.need_size || 'Choose your size first.');
      if (el.size) { el.size.classList.add('is-bad'); el.size.focus(); }
      return;
    }

    var v1 = findVariant(state.color, state.length, state.size);
    var v2 = findVariant(state.freeColor || state.color, state.length, state.size);
    if (!v1 || !v2) { fail(S.unavailable || 'That combination is not available.'); return; }
    if (!v1.available || !v2.available) { fail(S.sold_out || 'That size is sold out in this colour.'); return; }

    var p = pricing();
    adding = true;
    el.atc.setAttribute('aria-busy', 'true');

    /* Two lines, not one line of quantity 2. The properties are what makes
       them two: Shopify merges identical variants into a single line unless
       their line properties differ, and the bag has to be able to name one of
       them "Pair 2" and price it at zero.

       _sb_set ties the two together. Shopify does not promise to keep the
       order items were posted in - the free pair came back above pair 1 on the
       first run - and a shopper can buy a second set, so the bag groups by this
       token and orders within the group by _sb_pair rather than trusting the
       cart's own sequence.

       _sb_name is the title THIS page shows. The product is called
       "UltraSculpt(TM) High-Rise Pocket Legging" in the admin and
       "UltraSculpt(TM) Pocket Legging" in the brief, and the bag should not
       contradict the page the shopper just came from.

       Every one of these is underscore-prefixed, which keeps it out of the
       customer's view in the cart and at checkout while staying on the order
       for the merchant. */
    var set = Date.now().toString(36);
    var base = {
      _sb_offer: CFG.offer.code || 'b1g1f',
      _sb_set: set,
      _sb_cmp: String(p.compare),
      _sb_name: CFG.productTitle
    };
    fetch('/cart/add.js', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json', Accept: 'application/json' },
      body: JSON.stringify({
        items: [
          { id: v1.id, quantity: 1, properties: Object.assign({ _sb_pair: '1' }, base) },
          { id: v2.id, quantity: 1, properties: Object.assign({ _sb_pair: '2', _sb_free: '1' }, base) }
        ]
      })
    })
      .then(function (r) {
        return r.json().then(function (d) {
          if (!r.ok) throw new Error(d.description || d.message || (S.error || 'Could not add to bag.'));
          return d;
        });
      })
      .then(function () {
        document.dispatchEvent(new CustomEvent('sb:cart:open'));
      })
      .catch(function (e) { fail(e.message || String(e)); })
      .then(function () {
        adding = false;
        el.atc.removeAttribute('aria-busy');
      });
  }

  el.atc.addEventListener('click', add);
  if (stickyBits && stickyBits.btn) {
    stickyBits.btn.addEventListener('click', function () {
      // With no size chosen the sticky button sends the shopper to the picker
      // rather than failing at the bottom of the screen where the message is.
      if (!state.size) {
        el.size.scrollIntoView({ behavior: 'smooth', block: 'center' });
        setTimeout(add, 420);
        return;
      }
      add();
    });
  }

  /* --------------------------------------------------------- sticky bar */

  /* THE BAR IS FOR A BUTTON YOU CANNOT SEE - IN EITHER DIRECTION.

     It used to be for one you had scrolled PAST, and only that. The reason was
     good at the time: the real button sat just below the fold on a short phone,
     and a bar that appeared at load covered the two dropdowns and the button
     itself, which is the one thing it must never hide.

     The square gallery changes the premise. A full-width square is 390px of a
     659px screen, so the buy box no longer starts a few pixels below the fold -
     it starts 200 below it, and there is nothing for the bar to cover and no
     add control on screen at all until the shopper scrolls. "One tap to add,
     always reachable" is what the above-the-fold rule was protecting; with the
     square it is the bar that has to carry it.

     So: visible whenever the real button is not, above or below. When the
     button IS on screen the bar stays down, which keeps the old guarantee - it
     never covers the controls - and keeps the brief's first screen clean on any
     phone tall enough to show the button without one. */
  if (sticky && el.atc) {
    /* Geometry is read LIVE, not taken off the observer record.
       IntersectionObserver batches its records, and on a jump scroll - a tap on
       a link, a restored position, scrollTo - the rect it hands you is the one
       from the crossing it noticed, not where the button is now. Measured: the
       bar came on at the top of the page and went off further down, exactly
       inverted. A rAF-throttled scroll listener costs nothing and is always
       current. */
    var tick = false;
    var syncSticky = function () {
      tick = false;
      var r = el.atc.getBoundingClientRect();
      var h = window.innerHeight || document.documentElement.clientHeight;
      var offScreen = r.bottom < 0 || r.top > h;
      sticky.classList.toggle('is-on', offScreen);
    };
    var onScroll = function () {
      if (tick) return;
      tick = true;
      requestAnimationFrame(syncSticky);
    };
    window.addEventListener('scroll', onScroll, { passive: true });
    window.addEventListener('resize', onScroll, { passive: true });
    syncSticky();
  }

  /* --------------------------------------------------- header bag count */

  var bagCount = document.querySelector('[data-sb-bag-count]');
  document.addEventListener('sb:cart:painted', function (e) {
    if (!bagCount) return;
    var n = (e.detail && e.detail.cart && e.detail.cart.item_count) || 0;
    bagCount.textContent = n;
    bagCount.classList.toggle('is-on', n > 0);
  });

  document.querySelectorAll('[data-sb-bag-open]').forEach(function (b) {
    b.addEventListener('click', function () { document.dispatchEvent(new CustomEvent('sb:cart:open')); });
  });

  /* The colour row scrolls sideways on a phone and the colour chosen on arrival
     can sit well past the right edge - Majolica Blue is the twelfth of 27 - so it
     is brought into view once on load.

     IT RESTS ON A WHOLE SWATCH. Centring it left a half circle cut off at BOTH
     edges of the screen, which read as broken rather than as a row you can
     swipe. Aligning the chosen swatch to the left gutter instead gives the brief's
     own picture: the selected colour first, with its ring, then the next five
     across the width - and the cut edge, which is the only thing telling you the
     row scrolls, falls at the right where it belongs.

     scrollLeft is set directly rather than through scrollIntoView, which would
     also scroll the page away from the top. */
  function revealChosenSwatch() {
    ['[data-sb-swatch]', '[data-sb-free-swatch]'].forEach(function (sel) {
      var btn = root.querySelector(sel + '.is-on');
      if (!btn) return;
      var row = btn.parentElement;
      if (!row || row.scrollWidth <= row.clientWidth) return;
      var pad = parseFloat(getComputedStyle(row).paddingLeft) || 0;
      row.scrollLeft = Math.max(0, Math.round(btn.offsetLeft - pad));
    });
  }

  rebuildSelects();
  paint();
  revealChosenSwatch();
})();
