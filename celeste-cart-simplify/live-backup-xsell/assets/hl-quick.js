/* ==========================================================================================
   HL QUICK VIEW - the "+" that adds from inside the bag, without leaving it.

   Data comes from sections/hl-quick-data.liquid, fetched by handle:
       /products/<handle>?section_id=hl-quick-data
   It replaced /products/<handle>.js because three things the sheet shows are Liquid-only and that
   endpoint has none of them: the swatch COLOURS (hl-swatch-hex.liquid is the store's canonical
   lookup), the per-colour galleries (Shopify cannot attach a gallery to a variant, so this store
   names the colour in each media's ALT TEXT), and the promo line. Measured on the everyday legging:
   25 colours, 25 real hexes with no grey fallback, and all 25 carrying their own image group.

   ORDER ON SCREEN, which is the order of the decision:
       images -> thumbnails -> title -> rating -> promo -> Size -> Colour -> price -> ADD TO BAG
   The images come first with nothing above them; there is no "QUICK VIEW" caption, because the
   sheet is obviously a sheet and the caption only pushed the product down.

   THE PHOTO FOLLOWS THE COLOUR. Picking a colour swaps the main image AND the thumbnail strip.
   Before, a variant's single featured_image moved the main photo while the strip stayed on the
   previous colour - so a shopper choosing Aura Orange saw one red photo above six brown ones.
   ========================================================================================== */
