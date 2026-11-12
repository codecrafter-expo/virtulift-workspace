  /* Fixed supplier sports bra packs. One Shopify line; three display-only
     component rows. Catalog variant IDs are authoritative, not properties. */
  function braPacks() {
    return (BRA.packs || []).filter(function (p) {
      return p.id && p.image && Array.isArray(p.colors) && p.colors.length === 3 && Array.isArray(p.variants);
    });
  }
  function braInfo(item) {
    if (!item || BRA.enabled !== true || String(item.product_id) !== String(BRA.productId)) return null;
    var found = null;
    braPacks().some(function (p) {
      return p.variants.some(function (v) {
        if (String(v.id) !== String(item.variant_id || item.id)) return false;
        found = { pack: p, variant: v }; return true;
      });
    });
    return found;
  }
  function braVariant(pack, size) {
    return (pack && pack.variants || []).filter(function (v) {
      return String(v.size).toUpperCase() === size && v.available === true;
    })[0] || null;
  }
  // Colour families rank existing packs only; they never create or relabel one.
  function braColourFamily(color) {
    var key = String(color || '').toLowerCase().replace(/[^a-z0-9]/g, '');
    var aliases = { hotfudge: 'brown', volcanicash: 'grey', carbon: 'blue', eveningred: 'red', plumred: 'red',
      grassgreygreen: 'green', armygreen: 'green', quetzalgreen: 'green', heathergray: 'grey',
      heathergrey: 'grey', lightgrey: 'grey', lightgray: 'grey', gray: 'grey', navy: 'blue', darkblue: 'blue', colonyblue: 'blue' };
    return aliases[key] || key;
  }
  function rankedBraPacks(legs, size) {
    var colours = [];
    legs.forEach(function (r) {
      var colour = optionValue(r.item, 'color');
      for (var n = 0; n < Math.min(6, r.item.quantity || 1); n++) colours.push(colour);
    });
    var lead = String(colours[0] || '').toLowerCase().trim(), leadFamily = braColourFamily(lead);
    return braPacks().map(function (pack, order) {
      var available = size ? !!braVariant(pack, size) : pack.variants.some(function (v) { return v.available === true; });
      if (!available) return null;
      var exact = pack.colors.map(function (c) { return String(c).toLowerCase().trim(); });
      var families = pack.colors.map(braColourFamily);
      var score = lead && exact.indexOf(lead) !== -1 ? 1000 : leadFamily && families.indexOf(leadFamily) !== -1 ? 600 : 0;
      var remaining = families.slice();
      colours.forEach(function (colour, position) {
        var index = remaining.indexOf(braColourFamily(colour));
        if (index !== -1) { score += Math.max(10, 40 - position * 3); remaining.splice(index, 1); }
      });
      // Repeated colours are useful for an all-one-colour leggings order.
      score += families.filter(function (family) { return family === leadFamily; }).length * 3;
      return { pack: pack, score: score, order: order };
    }).filter(Boolean).sort(function (a, b) { return b.score - a.score || a.order - b.order; })
      .slice(0, 3).map(function (entry) { return entry.pack; });
  }
  function pickBraPack(rows) {
    if (BRA.enabled !== true || rows.some(function (r) { return braInfo(r.item); })) return null;
    var legs = rows.filter(function (r) { return String(r.item.product_id) === '8057659490355' && !r.addon; });
    if (!legs.length) return null;
    var lead = legs[0], source = lead.set || lead.item.key;
    var signature = legs.map(function (r) { return [r.item.key, r.item.quantity, optionValue(r.item, 'color')].join(':'); }).join('|');
    var changed = source + '|' + signature !== braSource;
    var packs = rankedBraPacks(legs, braSize);
    if (!packs.length && braSize) { braSize = ''; packs = rankedBraPacks(legs, ''); }
    if (!packs.length) return null;
    if (changed || !packs.some(function (p) { return p.id === braPackId; })) {
      braSource = source + '|' + signature;
      braPackId = packs[0].id;
    }
    var pack = packs.filter(function (p) { return p.id === braPackId; })[0];
    if (braSize && !braVariant(pack, braSize)) braSize = '';
    return { braPack: true, pack: pack, packs: packs, size: braSize, variant: braVariant(pack, braSize), parent: source };
  }
  function braPackHtml(selection) {
    var p = selection.pack;
    var packs = selection.packs.map(function (x) {
      return '<option value="' + esc(x.id) + '"' + (x.id === p.id ? ' selected' : '') + '>' + esc(x.label) + '</option>';
    }).join('');
    var sizes = ['S', 'M', 'L', 'XL'].map(function (size) {
      return '<option value="' + size + '"' + (size === selection.size ? ' selected' : '') + (!braVariant(p, size) ? ' disabled' : '') + '>' + size + '</option>';
    }).join('');
    return '<aside class="sb-up sb-up--bras" aria-label="Sports bra pack offer">' +
      '<div class="sb-bras__kicker"><span>MATCH YOUR LEGGINGS</span><span class="sb-bras__event">Black Friday</span></div>' +
      '<div class="sb-bras__grid"><img class="sb-bras__image" src="' + esc(img(p.image, 180)) + '" alt="' + esc(p.colors.join(', ') + ' sports bra three-pack') + '" width="48" height="76">' +
      '<div class="sb-bras__name">' + titleHtml(BRA.title || 'UltraSculpt™ Sports Bras') + '</div>' +
      '<div class="sb-bras__price"><s>' + money(Number(BRA.compare)) + '</s><strong>' + money(Number(BRA.price)) + '</strong></div>' +
      '<div class="sb-bras__controls"><select id="sb-bra-pack" data-sb-bra-pack aria-label="Choose a sports bra three-pack">' + packs + '</select><select id="sb-bra-size" data-sb-bra-size aria-label="Choose sports bra size"><option value="">Size</option>' + sizes + '</select></div>' +
      '<div class="sb-bras__extras"><span class="sb-bras__promo">BUY 1, GET 2 FREE</span><button type="button" class="sb-bras__chart" data-sb-bra-chart>Size chart</button><span class="sb-bras__count">3 bras included</span></div>' +
      '<button type="button" class="sb-up__add sb-bras__add" data-sb-add-bra' + (!selection.variant ? ' disabled' : '') + ' aria-label="Add selected three-pack of sports bras">+ Add</button></div></aside>';
  }
  function braRowsHtml(r) {
    var info = braInfo(r.item), p = info.pack;
    return p.colors.map(function (color, index) {
      var paid = index === 0, photo = (p.images || [])[index] || p.image;
      return '<article class="sb-line sb-line--bra' + (paid ? '' : ' sb-line--free') + '">' +
        '<img class="sb-line__img" src="' + esc(img(photo, 160)) + '" alt="' + esc(p.label + ' sports bra pack, ' + color + ' included') + '" width="76" height="76">' +
        '<div class="sb-line__mid"><div class="sb-line__t">' + titleHtml(BRA.title || r.name) + '</div><div class="sb-line__v">' + esc(color + ' · Size ' + info.variant.size) + '</div>' +
        '<div class="sb-line__meta sb-line__meta--v10">' + (paid ? '<span class="sb-line__pair">Buy 1, Get 2 FREE</span>' : '<span class="sb-line__tag">BUY 1, GET 2 FREE</span>') +
        '<button type="button" class="sb-line__rm" data-sb-remove="' + esc(r.item.key) + '" aria-label="Remove the entire three-bra pack">Remove bundle</button></div></div>' +
        '<div class="sb-line__right">' + (paid && r.compare > r.effective ? '<s class="sb-line__was">' + money(r.compare) + '</s>' : '') +
        '<strong class="sb-line__now' + (paid ? '' : ' sb-line__now--free') + '">' + money(paid ? r.effective : 0) + '</strong></div></article>';
    }).join('');
  }
  function repaintBra(focusSelector) {
    var top = el.scroll.scrollTop;
    paint(); el.scroll.scrollTop = top;
    var target = el.scroll.querySelector(focusSelector);
    if (target) target.focus({ preventScroll: true });
  }
  function braChartRows() {
    return BRA.sizeChart || [
      { size: 'S', cups: ['30C','30D','30DD','32A','32B','32C','32D'] },
      { size: 'M', cups: ['32DD','34A','34B','34C','34D','34DD','36A'] },
      { size: 'L', cups: ['36B','36C','36D','36DD','38A','38B','38C'] },
      { size: 'XL', cups: ['38D','38DD','40A','40B','40C','40D','42A'] }
    ];
  }
  function braRecommendation(band, cup) {
    var code = String(band) + String(cup).toUpperCase();
    return braChartRows().filter(function (row) { return row.cups.indexOf(code) !== -1; })[0] || null;
  }
  function openBraChart(trigger) {
    if (braModal) return;
    var selection = pickBraPack(rowsNow);
    if (!selection) return;
    braModalReturn = trigger;
    braModalOverflow = document.documentElement.style.overflow;
    braPanelInert = !!el.panel.inert;
    el.panel.inert = true;
    document.documentElement.style.overflow = 'hidden';
    var wrapper = document.createElement('div');
    wrapper.className = 'sb-bra-modal';
    wrapper.innerHTML = '<div class="sb-bra-modal__shade" data-bra-close></div><section class="sb-bra-modal__panel" role="dialog" aria-modal="true" aria-labelledby="sb-bra-chart-title" tabindex="-1">' +
      '<header><div><h2 id="sb-bra-chart-title">Find your sports bra size</h2><p>UltraSculpt™ Sports Bras</p></div><button type="button" data-bra-close class="sb-bra-modal__close" aria-label="Close size chart">×</button></header>' +
      '<div class="sb-bra-modal__body"><p class="sb-bra-modal__intro">Use your usual US bra size to find the supplier’s recommended fit.</p>' +
      '<div class="sb-bra-modal__finder"><label>Band<select data-bra-band><option value="">Choose</option>' + ['30','32','34','36','38','40','42'].map(function (b) { return '<option>' + b + '</option>'; }).join('') + '</select></label><label>Cup<select data-bra-cup><option value="">Choose</option><option>A</option><option>B</option><option>C</option><option>D</option><option>DD</option></select></label></div>' +
      '<p class="sb-bra-modal__recommendation" data-bra-recommendation aria-live="polite">Choose your band and cup, or tap a size below.</p>' +
      '<table><caption>Supplier size chart · US bra sizes</caption><thead><tr><th scope="col">Size</th><th scope="col">Bra sizes</th></tr></thead><tbody>' +
      braChartRows().map(function (row) { var available = !!braVariant(selection.pack, row.size); return '<tr data-bra-chart-choice="' + esc(row.size) + '"' + (!available ? ' class="is-unavailable"' : '') + '><th scope="row"><button type="button"' + (!available ? ' disabled' : '') + '>' + esc(row.size) + '</button></th><td>' + esc(row.cups.join(' · ')) + (!available ? '<small>Unavailable in this pack</small>' : '') + '</td></tr>'; }).join('') +
      '</tbody></table><details class="sb-bra-modal__measure"><summary>How to measure</summary><p><strong>Bust:</strong> Wrap a soft tape around the fullest part of your bust, keeping it level and comfortably snug.</p><p><strong>Underbust / hem:</strong> Measure around your ribcage directly below your bust. If you are unsure of your usual bra size, measure before ordering.</p><p>The supplier provides the bra-size guide above, not numerical body-measurement ranges.</p></details></div></section>';
    braModal = wrapper;
    document.body.appendChild(wrapper);
    wrapper.addEventListener('click', function (e) {
      if (e.target.closest('[data-bra-close]')) { closeBraChart(); return; }
      var row = e.target.closest('[data-bra-chart-choice]');
      if (!row) return;
      var size = row.getAttribute('data-bra-chart-choice');
      var current = pickBraPack(rowsNow);
      if (!current || !braVariant(current.pack, size)) return;
      braSize = size; closeBraChart(); repaintBra('[data-sb-bra-chart]');
    });
    wrapper.addEventListener('change', function () {
      var band = wrapper.querySelector('[data-bra-band]').value, cup = wrapper.querySelector('[data-bra-cup]').value;
      var row = braRecommendation(band, cup), text = wrapper.querySelector('[data-bra-recommendation]');
      var current = pickBraPack(rowsNow);
      if (!band || !cup) text.textContent = 'Choose your band and cup, or tap a size below.';
      else if (!row) text.textContent = 'This bra size is not listed in the supplier’s chart.';
      else text.textContent = braVariant(current.pack, row.size) ? 'Recommended: ' + row.size + '. Tap that size below to select it.' : 'Recommended: ' + row.size + '. This size is unavailable in the selected pack.';
      wrapper.querySelectorAll('[data-bra-chart-choice]').forEach(function (tr) { tr.classList.toggle('is-recommended', !!row && tr.getAttribute('data-bra-chart-choice') === row.size); });
    });
    document.addEventListener('keydown', braModalKeydown, true);
    wrapper.querySelector('.sb-bra-modal__close').focus();
  }
  function braModalKeydown(e) {
    if (!braModal) return;
    if (e.key === 'Escape') { e.preventDefault(); e.stopImmediatePropagation(); closeBraChart(); return; }
    if (e.key !== 'Tab') return;
    var all = Array.prototype.slice.call(braModal.querySelectorAll('button:not([disabled]),select:not([disabled]),summary,[href],[tabindex="0"]')).filter(function (n) { return n.offsetParent !== null; });
    if (!all.length) { e.preventDefault(); return; }
    var first = all[0], last = all[all.length - 1];
    if (e.shiftKey && (document.activeElement === first || !braModal.contains(document.activeElement))) { e.preventDefault(); last.focus(); }
    else if (!e.shiftKey && (document.activeElement === last || !braModal.contains(document.activeElement))) { e.preventDefault(); first.focus(); }
    e.stopPropagation();
  }
  function closeBraChart() {
    if (!braModal) return;
    braModal.remove(); braModal = null;
    document.removeEventListener('keydown', braModalKeydown, true);
    el.panel.inert = braPanelInert;
    document.documentElement.style.overflow = braModalOverflow;
    var target = braModalReturn && braModalReturn.isConnected ? braModalReturn : el.scroll.querySelector('[data-sb-bra-chart]');
    if (target) target.focus({ preventScroll: true });
  }
  function braAttemptLines(c, attempt) {
    return (c && c.items || []).filter(function (i) { return prop(i, '_clx_bra_attempt') === attempt; });
  }
  function validBraAttempt(c, attempt, variantId) {
    var lines = braAttemptLines(c, attempt), item = lines[0];
    return lines.length === 1 && !!braInfo(item) && item.quantity === 1 && String(item.variant_id || item.id) === String(variantId) &&
      Number(item.original_price) === Number(BRA.price) && Number(item.final_price) === Number(BRA.price) &&
      (item.final_line_price == null || Number(item.final_line_price) === Number(BRA.price));
  }
  function guardBraCheckout(c) {
    if (BRA.enabled !== true) return;
    braCheckoutBlocked = !!braPending || (c.items || []).some(function (i) {
      return prop(i, '_clx_bra_attempt') && String(i.product_id) === String(BRA.productId) &&
        (!braInfo(i) || i.quantity !== 1 || Number(i.original_price) !== Number(BRA.price) || Number(i.final_price) !== Number(BRA.price));
    });
    el.go.disabled = braCheckoutBlocked || trioCheckoutBlocked;
    if (el.go.disabled) el.go.setAttribute('aria-disabled', 'true');
    else el.go.removeAttribute('aria-disabled');
  }
  function verifyPendingBra(c) {
    if (!braPending || !c || !Array.isArray(c.items)) return;
    var lines = braAttemptLines(c, braPending);
    if (!lines.length || validBraAttempt(c, braPending, lines[0].variant_id || lines[0].id)) braPending = '';
  }
  function braCartRequest(path, body) {
    var prefix = window.Shopify && window.Shopify.routes && window.Shopify.routes.root || '/';
    return fetch(prefix + path, body ? { method: 'POST', headers: { 'Content-Type': 'application/json', Accept: 'application/json' }, body: JSON.stringify(body) } : { headers: { Accept: 'application/json' } }).then(function (r) {
      return r.json().then(function (data) { if (!r.ok) throw new Error(data.description || data.message || 'Could not update the bag.'); return data; });
    });
  }
  function rollbackBraPack(attempt) {
    return braCartRequest('cart.js').then(function (c) {
      if (!c || !Array.isArray(c.items)) throw new Error('Invalid cart response.');
      var lines = braAttemptLines(c, attempt);
      if (!lines.length) return c;
      var updates = {};
      lines.forEach(function (i) { if (!i.key) throw new Error('Missing cart line.'); updates[i.key] = 0; });
      return braCartRequest('cart/update.js', { updates: updates }).then(function (remaining) {
        if (!remaining || !Array.isArray(remaining.items) || braAttemptLines(remaining, attempt).length) throw new Error('Could not confirm pack removal.');
        return remaining;
      });
    });
  }
  function addBraPack(btn) {
    if (busy || braCheckoutBlocked) return Promise.resolve();
    var selection = pickBraPack(rowsNow);
    if (!selection || !selection.variant) { repaintBra('[data-sb-bra-size]'); return Promise.resolve(); }
    busy = true; btn.disabled = true; btn.setAttribute('aria-busy', 'true'); el.err.textContent = '';
    var attempt = 'bra-pack-' + Date.now() + '-' + Math.random().toString(36).slice(2, 10);
    braPending = attempt; guardBraCheckout(cart);
    return braCartRequest('cart/add.js', { items: [{ id: Number(selection.variant.id), quantity: 1, properties: {
      _sb_addon: '1', _sb_name: BRA.title || 'UltraSculpt™ Sports Bras', _sb_cmp: String(BRA.compare),
      _clx_bra_attempt: attempt, _clx_bra_pack: selection.pack.id, _clx_bra_parent: selection.parent
    } }] }).then(function () { return braCartRequest('cart.js'); }).then(function (c) {
      if (!validBraAttempt(c, attempt, selection.variant.id)) throw new Error('The pack price could not be verified.');
      braPending = ''; cart = c; CART_NOW = c; paint();
      document.dispatchEvent(new CustomEvent('sb:cart:painted', { detail: { cart: c } }));
    }).catch(function () {
      return rollbackBraPack(attempt).then(function (c) {
        braPending = ''; cart = c; CART_NOW = c; paint();
        fail(new Error('The sports bra pack could not be added at ' + money(Number(BRA.price)) + '. No bras from this attempt were kept. Please try again.'));
      }).catch(function () {
        braPending = attempt; braCheckoutBlocked = true; el.go.disabled = true; el.go.setAttribute('aria-disabled', 'true');
        fail(new Error('We could not verify or remove the sports bra pack. Reopen your bag and remove this pack before checkout.'));
      });
    }).then(function () { busy = false; btn.removeAttribute('aria-busy'); if (btn.isConnected) btn.disabled = false; });
  }
