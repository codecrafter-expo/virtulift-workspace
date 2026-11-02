/* UltraSculpt V6 bundle offer module.

   Ported from the approved preview (offer-reference/app.js). The preview only opened a
   simulated bag; this version resolves every selection to a real Shopify variant id and
   adds the whole bundle in one atomic /cart/add.js call.

   Pricing safety: the preview's prices are a DISPLAY of the offer. Shopify, not this
   file, has to charge them. Until `pricingLive` is true in the template the Add to Bag
   button validates and reports, but never adds, so nobody can be charged list price for
   a bundle. Client-side numbers never set a checkout total. */
(function () {
  'use strict';

  var root = document.getElementById('usv6');
  var dataEl = document.getElementById('usv6-data');
  if (!root || !dataEl || root.getAttribute('data-usv6-ready')) return;
  root.setAttribute('data-usv6-ready', '1');

  var DATA;
  try {
    DATA = JSON.parse(dataEl.textContent);
  } catch (e) {
    return;
  }

  /* The approved offer table. Totals and per-pair figures are shown exactly as the
     approved preview shows them; nothing here is recomputed or rounded at runtime. */
  var TIERS = [
    {
      key: 'b1g1f', total: 109.99, totalLabel: '$109.99', unitLabel: '$54.99 per pair',
      pairs: 2, paid: 1, title: 'Buy 1, Get 1 FREE', detail: '2 leggings total',
      shorts: false, flare: false, badge: null
    },
    {
      key: 'b2g2f', total: 159, totalLabel: '$159', unitLabel: '$53.00 per pair',
      pairs: 3, paid: 2, title: 'Buy 2 + 2 FREE Gifts', detail: '3 leggings total + black shorts',
      shorts: true, flare: false, badge: 'RECOMMENDED'
    },
    {
      key: 'b3g3f', total: 189, totalLabel: '$189', unitLabel: '$47.25 per pair',
      pairs: 4, paid: 3, title: 'Buy 3 + 3 FREE Gifts', detail: '4 leggings + black shorts + flares',
      shorts: true, flare: true, badge: 'BEST VALUE'
    }
  ];

  var MAX_PAIRS = 4;
  var state = {
    tier: 1,                 // middle tier selected by default
    active: 0,
    shared: true,
    busy: false,
    pairs: [],
    giftSizes: { shorts: '', flare: '' }
  };
  for (var i = 0; i < MAX_PAIRS; i++) state.pairs.push({ color: null, size: '', length: '' });

  var $ = function (id) { return document.getElementById(id); };
  var esc = function (s) {
    return String(s == null ? '' : s).replace(/[&<>"']/g, function (c) {
      return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c];
    });
  };

  var colorNames = DATA.colors.map(function (c) { return c.name; });
  var colorImage = {};
  DATA.colors.forEach(function (c) { colorImage[c.name] = c.image; });

  function variantFor(color, length, size) {
    for (var i = 0; i < DATA.variants.length; i++) {
      var v = DATA.variants[i];
      if (v.color === color && v.length === length && v.size === size) return v;
    }
    return null;
  }

  function anyAvailable(predicate) {
    return DATA.variants.some(function (v) { return v.available && predicate(v); });
  }

  function isComplete(p) {
    return p.color !== null && p.size && p.length && variantFor(p.color, p.length, p.size) !== null;
  }

  function visiblePairs() { return state.pairs.slice(0, TIERS[state.tier].pairs); }

  function giftVariant(kind) {
    var g = DATA.gifts[kind];
    var size = state.giftSizes[kind];
    if (!g || !g.configured || !size) return null;
    for (var i = 0; i < g.variants.length; i++) if (g.variants[i].size === size) return g.variants[i];
    return null;
  }

  /* ---------------- offer cards ---------------- */

  function detailRow(title, sub) {
    return '<span class="usv6-detail"><span class="usv6-check" aria-hidden="true">&#10003;</span>' +
      '<span><strong>' + esc(title) + '</strong><small>' + esc(sub) + '</small></span></span>';
  }

  function detailsHtml(i) {
    var t = TIERS[i];
    var html = '';
    if (i === 2) {
      html += detailRow(t.paid + ' UltraSculpt leggings pairs', 'Mix your favourite colours and choose your fit.');
      html += '<span class="usv6-divider">PLUS FREE GIFTS</span>';
    }
    html += detailRow('FREE extra leggings pair', 'Choose your own colour and fit.');
    if (t.shorts) html += detailRow('FREE black pocket shorts', 'One pair · Choose your gift size.');
    if (t.flare) html += detailRow('FREE black flare leggings', 'One pair · Choose your gift size.');
    return '<span class="usv6-details" id="usv6-details-' + i + '"' + (state.tier === i ? '' : ' hidden') +
      '>' + html + '</span>';
  }

  function artHtml(i) {
    var t = TIERS[i];
    var paid = '';
    for (var n = 0; n < t.paid; n++) paid += '<img src="' + esc(DATA.art.leggings) + '" alt="">';
    var free;
    if (i === 0) {
      free = '<img src="' + esc(DATA.art.leggings) + '" alt="Free leggings pair">';
    } else {
      var src = i === 1 ? DATA.art.duo : DATA.art.trio;
      var alt = i === 1
        ? 'Free leggings pair and black pocket shorts photographed together'
        : 'Free leggings pair, black pocket shorts and black flare leggings photographed together';
      free = '<img class="usv6-group-photo" src="' + esc(src) + '" alt="' + esc(alt) + '">';
    }
    // The caption lives outside the image row: as a sibling flex item it shared the line
    // and left the images with zero free space to grow into.
    return '<span class="usv6-art">' +
      '<span class="usv6-stack usv6-stack--paid"><span class="usv6-row">' + paid + '</span>' +
      '<small>' + t.paid + ' paid</small></span>' +
      '<b class="usv6-plus" aria-hidden="true">+</b>' +
      '<span class="usv6-stack usv6-stack--free"><span class="usv6-row">' + free + '</span>' +
      '<small>' + (i + 1) + ' FREE</small></span>' +
      '</span>';
  }

  function renderOffers() {
    $('usv6-offers').innerHTML = TIERS.map(function (t, i) {
      return '<button type="button" class="usv6-offer' + (i === state.tier ? ' is-selected' : '') + '"' +
        ' data-usv6-tier="' + i + '" aria-pressed="' + (i === state.tier) + '"' +
        ' aria-expanded="' + (i === state.tier) + '" aria-controls="usv6-details-' + i + '">' +
        artHtml(i) +
        '<span class="usv6-copy"><strong>' + esc(t.title) + '</strong>' +
        '<span class="usv6-unit">' + esc(t.unitLabel) + '</span>' +
        '<small>' + esc(t.detail) + '</small></span>' +
        '<span class="usv6-total">' + esc(t.totalLabel) + '</span>' +
        (t.badge ? '<span class="usv6-badge">' + esc(t.badge) + '</span>' : '') +
        detailsHtml(i) +
        '</button>';
    }).join('');
  }

  /* ---------------- gifts unlocked ---------------- */

  function renderGifts() {
    var t = TIERS[state.tier];
    var cards = [
      { name: 'Extra leggings pair', img: DATA.art.leggings, on: true, sub: 'Choose your own colour' },
      { name: 'Black pocket shorts', img: DATA.gifts.shorts.image, on: t.shorts, sub: 'One pair' },
      { name: 'Black flare leggings', img: DATA.gifts.flare.image, on: t.flare, sub: 'One pair' }
    ];
    $('usv6-gift-cards').innerHTML = cards.map(function (c) {
      return '<div class="usv6-gift' + (c.on ? '' : ' is-locked') + '">' +
        '<img src="' + esc(c.img) + '" alt="' + esc(c.name) + '">' +
        '<strong>' + esc(c.name) + '</strong><small>' + esc(c.sub) + '</small>' +
        '<span class="usv6-status">' + (c.on ? '✓ FREE' : '\u{1F512} Locked') + '</span></div>';
    }).join('');

    var up = $('usv6-upgrade');
    up.hidden = state.tier === 2;
    if (!up.hidden) {
      var next = TIERS[state.tier + 1];
      var delta = (next.total - TIERS[state.tier].total).toFixed(2).replace(/\.00$/, '');
      up.textContent = 'Add $' + delta + ': another leggings pair + ' +
        (state.tier === 0 ? 'FREE shorts' : 'FREE flares') + ' →';
    }
  }

  /* ---------------- pair tiles + colour editor ---------------- */

  function renderPairs() {
    var t = TIERS[state.tier];
    var wrap = $('usv6-pairs');
    wrap.style.setProperty('--usv6-count', t.pairs);
    wrap.innerHTML = visiblePairs().map(function (p, i) {
      var isFree = i === t.pairs - 1;
      var img = colorImage[p.color === null ? colorNames[0] : p.color];
      var label = p.color === null ? 'Choose colour' : p.color;
      var fit = p.size ? p.size + ' · ' + (p.length || 'Choose length') : 'Select fit below';
      return '<article class="usv6-pair' + (i === state.active ? ' is-active' : '') + '">' +
        '<button type="button" class="usv6-pair-title" data-usv6-pair="' + i + '"' +
        ' aria-pressed="' + (i === state.active) + '">' + (isFree ? 'Free pair' : 'Pair ' + (i + 1)) + '</button>' +
        '<button type="button" class="usv6-pair-photo" data-usv6-pair="' + i + '"' +
        ' aria-label="Customise ' + (isFree ? 'your free pair' : 'pair ' + (i + 1)) + '">' +
        (img ? '<img src="' + esc(img) + '" alt="' + esc(label) + ' leggings">' : '') +
        (isFree ? '<span class="usv6-free-tag">FREE</span>' : '') + '</button>' +
        '<strong>' + esc(label) + '</strong>' +
        '<button type="button" class="usv6-fit-summary" data-usv6-pair="' + i + '">' + esc(fit) + '</button>' +
        '</article>';
    }).join('');
  }

  function renderSwatches() {
    var t = TIERS[state.tier];
    var p = state.pairs[state.active];
    $('usv6-color-title').textContent = p.color === null ? 'Choose your colour' : 'Colour: ' + p.color;
    $('usv6-pair-label').textContent = 'Editing ' +
      (state.active === t.pairs - 1 ? 'your free pair' : 'pair ' + (state.active + 1));

    $('usv6-swatches').innerHTML = DATA.colors.map(function (c) {
      var sellable = anyAvailable(function (v) { return v.color === c.name; });
      return '<button type="button" class="usv6-swatch' + (p.color === c.name ? ' is-selected' : '') + '"' +
        ' data-usv6-color="' + esc(c.name) + '" aria-pressed="' + (p.color === c.name) + '"' +
        ' aria-label="' + esc(c.name) + '"' + (sellable ? '' : ' aria-disabled="true"') + '>' +
        '<span style="background-image:url(' + esc(c.image) + ')"></span>' +
        '<small>' + esc(c.name) + '</small></button>';
    }).join('');

    $('usv6-copy-color').disabled = p.color === null || t.pairs < 2;
    $('usv6-next-pair').disabled = t.pairs < 2;
    $('usv6-next-pair').textContent = state.active === t.pairs - 1 ? 'First pair →' : 'Next pair →';
  }

  function renderFit() {
    var p = state.pairs[state.active];
    var lengths = DATA.lengths.map(function (l) {
      var ok = anyAvailable(function (v) { return v.length === l && (p.color === null || v.color === p.color); });
      return '<button type="button" data-usv6-fit="length" data-usv6-value="' + esc(l) + '"' +
        ' aria-pressed="' + (p.length === l) + '"' + (ok ? '' : ' disabled') + '>' + esc(l) + '</button>';
    }).join('');

    var sizes = DATA.sizes.map(function (s) {
      var ok = anyAvailable(function (v) {
        return v.size === s &&
          (p.color === null || v.color === p.color) &&
          (!p.length || v.length === p.length);
      });
      return '<button type="button" data-usv6-fit="size" data-usv6-value="' + esc(s) + '"' +
        ' aria-pressed="' + (p.size === s) + '"' + (ok ? '' : ' disabled') + '>' + esc(s) + '</button>';
    }).join('');

    $('usv6-fit').innerHTML =
      '<div class="usv6-fit-heading"><h3>Length<span>' + esc(p.length) + '</span></h3></div>' +
      '<div class="usv6-length-grid" role="group" aria-label="Length">' + lengths + '</div>' +
      '<div class="usv6-fit-heading"><h3>Select size</h3><span>' +
      (state.shared ? 'For every pair' : 'For pair ' + (state.active + 1)) + '</span></div>' +
      '<div class="usv6-size-grid" role="group" aria-label="Size">' + sizes + '</div>';
  }

  function renderGiftFit() {
    var t = TIERS[state.tier];
    var kinds = [];
    if (t.shorts) kinds.push(['shorts', 'FREE black pocket shorts']);
    if (t.flare) kinds.push(['flare', 'FREE black flare leggings']);

    $('usv6-gift-fit').innerHTML = kinds.map(function (pair) {
      var kind = pair[0], label = pair[1];
      var g = DATA.gifts[kind];
      if (!g.configured) {
        return '<label>' + esc(label) + ' size<select disabled aria-label="' + esc(label) +
          ' size"><option>Gift product not yet mapped</option></select></label>';
      }
      var opts = ['<option value="">Select gift size</option>'].concat(g.variants.map(function (v) {
        return '<option value="' + esc(v.size) + '"' +
          (state.giftSizes[kind] === v.size ? ' selected' : '') +
          (v.available ? '' : ' disabled') + '>' + esc(v.size) +
          (v.available ? '' : ' — sold out') + '</option>';
      }));
      return '<label>' + esc(label) + ' size<select data-usv6-giftsize="' + kind + '" aria-label="' +
        esc(label) + ' size">' + opts.join('') + '</select></label>';
    }).join('');
  }

  function renderBuy() {
    var t = TIERS[state.tier];
    var vis = visiblePairs();
    var done = vis.filter(isComplete).length;
    var p = state.pairs[state.active];

    $('usv6-progress').textContent = done + ' of ' + t.pairs + ' pairs ready';
    $('usv6-summary').textContent = t.pairs + ' pairs' +
      (t.shorts ? ' + black pocket shorts' : '') + (t.flare ? ' + black flare leggings' : '');

    var btn = $('usv6-add');
    if (state.busy) {
      btn.textContent = 'ADDING…';
    } else if (done === t.pairs) {
      btn.textContent = '+ ADD TO BAG   ' + t.totalLabel + '  →';
    } else if (!p.size || !p.length) {
      btn.textContent = 'SELECT YOUR SIZE & LENGTH →';
    } else {
      btn.textContent = 'CHOOSE YOUR COLOURS · ' + done + '/' + t.pairs + ' READY';
    }
    btn.disabled = state.busy;

    $('usv6-note').textContent = done === t.pairs
      ? 'All set. Every pair is ready to add.'
      : state.shared
        ? 'Choose your fit once. Pick a colour for each pair.'
        : 'Customise the size, length and colour of each pair.';
  }

  function render() {
    var t = TIERS[state.tier];
    if (state.active > t.pairs - 1) state.active = t.pairs - 1;
    renderOffers();
    renderGifts();
    renderPairs();
    renderSwatches();
    renderFit();
    renderGiftFit();
    renderBuy();
  }

  /* ---------------- interaction ---------------- */

  function restoreFocus(selector) {
    var el = root.querySelector(selector);
    if (el) el.focus();
  }

  root.addEventListener('click', function (ev) {
    var el = ev.target.closest('[data-usv6-tier],[data-usv6-pair],[data-usv6-color],[data-usv6-fit]');
    if (!el || !root.contains(el)) return;

    if (el.hasAttribute('data-usv6-tier')) {
      state.tier = +el.getAttribute('data-usv6-tier');
      render();
      restoreFocus('[data-usv6-tier="' + state.tier + '"]');
      return;
    }
    if (el.hasAttribute('data-usv6-pair')) {
      state.active = +el.getAttribute('data-usv6-pair');
      render();
      restoreFocus('.usv6-pair-photo[data-usv6-pair="' + state.active + '"]');
      return;
    }
    if (el.hasAttribute('data-usv6-color')) {
      var name = el.getAttribute('data-usv6-color');
      state.pairs[state.active].color = name;
      render();
      restoreFocus('[data-usv6-color="' + CSS.escape(name) + '"]');
      return;
    }
    if (el.hasAttribute('data-usv6-fit')) {
      var key = el.getAttribute('data-usv6-fit');
      var value = el.getAttribute('data-usv6-value');
      if (state.shared) {
        state.pairs.forEach(function (p) { p[key] = value; });
      } else {
        state.pairs[state.active][key] = value;
      }
      render();
      restoreFocus('[data-usv6-fit="' + key + '"][data-usv6-value="' + CSS.escape(value) + '"]');
    }
  });

  root.addEventListener('change', function (ev) {
    var el = ev.target;
    if (el.id === 'usv6-samefit') {
      state.shared = el.checked;
      if (state.shared) {
        var p = state.pairs[state.active];
        state.pairs.forEach(function (x) { x.size = p.size; x.length = p.length; });
      }
      render();
      restoreFocus('#usv6-samefit');
      return;
    }
    if (el.hasAttribute('data-usv6-giftsize')) {
      state.giftSizes[el.getAttribute('data-usv6-giftsize')] = el.value;
      renderBuy();
    }
  });

  $('usv6-copy-color').addEventListener('click', function () {
    var c = state.pairs[state.active].color;
    visiblePairs().forEach(function (p) { p.color = c; });
    render();
    restoreFocus('#usv6-copy-color');
  });

  $('usv6-next-pair').addEventListener('click', function () {
    state.active = (state.active + 1) % TIERS[state.tier].pairs;
    render();
    restoreFocus('#usv6-next-pair');
  });

  $('usv6-upgrade').addEventListener('click', function () {
    if (state.tier < TIERS.length - 1) state.tier += 1;
    render();
    restoreFocus('[data-usv6-tier="' + state.tier + '"]');
  });

  /* ---------------- add to cart ---------------- */

  function blocked(html) {
    var box = $('usv6-blocked');
    box.innerHTML = html;
    box.hidden = !html;
  }

  function buildLines() {
    var t = TIERS[state.tier];
    var bundleId = 'usv6-' + Date.now().toString(36) + '-' + Math.random().toString(36).slice(2, 8);
    var items = [];
    visiblePairs().forEach(function (p, i) {
      var v = variantFor(p.color, p.length, p.size);
      items.push({
        id: v.id,
        quantity: 1,
        properties: {
          _usv6_bundle: bundleId,
          _usv6_tier: t.key,
          _usv6_role: i === t.pairs - 1 ? 'free-leggings' : 'paid-leggings',
          _usv6_pair: String(i + 1),
          Colour: p.color,
          Length: p.length,
          Size: p.size
        }
      });
    });
    if (t.shorts) {
      var s = giftVariant('shorts');
      if (!s) return { error: 'shorts' };
      items.push({
        id: s.id, quantity: 1,
        properties: {
          _usv6_bundle: bundleId, _usv6_tier: t.key, _usv6_role: 'gift-shorts',
          Colour: DATA.gifts.shorts.color, Size: s.size
        }
      });
    }
    if (t.flare) {
      var f = giftVariant('flare');
      if (!f) return { error: 'flare' };
      items.push({
        id: f.id, quantity: 1,
        properties: {
          _usv6_bundle: bundleId, _usv6_tier: t.key, _usv6_role: 'gift-flare',
          Colour: DATA.gifts.flare.color, Size: f.size
        }
      });
    }
    return { items: items, bundleId: bundleId };
  }

  function addToBag() {
    if (state.busy) return;                       // guards a double click
    blocked('');

    var t = TIERS[state.tier];
    var vis = visiblePairs();
    var missing = -1;
    for (var i = 0; i < vis.length; i++) if (!isComplete(vis[i])) { missing = i; break; }
    if (missing >= 0) {
      state.active = missing;
      render();
      $('usv6-customizer').scrollIntoView({ behavior: 'smooth', block: 'center' });
      var p = state.pairs[state.active];
      restoreFocus(!p.size || !p.length ? '.usv6-length-grid button' : '.usv6-swatch');
      return;
    }

    var built = buildLines();
    if (built.error === 'shorts' || built.error === 'flare') {
      var g = DATA.gifts[built.error];
      if (!g.configured) {
        blocked('<span class="usv6-error">This bundle cannot be added yet.</span> The free ' +
          (built.error === 'shorts' ? 'black pocket shorts' : 'black flare leggings') +
          ' has no Shopify product mapped to it, so no real gift variant exists to add.');
      } else {
        blocked('Choose the size of each free gift before adding.');
        var sel = root.querySelector('[data-usv6-giftsize="' + built.error + '"]');
        if (sel) sel.focus();
      }
      return;
    }

    if (!DATA.pricingLive) {
      blocked('<span class="usv6-error">Preview only — not added to the bag.</span> ' +
        'Every selection below resolves to a real variant, but the bundle price of ' +
        t.totalLabel + ' is not yet enforced by Shopify. Adding now would charge list price ' +
        'per item instead of the offer total, so the module refuses to add until the bundle ' +
        'pricing mechanism is switched on.' +
        '<br><br>Resolved lines: ' +
        built.items.map(function (it) {
          return esc(it.properties._usv6_role) + ' &rarr; variant ' + it.id;
        }).join(', '));
      return;
    }

    state.busy = true;
    renderBuy();
    fetch(window.Shopify && window.Shopify.routes && window.Shopify.routes.root
      ? window.Shopify.routes.root + 'cart/add.js' : '/cart/add.js', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json', Accept: 'application/json' },
      body: JSON.stringify({ items: built.items })
    }).then(function (res) {
      return res.json().then(function (body) { return { ok: res.ok, body: body }; });
    }).then(function (out) {
      state.busy = false;
      renderBuy();
      if (!out.ok) {
        blocked('<span class="usv6-error">Nothing was added.</span> ' +
          esc((out.body && (out.body.description || out.body.message)) ||
            'Shopify rejected the bundle, so no partial bundle was created.'));
        return;
      }
      document.dispatchEvent(new CustomEvent('usv6:bundle-added', { detail: out.body }));
      window.location.href = (window.Shopify && window.Shopify.routes && window.Shopify.routes.root
        ? window.Shopify.routes.root : '/') + 'cart';
    }).catch(function (err) {
      state.busy = false;
      renderBuy();
      blocked('<span class="usv6-error">Nothing was added.</span> ' + esc(String(err)));
    });
  }

  $('usv6-add').addEventListener('click', addToBag);

  render();
})();
