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
                hasChart: false, handle: null, chartHtml: null };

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

  function load(handle) {
    return fetch(root() + '/products/' + encodeURIComponent(handle) + '?section_id=hl-quick-data',
                 { credentials: 'same-origin' })
      .then(function (r) { if (!r.ok) throw new Error('quick data ' + r.status); return r.text(); })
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
    var foot = el.querySelector('[data-hl-qk-foot]');
    var addBtn = el.querySelector('[data-hl-qk-add]');
    var p = state.p;
    if (!p) {
      body.innerHTML = '<div class="hl-qk__loading"><span class="hl-qk__spin"></span></div>';
      foot.hidden = true; return;
    }

    var ns = names();
    var v = current();
    var priced = v || (p.variants || []).filter(function (x) { return x.available; })[0] || p.variants[0];
    var price = priced ? priced.price : p.price;
    var compare = priced ? priced.compare_at : p.compare_at;

    var imgs = gallery();
    var main = (state.thumb && imgs.indexOf(state.thumb) !== -1) ? state.thumb : imgs[0];
    var thumbs = imgs.slice(0, 10).map(function (src) {
      return '<li><button type="button" data-hl-qk-thumb="' + esc(src) + '"' +
             (src === main ? ' aria-current="true"' : '') +
             '><img src="' + esc(src) + '&width=112" alt="" loading="lazy"></button></li>';
    }).join('');

    // Size before colour: size is the choice that can fail, and it gates the swatches.
    var order = ns.map(function (n, i) { return i; }).sort(function (a, b) {
      return (p.options[a].colour ? 1 : 0) - (p.options[b].colour ? 1 : 0) || a - b;
    });

    var rows = order.map(function (idx) {
      var opt = p.options[idx];
      var name = opt.name;
      var picked = state.chosen[name];
      var chips = opt.values.map(function (val) {
        var ok = reachable(idx, val.value);
        var attrs = ' data-hl-qk-opt="' + esc(name) + '" data-hl-qk-val="' + esc(val.value) + '"' +
                    ' aria-pressed="' + (picked === val.value ? 'true' : 'false') + '"' +
                    (ok ? '' : ' aria-disabled="true"');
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

      var instruction = picked
        ? '<span class="hl-qk__picked">' + esc(picked) + '</span>'
        : '<em>' + esc(str('choose', 'Choose a') + ' ' + name.toLowerCase() + '.') + '</em>';
      var aside = opt.colour
        ? (opt.values.length > 1
            ? '<span class="hl-qk__count">' + opt.values.length + ' ' + esc(str('colours', 'colors')) + '</span>'
            : '')
        : (state.hasChart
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
      '<div class="hl-qk__main">' +
        (main ? '<img src="' + esc(main) + '&width=900" alt="' + esc(p.title) + '">' : '') +
      '</div>' +
      (thumbs ? '<ul class="hl-qk__thumbs" role="list">' + thumbs + '</ul>' : '') +
      '<h2 class="hl-qk__title">' + esc(p.title) + '</h2>' +
      (r.value ? '<p class="hl-qk__rating">' + stars(r.value) +
                 '<span class="hl-qk__rating-count">' + esc(rtext) + '</span></p>' : '') +
      (p.promo ? '<p class="hl-qk__promo">' + esc(p.promo) + '</p>' : '') +
      rows +
      /* The price sits UNDER the swatches, where the decision ends, rather than beside the button.
         In the footer it read as part of the CTA; here it reads as the answer to the choices. */
      '<p class="hl-qk__price">' + money(price) +
        (compare && compare > price ? ' <s>' + money(compare) + '</s>' : '') + '</p>' +
      (v && !v.available ? '<p class="hl-qk__oos">' + esc(str('soldout', 'Sold out')) + '</p>' : '') +
      '<a class="hl-qk__full" href="' + esc(root() + p.url) + '">' +
        esc(str('full', 'View full details')) + '</a>';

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
      : missing.length ? (str('select', 'Select a') + ' ' + missing[0].toLowerCase())
      : (v && !v.available) ? str('soldout', 'Sold out')
      : str('add', 'ADD TO BAG');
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
    body.innerHTML = '<div class="hl-qk__loading"><span class="hl-qk__spin"></span></div>';
    fetch(root() + '/products/' + encodeURIComponent(state.handle) + '?section_id=hl-size-guide',
          { credentials: 'same-origin' })
      .then(function (r) { return r.ok ? r.text() : ''; })
      .then(function (html) {
        var doc = new DOMParser().parseFromString(html || '', 'text/html');
        var panel = doc.querySelector('[data-hl-sg]');
        state.chartHtml = panel ? panel.outerHTML
          : '<p class="hl-qk__err">' + esc(str('noguide', 'No size guide for this product.')) + '</p>';
        body.innerHTML = state.chartHtml;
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

  function openFor(handle) {
    state.p = null; state.chosen = {}; state.busy = false;
    state.thumb = null; state.handle = handle; state.chartHtml = null;
    open(); render();
    load(handle).then(function (p) {
      state.p = p;
      // Preselect anything with a single possibility, so only real questions are asked.
      (p.options || []).forEach(function (o) {
        if (o.values.length === 1) state.chosen[o.name] = o.values[0].value;
      });
      if ((p.options || []).every(function (o) { return state.chosen[o.name]; })) {
        var v = current();
        if (v && v.available) { add(); return; }
      }
      render();
    }).catch(function () {
      sheet().querySelector('[data-hl-qk-body]').innerHTML =
        '<p class="hl-qk__err">' + esc(str('error', 'Sorry, that could not be loaded.')) + '</p>';
    });
  }

  document.addEventListener('click', function (e) {
    var t = e.target;
    if (!t || !t.closest) return;

    var trigger = t.closest('[data-hl-quick]');
    if (trigger) {
      var handle = trigger.getAttribute('data-hl-quick');
      if (handle) {
        e.preventDefault(); e.stopPropagation();
        state.hasChart = trigger.getAttribute('data-hl-sizechart') === '1';
        openFor(handle);
      }
      return;
    }
    if (t.closest('[data-hl-qk-close]')) { e.preventDefault(); close(); return; }
    if (t.closest('[data-hl-qk-add]')) { e.preventDefault(); add(); return; }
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
      if (state.chosen[name] === val) delete state.chosen[name];
      else state.chosen[name] = val;
      state.thumb = null;   // the colour decides the gallery again
      render();
    }
  }, true);
})();
