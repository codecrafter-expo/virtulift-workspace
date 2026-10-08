(function () {
  var SID = "x";

  /* TC's .anim-slide-up is in its markup from first paint, so a block never shows and then hides. This script runs
     while the page is still parsing (right after the widget's markup), so set the class and start the reveal
     observer HERE, not in boot() below - booting waits for the whole page, and fading out what the shopper already
     sees was the round-2 finding. Rise 40px + fade .6s, once; the tiers wait 500ms on desktop. */
  (function () {
    var R = document.getElementById('clx-pk-' + SID);
    if (!R || typeof IntersectionObserver === 'undefined' || (window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches)) return;
    var desk = window.matchMedia && matchMedia('(min-width: 769px)').matches;
    var io = new IntersectionObserver(function (es) {
      es.forEach(function (en) {
        if (!en.isIntersecting) return;
        io.unobserve(en.target);
        var el = en.target;
        setTimeout(function () { el.classList.add('is-visible'); }, desk && el.classList.contains('clx-pk__qty') ? 500 : 0);
      });
    });
    ['.clx-pk__qty', '.clx-pk__colors', '.clx-pk__bundle-inner', '.clx-pk__price-row', '.clx-pk__ship', '.clx-pk__buy'].forEach(function (s) {
      var el = R.querySelector(s); if (el) { el.classList.add('clx-pk-anim'); io.observe(el); }
    });
  }());

  /* The theme's sticky-bar size gate is a window capture listener registered while the page parses; it fires in
     registration order, so the widget's guard must be registered now (this script sits earlier in the page) and
     filled in once the widget boots. */
  var stickyGuard = null;
  window.addEventListener('click', function (e) { if (stickyGuard) stickyGuard(e); }, true);
  var ready = function (fn) {
    if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', fn); else fn();
  };

  ready(function boot () {
  var ROOT = document.getElementById('clx-pk-' + SID);
  if (!ROOT || ROOT.dataset.clxPkInit) return;
  ROOT.dataset.clxPkInit = '1';

  var root = (window.Shopify && window.Shopify.routes && window.Shopify.routes.root) || '/';
  var $ = function (s, r) { return (r || ROOT).querySelector(s); };
  var $$ = function (s, r) { return Array.prototype.slice.call((r || ROOT).querySelectorAll(s)); };
  var esc = function (s) { return String(s == null ? '' : s).replace(/[&<>"']/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]; }); };

  var FORM_ID = ROOT.getAttribute('data-form-id');
  var SHIP_MIN = parseInt(ROOT.getAttribute('data-ship-min'), 10) || 0;
  var SIX = parseInt(ROOT.getAttribute('data-six-price'), 10) || 0;
  var NOUN = ROOT.getAttribute('data-noun') || 'item';
  var CODE = ROOT.getAttribute('data-code') || '';
  var PCT = parseFloat(ROOT.getAttribute('data-code-pct')) || 0;
  var HANDLE = ROOT.getAttribute('data-handle');
  var IO = $('[data-pk-io]');
  var CFG = {};
  try { CFG = JSON.parse($('[data-pk-config]').textContent); } catch (e) { CFG = {}; }

  /* ---------------------------------------------------------------- variants */
  var json = function (id) {
    var el = document.getElementById(id + '-' + SID);
    if (!el) return null;
    try { return JSON.parse(el.textContent); } catch (e) { return null; }
  };
  var VARIANTS = json('ProductJson') || [];
  var OPTS = json('ProductOptionsJson') || [];
  var AXES = OPTS.length || 3;
  /* The section merges custom.pdp_variant_matrix past Liquid's 250-variant cap.
     It has been cross-wired to another product before, so only trust it when it
     demonstrably describes THIS product. */
  (function mergeMatrix () {
    var m = json('ProductMatrixJson');
    if (!m || !m.v || !m.v.length || !m.o) return;
    var have = Object.create(null), i;
    for (i = 0; i < VARIANTS.length; i++) have[VARIANTS[i].id] = 1;
    var overlap = 0;
    for (i = 0; i < m.v.length; i++) if (have[m.v[i][0]]) overlap++;
    if (overlap < Math.min(VARIANTS.length, m.v.length) * 0.5) return;
    var names = m.n || [], dicts = m.o || [];
    for (i = 0; i < m.v.length; i++) {
      var row = m.v[i];
      if (have[row[0]]) continue;
      var opts = [], j;
      for (j = 0; j < names.length; j++) { var d = dicts[j] || [], ix = row[1 + j]; opts.push(ix >= 0 && ix < d.length ? d[ix] : null); }
      var p = 1 + names.length;
      VARIANTS.push({ id: row[0], title: opts.filter(Boolean).join(' / '), available: row[p + 2] === 1, price: row[p], compare_at_price: row[p + 1], options: opts });
    }
  }());
  if (!VARIANTS.length) { ROOT.hidden = true; return; }

  var optsOf = function (v) { return (v.options || String(v.title || '').split(' / ')).slice(0, AXES); };
  var axisOf = function (re, dflt) {
    for (var i = 0; i < OPTS.length; i++) if (re.test(String(OPTS[i] || ''))) return i;
    return dflt;
  };
  var CA = axisOf(/colou?r/i, 0), LA = axisOf(/length/i, -1), ZA = axisOf(/size/i, AXES - 1);
  var VALUES = [];
  for (var a = 0; a < AXES; a++) {
    var seen = Object.create(null), list = [];
    VARIANTS.forEach(function (v) { var x = optsOf(v)[a]; if (x != null && !seen[x]) { seen[x] = 1; list.push(x); } });
    VALUES.push(list);
  }
  var byId = Object.create(null);
  VARIANTS.forEach(function (v) { byId[String(v.id)] = v; });
  var find = function (colour, len, size) {
    for (var i = 0; i < VARIANTS.length; i++) {
      var o = optsOf(VARIANTS[i]);
      if (o[CA] === colour && (LA < 0 || o[LA] === len) && o[ZA] === size) return VARIANTS[i];
    }
    return null;
  };
  var buyable = function (colour, len, size) { var v = find(colour, len, size); return !!(v && v.available); };
  var colourHasAny = function (colour, len) {
    return VARIANTS.some(function (v) { var o = optsOf(v); return v.available && o[CA] === colour && (LA < 0 || !len || o[LA] === len); });
  };

  /* --------------------------------------------------------------- money */
  var money = function (c) { var s = (Math.round(c) / 100).toFixed(2).replace(/\B(?=(\d{3})+(?!\d))/g, ','); return '$' + s; };
  var moneyTrim = function (c) { return money(c).replace(/\.00$/, ''); };
  var dollarsFloor = function (c) { return '$' + Math.floor(c / 100).toString().replace(/\B(?=(\d{3})+(?!\d))/g, ','); };
  var afterCode = function (c) { return c - Math.floor(c * PCT / 100); };       /* Shopify floors the code's cents */

  /* --------------------------------------------- the main pickers above */
  var activeValue = function (pos) {
    var el = document.querySelector('.pdp-option-selector[data-section-id="' + SID + '"][data-option-position="' + pos + '"].active');
    return el ? el.getAttribute('data-option-value') : null;
  };
  var mainColour = function () { return activeValue(CA + 1) || (VALUES[CA] && VALUES[CA][0]); };
  var mainLength = function () { return LA < 0 ? null : (activeValue(LA + 1) || (VALUES[LA] && VALUES[LA][0])); };
  var mainSize = function () { return activeValue(ZA + 1); };   /* null until the shopper picks - the theme's own gate */
  var nativeId = function () { return document.getElementById('pdp-variant-id-' + SID); };
  var nativeAtc = function () { return document.getElementById('pdp-add-to-bag-' + SID); };
  var mainVariant = function () {
    if (!mainSize()) return null;
    var el = nativeId();
    return (el && byId[String(el.value)]) || null;
  };

  /* swatch colours come from the PDP's own grid, so they can never drift */
  var SW = (function () {
    var map = Object.create(null);
    document.querySelectorAll('.pdp-color-swatch[data-section-id="' + SID + '"][data-option-value]').forEach(function (btn) {
      var inner = btn.querySelector('.pdp-swatch-inner');
      if (!inner) return;
      var cs = getComputedStyle(inner);
      map[btn.getAttribute('data-option-value')] = { bg: cs.backgroundColor, img: cs.backgroundImage && cs.backgroundImage !== 'none' ? cs.backgroundImage : '' };
    });
    return map;
  }());
  var isLight = function (rgb) {
    var m = String(rgb || '').match(/\d+/g); if (!m) return false;
    return (0.299 * m[0] + 0.587 * m[1] + 0.114 * m[2]) > 205;
  };

  var pushing = false;
  var pushMain = function (pos, value) {
    if (!value || activeValue(pos) === value) return;
    var btn = document.querySelector('.pdp-option-selector[data-section-id="' + SID + '"][data-option-position="' + pos + '"][data-option-value="' + String(value).replace(/"/g, '\\"') + '"]');
    if (!btn) return;
    pushing = true;
    try { btn.click(); } catch (e) {}
    setTimeout(function () { pushing = false; }, 0);
  };

  /* TC ProductForm: a click on the disabled submit with no size checked adds variant-selects.highlight-me for 500ms
     (.3s horizontal-shake) and does nothing else - no toast, no scroll, no submit */
  var shakeTimer = null;
  var shakeSize = function () {
    var lbl = document.getElementById('pdp-size-label-' + SID), blk = lbl && lbl.closest('.pdp-size-option-block');
    if (!blk) return;
    blk.classList.remove('clx-pk-highlight'); void blk.offsetWidth; blk.classList.add('clx-pk-highlight');
    clearTimeout(shakeTimer); shakeTimer = setTimeout(function () { blk.classList.remove('clx-pk-highlight'); }, 500);
  };

  /* --------------------------------------------------------- colour data */
  var COLOURS = (CFG.colours && CFG.colours.length ? CFG.colours : (VALUES[CA] || []).map(function (n) { return { name: n, img: '' }; }));
  var CBY = Object.create(null);
  COLOURS.forEach(function (c) { CBY[c.name] = c; });
  var imgFor = function (name) { return (CBY[name] && CBY[name].img) || CFG.fallbackImage || ''; };
  var cycle = function (list, n) { var out = []; for (var i = 0; i < n; i++) out.push(list[i % list.length]); return out; };

  /* presets: custom.pack_config when an operator set it, else derived from the
     product's own colour order so a new product needs no data entry */
  /* TC's tiers are separate products, each with its OWN curated line-up (its 6-Pack Top Seller is six different
     colours, not the 3-Pack doubled). Order of precedence per tier: custom.pack_config (presets / presets6), then
     this product's curated defaults (the packs the hero photos are made for), then packs derived from the colour
     order so a new product needs no data entry. Each preset may carry "image": one pack photo for its tile. */
  var NAMES = COLOURS.map(function (c) { return c.name; });
  var mapPresets = function (raw, tag) {
    if (raw && typeof raw === 'string') { try { raw = JSON.parse(raw); } catch (e) { raw = null; } }
    if (!Array.isArray(raw)) return [];
    return raw.map(function (p, i) {
      var cs = (p.colours || p.colors || []).filter(function (c) { return NAMES.indexOf(c) !== -1; });
      /* the photo shows every colour it was made with: drop it if one of them is no longer offered (the tile then
         falls back to the per-colour composite of what the pack really contains) */
      var whole = cs.length === (p.colours || p.colors || []).length;
      return cs.length ? { id: tag + i, colours: cs, badge: p.badge != null ? p.badge : (i === 0 ? 'Top Seller' : ''), img: whole ? (p.image || '') : '' } : null;
    }).filter(Boolean);
  };
  var autoPresets = function (n, tag) {
    var C = NAMES, list = [];
    var add = function (cs, badge) { if (cs.length && cs.every(Boolean)) list.push({ id: tag + list.length, colours: cs, badge: badge || '', img: '' }); };
    if (!C.length) return list;
    if (n === 6) {
      add(C.length >= 6 ? C.slice(0, 6) : C.slice(0, 3), 'Top Seller');
      add([C[0]]);
      if (C.length >= 3) { add([C[1], C[1], C[1], C[2], C[2], C[2]]); add([C[0], C[0], C[1], C[1], C[2], C[2]]); }
      if (C.length >= 12) add(C.slice(6, 12));
    } else {
      add(C.length >= 3 ? [C[0], C[1], C[2]] : [C[0]], 'Top Seller');
      add([C[0]]);
      for (var k = 3; k <= 12 && k + 3 <= C.length; k += 3) add([C[k], C[k + 1], C[k + 2]]);
    }
    return list;
  };
  var DEF = CFG.defaults || {};
  var pick = function (own, def, n, tag) { var l = mapPresets(own, tag); if (!l.length) l = mapPresets(def, tag); return l.length ? l : autoPresets(n, tag); };
  var PRESETS3 = pick(CFG.presets, DEF.presets, 3, 'a');
  var PRESETS6 = pick(CFG.presets6, DEF.presets6, 6, 'b');
  var presetsFor = function (q) { return q === 6 ? PRESETS6 : PRESETS3; };
  var presetById = function (id) { var all = PRESETS3.concat(PRESETS6); for (var i = 0; i < all.length; i++) if (all[i].id === id) return all[i]; return null; };

  /* --------------------------------------------------------------- state */
  var booting = true;   /* the sold-out switch to the editor scrolls it into view, except while the page boots */
  var S = {
    qty: 1,
    mode: 'single',            /* single | preset | bundle */
    preset: PRESETS3.length ? PRESETS3[0].id : null,
    sel: [],                   /* bundle selections, append-ordered: {colour, len, size} */
    colorsOpen: false, tilesOpen: false, swAll: false,
    sheet: { index: -1, mode: 'add', colour: null, len: null, size: null, swAll: false },
    promo: false
  };

  /* the combos actually being bought */
  var currentItems = function () {
    var n = S.qty, len = mainLength(), size = mainSize();
    if (S.mode === 'single') return [{ colour: mainColour(), len: len, size: size }];
    if (S.mode === 'preset') {
      var p = presetById(S.preset) || presetsFor(n)[0];
      return cycle(p ? p.colours : [mainColour()], n).map(function (c) { return { colour: c, len: len, size: size }; });
    }
    return S.sel.slice(0, n);
  };

  /* ----------------------------------------------------------- rendering */
  var PENCIL = '<svg viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linejoin="round" aria-hidden="true"><path d="M10.9 2.4l2.7 2.7-8.2 8.2-3.3.6.6-3.3z"/><path d="M9.4 3.9l2.7 2.7"/></svg>';
  var CHECK = '<svg viewBox="0 0 12 12" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M2.2 6.3l2.4 2.4 5.2-5.4"/></svg>';
  /* TC's slot-hover edit icon is a solid pencil (Material "edit", Apache-2.0) */
  var PENCIL_SOLID = '<svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M3 17.25V21h3.75L17.81 9.94l-3.75-3.75L3 17.25zM20.71 7.04a1 1 0 0 0 0-1.41l-2.34-2.34a1 1 0 0 0-1.41 0l-1.83 1.83 3.75 3.75 1.83-1.83z"/></svg>';
  /* TC's "Ships Free" tick: filled, in an 11x8 box (own artwork) */
  var TICK = '<svg viewBox="0 0 11 8" fill="currentColor" aria-hidden="true"><path d="M0.5 4.1L1.7 2.9L4 5.2L9.3 0L10.5 1.2L4 7.7Z"/></svg>';

  /* TC's tiles, swatches and size chips are native radio groups: one tab stop per group, arrows move + select */
  var rove = function (box) {
    if (!box) return;
    var items = Array.prototype.filter.call(box.querySelectorAll('[role="radio"]'), function (el) { return !el.hasAttribute('data-pk-byo'); });
    if (!items.length) return;
    var on = items.filter(function (el) { return el.getAttribute('aria-checked') === 'true'; })[0] || items[0];
    items.forEach(function (el) { el.setAttribute('tabindex', el === on ? '0' : '-1'); });
  };

  var swatchHtml = function (name, checked, off, hiddenByLimit) {
    var c = SW[name] || {};
    var style = c.img ? 'background-image:' + c.img + ';' : ('background-color:' + (c.bg || '#d9d9d9') + ';');
    return '<button type="button" class="clx-pk__sw' + (isLight(c.bg) ? ' clx-pk__sw--light' : '') + (off ? ' is-off' : '') + (hiddenByLimit ? ' is-more-hidden' : '') + '"'
         + ' role="radio" aria-checked="' + (checked ? 'true' : 'false') + '" aria-label="' + esc(name) + '" data-pk-sw="' + esc(name) + '">'
         + '<pk-t class="clx-pk__sw-c" style="' + style + '"></pk-t><pk-t class="clx-pk__sw-x"></pk-t></button>';
  };

  /* TC: 9 visible; the rest behind "More"; available colours sorted first */
  var renderSwatchRow = function (box, current, len, size, allOpen) {
    var limit = parseInt(box.getAttribute('data-limit'), 10) || 9;
    var names = COLOURS.map(function (c) { return c.name; });
    var avail = function (n) { return size ? buyable(n, len, size) : colourHasAny(n, len); };
    names.sort(function (x, y) { return Number(!avail(x)) - Number(!avail(y)); });
    /* the chosen colour is never hidden behind "More" */
    var ci = names.indexOf(current);
    if (ci >= limit) { names.splice(ci, 1); names.splice(limit - 1, 0, current); }
    var hiddenAvail = names.slice(limit).some(avail);
    var html = names.map(function (n, i) { return swatchHtml(n, n === current, !avail(n), i >= limit); }).join('');
    if (names.length > limit) html += '<button type="button" class="clx-pk__more" data-pk-more aria-expanded="' + (allOpen ? 'true' : 'false') + '">' + (allOpen ? 'Less' : 'More') + '</button>';
    box.innerHTML = html;
    box.classList.toggle('is-all', !!allOpen);
    var more = box.querySelector('[data-pk-more]');
    if (more && !hiddenAvail && !allOpen) more.hidden = names.length <= limit;
  };

  var colourLine = function () {
    var word = $('[data-pk-colors-word]'), val = $('[data-pk-colors-value]'), tog = $('[data-pk-colors-toggle]');
    if (S.mode === 'single') { word.textContent = 'Color:'; val.textContent = mainColour() || ''; tog.hidden = true; return; }
    word.textContent = 'Colors:';
    if (S.mode === 'bundle') { val.textContent = 'Custom Colors'; tog.hidden = true; return; }
    /* TC (read live 2026-10-06): count each colour and prefix "Nx " when it repeats.
       <= 2 colours: the counted list, no toggle ("3x White", "3x Black, 3x White", "6x Black").
       >  2 colours: the first two names WITHOUT counts + "+N More"; expanded: all WITH counts. */
    var count = Object.create(null), names = [];
    currentItems().forEach(function (it) { if (!it.colour) return; if (!count[it.colour]) { count[it.colour] = 0; names.push(it.colour); } count[it.colour]++; });
    var full = names.map(function (n) { return (count[n] > 1 ? count[n] + 'x ' : '') + n; }).join(', ');
    if (names.length <= 2) { val.textContent = full; tog.hidden = true; return; }
    tog.hidden = false;
    if (S.colorsOpen) { val.textContent = full; tog.textContent = 'Hide'; tog.setAttribute('aria-expanded', 'true'); }
    else { val.textContent = names.slice(0, 2).join(', '); tog.textContent = '+' + (names.length - 2) + ' More'; tog.setAttribute('aria-expanded', 'false'); }
  };

  var tileMedia = function (colours) {
    var uniq = [];
    colours.forEach(function (c) { if (uniq.indexOf(c) === -1) uniq.push(c); });
    /* TC's single-colour packs still show three garments ("3x White" = three white tees) */
    return (uniq.length >= 3 ? uniq.slice(0, 3) : cycle(uniq, 3)).map(function (c) { return '<img src="' + esc(imgFor(c)) + '" alt="" loading="lazy" decoding="async">'; }).join('');
  };

  var renderTiles = function () {
    var box = $('[data-pk-tiles]');
    var html = '', LIST = presetsFor(S.qty);
    /* custom.pack_config's photo first (custom_image / custom_image6), else this product's default Custom Pack photo */
    var customImg = S.qty === 6 ? (CFG.customImage6 || CFG.customImage || DEF.custom_image6 || DEF.custom_image) : (CFG.customImage || DEF.custom_image);
    LIST.forEach(function (p, i) {
      /* TC's --4 grid: preset 1, the Custom Pack tile, presets 2-3, then "+"; the rest are extras */
      var extra = i >= 3;
      var checked = S.mode !== 'single' && S.mode !== 'bundle' && S.preset === p.id;
      var off = !!mainSize() && p.colours.some(function (c) { return !buyable(c, mainLength(), mainSize()); });
      var media = p.img
        ? '<pk-t class="clx-pk__tile-media is-pack"><img src="' + esc(p.img) + '" alt="" loading="lazy" decoding="async"></pk-t>'
        : '<pk-t class="clx-pk__tile-media">' + tileMedia(p.colours) + '</pk-t>';
      html += '<div class="clx-pk__tile' + (extra ? ' is-extra' : '') + (off ? ' is-off' : '') + '">'
            + (p.badge ? '<pk-t class="clx-pk__badge"><pk-t aria-hidden="true">&#x1F525;</pk-t>' + esc(p.badge) + '</pk-t>' : '')
            + '<div class="clx-pk__tile-btn" role="radio" tabindex="0" aria-checked="' + (checked ? 'true' : 'false') + '"' + (off ? ' aria-disabled="true"' : '') + ' aria-label="' + esc(S.qty + '-Pack: ' + cycle(p.colours, S.qty).join(', ')) + '" data-pk-preset="' + p.id + '">'
            + media
            + '<button type="button" class="clx-pk__tile-edit" data-pk-edit="' + p.id + '" aria-label="Customize pack"><pk-t class="clx-pk__tile-edit-icon" aria-hidden="true">&#x270E;</pk-t><pk-t>Customize</pk-t></button>'
            + '</div></div>';
      if (i === 0) {
        var stack = cycle(COLOURS.slice(0, 4).map(function (c) { return (SW[c.name] || {}).bg || '#ccc'; }), 4)
          .map(function (bg) { return '<pk-t style="background:' + bg + '"></pk-t>'; }).join('');
        html += '<div class="clx-pk__tile">'
              + '<div class="clx-pk__tile-btn is-custom' + (customImg ? ' has-img' : '') + '" role="radio" tabindex="0" aria-checked="' + (S.mode === 'bundle' ? 'true' : 'false') + '" aria-label="Build your own pack" data-pk-byo>'
              + (customImg ? '<img src="' + esc(customImg) + '" alt="" loading="lazy" decoding="async">' : '')
              + '<pk-t class="clx-pk__custom-art"><pk-t class="clx-pk__custom-brand">Celeste L&rsquo;Amour</pk-t><pk-t class="clx-pk__custom-stack">' + stack + '</pk-t><pk-t class="clx-pk__custom-label">Custom Pack</pk-t></pk-t>'
              + '</div></div>';
      }
    });
    if (LIST.length > 3) html += '<button type="button" class="clx-pk__plus" data-pk-plus aria-label="Show more packs" aria-expanded="' + (S.tilesOpen ? 'true' : 'false') + '"><pk-t aria-hidden="true">+</pk-t></button>';
    box.innerHTML = html;
    /* never hide the shopper's own pick behind "+" */
    var idx = -1; LIST.forEach(function (p, i) { if (p.id === S.preset) idx = i; });
    box.classList.toggle('is-all', S.tilesOpen || (S.mode === 'preset' && idx >= 3));
  };

  var slotLabel = function (it) {
    var len = it.len ? (/full/i.test(it.len) ? 'Full' : (/7\/8/.test(it.len) ? '7/8' : it.len)) : '';
    return [it.size, len].filter(Boolean).join(' · ');
  };

  var renderSlots = function () {
    var box = $('[data-pk-slots]'), n = S.qty, html = '';
    box.setAttribute('data-count', String(n));
    for (var i = 0; i < n; i++) {
      var it = S.sel[i];
      if (it) {
        var off = it.size && !buyable(it.colour, it.len, it.size);
        var src = imgFor(it.colour);
        html += '<button type="button" class="clx-pk__slot clx-pk__slot--filled' + (off ? ' clx-pk__slot--off' : '') + '" data-pk-slot="' + i + '" data-pk-slot-filled aria-label="Edit slot ' + (i + 1) + '">'
              + (src ? '<img class="clx-pk__slot-img" src="' + esc(src) + '" alt="' + esc(it.colour) + '" loading="lazy">' : '<pk-t class="clx-pk__slot-swatch" style="background:' + ((SW[it.colour] || {}).bg || '#ccc') + '"></pk-t>')
              + (off ? '<pk-t class="clx-pk__slot-x" aria-hidden="true"></pk-t>' : '')
              + '<pk-t class="clx-pk__slot-hover" aria-hidden="true"><pk-t>' + PENCIL_SOLID + '</pk-t></pk-t>'
              + '<pk-t class="clx-pk__slot-text"><pk-t>' + esc(it.colour) + '</pk-t><pk-t>' + esc(slotLabel(it)) + '</pk-t></pk-t>'
              + '</button>';
      } else {
        html += '<button type="button" class="clx-pk__slot clx-pk__slot--empty" data-pk-slot="' + i + '" data-pk-slot-empty aria-label="Add a ' + esc(NOUN) + ' to slot ' + (i + 1) + '"><pk-t class="clx-pk__slot-plus">+</pk-t></button>';
      }
    }
    box.innerHTML = html;
    $('[data-pk-count]').textContent = Math.min(S.sel.length, n) + ' / ' + n;
  };

  /* ----------------------------------------------------------- pricing */
  var totals = function () {
    var v = mainVariant();
    var unit = v ? v.price : parseInt(ROOT.getAttribute('data-unit-price'), 10);
    var cmp = v ? (v.compare_at_price || 0) : (parseInt(ROOT.getAttribute('data-unit-compare'), 10) || 0);
    var q = S.qty, total;
    if (q === 1) total = unit;   /* TC: the quantity select feeds the form only; the row stays per-unit */
    else if (q === 6 && SIX > 0) total = SIX;
    else total = Math.round(unit * (q / 3) * 2);
    return { unit: unit, cmp: cmp, was: unit * q, total: total, code: CODE ? afterCode(total) : total };
  };

  var renderPrice = function () {
    var t = totals(), q = S.qty;
    var per = $('[data-pk-per]'), was = $('[data-pk-was]'), tot = $('[data-pk-total]'), pi = $('[data-pk-pi]');
    tot.textContent = money(t.total);
    if (q === 1) {
      /* TC's singles show the price alone (no compare-at); a struck $54.95 here would also sit on a different
         basis from the packs' struck N x price */
      per.hidden = true; was.hidden = true;
    } else {
      /* TC's per-item figure follows the applied code ($99.99 -> $26.66/shirt with FALLSALE) */
      $('[data-pk-per-val]').textContent = money(Math.floor((S.promo ? t.code : t.total) / q));
      per.hidden = false;
      was.textContent = money(t.was); was.hidden = false;
    }
    /* tier savings, TC-style: what the pack saves against singles at the code price, floored to whole dollars */
    var unit = t.unit;
    var p3 = Math.round(unit * 2), p6 = SIX > 0 ? SIX : unit * 4;
    var c3 = CODE ? afterCode(p3) : p3, c6 = CODE ? afterCode(p6) : p6;
    $('[data-pk-save3]').textContent = 'Save ' + dollarsFloor(unit * 3 - c3);
    $('[data-pk-save6]').textContent = 'Save ' + dollarsFloor(unit * 6 - c6);
    if (CODE) {
      var codePrice = moneyTrim(t.code);
      $('[data-pk-dc-price]').textContent = codePrice;
      $('[data-pk-dc-btn-price]').textContent = codePrice;
    }
    /* delivery */
    /* the row stays per item (TC), but the badge must be true for the cart: N singles are priced by the BXGY
       (every 3rd free), and the code comes off afterwards - Shopify tests the threshold on the discounted subtotal */
    var units = S.qty === 1 ? (parseInt($('[data-pk-qtyselect]').value, 10) || 1) : 1;
    var cartTotal = units > 1 ? t.unit * (units - Math.floor(units / 3)) : t.total;
    var basis = S.promo ? afterCode(cartTotal) : cartTotal, sf = $('[data-pk-shipfree]'), free = basis >= SHIP_MIN;
    if (!sf.firstChild) sf.innerHTML = TICK + '<pk-t>Ships Free</pk-t>';
    sf.setAttribute('data-state', free ? 'free' : '');
    sf.classList.toggle('is-hidden', !free);
    sf.setAttribute('aria-hidden', free ? 'false' : 'true');
  };

  var bundleComplete = function () {
    return S.sel.length >= S.qty && S.sel.slice(0, S.qty).every(function (it) { return it && it.size; });
  };
  /* could the form be shaped right now? single mode always defers to the theme's own size gate */
  var packReady = function () {
    if (S.mode === 'single') return true;
    if (S.mode === 'bundle' && !bundleComplete()) return false;
    var items = currentItems();
    return items.length >= S.qty && items.every(function (it) { return it.size && buyable(it.colour, it.len, it.size); });
  };
  var renderAtc = function () {
    var btn = $('[data-pk-atc]'), label = 'Add To Cart', disabled = false, soft = false;
    var oos = currentItems().filter(function (it) { return it && it.size && !buyable(it.colour, it.len, it.size); }).length;
    if (S.mode === 'bundle' && (oos || !bundleComplete())) {
      /* TC getSubmitButtonText: the out-of-stock count wins over "Choose ... Sizes", even while unfinished */
      label = oos ? oos + (oos === 1 ? ' Item Is' : ' Items Are') + ' Out of Stock'
                  : 'Choose ' + NOUN.charAt(0).toUpperCase() + NOUN.slice(1) + ' Sizes';
      disabled = true;
    }
    /* TC: "Select A Size" is a disabled submit at .5 whose click only shakes the size picker. aria-disabled keeps the
       click alive for that shake without ever submitting. */
    else if (!mainSize() && S.mode !== 'bundle') { label = 'Select A Size'; soft = true; }
    else if (oos) { label = 'Sold Out'; disabled = true; }
    btn.textContent = label;
    btn.disabled = disabled;
    if (soft) btn.setAttribute('aria-disabled', 'true'); else btn.removeAttribute('aria-disabled');
    /* TC's sticky bar always reads "Add To Cart" */
    var sb = document.getElementById('pp-sticky-atc-btn-' + SID);
    if (sb && sb.textContent !== 'Add To Cart') sb.textContent = 'Add To Cart';
  };

  var render = function (opts) {
    opts = opts || {};
    if (S.mode === 'preset' && mainSize() && presetById(S.preset) && currentItems().some(function (it) { return !buyable(it.colour, it.len, it.size); })) { customizePreset(S.preset, booting); return; }
    ROOT.setAttribute('data-mode', S.mode);
    $('[data-pk-qty-label]').textContent = S.qty === 1 ? 'Single' : String(S.qty);
    $$('[data-pk-tier]').forEach(function (r) { r.checked = parseInt(r.value, 10) === S.qty; });
    var single = S.mode === 'single';
    $('[data-pk-swatches]').hidden = !single;
    $('[data-pk-tiles]').hidden = single;
    $('[data-pk-bundle]').hidden = S.mode !== 'bundle';
    if (single) renderSwatchRow($('[data-pk-swatches]'), mainColour(), mainLength(), mainSize(), S.swAll);
    else renderTiles();
    if (S.mode === 'bundle') renderSlots();
    colourLine();
    renderPrice();
    renderAtc();
    syncMainFromBundle();
    rove($('[data-pk-swatches]')); rove($('[data-pk-tiles]'));
    sync();
  };

  /* ------------------------------------------------------- form shaping */
  var setNativeDisabled = function (off) { var el = nativeId(); if (el) el.disabled = !!off; };
  var qtyInput = function () {
    var el = IO.querySelector('[data-pk-qty-input]');
    if (!el) { el = document.createElement('input'); el.type = 'hidden'; el.name = 'quantity'; el.setAttribute('form', FORM_ID); el.setAttribute('data-pk-qty-input', ''); }
    return el;
  };
  var sync = function () {
    IO.textContent = '';
    if (S.mode === 'single') {
      setNativeDisabled(false);
      var q = qtyInput(); q.value = $('[data-pk-qtyselect]').value || '1'; IO.appendChild(q);
      return;
    }
    var items = currentItems();
    if (items.length < S.qty || items.some(function (it) { return !it.size; })) { setNativeDisabled(false); return; }
    var ids = [];
    for (var i = 0; i < items.length; i++) {
      var v = find(items[i].colour, items[i].len, items[i].size);
      if (!v || !v.available) { setNativeDisabled(false); return; }
      ids.push(v.id);
    }
    ids.forEach(function (id, i) {
      [['id', id], ['quantity', 1]].forEach(function (pair) {
        var inp = document.createElement('input');
        inp.type = 'hidden'; inp.name = 'items[' + i + '][' + pair[0] + ']'; inp.value = pair[1]; inp.setAttribute('form', FORM_ID);
        IO.appendChild(inp);
      });
    });
    setNativeDisabled(true);
  };

  /* ------------------------------------------------------- tier / modes */
  var setQty = function (q) {
    var prev = S.qty;
    /* TC: every tier is its own page, so expanders start collapsed and the tier opens on its own first pack */
    if (q !== prev) { S.tilesOpen = false; S.colorsOpen = false; S.swAll = false; }
    S.qty = q;
    if (q === 1) S.mode = 'single';
    else {
      if (S.mode === 'single' || (S.mode === 'preset' && q !== prev)) { S.mode = 'preset'; var L = presetsFor(q); S.preset = L[0] ? L[0].id : null; }
      if (S.mode === 'bundle' && S.sel.length > q) S.sel = S.sel.slice(0, q);
      if (S.mode === 'preset') { var p = presetById(S.preset); if (p) pushMain(CA + 1, p.colours[0]); }
    }
    /* TC's tiers are separate product URLs; here the tier rides in ?pack= (replaceState: no history entry) */
    try { var u = new URL(location.href); if (q > 1) u.searchParams.set('pack', String(q)); else u.searchParams.delete('pack'); history.replaceState(history.state, '', u.toString()); } catch (e) {}
    render();
  };
  var choosePreset = function (id) {
    var tile = ROOT.querySelector('[data-pk-preset="' + id + '"]');
    if (tile && tile.getAttribute('aria-disabled') === 'true') return;   /* sold out at this size (TC: disabled radio) */
    if (S.mode === 'bundle') S.colorsOpen = false;   /* TC setupToggleColors keeps an existing "Hide" */
    S.mode = 'preset'; S.preset = id;
    var p = presetById(id); if (p) pushMain(CA + 1, p.colours[0]);
    render();
  };
  /* TC revealTCustomPack / revealTCustomPackEmpty: wrapper.scrollIntoView({ behavior: 'smooth', block: 'center' }) */
  var revealBundle = function () {
    var b = $('[data-pk-bundle]');
    if (b && !b.hidden && b.scrollIntoView) b.scrollIntoView({ behavior: 'smooth', block: 'center' });
  };
  var customizePreset = function (id, quiet) {
    var p = presetById(id); if (!p) return;
    var keep = S.mode === 'bundle' ? S.sel.slice() : [];   /* TC keeps each slot's own size when re-customizing */
    S.preset = id; S.mode = 'bundle';
    var len = mainLength(), size = mainSize();
    S.sel = cycle(p.colours, S.qty).map(function (c, i) {
      var k = keep[i] && keep[i].size ? keep[i] : null;
      return { colour: c, len: k ? k.len : len, size: k ? k.size : size };
    });
    render();
    if (!quiet) revealBundle();
  };
  var buildOwn = function () { S.mode = 'bundle'; S.sel = []; render(); revealBundle(); };

  /* the main size/length re-sizes every slot (TC's applyMainSizeToAllSlots) */
  var applyMainToSlots = function () {
    if (S.mode !== 'bundle' || !S.sel.length) return;
    var len = mainLength(), size = mainSize();
    S.sel = S.sel.map(function (it) { return { colour: it.colour, len: len || it.len, size: size || it.size }; });
  };

  /* TC ProductInfo.syncMainSizeFromBundle: over the FILLED slots, one shared size (all sized) -> that size in the main
     picker; several sizes, or any slot without one -> "Mixed Sizes" with nothing highlighted. Cosmetic on Celeste: the
     theme keeps its own selection, so its variant id and its size gate stay consistent. */
  var syncMainFromBundle = function () {
    var lbl = document.getElementById('pdp-size-label-' + SID), blk = lbl && lbl.closest('.pdp-size-option-block');
    if (!blk) return;
    var mixed = false;
    if (S.mode === 'bundle' && S.sel.length) {
      var sizes = S.sel.slice(0, S.qty).map(function (it) { return (it && it.size) || ''; });
      var uniq = sizes.filter(function (z, i) { return z && sizes.indexOf(z) === i; });
      if (uniq.length > 1 || (uniq.length === 1 && sizes.indexOf('') !== -1)) mixed = true;
      else if (uniq.length === 1 && uniq[0] !== mainSize()) pushMain(ZA + 1, uniq[0]);
    }
    blk.classList.toggle('clx-pk-mixed', mixed);
    if (mixed) lbl.textContent = 'Mixed Sizes';
    else if (lbl.textContent === 'Mixed Sizes') lbl.textContent = mainSize() || '';
  };

  /* ---------------------------------------------------------- the popup */
  var OV = ROOT.querySelector('[data-pk-overlay]');
  document.body.appendChild(OV);                       /* no ancestor transform/overflow can clip it */
  var $o = function (s) { return OV.querySelector(s); };
  var opener = null, media = null, mediaLoading = null;

  var loadMedia = function () {
    if (media) return Promise.resolve(media);
    if (mediaLoading) return mediaLoading;
    mediaLoading = fetch(root + 'products/' + HANDLE + '.js', { headers: { Accept: 'application/json' } })
      .then(function (r) { return r.json(); })
      .then(function (p) {
        var w = window.innerWidth >= 768 ? 900 : 600;   /* desktop zooms 3x on hover, as TC's does */
        var map = Object.create(null), sized = function (src) { return src + (src.indexOf('?') > -1 ? '&' : '?') + 'width=' + w; };
        (p.media || []).forEach(function (m) {
          var alt = String(m.alt || '').trim(), src = m.src || (m.preview_image && m.preview_image.src);
          if (!alt || !src || m.media_type && m.media_type !== 'image') return;
          (map[alt] = map[alt] || []).push(sized(src));
        });
        /* lead the strip with the same clean photo the slot shows (custom.pack_colour_images),
           as TC leads with the product shot; callouts stay further along, as TC's do */
        Object.keys(map).forEach(function (c) {
          var pick = (CBY[c] && CBY[c].pick) || 1;
          if (pick > 1 && map[c][pick - 1]) map[c] = [map[c][pick - 1]].concat(map[c].filter(function (_, i) { return i !== pick - 1; }));
        });
        media = map; return map;
      })
      .catch(function () { media = Object.create(null); return media; });
    return mediaLoading;
  };

  var renderGallery = function () {
    var strip = $o('[data-pk-strip]'), name = S.sheet.colour;
    var paint = function (list) {
      if (!list || !list.length) list = [imgFor(name)].filter(Boolean);
      strip.innerHTML = list.slice(0, 8).map(function (u, i) { return '<pk-t class="clx-pk-sheet__slide"><img src="' + esc(u) + '" alt="' + esc(name + ' ' + (i + 1)) + '" loading="' + (i < 3 ? 'eager' : 'lazy') + '"></pk-t>'; }).join('');
      Array.prototype.forEach.call(strip.querySelectorAll('img'), function (im) {
        var done = function () { im.parentNode && im.parentNode.classList.add('is-loaded'); };
        if (im.complete && im.naturalWidth) done(); else { im.addEventListener('load', done, { once: true }); im.addEventListener('error', done, { once: true }); }
      });
      strip.scrollLeft = 0; progress();
    };
    paint(media ? media[name] : null);
    if (!media) loadMedia().then(function (m) { if (S.sheet.colour === name) paint(m[name]); });
  };
  var progress = function () {
    var strip = $o('[data-pk-strip]'), bar = $o('[data-pk-progress]'), sl = strip.children, n = sl.length;
    if (!n) { bar.style.width = '0'; return; }
    var step = n > 1 ? (sl[1].offsetLeft - sl[0].offsetLeft) : strip.clientWidth;
    var i = Math.min(n - 1, Math.round(strip.scrollLeft / Math.max(step, 1)));
    bar.style.width = ((i + 1) / n * 100) + '%';
  };

  var chipsHtml = function (axis, values, current, okFn) {
    return values.map(function (val) {
      var ok = okFn(val);
      var label = axis === 'len' ? (/full/i.test(val) ? 'Full Length' : val) : val;
      return '<button type="button" class="clx-pk-sheet__chip' + (ok ? '' : ' is-off') + '" role="radio" aria-checked="' + (val === current ? 'true' : 'false') + '" data-pk-' + axis + '="' + esc(val) + '">' + esc(label) + '</button>';
    }).join('');
  };

  var renderSheet = function () {
    var sh = S.sheet;
    if (LA >= 0) {
      $o('[data-pk-len-display]').textContent = sh.len || '';
      $o('[data-pk-lens]').innerHTML = chipsHtml('len', VALUES[LA], sh.len, function (l) { return sh.colour ? colourHasAny(sh.colour, l) : true; });
    } else $o('[data-pk-len-row]').hidden = true;
    $o('[data-pk-size-display]').textContent = sh.size || 'Choose a size.';   /* TC; the live value once picked is ours */
    $o('[data-pk-sizes]').innerHTML = chipsHtml('size', VALUES[ZA], sh.size, function (z) { return sh.colour ? buyable(sh.colour, sh.len, z) : true; });
    $o('[data-pk-sheet-colour]').textContent = sh.colour || '';
    renderSwatchRow($o('[data-pk-sheet-swatches]'), sh.colour, sh.len, sh.size, sh.swAll);
    rove($o('[data-pk-lens]')); rove($o('[data-pk-sizes]')); rove($o('[data-pk-sheet-swatches]'));
    var ready = !!(sh.colour && sh.size && buyable(sh.colour, sh.len, sh.size));
    var c = $o('[data-pk-confirm]');
    c.disabled = !ready; c.setAttribute('aria-disabled', ready ? 'false' : 'true');
    $o('[data-pk-confirm-text]').textContent = ready ? (sh.mode === 'edit' ? 'Update' : 'Add to Bundle') : 'Select a size';
  };

  var openSheet = function (index, mode) {
    var sh = S.sheet, it = S.sel[index];
    sh.index = index; sh.mode = mode;
    /* add keeps the last colour picked, like TC's modal; edit loads the slot */
    sh.colour = (mode === 'edit' && it) ? it.colour : (sh.colour || mainColour());
    sh.len = (it && it.len) || mainLength();
    sh.size = (it && it.size) || mainSize();
    sh.swAll = false;
    opener = document.activeElement;
    OV.setAttribute('data-open', 'true'); OV.setAttribute('aria-hidden', 'false'); OV.removeAttribute('inert');
    document.body.style.overflow = 'hidden';
    renderSheet(); renderGallery();
    requestAnimationFrame(function () { var x = $o('[data-pk-close]'); if (x) x.focus({ preventScroll: true }); });
  };
  var closeSheet = function () {
    var chart = document.getElementById('pdp-size-chart-modal-' + SID);
    if (chart) chart.style.zIndex = '';
    S.sheet.index = -1;
    OV.setAttribute('data-open', 'false'); OV.setAttribute('aria-hidden', 'true'); OV.setAttribute('inert', '');
    document.body.style.overflow = '';
    if (opener && document.contains(opener)) { try { opener.focus({ preventScroll: true }); } catch (e) {} }
    opener = null;
  };
  var confirmSheet = function () {
    var sh = S.sheet;
    if (!(sh.colour && sh.size && buyable(sh.colour, sh.len, sh.size))) return;
    var item = { colour: sh.colour, len: sh.len, size: sh.size };
    if (sh.mode === 'edit' && S.sel[sh.index]) S.sel[sh.index] = item;
    else if (S.sel.length < S.qty) S.sel.push(item);
    /* the first pick seeds the PDP's own size/length, so the shopper is never asked twice */
    if (!mainSize()) pushMain(ZA + 1, sh.size);
    closeSheet();
    render();
  };

  OV.addEventListener('click', function (e) {
    var t = e.target;
    if (t === OV || t.closest('[data-pk-close]')) { closeSheet(); return; }
    if (t.closest('[data-pk-confirm]')) { confirmSheet(); return; }
    var arw = t.closest('[data-pk-arrow]');
    if (arw) {
      var st = $o('[data-pk-strip]'), sl = st.children, max = st.scrollWidth - st.clientWidth;
      var step = sl.length > 1 ? sl[1].offsetLeft - sl[0].offsetLeft : st.clientWidth;
      var to = st.scrollLeft + step * parseInt(arw.getAttribute('data-pk-arrow'), 10);
      st.scrollTo({ left: to > max + 1 ? 0 : (to < -1 ? max : to), behavior: 'smooth' });
      return;
    }
    if (t.closest('[data-pk-guide]')) {
      /* TC opens the size guide OVER the popup. The theme's chart is a fixed modal at
         z-index 99999 and this popup sits above site teasers, so lift the chart for the
         moment it is open rather than closing the shopper's half-made pick. */
      var modal = document.getElementById('pdp-size-chart-modal-' + SID);
      var g = document.querySelector('.pdp-size-chart-link[data-size-chart-open="' + SID + '"]') || document.querySelector('.pdp-size-chart-link');
      if (modal) modal.style.zIndex = '2147483001';
      if (g) g.click();
      return;
    }
    var more = t.closest('[data-pk-more]');
    if (more) { S.sheet.swAll = !S.sheet.swAll; renderSheet(); return; }
    var sw = t.closest('[data-pk-sw]');
    if (sw) {
      S.sheet.colour = sw.getAttribute('data-pk-sw');
      if (S.sheet.size && !buyable(S.sheet.colour, S.sheet.len, S.sheet.size) && !colourHasAny(S.sheet.colour, S.sheet.len)) S.sheet.size = null;
      renderSheet(); renderGallery(); return;
    }
    var z = t.closest('[data-pk-size]');
    if (z) { S.sheet.size = z.getAttribute('data-pk-size'); renderSheet(); return; }
    var l = t.closest('[data-pk-len]');
    if (l) { S.sheet.len = l.getAttribute('data-pk-len'); renderSheet(); return; }
  });
  $o('[data-pk-strip]').addEventListener('scroll', progress, { passive: true });
  /* TC's .zoomable-container: hover zooms the photo 3x around the pointer, desktop only */
  (function () {
    var strip = $o('[data-pk-strip]'), canZoom = window.matchMedia && matchMedia('(min-width: 768px) and (hover: hover)');
    var off = function (s) { if (s) s.classList.remove('is-zoomed'); };
    strip.addEventListener('mousemove', function (e) {
      if (!canZoom || !canZoom.matches) return;
      var s = e.target.closest && e.target.closest('.clx-pk-sheet__slide');
      Array.prototype.forEach.call(strip.querySelectorAll('.is-zoomed'), function (z) { if (z !== s) off(z); });
      if (!s) return;
      var r = s.getBoundingClientRect();
      s.style.setProperty('--zx', ((e.clientX - r.left) / r.width * 100) + '%');
      s.style.setProperty('--zy', ((e.clientY - r.top) / r.height * 100) + '%');
      s.classList.add('is-zoomed');
    });
    strip.addEventListener('mouseleave', function () { Array.prototype.forEach.call(strip.querySelectorAll('.is-zoomed'), off); });
  }());
  document.addEventListener('keydown', function (e) { if (e.key === 'Escape' && OV.getAttribute('data-open') === 'true') closeSheet(); });

  /* ---------------------------------------------------- promo code */
  var DC = $('[data-pk-dc]');
  var setPromo = function (on) {
    S.promo = !!on;
    if (DC) {
      DC.setAttribute('data-applied', on ? 'true' : 'false');
      var b = $('[data-pk-dc-btn]');
      b.classList.toggle('clx-pk__dc-btn--applied', !!on);
      b.disabled = !!on; b.classList.remove('is-loading'); b.removeAttribute('aria-busy');
      $('[data-pk-dc-btn-text]').textContent = on ? ('Getting ' + PCT + '% OFF with ' + CODE) : 'Apply Code';
      if (on) b.setAttribute('aria-disabled', 'true'); else b.removeAttribute('aria-disabled');
    }
    renderPrice();
  };
  var readPromo = function () {
    if (!CODE) return Promise.resolve(false);
    return fetch(root + 'cart.js', { headers: { Accept: 'application/json' } })
      .then(function (r) { return r.json(); })
      .then(function (c) {
        var hit = (c.discount_codes || []).filter(function (d) { return String(d.code).toUpperCase() === CODE.toUpperCase(); })[0];
        /* an EMPTY cart reports every armed code as applicable:false - there is
           nothing for an order discount to attach to yet - so armed counts there */
        return !!hit && (c.item_count === 0 ? true : !!hit.applicable);
      })
      .catch(function () { return false; });
  };
  if (DC) {
    $('[data-pk-dc-btn]').addEventListener('click', function () {
      if (S.promo) return;
      var b = this, status = $('[data-pk-dc-status]');
      b.disabled = true; b.classList.add('is-loading'); b.setAttribute('aria-busy', 'true'); status.hidden = true;
      if (navigator.clipboard && navigator.clipboard.writeText) navigator.clipboard.writeText(CODE).catch(function () {});   /* TC copies the code */
      /* Shopify's own route arms the code for this session; no navigation */
      fetch(root + 'discount/' + encodeURIComponent(CODE) + '?redirect=' + encodeURIComponent(root + 'cart.js'), { credentials: 'same-origin' })
        .then(function () { return readPromo(); })
        .then(function (on) {
          if (on) { setPromo(true); return; }
          b.disabled = false; b.classList.remove('is-loading'); b.removeAttribute('aria-busy');
          status.textContent = "We couldn't apply this discount code. Please try again."; status.hidden = false;
        });
    });
    readPromo().then(setPromo);
    document.addEventListener('cart:updated', function () { readPromo().then(setPromo); });
  }

  /* ---------------------------------------------------------- events */
  ROOT.addEventListener('change', function (e) {
    var t = e.target;
    if (t.matches('[data-pk-tier]')) { setQty(parseInt(t.value, 10) || 1); return; }
    if (t.matches('[data-pk-qtyselect]')) { renderPrice(); sync(); return; }
  });

  ROOT.addEventListener('click', function (e) {
    var t = e.target;
    var tog = t.closest('[data-pk-colors-toggle]');
    if (tog) { e.preventDefault(); S.colorsOpen = !S.colorsOpen; colourLine(); return; }

    var more = t.closest('[data-pk-more]');
    if (more) { S.swAll = !S.swAll; render(); return; }
    var sw = t.closest('[data-pk-sw]');
    if (sw && S.mode === 'single') { pushMain(CA + 1, sw.getAttribute('data-pk-sw')); setTimeout(function () { render(); }, 60); return; }

    var plus = t.closest('[data-pk-plus]');
    if (plus) { S.tilesOpen = true; renderTiles(); return; }
    var edit = t.closest('[data-pk-edit]');
    if (edit) { e.stopPropagation(); customizePreset(edit.getAttribute('data-pk-edit')); return; }
    var byo = t.closest('[data-pk-byo]');
    if (byo) { buildOwn(); return; }
    var pre = t.closest('[data-pk-preset]');
    if (pre) { choosePreset(pre.getAttribute('data-pk-preset')); return; }

    var cta = t.closest('[data-pk-cta]');
    if (cta) {
      var g = $('[data-pk-slots]');
      g.classList.remove('is-shaking'); void g.offsetWidth; g.classList.add('is-shaking');
      return;
    }
    var empty = t.closest('[data-pk-slot-empty]');
    if (empty) { openSheet(S.sel.length, 'add'); return; }
    var filled = t.closest('[data-pk-slot-filled]');
    if (filled) { openSheet(parseInt(filled.getAttribute('data-pk-slot'), 10), 'edit'); return; }

    var buyRow = $('.clx-pk__buy'), atcBtn = $('[data-pk-atc]');
    if ((t === buyRow || t.closest('[data-pk-atc]')) && (atcBtn.disabled || atcBtn.getAttribute('aria-disabled') === 'true')) {
      if (!mainSize()) shakeSize();
      return;
    }
    var atc = t.closest('[data-pk-atc]');
    if (atc) {
      sync();
      var n = nativeAtc();
      if (n) n.click();
      return;
    }
  });
  ROOT.addEventListener('keydown', function (e) {
    if ((e.key === 'Enter' || e.key === ' ') && e.target.matches('[role="radio"][tabindex]')) { e.preventDefault(); e.target.click(); }
  });
  /* TC uses native radio groups: arrow keys move AND select; the row re-renders, so focus follows by key */
  var arrowNav = function (e) {
    if (!/^Arrow(Left|Right|Up|Down)$/.test(e.key)) return;
    var cur = e.target.closest && e.target.closest('[role="radio"]');
    if (!cur || cur.tagName === 'INPUT' || cur.hasAttribute('data-pk-byo')) return;
    var group = cur.closest('[role="radiogroup"]');
    if (!group) return;
    var items = Array.prototype.filter.call(group.querySelectorAll('[role="radio"]'), function (el) {
      return el.offsetParent !== null && !el.hasAttribute('data-pk-byo') && el.getAttribute('aria-disabled') !== 'true';
    });
    var i = items.indexOf(cur); if (i < 0 || items.length < 2) return;
    var next = items[(i + (/Left|Up/.test(e.key) ? -1 : 1) + items.length) % items.length];
    var key = ['data-pk-preset', 'data-pk-sw', 'data-pk-size', 'data-pk-len'].filter(function (a) { return next.hasAttribute(a); })[0];
    var sel = key ? '[' + key + '="' + String(next.getAttribute(key)).replace(/"/g, '\\"') + '"]' : null;
    var scope = group.closest('.clx-pk-sheet') ? OV : ROOT;
    e.preventDefault();
    next.click();
    setTimeout(function () { var again = sel && scope.querySelector(sel); (again || next).focus(); }, 80);
  };
  ROOT.addEventListener('keydown', arrowNav);
  OV.addEventListener('keydown', arrowNav);

  /* TC bounces the CTA twice (1.5s delay) every time it scrolls back into view - TCustomPack re-adds the class */
  (function () {
    var cta = $('[data-pk-cta]');
    if (!cta || typeof IntersectionObserver === 'undefined') return;
    new IntersectionObserver(function (entries) {
      entries.forEach(function (en) {
        if (!en.isIntersecting) { en.target.classList.remove('is-visible'); return; }
        en.target.classList.remove('is-visible'); void en.target.offsetWidth; en.target.classList.add('is-visible');
      });
    }, { threshold: 0.5 }).observe(cta);
  }());

  /* the PDP's own pickers: re-read them after every click (no change event fires) */
  document.addEventListener('click', function (e) {
    if (pushing || !e.target.closest) return;
    var hit = e.target.closest('.pdp-color-swatch[data-section-id="' + SID + '"], .pdp-option-selector[data-section-id="' + SID + '"]');
    if (!hit) return;
    setTimeout(function () { applyMainToSlots(); render(); }, 60);
  }, true);

  /* last word before the theme's bag router reads FormData */
  var preflight = function (e) {
    var t = e.target.closest && e.target.closest('#pdp-add-to-bag-' + CSS.escape(SID) + ', #pp-sticky-atc-btn-' + CSS.escape(SID) + ', [data-pk-atc]');
    if (t) sync();
  };
  window.addEventListener('pointerdown', preflight, true);
  /* The theme's sticky "+ ADD TO BAG" bar posts the same form. With a pack unfinished the form
     is still in single mode, so that tap would add ONE legging. Stop it, bring the shopper
     back to the pack and point at what is missing - as the disabled main button does. */
  stickyGuard = function (e) {
    var t = e.target.closest && e.target.closest('#pp-sticky-atc-btn-' + CSS.escape(SID));
    if (!t || (mainSize() && packReady()) || (S.mode === 'bundle' && packReady())) return;
    e.preventDefault(); e.stopImmediatePropagation();
    if (!mainSize() && S.mode !== 'bundle') {   /* no size: show the picker and shake it, as the main button does - no toast */
      var lbl = document.getElementById('pdp-size-label-' + SID), blk = lbl && lbl.closest('.pdp-size-option-block');
      if (blk) blk.scrollIntoView({ block: 'center', behavior: 'smooth' });
      shakeSize(); return;
    }
    ROOT.scrollIntoView({ block: 'start', behavior: 'smooth' });
    var g = $('[data-pk-slots]');
    if (S.mode === 'bundle' && g) { g.classList.remove('is-shaking'); void g.offsetWidth; g.classList.add('is-shaking'); }
  };
  window.addEventListener('keydown', function (e) { if (e.key === 'Enter' || e.key === ' ') preflight(e); }, true);

  /* hide the theme's own colour block and Add to Bag on THIS product only; both
     stay in the DOM as the source of truth this widget drives */
  (function () {
    var css = document.createElement('style');
    css.textContent =
      '.pp-section-' + SID.replace(/[^\w-]/g, '') + ' .pdp-color-option-block{display:none!important}' +
      /* zero-height + invisible, NOT clipped: the theme's sticky bar is an IntersectionObserver on
         #pdp-add-to-bag, and a clipped target never intersects, so the bar would stop updating.
         Left in flow right under this widget, it keeps the geometry the observer expects. */
      'body.hl-pdp-page #MainContent .shopdev [data-hl-block="add_to_bag"]:has(#pdp-add-to-bag-' + CSS.escape(SID) + '),[data-hl-block="add_to_bag"]:has(#pdp-add-to-bag-' + CSS.escape(SID) + '){height:0!important;min-height:0!important;margin:0!important;padding:0!important;border:0!important;overflow:visible!important;visibility:hidden!important;pointer-events:none!important}' +
      /* hl-pdp-parity.css adds 46px above the cross-sell tabs below 1024px; TC's next module sits 12px under the button */
      '@media (max-width:1023px){body.hl-pdp-page #MainContent [data-hl-block="add_to_bag"]:has(#pdp-add-to-bag-' + CSS.escape(SID) + ') + .pdp-cross-sell-tabs-section.hl-moved{margin-top:0!important}}';
    /* TC's sticky bar (.liquid-pdp__sticky-add-to-cart): a plain white bar, border-top 1px #dbdbdb, padding 8px 10px,
       one full-width #0b0b0b "Add To Cart" (16px/700, radius 5, padding 12px 18px), no thumbnail and no price (the
       theme's pill showed the SINGLE price while a pack was selected); hidden from 768px. Two ids out-rank the
       theme's body.hl-pdp-page #MainContent .pp-sticky-atc ...!important rules. */
    var SB = 'body.hl-pdp-page #MainContent #pp-sticky-atc-' + CSS.escape(SID);
    css.textContent +=
      SB + '.pp-sticky-atc{left:0!important;right:0!important;bottom:0!important;width:100%!important;height:auto!important;padding:8px 10px calc(8px + env(safe-area-inset-bottom,0px))!important;border-radius:0!important;border:0!important;border-top:1px solid #dbdbdb!important;background:#fff!important;box-shadow:none!important}' +
      SB + ' .pp-sticky-product-info{display:none!important}' +
      SB + ' .pp-sticky-btn{flex:1 1 auto;height:48px!important;padding:12px 18px!important;border-radius:5px!important;background:#0b0b0b!important;color:#fff!important;font-family:var(--clx-pk-font,"DM Sans"),system-ui,sans-serif!important;font-size:16px!important;font-weight:700!important;line-height:24px!important;letter-spacing:normal!important;text-transform:capitalize!important}' +
      /* TC fades its bar in and out over .5s */
      SB + '.pp-sticky-atc{opacity:0;transition:opacity .5s,display .5s allow-discrete}' + SB + '.pp-sticky-atc.visible{opacity:1}' +
      '@starting-style{' + SB + '.pp-sticky-atc.visible{opacity:0}}' +
      '@media (min-width:768px){' + SB + '.pp-sticky-atc,' + SB + '.pp-sticky-atc.visible{display:none!important}}' +
      /* the theme puts 14px (phone) / 16px (desktop) under the block that holds this widget; TC's next module sits 12px under the button */
      'body.hl-pdp-page #MainContent .shopdev [data-hl-block="custom_liquid"]:has(> #clx-pk-' + CSS.escape(SID) + '){margin-bottom:0!important}';
    document.head.appendChild(css);
    /* TC shows its sticky bar as soon as the buy button leaves the top of the screen. The theme's bar watches its own
       (hidden) Add to Bag, which sits ~73px further down, so lift that hidden button onto ours. It stays invisible and
       inert (visibility:hidden, pointer-events:none). */
    var docBottom = function (el) { var y = el.offsetHeight; while (el) { y += el.offsetTop; el = el.offsetParent; } return y; };   /* ignores the entrance transform */
    var lift = function () {
      var n = nativeAtc(), a = $('[data-pk-atc]'); if (!n || !a) return;
      n.style.setProperty('position', 'relative', 'important'); n.style.setProperty('top', '0px', 'important');
      n.style.setProperty('top', -Math.round(docBottom(n) - docBottom(a)) + 'px', 'important');
    };
    lift(); window.addEventListener('resize', lift);
    if (document.fonts && document.fonts.ready) document.fonts.ready.then(lift);
    var blk = document.querySelector('.pdp-color-swatch[data-section-id="' + SID + '"]');
    blk = blk && blk.closest('.pdp-color-option-block');
    if (blk) blk.style.setProperty('display', 'none', 'important');
  }());

  /* "Arrives MM/DD - MM/DD", always current: the checkout's rule (ships today on a weekday before the store-time
     cutoff, else the next weekday, then MIN-MAX transit business days, weekends skipped), computed in the browser
     against the STORE's clock and refreshed every minute and whenever the tab comes back - it rolls over at the
     noon cutoff and at midnight without a reload, and a cached page can never show yesterday's window. */
  (function () {
    var el = $('[data-pk-ship-date]'); if (!el) return;
    var MIN = parseInt(el.getAttribute('data-min'), 10) || 3, MAX = parseInt(el.getAttribute('data-max'), 10) || 5;
    var CUT = parseInt(el.getAttribute('data-cutoff'), 10) || 12, TZ = el.getAttribute('data-tz') || 'America/New_York';
    var storeNow = function () {
      try {
        var p = {};
        new Intl.DateTimeFormat('en-US', { timeZone: TZ, year: 'numeric', month: 'numeric', day: 'numeric', hour: 'numeric', hourCycle: 'h23' })
          .formatToParts(new Date()).forEach(function (x) { p[x.type] = x.value; });
        return { d: new Date(Date.UTC(+p.year, +p.month - 1, +p.day, 12)), h: +p.hour % 24 };
      } catch (e) {
        var n = new Date(); return { d: new Date(Date.UTC(n.getFullYear(), n.getMonth(), n.getDate(), 12)), h: n.getHours() };
      }
    };
    var weekday = function (d) { var w = d.getUTCDay(); return w >= 1 && w <= 5; };
    var next = function (d) { return new Date(d.getTime() + 864e5); };
    var addBiz = function (d, n) { while (n > 0) { d = next(d); if (weekday(d)) n--; } return d; };
    var mmdd = function (d) { return ('0' + (d.getUTCMonth() + 1)).slice(-2) + '/' + ('0' + d.getUTCDate()).slice(-2); };
    var paint = function () {
      var now = storeNow(), ship = now.d;
      if (!weekday(ship) || now.h >= CUT) { do { ship = next(ship); } while (!weekday(ship)); }
      var txt = mmdd(addBiz(ship, MIN)) + ' - ' + mmdd(addBiz(ship, MAX));
      if (el.textContent !== txt) el.textContent = txt;
    };
    paint();
    setInterval(paint, 60000);
    document.addEventListener('visibilitychange', function () { if (!document.hidden) paint(); });
  }());

  var pq = parseInt(new URLSearchParams(location.search).get('pack'), 10);
  if (pq === 3 || pq === 6) setQty(pq);
  render();
  booting = false;
  });
}());
