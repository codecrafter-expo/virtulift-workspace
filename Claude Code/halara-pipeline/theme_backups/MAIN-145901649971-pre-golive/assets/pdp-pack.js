/*
  pdp-pack.js - True Classic style option cards + multi-colour pack builder.
  Markup: snippets/pdp-pack.liquid.  Styles: assets/pdp-pack.css.

  RELATIONSHIP TO pdp-vuori.js (read this before changing anything)
  ----------------------------------------------------------------
  pdp-vuori.js owns the base product: it binds change listeners directly to the
  swatch and size radios, resolves a variant from [data-pdp-variants], and on
  every render() rewrites the price, relabels BOTH Add to Bag buttons and
  strips `disabled` from them. This script therefore:

    * MOVES those radios into the cards rather than cloning or rebuilding them,
      so pdp-vuori keeps the exact element references it bound to. Moving inside
      [data-pdp-vuori] is invisible to every selector it uses.
    * Never listens on form[data-pdp-form]'s bubble phase. In pack mode it takes
      the sticky form over in the CAPTURE phase with stopImmediatePropagation,
      and hides the inline buy block entirely in favour of its own, because
      sharing one button would mean fighting render()'s label and disabled
      rewrite on every colour change.
    * Re-applies its own price and label AFTER 'variant:change', which
      pdp-vuori fires at the END of render(). That ordering is the whole trick:
      last write wins, with no MutationObserver and no polling.
    * Drives selection through the real radios (checked + dispatch 'change')
      rather than pdp-vuori's private state, so the gallery, hidden variant id
      and URL all update exactly as if the shopper had clicked.
    * Adds via window.MasterTheme.cart.add so the theme's drawer, toast, section
      re-render and cart:updated event all behave exactly as they do elsewhere.

  SIZE MODEL
  ----------
  The top card's size is the PACK's size and the default for every slot. A slot
  only keeps its own size once the shopper deliberately picks a different one in
  the slot editor (sizeLocked); everything else follows the top card, so
  changing size once re-sizes the whole pack instead of silently leaving three
  pairs at the old size.

  CART SHAPE
  ----------
  One line item: the pack product's variant for the chosen size, quantity 1,
  with the manifest in line-item properties. Visible "Item N" lines so the
  shopper can check their own pack in cart and checkout; underscore-prefixed
  keys for the machine-readable component ids.
*/
(function () {
  'use strict';

  function $(sel, root) { return (root || document).querySelector(sel); }
  function $$(sel, root) { return Array.prototype.slice.call((root || document).querySelectorAll(sel)); }
  function money(cents) {
    if (window.MasterTheme && typeof window.MasterTheme.formatMoney === 'function') return window.MasterTheme.formatMoney(cents);
    return '$' + (cents / 100).toFixed(2);
  }
  function cssEscape(v) {
    if (window.CSS && typeof window.CSS.escape === 'function') return window.CSS.escape(v);
    return String(v).replace(/[^a-zA-Z0-9_-]/g, function (c) { return '\\' + c; });
  }
  function shortSize(full) { return String(full || '').split('(')[0].trim(); }
  /* replace only text nodes so any visually-hidden label span inside survives */
  function setText(el, text) {
    if (!el) return;
    var replaced = false;
    Array.prototype.slice.call(el.childNodes).forEach(function (n) {
      if (n.nodeType !== 3) return;
      if (replaced) { n.textContent = ''; return; }
      n.textContent = text; replaced = true;
    });
    if (!replaced) el.appendChild(document.createTextNode(text));
  }

  function boot(host) {
    if (host.__pdpPack) return;

    var root = host.closest('[data-pdp-vuori]');
    var cfgNode = $('[data-pk-config]', host);
    if (!root || !cfgNode) return;

    var cfg;
    try { cfg = JSON.parse(cfgNode.textContent); } catch (e) { return; }
    if (!cfg || !cfg.tiers || !cfg.tiers.length) return;

    var variants = [];
    try { variants = JSON.parse($('[data-pdp-variants]', root).textContent) || []; } catch (e2) { variants = []; }

    var colourPos = parseInt(host.dataset.colourPosition, 10) || 0;
    var sizePos = parseInt(host.dataset.sizePosition, 10) || 0;
    if (!colourPos || !sizePos || !variants.length) return;

    /* ---------------------------------------------------------------- refs */
    var cards = $$('[data-pk-card]', host);
    var sizeBody = $('[data-pk-body="size"]', host);
    var colourBody = $('[data-pk-body="colour"]', host);
    var sizeValue = $('[data-pk-size-value]', host);
    var tierLabel = $('[data-pk-tier-label]', host);
    var coloursSummary = $('[data-pk-colors-summary]', host);
    var summaryMedia = $('[data-pk-summary-media]', host);
    var qtyOut = $('[data-pk-qty]', host);
    var tierInputs = $$('[data-pk-tier]', host);
    var packOnly = $('[data-pk-packonly]', host);
    var singleWrap = $('.pk__single', host);
    var coloursLine = $('[data-pk-colors-line]', host);
    var coloursMore = $('[data-pk-colors-more]', host);
    var slotsWrap = $('[data-pk-slots]', host);
    var countOut = $('[data-pk-count]', host);
    var buy = $('[data-pk-buy]', host);
    var priceNow = $('[data-pk-total]', host);
    var priceWas = $('[data-pk-compare]', host);
    var priceUnit = $('[data-pk-unit]', host);
    var saveOut = $('[data-pk-save]', host);
    var atc = $('[data-pk-atc]', host);

    var sheet = $('[data-pk-sheet]', host);
    var sheetImg = $('[data-pk-sheet-img]', sheet);
    var sheetIndex = $('[data-pk-sheet-index]', sheet);
    var sheetTotal = $('[data-pk-sheet-total]', sheet);
    var sheetSizeValue = $('[data-pk-sheet-size-value]', sheet);
    var sheetColourValue = $('[data-pk-sheet-colour-value]', sheet);
    var sheetSizes = $$('[data-pk-sheet-sizes] input', sheet);
    var sheetColours = $$('[data-pk-sheet-colours] input', sheet);
    var sheetConfirm = $('[data-pk-sheet-confirm]', sheet);

    /* the section's own pieces we cooperate with */
    var vuoriBuy = $('.pdp-v__buy', root);
    var stickyForm = $('form[data-pdp-form-sticky]', root);
    var stickyLabel = $('[data-pdp-atc-label-sticky]', root);
    var priceCur = $('[data-price-current]', root);
    var priceCmp = $('[data-price-compare]', root);
    var priceBox = $('[data-pdp-price] .price', root) || $('[data-pdp-price]', root);
    var status = $('[data-pdp-status]', root);

    var byName = {};
    cfg.colors.forEach(function (c) { byName[c.name] = c; });
    var tierByQty = {};
    cfg.tiers.forEach(function (t) { tierByQty[t.qty] = t; });
    var presetById = {};
    cfg.presets.forEach(function (p) { presetById[p.id] = p; });

    /* --------------------------------------------------------------- state */
    var state = {
      qty: 1,
      preset: null,   /* preset id, 'custom', or null in Single mode          */
      slots: [],      /* [{colour, size|null, sizeLocked}|null], length = qty  */
      editing: -1,
      sheetColour: null,
      sheetSize: null,
      busy: false
    };

    /* ------------------------------------------------------------- helpers */
    function vuori() { return root.__pdpVuori && root.__pdpVuori.variants; }
    function topSize() { var v = vuori(); return (v && v.state.size) || null; }
    function topColour() { var v = vuori(); return (v && v.state.colour) || null; }

    function variantFor(colour, size) {
      for (var i = 0; i < variants.length; i++) {
        var v = variants[i];
        if (v.options[colourPos - 1] === colour && v.options[sizePos - 1] === size) return v;
      }
      return null;
    }
    function colourHasStock(colour, size) {
      if (!size) return variants.some(function (v) { return v.options[colourPos - 1] === colour && v.available; });
      var v = variantFor(colour, size);
      return !!(v && v.available);
    }
    function sizeHasStock(size, colour) {
      if (!colour) return variants.some(function (v) { return v.options[sizePos - 1] === size && v.available; });
      var v = variantFor(colour, size);
      return !!(v && v.available);
    }

    function setTopSize(full) {
      var inp = $('[data-pdp-sizes] input[value="' + cssEscape(full) + '"]', root);
      if (!inp || inp.checked) return;
      inp.checked = true;
      inp.dispatchEvent(new Event('change', { bubbles: true }));
    }
    function setTopColour(name) {
      var inp = $('[data-pdp-swatches] input[value="' + cssEscape(name) + '"]', root);
      if (!inp || inp.checked) return;
      inp.checked = true;
      inp.dispatchEvent(new Event('change', { bubbles: true }));
    }
    function announce(msg) {
      if (!status) return;
      status.textContent = '';
      window.setTimeout(function () { status.textContent = msg; }, 30);
    }

    function complete(s) { return !!(s && s.colour && s.size); }
    function filledCount() { return state.slots.filter(complete).length; }
    function isPack() { return state.qty > 1; }
    function currentTier() { return tierByQty[state.qty] || null; }
    function packVariantId() {
      var t = currentTier(); var sz = topSize();
      if (!t || !sz || !t.bySize[sz]) return null;
      return t.bySize[sz].id;
    }
    /* the top card's size flows into every slot that is not individually locked */
    function syncSlotSizes() {
      var sz = topSize();
      if (!sz) return;
      state.slots.forEach(function (s) { if (s && !s.sizeLocked) s.size = sz; });
    }

    /* --------------------------------------------------------- card moving */
    var srcSize = $('[data-pdp-size]', root);
    var srcSwatches = $('[data-pdp-swatches]', root);
    if (srcSize && sizeBody) sizeBody.appendChild(srcSize);
    if (srcSwatches && colourBody) colourBody.appendChild(srcSwatches);

    /* ------------------------------------------------------------ accordion */
    cards.forEach(function (card) {
      card.addEventListener('toggle', function () {
        if (card.open) cards.forEach(function (o) { if (o !== card) o.open = false; });
        var act = $('.pk__act', card);
        if (act) act.textContent = card.open ? 'Done' : 'Edit';
      });
    });

    /* ------------------------------------------------------------- rendering */
    /* Preset tiles show the pack's actual colours as flat chips. Hex, not the
       variant photo: at 17px a full-length model shot is unreadable mush, while
       the hex reads instantly as "this pack is black, green, brown". */
    function renderPresetMedia() {
      cfg.presets.forEach(function (p) {
        var slot = $('[data-pk-preset-media="' + cssEscape(p.id) + '"]', host);
        if (!slot) return;
        slot.textContent = '';
        if (p.imageUrl) {
          var img = document.createElement('img');
          img.src = p.imageUrl; img.alt = ''; img.loading = 'lazy'; img.decoding = 'async';
          slot.appendChild(img);
          return;
        }
        var chips = document.createElement('span');
        chips.className = 'pk__chips';
        var n = isPack() ? state.qty : 4;
        for (var i = 0; i < n; i++) {
          var name = p.colors[i % p.colors.length];
          var c = byName[name] || {};
          var dot = document.createElement('span');
          dot.className = 'pk__chip';
          dot.title = name;
          dot.style.backgroundColor = c.hex || '#DDD';
          chips.appendChild(dot);
        }
        slot.appendChild(chips);
      });
    }

    function renderSlots() {
      if (!slotsWrap) return;
      slotsWrap.textContent = '';
      slotsWrap.style.setProperty('--pk-cols', String(Math.min(state.qty, 4)));
      for (var i = 0; i < state.qty; i++) {
        var s = state.slots[i];
        var btn = document.createElement('button');
        btn.type = 'button';
        btn.className = 'pk__slot' + (s && s.colour ? '' : ' pk__slot--empty');
        btn.setAttribute('data-pk-slot', String(i));
        if (s && s.colour) {
          var c = byName[s.colour] || {};
          var media = document.createElement('span');
          media.className = 'pk__slot-media';
          if (c.img) media.style.backgroundImage = 'url(' + c.img + ')';
          else if (c.hex) media.style.backgroundColor = c.hex;
          var name = document.createElement('span');
          name.className = 'pk__slot-name';
          name.textContent = s.colour;
          var size = document.createElement('span');
          size.className = 'pk__slot-size' + (s.size ? '' : ' pk__slot-size--todo');
          size.textContent = s.size ? shortSize(s.size) : 'Pick size';
          btn.appendChild(media); btn.appendChild(name); btn.appendChild(size);
          btn.setAttribute('aria-label', 'Item ' + (i + 1) + ': ' + s.colour + (s.size ? ', ' + s.size : ', size not chosen') + '. Edit');
        } else {
          var plus = document.createElement('span');
          plus.className = 'pk__slot-plus';
          plus.setAttribute('aria-hidden', 'true');
          plus.textContent = '+';
          btn.appendChild(plus);
          btn.setAttribute('aria-label', 'Choose item ' + (i + 1) + ' of ' + state.qty);
        }
        slotsWrap.appendChild(btn);
      }
      if (countOut) countOut.textContent = filledCount() + ' / ' + state.qty;
    }

    function colourNames() {
      return state.slots.filter(function (s) { return s && s.colour; }).map(function (s) { return s.colour; });
    }

    function renderColourLine() {
      if (!coloursLine) return;
      var names = colourNames();
      var uniq = names.filter(function (n, i) { return names.indexOf(n) === i; });
      if (!uniq.length) {
        coloursLine.textContent = 'None chosen yet';
        if (coloursMore) coloursMore.hidden = true;
        return;
      }
      var expanded = coloursMore && coloursMore.getAttribute('aria-expanded') === 'true';
      if (expanded || uniq.length <= 2) {
        coloursLine.textContent = uniq.join(', ');
        if (coloursMore) {
          coloursMore.hidden = uniq.length <= 2;
          if (!coloursMore.hidden) coloursMore.textContent = 'Show less';
        }
      } else {
        coloursLine.textContent = uniq.slice(0, 2).join(', ');
        if (coloursMore) {
          coloursMore.hidden = false;
          coloursMore.textContent = '+ ' + (uniq.length - 2) + ' More';
        }
      }
    }

    function summaryColourText() {
      if (!isPack()) return topColour() || 'Choose a colour';
      var names = colourNames();
      if (!names.length) return 'Choose your colours';
      var uniq = names.filter(function (n, i) { return names.indexOf(n) === i; });
      var head = uniq.slice(0, 3).join(', ');
      return uniq.length > 3 ? head + ' +' + (uniq.length - 3) : head;
    }

    function renderPrice() {
      var t = currentTier();
      if (!isPack() || !t) return;
      var save = t.compareAt - t.price;
      if (priceNow) priceNow.textContent = money(t.price);
      if (priceWas) { priceWas.textContent = money(t.compareAt); priceWas.hidden = save <= 0; }
      if (priceUnit) priceUnit.textContent = money(Math.round(t.price / t.qty)) + '/item';
      if (saveOut) {
        saveOut.hidden = save <= 0;
        if (save > 0) saveOut.textContent = 'You save ' + money(save) + ' (' + Math.round((save / t.compareAt) * 100) + '%)';
      }
      /* last write wins over pdp-vuori's render(), which fired just before us */
      if (priceCur) setText(priceCur, money(t.price));
      if (priceCmp) { priceCmp.hidden = save <= 0; if (save > 0) setText(priceCmp, money(t.compareAt)); }
      if (priceBox && priceBox.classList) priceBox.classList.toggle('price--on-sale', save > 0);
    }

    function atcLabel() {
      if (state.busy) return atc.dataset.labelAdding;
      if (colourNames().length < state.qty) return atc.dataset.labelFill;
      if (!topSize()) return atc.dataset.labelSize;
      if (filledCount() < state.qty) return atc.dataset.labelFill;
      return atc.dataset.labelAdd;
    }

    function renderBuy() {
      if (buy) buy.hidden = !isPack();
      if (vuoriBuy) vuoriBuy.hidden = isPack();
      if (!isPack()) return;
      var ready = !!topSize() && filledCount() === state.qty && !!packVariantId();
      if (atc) {
        atc.textContent = atcLabel();
        atc.dataset.pkState = ready ? 'ready' : 'blocked';
        atc.setAttribute('aria-busy', state.busy ? 'true' : 'false');
      }
      if (stickyLabel) stickyLabel.textContent = atcLabel();
    }

    function renderSummaries() {
      var t = currentTier();
      if (qtyOut) qtyOut.textContent = String(state.qty);
      if (tierLabel) tierLabel.textContent = isPack() && t ? t.label : ((cfg.single && cfg.single.label) || 'Single');
      if (coloursSummary) coloursSummary.textContent = summaryColourText();
      if (sizeValue) sizeValue.textContent = topSize() ? shortSize(topSize()) : 'Select';
      if (summaryMedia) {
        var img = summaryMedia.querySelector('img');
        var src = (isPack() && t && t.image) ? t.image : cfg.packSummaryImage;
        if (img && src && img.getAttribute('src') !== src) img.setAttribute('src', src);
      }
      if (packOnly) packOnly.hidden = !isPack();
      if (singleWrap) singleWrap.hidden = isPack();
    }

    function render() {
      renderSummaries();
      if (isPack()) { renderPresetMedia(); renderSlots(); renderColourLine(); renderPrice(); }
      renderBuy();
      host.dataset.pkMode = isPack() ? 'pack' : 'single';
    }

    /* ------------------------------------------------------- tier + presets */
    /* hard: replace every slot (the shopper clicked the tile).
       soft: only fill slots that have no colour yet (the tier grew). */
    function fillFromPreset(id, hard) {
      var p = presetById[id];
      if (!p) return;
      var sz = topSize();
      for (var i = 0; i < state.qty; i++) {
        if (!hard && state.slots[i] && state.slots[i].colour) continue;
        state.slots[i] = { colour: p.colors[i % p.colors.length], size: sz, sizeLocked: false };
      }
      if (hard && p.colors[0]) setTopColour(p.colors[0]);
    }

    function markPreset(id) {
      state.preset = id;
      $$('[data-pk-preset-wrap]', host).forEach(function (w) {
        w.classList.toggle('is-active', w.getAttribute('data-pk-preset-wrap') === id);
      });
    }

    function applyPreset(id, openFirst) {
      markPreset(id);
      if (id === 'custom') {
        state.slots = new Array(state.qty).fill(null);
      } else {
        fillFromPreset(id, true);
      }
      render();
      if (openFirst) openSheet(0);
    }

    function setQty(qty) {
      var was = state.qty;
      state.qty = qty;
      tierInputs.forEach(function (i) { i.checked = parseInt(i.dataset.pkTier, 10) === qty; });

      if (qty === 1) {
        state.slots = [];
        markPreset(null);
        render();
        /* hand the button and price back to pdp-vuori in one pass */
        var v = vuori(); if (v && was > 1) v.render();
        return;
      }

      var next = [];
      for (var i = 0; i < qty; i++) next.push(state.slots[i] || null);
      state.slots = next;

      if (!state.preset) markPreset((cfg.presets[0] && cfg.presets[0].id) || 'custom');
      if (state.preset && state.preset !== 'custom') fillFromPreset(state.preset, false);
      syncSlotSizes();
      render();
    }

    tierInputs.forEach(function (inp) {
      inp.addEventListener('change', function () {
        if (!inp.checked) return;
        setQty(parseInt(inp.dataset.pkTier, 10) || 1);
      });
    });

    host.addEventListener('click', function (e) {
      var pick = e.target.closest('[data-pk-preset]');
      if (pick) {
        var id = pick.getAttribute('data-pk-preset');
        applyPreset(id, id === 'custom');
        return;
      }
      var edit = e.target.closest('[data-pk-preset-edit]');
      if (edit) { applyPreset(edit.getAttribute('data-pk-preset-edit'), true); return; }
      var slot = e.target.closest('[data-pk-slot]');
      if (slot) { openSheet(parseInt(slot.getAttribute('data-pk-slot'), 10)); return; }
      if (coloursMore && e.target.closest('[data-pk-colors-more]')) {
        var open = coloursMore.getAttribute('aria-expanded') === 'true';
        coloursMore.setAttribute('aria-expanded', open ? 'false' : 'true');
        renderColourLine();
      }
    });

    /* ---------------------------------------------------------------- sheet */
    function renderSheetAvailability() {
      sheetSizes.forEach(function (inp) {
        var ok = sizeHasStock(inp.value, state.sheetColour);
        inp.setAttribute('aria-disabled', ok ? 'false' : 'true');
        var lab = $('label[for="' + cssEscape(inp.id) + '"]', sheet);
        if (lab) lab.setAttribute('data-unavailable', ok ? 'false' : 'true');
        inp.checked = inp.value === state.sheetSize;
      });
      sheetColours.forEach(function (inp) {
        var ok = colourHasStock(inp.value, state.sheetSize);
        inp.setAttribute('aria-disabled', ok ? 'false' : 'true');
        inp.checked = inp.value === state.sheetColour;
      });
      if (sheetSizeValue) sheetSizeValue.textContent = state.sheetSize || 'Choose a size.';
      if (sheetColourValue) sheetColourValue.textContent = state.sheetColour || 'Choose a colour.';
      /* Always show a garment, never the white catalogue hero: the slot's own
         colour if it has one, else whatever the gallery is currently showing,
         else the first colour. Liquid seeds the tag with the hero because it
         cannot know any of those. */
      if (sheetImg) {
        var c = byName[state.sheetColour] || byName[topColour()] || cfg.colors[0];
        if (c && c.img) sheetImg.setAttribute('src', c.img);
      }
      var d = sheetConfirm.dataset;
      var label = !state.sheetColour ? d.labelColour : (!state.sheetSize ? d.labelSize : d.labelAdd);
      sheetConfirm.textContent = label;
      sheetConfirm.dataset.pkState = (state.sheetSize && state.sheetColour) ? 'ready' : 'blocked';
    }

    function openSheet(index) {
      if (index < 0 || index >= state.qty) return;
      state.editing = index;
      var existing = state.slots[index];
      state.sheetColour = existing ? existing.colour : null;
      state.sheetSize = (existing && existing.size) || topSize();
      if (sheetIndex) sheetIndex.textContent = String(index + 1);
      if (sheetTotal) sheetTotal.textContent = String(state.qty);
      renderSheetAvailability();
      if (typeof sheet.showModal === 'function' && !sheet.open) sheet.showModal();
    }
    function closeSheet() { if (sheet.open) sheet.close(); }

    sheetSizes.forEach(function (inp) {
      inp.addEventListener('change', function () { if (inp.checked) { state.sheetSize = inp.value; renderSheetAvailability(); } });
    });
    sheetColours.forEach(function (inp) {
      inp.addEventListener('change', function () { if (inp.checked) { state.sheetColour = inp.value; renderSheetAvailability(); } });
    });
    $$('[data-pk-sheet-close]', sheet).forEach(function (b) { b.addEventListener('click', closeSheet); });
    /* a click on the dialog element itself is the backdrop; the panel eats its own */
    sheet.addEventListener('click', function (e) { if (e.target === sheet) closeSheet(); });

    sheetConfirm.addEventListener('click', function () {
      if (!state.sheetSize || !state.sheetColour) return;
      var top = topSize();
      state.slots[state.editing] = {
        colour: state.sheetColour,
        size: state.sheetSize,
        sizeLocked: !!(top && state.sheetSize !== top)
      };
      /* the first pick also seeds the pack's size, so nobody is asked twice */
      if (!top) setTopSize(state.sheetSize);
      if (state.editing === 0) setTopColour(state.sheetColour);
      if (state.preset !== 'custom') markPreset(state.preset || 'custom');
      closeSheet();
      render();
      var next = -1;
      for (var i = 0; i < state.qty; i++) { if (!complete(state.slots[i])) { next = i; break; } }
      if (next > -1) window.setTimeout(function () { openSheet(next); }, 240);
    });

    /* ------------------------------------------------------------------ add */
    function properties() {
      var t = currentTier();
      var props = {
        'Pack': t.label,
        '_pack_qty': String(state.qty),
        '_pack_preset': state.preset || 'custom',
        '_pack_parent': root.dataset.productHandle || '',
        '_cart_source': 'PDP Pack Builder'
      };
      var ids = [];
      state.slots.forEach(function (s, i) {
        props['Item ' + (i + 1)] = s.colour + ' — ' + s.size;
        var v = variantFor(s.colour, s.size);
        ids.push(v ? v.id : '');
      });
      props['_pack_items'] = ids.join('|');
      return props;
    }

    function openCard(key) {
      cards.forEach(function (c) { c.open = c.getAttribute('data-pk-card') === key; });
    }

    function addPack() {
      if (state.busy) return;
      if (colourNames().length < state.qty) {
        announce('Please choose all ' + state.qty + ' colours.');
        openCard('pack');
        for (var i = 0; i < state.qty; i++) { if (!(state.slots[i] && state.slots[i].colour)) { openSheet(i); return; } }
        return;
      }
      if (!topSize()) { announce('Please select a size.'); openCard('size'); return; }
      if (filledCount() < state.qty) {
        announce('Please finish every item in the pack.');
        openCard('pack');
        for (var j = 0; j < state.qty; j++) { if (!complete(state.slots[j])) { openSheet(j); return; } }
        return;
      }
      var id = packVariantId();
      if (!id) { announce('That pack size is unavailable.'); return; }
      var cart = window.MasterTheme && window.MasterTheme.cart;
      if (!cart || typeof cart.add !== 'function') return;
      state.busy = true; renderBuy();
      cart.add({ id: id, quantity: 1, properties: properties() })
        .then(function () { announce('Added to bag.'); })
        .catch(function () { /* theme Toast already surfaced cart:error */ })
        .then(function () { state.busy = false; renderBuy(); });
    }

    if (atc) atc.addEventListener('click', addPack);

    /* Sticky bar: capture phase + stopImmediatePropagation is what keeps
       pdp-vuori's own bubble-phase submit handler from ALSO adding the base
       variant. Only in pack mode; in Single mode it is left completely alone. */
    if (stickyForm) {
      stickyForm.addEventListener('submit', function (e) {
        if (!isPack()) return;
        e.preventDefault();
        e.stopImmediatePropagation();
        addPack();
      }, true);
    }

    /* --------------------------------------------------- sync with pdp-vuori */
    /* fires at the END of its render(), so anything written here wins */
    root.addEventListener('variant:change', function () {
      if (isPack()) {
        syncSlotSizes();
        renderSlots();
        renderColourLine();
        renderPrice();
      }
      renderSummaries();
      renderBuy();
    });

    /* ---------------------------------------------------------------- start */
    var initial = 1;
    cfg.tiers.forEach(function (t) { if (t['default']) initial = t.qty; });
    host.setAttribute('data-ready', '');
    setQty(initial);
    /* Collapsed by default, exactly like True Classic: the shopper sees the
       summary rows and opens the one they want. */
    cards.forEach(function (c) { c.open = false; });

    host.__pdpPack = { state: state, render: render, openSheet: openSheet, setQty: setQty };
  }

  function init() { $$('[data-pdp-pack]').forEach(boot); }

  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init);
  else init();
  document.addEventListener('shopify:section:load', init);

  window.PdpPack = { init: init };
})();