(function () {
  'use strict';

  var SHEET_ID = 'hl-quick-sheet';
  var SG_ID = 'hl-quick-guide';
  var cfgEl = null;
  var state = { p: null, chosen: {}, busy: false, thumb: null,
                hasChart: false, handle: null, chartHtml: null, preColor: null, noAdd: false };

  function cfg() {
    if (!cfgEl) cfgEl = document.querySelector('[data-hl-quick-config]');
    try { return JSON.parse((cfgEl && cfgEl.textContent) || '{}'); } catch (e) { return {}; }
  }
  function str(k, d) { var s = cfg().strings || {}; return s[k] || d; }
  function root() { return (cfg().rootUrl || '/').replace(/\/$/, ''); }
  function money(c) {
    var v = (Math.round(c) / 100).toFixed(2).replace(/\B(?=(\d{3})+(?!\d))/g, ',');
    return (cfg().moneyFormat || '${{amount}}').replace(/\{\{\s*\w+\s*\}\}/, v);
  }
  function esc(s) {
    return String(s == null ? '' : s).replace(/[&<>"']/g, function (c) {
      return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c];
    });
  }

  /* ---------------- sheet chrome ---------------- */

  function sheet() {
    var el = document.getElementById(SHEET_ID);
    if (el) return el;
    el = document.createElement('dialog');
    el.id = SHEET_ID;
    el.className = 'hl-qk';
    el.setAttribute('aria-label', str('title', 'Quick view'));
    // No caption row: the close button floats over the image so the product starts at the top.
    el.innerHTML =
      '<div class="hl-qk__inner">' +
        '<button type="button" class="hl-qk__close" data-hl-qk-close aria-label="' +
          esc(str('close', 'Close')) + '">&#215;</button>' +
        '<div class="hl-qk__body" data-hl-qk-body></div>' +
        '<div class="hl-qk__foot" data-hl-qk-foot hidden>' +
          '<button type="button" class="hl-qk__add" data-hl-qk-add></button>' +
        '</div>' +
      '</div>';
    document.body.appendChild(el);
    el.addEventListener('click', function (e) { if (e.target === el) close(); });
    el.addEventListener('close', function () { state.p = null; state.chosen = {}; });
    return el;
  }
  function close() { var el = document.getElementById(SHEET_ID); if (el && el.open) el.close(); }
  function open() {
    var el = sheet();
    if (!el.open) {
      if (typeof el.showModal === 'function') el.showModal(); else el.setAttribute('open', '');
    }
    return el;
  }

  /* ---------------- data ---------------- */

  /* ------------------------------------------------------------------ PREFETCH AND CACHE
     Measured on the cart 2026-09-29, before this: tapping "+" cost 210-281ms of dead time waiting
     for the quick-data payload (19-82KB depending on how many variants a product has), and opening
     the size guide cost another ~201ms. Both were refetched every single time, including reopening
     a product the shopper had already looked at.

     Two changes remove that wait entirely for anything the shopper is about to touch:
       - the cache holds the PROMISE, not the result, so two taps in flight share one request;
       - warm() runs on pointerenter/touchstart, which fires before the click, and on idle for the
         first few cards in the rail so even the very first tap is usually instant.
     The add itself is Shopify's /cart/add.js (~723ms) and the bag re-render (~624ms) - neither is
     ours to remove, and an optimistic add is deliberately NOT done here: showing a line the cart
     might reject is the failure this whole build exists to avoid. */
  var CACHE = { data: {}, chart: {} };
  /* The footer node is MOVED into the body by render() so the CTA sits in the content flow.
     That puts it in the path of the next `body.innerHTML = ...`, so keep a reference: it is
     how the node survives being detached and is found again on the next open. */
  var footNode = null;
  /* Supersession counter. A response that lands after the shopper has opened a different
     product must not paint over the product they are now looking at. */
  var OPEN = 0;

  /* NOTHING here may use a bare fetch(). fetch() has no default timeout, so a request that
     stalls - a dropped mobile connection, a throttled section render - leaves a promise that
     NEVER settles. load() caches the promise, so one stalled warm() poisons every later tap
     on that card with a spinner that cannot end. AbortController releases the stalled
     connection; the rejection lets the caller evict the cache entry and start again. */
  /* 20s, not 8s. The quick-data section is 25-60KB after Phase 21's trim (200 variants
     on the heaviest product), and 8s was measured against a desktop connection - on mobile
     data a working-but-slow request was being aborted and reported as a failure. The point
     of the bound is to stop a DEAD request hanging forever, not to police a slow one. */
  var NET_TIMEOUT = 20000;

  function getText(url) {
    var ctl = (typeof AbortController === 'function') ? new AbortController() : null;
    var opts = { credentials: 'same-origin' };
    if (ctl) opts.signal = ctl.signal;
    return new Promise(function (resolve, reject) {
      var settled = false;
      var timer = setTimeout(function () {
        if (settled) return;
        settled = true;
        if (ctl) { try { ctl.abort(); } catch (e) {} }
        reject(new Error('timeout'));
      }, NET_TIMEOUT);
      fetch(url, opts).then(function (r) {
        if (!r.ok) throw new Error('http ' + r.status);
        return r.text();
      }).then(function (t) {
        if (settled) return;
        settled = true; clearTimeout(timer); resolve(t);
      }, function (e) {
        if (settled) return;
        settled = true; clearTimeout(timer); reject(e);
      });
    });
  }
  var WARM_ON_IDLE = 4;   // rail cards warmed up front; the rest warm on hover/touch

  function load(handle) {
    if (CACHE.data[handle]) return CACHE.data[handle];
    var pr = fetchData(handle);
    CACHE.data[handle] = pr;
    pr.catch(function () { delete CACHE.data[handle]; });   // never cache a failure
    return pr;
  }
  function loadChart(handle) {
    if (CACHE.chart[handle]) return CACHE.chart[handle];
    /* Was tolerant of a non-ok response - it cached the "no size guide" message as though
       that were the answer. A failed request is not an absent size guide: reject, so the
       entry is evicted and the next tap asks again. */
    var pr = getText(root() + '/products/' + encodeURIComponent(handle) + '?section_id=hl-size-guide')
      .then(function (html) {
        var doc = new DOMParser().parseFromString(html || '', 'text/html');
        var panel = doc.querySelector('[data-hl-sg]');
        return panel ? panel.outerHTML
          : '<p class="hl-qk__err">' + esc(str('noguide', 'No size guide for this product.')) + '</p>';
      });
    CACHE.chart[handle] = pr;
    pr.catch(function () { delete CACHE.chart[handle]; });
    return pr;
  }
  // Fire and forget. Never let a prefetch failure surface - the real open will retry and report.
  function warm(handle) {
    if (!handle) return;
    try { load(handle).then(function () { loadChart(handle); }).catch(function () {}); } catch (e) {}
  }

  function fetchData(handle) {
    return getText(root() + '/products/' + encodeURIComponent(handle) + '?section_id=hl-quick-data')
      .then(function (t) {
        // The section comes wrapped in Shopify's own <div>; the JSON is the outermost braces.
        var i = t.indexOf('{'), j = t.lastIndexOf('}');
        if (i < 0 || j < i) throw new Error('no json');
        return JSON.parse(t.slice(i, j + 1));
      });
  }

  function names() { return (state.p.options || []).map(function (o) { return o.name; }); }
  function colourName() {
    var o = (state.p.options || []).filter(function (x) { return x.colour; })[0];
    return o ? o.name : null;
  }
  function current() {
    var ns = names();
    if (ns.some(function (n) { return !state.chosen[n]; })) return null;
    return (state.p.variants || []).filter(function (v) {
      return ns.every(function (n, i) { return v.options[i] === state.chosen[n]; });
    })[0] || null;
  }
  /* Buyable ANYWHERE in the product, ignoring what else is chosen.
     The difference between this and reachable() is the difference between "not with your current
     choices" and "never". A value that is merely blocked by another axis must stay CLICKABLE, or
     the sheet dead-ends: this product is a sparse 22x2x5 grid - 220 combinations, 200 variants -
     and Blackberry Cordial, Falling Gray Purple, Iceberg Green and June Bug have no Full Length
     variant at any size. Choose Full Length first and those four colours went permanently grey with
     no way back except realising you had to un-tap Length. Halara re-resolves instead, and so does
     this now: the chip is still struck to say "not with Full Length", but tapping it switches you
     to that colour and clears the axis that conflicts. */
  function everAvailable(idx, value) {
    return (state.p.variants || []).some(function (v) {
      return v.options[idx] === value && v.available;
    });
  }
  /* Drop any OTHER chosen axis that cannot co-exist with (idx, value). Loops because clearing one
     axis can leave a second still conflicting on a three-axis product. */
  function reresolve(idx, value) {
    var ns = names();
    for (var pass = 0; pass < ns.length; pass++) {
      var clash = null;
      for (var i = 0; i < ns.length && !clash; i++) {
        if (i === idx || !state.chosen[ns[i]]) continue;
        var ok = (state.p.variants || []).some(function (v) {
          return v.available && v.options[idx] === value && v.options[i] === state.chosen[ns[i]];
        });
        if (!ok) clash = ns[i];
      }
      if (!clash) return;
      delete state.chosen[clash];
    }
  }
  // Any buyable variant with this value, given the other choices - so dead combinations are struck
  // through rather than discovered on the error.
  function reachable(idx, value) {
    var ns = names();
    return (state.p.variants || []).some(function (v) {
      if (v.options[idx] !== value || !v.available) return false;
      return ns.every(function (n, i) {
        return i === idx || !state.chosen[n] || v.options[i] === state.chosen[n];
      });
    });
  }
  // The gallery for the chosen colour, falling back to the whole product gallery.
  function gallery() {
    var cn = colourName();
    var picked = cn && state.chosen[cn];
    var group = picked && state.p.colour_media ? state.p.colour_media[picked] : null;
    if (group && group.length) return group;
    return state.p.images || [];
  }

  /* ---------------- render ---------------- */

  /* Their rating prints "4.5 (70k)" - the count abbreviated. */
  function shortCount(n) {
    var v = parseInt(n, 10);
    if (!v && v !== 0) return '';
    if (v >= 1000000) return (Math.round(v / 100000) / 10) + 'M';
    if (v >= 1000) return Math.round(v / 1000) + 'k';
    return String(v);
  }

  var TC_STAR = '<svg class="hl-qk__rv-star" viewBox="0 0 16 16" fill="currentColor" aria-hidden="true">' +
    '<path d="M3.612 15.443c-.386.198-.824-.149-.746-.592l.83-4.73L.173 6.765c-.329-.314-.158-.888.283-.95l4.898-.696L7.538.792c.197-.39.73-.39.927 0l2.184 4.327 4.898.696c.441.062.612.636.282.95l-3.522 3.356.83 4.73c.078.443-.36.79-.746.592L8 13.187l-4.389 2.256z"></path></svg>';

  /* The avatars and the "N Customers" style figures are NOT invented here: avatars come from
     theme settings (image pickers) and the figures from a settings string. Blank by default,
     because they are claims about the business and must be the merchant's own. */
  function reviewRow(p) {
    var r = p.rating || {};
    var c = cfg();
    var av = (c.reviewAvatars || []).filter(Boolean).slice(0, 3);
    var stats = c.reviewStats || [];
    var hasRating = !!r.value;
    if (!hasRating && !av.length && !stats.length) return '';

    var avatars = av.length
      ? '<span class="hl-qk__rv-avatars" aria-hidden="true">' + av.map(function (src) {
          return '<img class="hl-qk__rv-avatar" src="' + esc(src) + '" alt="" width="24" height="24" loading="lazy">';
        }).join('') + '</span>'
      : '';

    var items = '';
    if (hasRating) {
      var cnt = r.count ? shortCount(r.count) : '';
      items += '<span class="hl-qk__rv-item hl-qk__rv-item--rating">' +
                 '<strong class="hl-qk__rv-value">' + esc(r.value) + '</strong>' + TC_STAR +
                 (cnt ? '<span>(' + esc(cnt) + ')</span>' : '') +
               '</span>';
    }
    items += stats.map(function (st) {
      if (!st || !st.value) return '';
      return '<span class="hl-qk__rv-item"><strong class="hl-qk__rv-value">' + esc(st.value) + '</strong> ' +
             esc(st.label || '') + '</span>';
    }).join('');

    var sr = hasRating
      ? '<span class="hl-vh">Average rating ' + esc(r.value) + ' out of 5' +
        (r.count ? ', ' + esc(r.count) + ' reviews' : '') + '.</span>'
      : '';
    return '<div class="hl-qk__rv">' + sr + avatars +
           '<span class="hl-qk__rv-list">' + items + '</span></div>';
  }

  function stars(v) {
    var pct = Math.max(0, Math.min(5, parseFloat(v) || 0)) * 20;
    var row = '★★★★★';
    return '<span class="hl-qk__stars" aria-hidden="true">' +
             '<span class="hl-qk__stars-bg">' + row + '</span>' +
             '<span class="hl-qk__stars-fg" style="width:' + pct + '%">' + row + '</span>' +
           '</span>';
  }

  function render() {
    var el = sheet();
    var body = el.querySelector('[data-hl-qk-body]');
    var foot = el.querySelector('[data-hl-qk-foot]') || footNode;
    if (foot) footNode = foot;
    var addBtn = el.querySelector('[data-hl-qk-add]') ||
                 (foot ? foot.querySelector('[data-hl-qk-add]') : null);
    var p = state.p;
    if (!p) {
      /* Put the footer BACK in the sheet before clearing the body. render() moves it into
         the body so the CTA sits in the content flow, which puts it in the path of this
         innerHTML wipe. Merely detaching it is not enough: [data-hl-qk-add] lives inside it,
         and every later el.querySelector for the button would return null. Re-homing it to
         the sheet restores the original DOM shape, so both lookups keep working. */
      var home = el.querySelector('.hl-qk__inner') || el;
      if (foot && foot.parentNode === body) home.appendChild(foot);
      body.innerHTML = '<div class="hl-qk__loading"><span class="hl-qk__spin"></span></div>';
      if (foot) foot.hidden = true;
      return;
    }

    var ns = names();
    var v = current();
    var priced = v || (p.variants || []).filter(function (x) { return x.available; })[0] || p.variants[0];
    var price = priced ? priced.price : p.price;
    var compare = priced ? priced.compare_at : p.compare_at;

    var imgs = gallery();
    var main = (state.thumb && imgs.indexOf(state.thumb) !== -1) ? state.thumb : imgs[0];
    /* True Classic show a PAIRED gallery - two images side by side in one horizontal
       scroller - rather than a hero with a thumbnail rail under it. At 375px each of their
       items is 188 x 234, which is 50% width at a 4/5 ratio, so the pair is expressed that
       way here and holds at any drawer width. */
    var shots = imgs.slice(0, 10);
    var pairs = '';
    /* The first four images - the two slides the sheet opens on - must NOT be lazy.
       loading="lazy" inside a showModal() dialog never resolves its visibility check, so
       they were never fetched at all: measured 0 of 10 loaded after 8 seconds with the
       first slide plainly on screen. Everything past the opening pair stays lazy, because
       swiping scrolls the rail and a scroll is a signal the lazy loader does act on. */
    for (var gi = 0; gi < shots.length; gi += 2) {
      var eagerA = gi < 4 ? ' loading="eager" fetchpriority="high"' : ' loading="lazy"';
      var eagerB = (gi + 1) < 4 ? ' loading="eager" fetchpriority="high"' : ' loading="lazy"';
      pairs += '<li class="hl-qk__g-slide">' +
        '<span class="hl-qk__g-item"><img src="' + esc(shots[gi]) + '&width=400" alt=""' + eagerA + '></span>' +
        (shots[gi + 1]
          ? '<span class="hl-qk__g-item"><img src="' + esc(shots[gi + 1]) + '&width=400" alt=""' + eagerB + '></span>'
          : '<span class="hl-qk__g-item"></span>') +
      '</li>';
    }

    // Size before colour: size is the choice that can fail, and it gates the swatches.
    var order = ns.map(function (n, i) { return i; }).sort(function (a, b) {
      return (p.options[a].colour ? 1 : 0) - (p.options[b].colour ? 1 : 0) || a - b;
    });

    var rows = order.map(function (idx) {
      var opt = p.options[idx];
      var name = opt.name;
      var picked = state.chosen[name];
      var chips = opt.values.map(function (val) {
        var ok = reachable(idx, val.value);        // buyable with the current choices
        var ever = ok || everAvailable(idx, val.value); // buyable at all, somewhere in the grid
        // Struck when it does not fit the current choices; DISABLED only when it is never buyable.
        var attrs = ' data-hl-qk-opt="' + esc(name) + '" data-hl-qk-val="' + esc(val.value) + '"' +
                    ' aria-pressed="' + (picked === val.value ? 'true' : 'false') + '"' +
                    (ever ? '' : ' aria-disabled="true"');
        if (opt.colour) {
          /* THE SWATCH IS THE COLOUR, not a photograph of the garment. Twenty-five little pictures
             of the same leggings told a shopper nothing; a dot tells them the colour at a glance. */
          var fill = val.image ? 'background-image:url(' + val.image + ')'
                               : 'background-color:' + (val.hex || '#D9D9D9');
          return '<button type="button" class="hl-qk__sw' + (ok ? '' : ' is-out') + '"' + attrs +
                 ' title="' + esc(val.value) + '"><span class="hl-qk__dot" style="' + fill +
                 '"></span></button>';
        }
        return '<button type="button" class="hl-qk__chip' + (ok ? '' : ' is-out') + '"' + attrs +
               '>' + esc(val.value) + '</button>';
      }).join('');

      /* OPTIONS THAT LIVE ON ANOTHER PRODUCT.
         This family is split across products: 7/8 and Full Length are here, but Capri, Pedal
         Pusher and the 5"/7"/9" bikers are each their own product, and 1X/2X/3X sit on a separate
         plus-size one. The PDP offers all of them; the sheet used to show only this product's,
         so a shopper looking for 2X or Capri was told, wrongly, that it does not exist.
         The mapping is authored on the product (custom.pdp_length_links / pdp_plus_size_links)
         and arrives in the payload. A chip carrying data-hl-qk-family swaps the SHEET to that
         product - it never closes and never navigates away. */
      var family = [];
      if (!opt.colour) {
        var axis = (p.axis_label || 'Length').toLowerCase();
        if (name.toLowerCase() === axis) family = p.length_links || [];
        else if (/size/i.test(name)) family = p.plus_size_links || [];
      }
      chips += family.map(function (f) {
        return '<button type="button" class="hl-qk__chip hl-qk__chip--away' +
               (f.sold_out ? ' is-out' : '') + '" data-hl-qk-family="' + esc(f.handle) + '"' +
               (f.variant_id ? ' data-hl-qk-family-variant="' + f.variant_id + '"' : '') +
               ' aria-pressed="false"' + (f.sold_out ? ' aria-disabled="true"' : '') +
               '>' + esc(f.label) + '<span class="hl-qk__away" aria-hidden="true">&rsaquo;</span></button>';
      }).join('');

      var instruction = picked
        ? '<span class="hl-qk__picked">' + esc(picked) + '</span>'
        : '<em>' + esc(str('choose', 'Choose a') + ' ' + name.toLowerCase() + '.') + '</em>';
      // THE SIZE GUIDE BELONGS TO THE SIZE ROW, NOTHING ELSE.
      // This tested `!opt.colour`, so every non-colour option got one. On a product with a Length
      // axis - e.g. the UltraSculpt legging, Color(22) x Length(2) x Size(5) - the sheet rendered
      // TWO "Size Guide" buttons, one of them sitting next to "7/8 Length / Full Length", where a
      // size chart answers nothing. Measured on the cart 2026-09-29: 2 buttons, on the Length and
      // Size rows. Match the option name instead; "Length" does not contain "size", and a store
      // that renames the axis "Select Size (US)" still matches.
      var isSizeAxis = /size/i.test(name);
      /* True Classic's colour row carries nothing on the right - the chosen colour is
         already named in the label. The count is dropped to match. */
      var aside = opt.colour
        ? ''
        : (state.hasChart && isSizeAxis
            ? '<button type="button" class="hl-qk__guide" data-hl-qk-guide>' +
              esc(str('guide', 'Size Guide')) + '</button>' : '');

      return '<div class="hl-qk__row">' +
               '<p class="hl-qk__label"><span>' + esc(name) + ': ' + instruction + '</span>' + aside + '</p>' +
               '<div class="hl-qk__opts' + (opt.colour ? ' hl-qk__opts--sw' : '') + '">' + chips + '</div>' +
             '</div>';
    }).join('');

    var r = p.rating || {};
    var rtext = r.count ? (String(r.count) === '1' ? '1 Review' : r.count + ' Reviews') : '';

    body.innerHTML =
      (pairs ? '<ul class="hl-qk__gallery" role="list">' + pairs + '</ul>' : '') +
      '<h2 class="hl-qk__title">' + esc(p.title) + '</h2>' +
      reviewRow(p) +
      (p.promo ? '<p class="hl-qk__promo">' + esc(p.promo) + '</p>' : '') +
      rows +
      /* The price sits UNDER the swatches, where the decision ends, rather than beside the button.
         In the footer it read as part of the CTA; here it reads as the answer to the choices. */
      '<p class="hl-qk__price">' + money(price) +
        (compare && compare > price ? ' <s>' + money(compare) + '</s>' : '') + '</p>' +
      (v && !v.available ? '<p class="hl-qk__oos">' + esc(str('soldout', 'Sold out')) + '</p>' : '') +
      '<a class="hl-qk__full" href="' + esc(root() + p.url) + '">' +
        esc(str('full', 'View full details')) + '</a>';

    /* True Classic place the CTA in the content flow, under the price, not in a sticky
       footer. Moving the existing node keeps every addBtn state path below intact. */
    var fullLink = body.querySelector('.hl-qk__full');
    /* Guarded: a missing footer must degrade to "no CTA in the flow", never to a throw
       that takes the whole render down with it. */
    if (foot) {
      if (fullLink) { body.insertBefore(foot, fullLink); } else { body.appendChild(foot); }
    }

    /* KEEP THE CHOSEN SWATCH ON SCREEN. The colour row scrolls sideways and the selection can sit
       well off to the right, so after picking "Evening Red" the shopper saw red leggings above a
       row of nine colours that did not include the one they had just chosen. */
    var chosenSw = body.querySelector('.hl-qk__sw[aria-pressed="true"]');
    if (chosenSw && chosenSw.parentElement) {
      var rail = chosenSw.parentElement;
      rail.scrollLeft = Math.max(0, chosenSw.offsetLeft - rail.offsetLeft -
                                    (rail.clientWidth / 2) + (chosenSw.offsetWidth / 2));
    }

    foot.hidden = false;
    var missing = order.map(function (i) { return ns[i]; })
                       .filter(function (n) { return !state.chosen[n]; });
    var ready = !!(v && v.available);
    addBtn.disabled = state.busy || !ready;
    addBtn.textContent = state.busy ? str('adding', 'Adding...')
      : missing.length ? (str('select', 'Select A') + ' ' + missing[0])
      : (v && !v.available) ? str('soldout', 'Sold Out')
      : str('add', 'Add To Bag');
  }

  /* ---------------- size guide ---------------- */

  function guideSheet() {
    var el = document.getElementById(SG_ID);
    if (el) return el;
    el = document.createElement('dialog');
    el.id = SG_ID;
    el.className = 'hl-qk hl-sg-sheet';
    el.innerHTML =
      '<div class="hl-qk__inner">' +
        '<header class="hl-qk__head">' +
          '<p class="hl-qk__eyebrow">' + esc(str('guide', 'Size Guide')) + '</p>' +
          '<button type="button" class="hl-qk__close hl-qk__close--inline" data-hl-qk-guide-close aria-label="' +
            esc(str('close', 'Close')) + '">&#215;</button>' +
        '</header>' +
        '<div class="hl-qk__body" data-hl-qk-guide-body></div>' +
      '</div>';
    document.body.appendChild(el);
    el.addEventListener('click', function (e) { if (e.target === el) el.close(); });
    return el;
  }

  function openGuide() {
    var el = guideSheet();
    var body = el.querySelector('[data-hl-qk-guide-body]');
    if (!el.open) {
      if (typeof el.showModal === 'function') el.showModal(); else el.setAttribute('open', '');
    }
    if (state.chartHtml != null) { body.innerHTML = state.chartHtml; return; }
    var h = state.handle;
    // Already warmed in the overwhelming majority of cases, so this paints without a spinner.
    if (!CACHE.chart[h]) body.innerHTML = '<div class="hl-qk__loading"><span class="hl-qk__spin"></span></div>';
    loadChart(h)
      .then(function (html) {
        if (state.handle !== h) return;        // the shopper swapped product while this was in flight
        state.chartHtml = html;
        body.innerHTML = html;
      })
      .catch(function () {
        body.innerHTML = '<p class="hl-qk__err">' +
          esc(str('error', 'Sorry, that could not be loaded.')) + '</p>';
      });
  }

  /* Unit, length and country switching is a DOM change: every cell already carries data-in and
     data-cm, every length has its own table, every country column is rendered and hidden. */
  function guideToggle(btn) {
    var panel = btn.closest('[data-hl-sg]');
    if (!panel) return;
    var unit = btn.getAttribute('data-hl-sg-unit');
    var len = btn.getAttribute('data-hl-sg-length');
    var country = btn.getAttribute('data-hl-sg-country');
    function press(sel, on) {
      Array.prototype.forEach.call(panel.querySelectorAll(sel), function (b) {
        b.setAttribute('aria-pressed', b === on ? 'true' : 'false');
      });
    }
    if (unit) {
      press('[data-hl-sg-unit]', btn);
      panel.setAttribute('data-unit', unit);
      Array.prototype.forEach.call(panel.querySelectorAll('td[data-in]'), function (td) {
        td.textContent = td.getAttribute(unit === 'cm' ? 'data-cm' : 'data-in') || '';
      });
    }
    if (len) {
      press('[data-hl-sg-length]', btn);
      Array.prototype.forEach.call(panel.querySelectorAll('[data-hl-sg-table]'), function (t) {
        t.hidden = t.getAttribute('data-hl-sg-table') !== len;
      });
    }
    if (country) {
      press('[data-hl-sg-country]', btn);
      panel.setAttribute('data-country', country);
      Array.prototype.forEach.call(panel.querySelectorAll('[data-hl-sg-col]'), function (c) {
        c.hidden = c.getAttribute('data-hl-sg-col') !== country;
      });
    }
  }

  /* ---------------- add ---------------- */

  function add() {
    var v = current();
    if (!v || !v.available || state.busy) return;
    state.busy = true; render();
    fetch(root() + '/cart/add.js', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json', Accept: 'application/json' },
      body: JSON.stringify({ items: [{ id: v.id, quantity: 1 }] })
    }).then(function (r) { return r.json().catch(function () { return {}; }); })
      .then(function (res) {
        state.busy = false;
        if (res && res.status && res.status >= 400) { render(); return; }
        close();
        // One event, two listeners: the drawer opens and shows it, any bag on the page re-renders.
        document.dispatchEvent(new CustomEvent('hl:cart-added', { detail: { variant: v.id } }));
        document.dispatchEvent(new CustomEvent('hl:cart-changed'));
      })
      .catch(function () { state.busy = false; render(); });
  }

  /* ---------------- wiring ---------------- */

  /* swapped = this is a family jump from inside the sheet, not a "+" on a card.
     It matters for two reasons: the sheet must NOT auto-add (a shopper who taps "Capri" is
     changing their mind, not buying), and there is no trigger element to read the size-chart
     flag from - so hasChart comes off the payload instead. */
  function openFor(handle, swapped, preColor, noAdd) {
    state.p = null; state.chosen = {}; state.busy = false;
    state.thumb = null; state.handle = handle; state.chartHtml = null;
    state.swapped = swapped;        // so "Try again" reproduces the original intent exactly
    state.preColor = preColor || null;   // colour already chosen on a rail card, if any
    state.noAdd = !!noAdd;               // trigger that must always show the sheet, never add
    var token = ++OPEN;
    var live = function () { return token === OPEN; };
    open(); render();
    var applied = function (p) {
      state.p = p;
      if (typeof p.has_chart === 'boolean') state.hasChart = p.has_chart;
      if (state.hasChart) loadChart(handle).catch(function () {});   // free by the time it is tapped
      // The products one tap away - a family jump - are worth warming too.
      (p.length_links || []).concat(p.plus_size_links || []).slice(0, 4).forEach(function (f) {
        if (f && f.handle) warm(f.handle);
      });
      // Preselect anything with a single possibility, so only real questions are asked.
      (p.options || []).forEach(function (o) {
        if (o.values.length === 1) state.chosen[o.name] = o.values[0].value;
      });
      if (!swapped && !state.noAdd && (p.options || []).every(function (o) { return state.chosen[o.name]; })) {
        var v = current();
        if (v && v.available) { add(); return; }
      }
      /* The colour the shopper already picked on a rail card, carried into the sheet.
         Matched against the real option values, so a colour this product does not have is
         ignored rather than leaving the sheet on a combination that resolves to nothing. */
      if (state.preColor) {
        var want = String(state.preColor).trim().toLowerCase();
        (p.options || []).forEach(function (o) {
          var nm = String(o.name || '').toLowerCase();
          if (nm.indexOf('color') < 0 && nm.indexOf('colour') < 0) return;
          (o.values || []).forEach(function (ov) {
            if (String(ov.value).trim().toLowerCase() === want) state.chosen[o.name] = ov.value;
          });
        });
      }
      render();
    };

    /* A warm that failed OR STALLED must not poison the tap. load() caches the promise, so
       whatever warm() got is what a later tap gets back. getText() now bounds every request,
       which turns a stall into a rejection - and each retry below deletes the cache entry
       first, so it issues a genuinely FRESH request rather than awaiting the dead one again.
       Three attempts, because the failure being chased is a transient connection one. */
    /* THE FAILSAFE. A shopper who taps a product must never be left holding an error.
       The card is a real <a href="/products/..."> and this script only preventDefault()s
       it, so when every attempt has genuinely failed the honest thing is to let that link
       do what it would have done with no JavaScript at all: go to the product page. The
       sheet closes first so they are not left looking at a spinner behind the navigation.
       Only when there is no href to fall back to - a family jump from inside the sheet -
       does the error panel show, and even then it offers a retry rather than a dead end. */
    var showError = function () {
      var body = sheet().querySelector('[data-hl-qk-body]');
      if (!body) return;
      body.innerHTML =
        '<div class="hl-qk__err">' + esc(str('error', 'Sorry, that could not be loaded.')) +
        '<button type="button" class="hl-qk__retry" data-hl-qk-retry>' +
        esc(str('retry', 'Try again')) + '</button></div>';
    };

    /* Reached ONLY when the data genuinely could not be fetched - never for a rendering bug,
       which showError() handles in place. The card is a real <a href="/products/..."> that
       this script preventDefault()s, so following it is what would have happened with no
       JavaScript at all and the shopper still reaches the product. */
    var fail = function () {
      var href = null;
      try {
        var card = document.querySelector('[data-hl-quick="' + (window.CSS && CSS.escape ? CSS.escape(handle) : handle) + '"]');
        if (card && card.tagName === 'A') href = card.getAttribute('href');
      } catch (e) {}
      if (!href && state.p && state.p.url) href = state.p.url;
      if (href) { try { close(); } catch (e) {} window.location.href = href; return; }
      showError();
    };

    var attempt = function (n) {
      return load(handle).catch(function (err) {
        delete CACHE.data[handle];
        if (!live() || n >= 3) throw err;
        return attempt(n + 1);
      });
    };
    attempt(1).then(function (p) {
      if (!live()) return;             // shopper opened another product meanwhile
      /* A throw HERE is a bug in our own rendering, not a network failure, and it must not be
         treated like one. Routing it through fail() sent the shopper to the product page -
         a silent bounce off the cart that also hid the exception completely. Report it in the
         sheet, keep them where they are, and re-throw asynchronously so it reaches the console
         and any error monitoring instead of being swallowed. */
      try {
        applied(p);
      } catch (e) {
        showError();
        setTimeout(function () { throw e; }, 0);
      }
    }, function () {
      if (live()) fail();              // genuine load failure -> the product-page failsafe
    });
  }

  /* pointerenter covers mouse; touchstart fires ~100ms before click on touch. Both are passive and
     capture-phase so they run whatever the card does with the event. */
  ['pointerenter', 'touchstart'].forEach(function (ev) {
    document.addEventListener(ev, function (e) {
      var trig = e.target && e.target.closest && e.target.closest('[data-hl-quick]');
      if (trig) warm(trig.getAttribute('data-hl-quick'));
    }, { capture: true, passive: true });
  });

  // The first few cards in the rail, warmed while the browser is idle, so even the first tap is free.
  (function warmRail() {
    var go = function () {
      var seen = {}, queue = [];
      [].slice.call(document.querySelectorAll('[data-hl-quick]')).some(function (b) {
        var h = b.getAttribute('data-hl-quick');
        if (!h || seen[h]) return false;
        seen[h] = 1; queue.push(h);
        return queue.length >= WARM_ON_IDLE;
      });
      /* One at a time. Firing all of these at once put several section renders in flight
         together - the heaviest of them 200 variants / 82KB - which is what made a
         throttled or dropped response likely enough to be noticed. */
      (function next() {
        var h = queue.shift();
        if (!h) return;
        load(h).then(function () { loadChart(h); }).catch(function () {}).then(next, next);
      })();
    };
    if (typeof requestIdleCallback === 'function') requestIdleCallback(go, { timeout: 3000 });
    else setTimeout(go, 1200);
  })();

  document.addEventListener('click', function (e) {
    var t = e.target;
    if (!t || !t.closest) return;

    var trigger = t.closest('[data-hl-quick]');
    if (trigger) {
      var handle = trigger.getAttribute('data-hl-quick');
      if (handle) {
        e.preventDefault(); e.stopPropagation();
        state.hasChart = trigger.getAttribute('data-hl-sizechart') === '1';
        openFor(handle, false, trigger.getAttribute('data-hl-quick-color'),
                trigger.hasAttribute('data-hl-quick-noadd'));
      }
      return;
    }
    if (t.closest('[data-hl-qk-close]')) { e.preventDefault(); close(); return; }
    if (t.closest('[data-hl-qk-add]')) { e.preventDefault(); add(); return; }
    var away = t.closest('[data-hl-qk-family]');
    if (away) {
      e.preventDefault(); e.stopPropagation();
      if (away.getAttribute('aria-disabled') === 'true') return;
      openFor(away.getAttribute('data-hl-qk-family'), true);
      return;
    }
    /* Re-open the SAME product with the SAME intent: a retry after a single-variant "+"
       should still add, and a retry after a family jump should still not. */
    if (t.closest('[data-hl-qk-retry]')) {
      e.preventDefault();
      if (state.handle) openFor(state.handle, state.swapped, state.preColor, state.noAdd);
      return;
    }
    if (t.closest('[data-hl-qk-guide]')) { e.preventDefault(); openGuide(); return; }
    if (t.closest('[data-hl-qk-guide-close]')) {
      e.preventDefault();
      var g = document.getElementById(SG_ID); if (g && g.open) g.close();
      return;
    }
    var sgBtn = t.closest('[data-hl-sg-unit],[data-hl-sg-length],[data-hl-sg-country]');
    if (sgBtn) { e.preventDefault(); guideToggle(sgBtn); return; }

    var sheetEl = document.getElementById(SHEET_ID);
    var th = t.closest('[data-hl-qk-thumb]');
    if (th && sheetEl && sheetEl.contains(th)) {
      e.preventDefault(); state.thumb = th.getAttribute('data-hl-qk-thumb'); render(); return;
    }
    var opt = t.closest('[data-hl-qk-opt]');
    if (opt && sheetEl && sheetEl.contains(opt)) {
      e.preventDefault();
      if (opt.getAttribute('aria-disabled') === 'true') return;
      var name = opt.getAttribute('data-hl-qk-opt');
      var val = opt.getAttribute('data-hl-qk-val');
      // Tapping the chosen value again clears it, so a dead combination can be backed out of.
      if (state.chosen[name] === val) {
        delete state.chosen[name];
      } else {
        state.chosen[name] = val;
        reresolve(names().indexOf(name), val);   // never leave the shopper on a dead combination
      }
      state.thumb = null;   // the colour decides the gallery again
      render();
    }
  }, true);
})();
