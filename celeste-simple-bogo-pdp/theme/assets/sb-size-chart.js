/* ==========================================================================
   SIMPLE BOGO PDP  -  assets/sb-size-chart.js

   Builds the chart from snippets/sb-size-chart-data.liquid and opens it from
   the "Size chart" link beside "2. Size and length:".

   Three controls, and only three, because only three change a number:
     country  - which ladder the US SIZE column shows
     unit     - in / cm, across both tables and the model card
     length   - 7/8 or full, which moves inseam and outseam

   The body table has no length control of its own: waist and hip are
   identical for both lengths in the source data, so a control there would be
   a switch wired to nothing. See the note at the top of the section.

   It also arrives pointed at what the shopper has already chosen - their
   length is preselected and their size row is outlined - which is the thing a
   size chart is opened to check.
   ========================================================================== */
(function () {
  'use strict';

  var root = document.querySelector('[data-sb-sc]');
  if (!root) return;

  var DATA = {};
  var S = {};
  try {
    DATA = JSON.parse(root.querySelector('[data-sb-sc-data]').textContent);
    S = JSON.parse(root.querySelector('[data-sb-sc-strings]').textContent);
  } catch (e) { return; }

  var el = {
    panel: root.querySelector('[data-sb-sc-panel]'),
    veil: root.querySelector('[data-sb-sc-veil]'),
    close: root.querySelector('[data-sb-sc-close]'),
    title: root.querySelector('[data-sb-sc-title]'),
    country: root.querySelector('[data-sb-sc-country]'),
    units: root.querySelector('[data-sb-sc-units]'),
    lengths: root.querySelector('[data-sb-sc-lengths]'),
    scroll: root.querySelector('[data-sb-sc-scroll]'),
    bodyTitle: root.querySelector('[data-sb-sc-body-title]'),
    bodyTable: root.querySelector('[data-sb-sc-body-table]'),
    bodyNote: root.querySelector('[data-sb-sc-body-note]'),
    prodTitle: root.querySelector('[data-sb-sc-prod-title]'),
    prodTable: root.querySelector('[data-sb-sc-prod-table]'),
    prodNote: root.querySelector('[data-sb-sc-prod-note]'),
    modelTitle: root.querySelector('[data-sb-sc-model-title]'),
    model: root.querySelector('[data-sb-sc-model]'),
    cmp: root.querySelector('[data-sb-sc-compare-layer]'),
    cmpImg: root.querySelector('[data-sb-sc-compare-img]')
  };

  var state = {
    country: DATA.default_country || 'US',
    unit: DATA.default_unit || 'in',
    length: DATA.default_length || '7/8_length',
    size: ''
  };

  var lastFocus = null;

  function esc(s) {
    return String(s == null ? '' : s)
      .replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;')
      .replace(/"/g, '&quot;').replace(/'/g, '&#39;');
  }

  /* The country label is "US SIZE"; the column heading in the live chart is the
     same string, so it is taken from the same place rather than restated. */
  function countryLabel(code) {
    var c = (DATA.countries || []).filter(function (x) { return x.code === code; })[0];
    return c ? c.label : code;
  }

  function unitSuffix() {
    return ' (' + state.unit + ')';
  }

  /* ----------------------------------------------------------- the controls */

  function buildControls() {
    el.title.textContent = DATA.title || el.title.textContent;

    el.country.innerHTML = (DATA.countries || []).map(function (c) {
      return '<option value="' + esc(c.code) + '"' +
        (c.code === state.country ? ' selected' : '') + '>' + esc(c.label) + '</option>';
    }).join('');

    el.units.innerHTML = ['in', 'cm'].map(function (u) {
      return '<button type="button" class="sb-sc__pill' + (u === state.unit ? ' is-on' : '') +
        '" data-sb-sc-unit="' + u + '" aria-pressed="' + (u === state.unit) + '">' +
        u.toUpperCase() + '</button>';
    }).join('');

    el.lengths.innerHTML = (DATA.lengths || []).map(function (l) {
      return '<button type="button" class="sb-sc__pill' + (l.code === state.length ? ' is-on' : '') +
        '" data-sb-sc-length="' + esc(l.code) + '" aria-pressed="' + (l.code === state.length) + '">' +
        esc(l.label) + '</button>';
    }).join('');
  }

  function markPills() {
    root.querySelectorAll('[data-sb-sc-unit]').forEach(function (b) {
      var on = b.getAttribute('data-sb-sc-unit') === state.unit;
      b.classList.toggle('is-on', on);
      b.setAttribute('aria-pressed', on ? 'true' : 'false');
    });
    root.querySelectorAll('[data-sb-sc-length]').forEach(function (b) {
      var on = b.getAttribute('data-sb-sc-length') === state.length;
      b.classList.toggle('is-on', on);
      b.setAttribute('aria-pressed', on ? 'true' : 'false');
    });
  }

  /* ------------------------------------------------------------- the tables */

  function row(cells, tag, on) {
    return '<tr' + (on ? ' class="is-on"' : '') + '>' +
      cells.map(function (c, i) {
        var t = (i === 0 && tag === 'td') ? 'th' : tag;
        var scope = t === 'th' && tag === 'td' ? ' scope="row"' : '';
        return '<' + t + scope + '>' + esc(c) + '</' + t + '>';
      }).join('') + '</tr>';
  }

  function buildBody() {
    el.bodyTitle.textContent = DATA.body_title || '';
    el.bodyNote.textContent = DATA.body_note || '';

    var head = row([S.size || 'Size', countryLabel(state.country),
                    (S.waist_col || 'Waist') + unitSuffix(),
                    (S.hip_col || 'Hip') + unitSuffix()], 'th');

    var body = (DATA.body_measurements || []).map(function (r) {
      var m = (r.measurements || {})[state.length] || {};
      var w = (m.waist || {})[state.unit] || '';
      var h = (m.hip || {})[state.unit] || '';
      var cs = (r.country_sizes || {})[state.country] || '';
      return row([r.size, cs, w, h], 'td', r.size === state.size);
    }).join('');

    el.bodyTable.innerHTML = '<thead>' + head + '</thead><tbody>' + body + '</tbody>';
  }

  function buildProduct() {
    el.prodTitle.textContent = DATA.product_title || '';
    // The tolerance is quoted in inches in the source string; in cm mode that
    // number would be wrong, so it is converted rather than repeated.
    var note = DATA.product_note || '';
    if (state.unit === 'cm') note = note.replace(/0\.6\s*in\.?/i, '1.5 cm.');
    el.prodNote.textContent = note;

    var head = row([S.size || 'Size',
                    (S.inseam_col || 'Inseam') + unitSuffix(),
                    (S.outseam_col || 'Outseam') + unitSuffix()], 'th');

    var body = (DATA.product_measurements || []).map(function (r) {
      var m = (r.measurements || {})[state.length] || {};
      return row([r.size, (m.inseam || {})[state.unit] || '',
                  (m.outseam || {})[state.unit] || ''], 'td', r.size === state.size);
    }).join('');

    el.prodTable.innerHTML = '<thead>' + head + '</thead><tbody>' + body + '</tbody>';
  }

  function buildModel() {
    el.modelTitle.textContent = S.model_title || 'Model Fit';
    var m = DATA.model_fit;
    if (!m) { el.model.hidden = true; return; }
    var d = m.details || {};
    var pick = function (k) { return (d[k] || {})[state.unit] || ''; };
    var u = state.unit;
    var parts = [
      [S.bust || 'Bust', pick('bust')],
      [S.waist || 'Waist', pick('waist')],
      [S.hip || 'Hip', pick('hip')]
    ].filter(function (p) { return p[1]; })
      .map(function (p) { return '<span>' + esc(p[0]) + ': <b>' + esc(p[1]) + ' ' + u + '</b></span>'; })
      .join('');

    el.model.innerHTML =
      (m.image ? '<img src="' + esc(m.image) + '" alt="' + esc(m.image_alt || '') +
        '" width="52" height="52" loading="lazy">' : '') +
      '<div><p class="sb-sc__model-t">' + esc((m.title || {})[state.unit] || '') + '</p>' +
      '<p class="sb-sc__model-d">' + parts + '</p></div>';
  }

  function paint() {
    markPills();
    buildBody();
    buildProduct();
    buildModel();
  }

  /* ------------------------------------------- the length comparison */

  /* The picture is the same one the packs page shows, and it answers the one
     question the inseam column raises. Its src waits in data-src so that a
     sheet nobody opens costs nobody a download. */
  function openCompare() {
    if (!el.cmp) return;
    var img = el.cmpImg;
    if (img && !img.getAttribute('src')) img.src = img.getAttribute('data-src') || '';
    el.cmp.hidden = false;
  }

  function shutCompare() {
    if (el.cmp) el.cmp.hidden = true;
  }

  /* ------------------------------------------------------- open / shut */

  /* Arrive pointed at what has already been chosen on the page: the shopper's
     length preselected, their size row outlined. Both are read live rather
     than listened for, because the chart is built fresh on every open. */
  function syncFromPdp() {
    var sizeSel = document.querySelector('[data-sb-size]');
    var lenSel = document.querySelector('[data-sb-length]');
    state.size = sizeSel && sizeSel.value ? sizeSel.value : '';
    if (lenSel && lenSel.value) {
      var want = String(lenSel.value).toLowerCase();
      (DATA.lengths || []).forEach(function (l) {
        if (String(l.label).toLowerCase() === want) state.length = l.code;
      });
    }
    paint();
  }

  function open() {
    lastFocus = document.activeElement;
    root.hidden = false;
    root.classList.add('is-open');
    document.documentElement.style.overflow = 'hidden';
    syncFromPdp();
    requestAnimationFrame(function () { root.classList.add('is-in'); });
    if (el.close) el.close.focus();
  }

  function shut() {
    shutCompare();
    root.classList.remove('is-in');
    document.documentElement.style.overflow = '';
    setTimeout(function () {
      root.classList.remove('is-open');
      root.hidden = true;
    }, 240);
    if (lastFocus && lastFocus.focus) lastFocus.focus();
  }

  /* ------------------------------------------------------------- wiring */

  buildControls();
  paint();

  el.country.addEventListener('change', function () {
    state.country = el.country.value;
    paint();
  });

  root.addEventListener('click', function (e) {
    var u = e.target.closest('[data-sb-sc-unit]');
    if (u) { state.unit = u.getAttribute('data-sb-sc-unit'); paint(); return; }
    var l = e.target.closest('[data-sb-sc-length]');
    if (l) { state.length = l.getAttribute('data-sb-sc-length'); paint(); return; }
    if (e.target.closest('[data-sb-sc-compare]')) { openCompare(); return; }
    if (e.target.closest('[data-sb-sc-compare-close]')) { shutCompare(); return; }
    if (e.target.closest('[data-sb-sc-close]') || e.target.closest('[data-sb-sc-veil]')) shut();
  });

  document.addEventListener('keydown', function (e) {
    if (e.key !== 'Escape' || !root.classList.contains('is-open')) return;
    // Escape closes the picture first, and the chart only once it is gone -
    // otherwise one key takes two steps and the shopper loses their place.
    if (el.cmp && !el.cmp.hidden) { shutCompare(); return; }
    shut();
  });

  /* Keep tab inside the sheet while it is up. */
  el.panel.addEventListener('keydown', function (e) {
    if (e.key !== 'Tab') return;
    var f = el.panel.querySelectorAll('button, select, [href], input, [tabindex]:not([tabindex="-1"])');
    if (!f.length) return;
    var first = f[0], last = f[f.length - 1];
    if (e.shiftKey && document.activeElement === first) { e.preventDefault(); last.focus(); }
    else if (!e.shiftKey && document.activeElement === last) { e.preventDefault(); first.focus(); }
  });

  document.addEventListener('click', function (e) {
    if (e.target.closest('[data-sb-size-chart]')) { e.preventDefault(); open(); }
  });
}());
