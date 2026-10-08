"""Fourth batch: behaviour (audit/behaviour/FINDINGS.md) + the entrance animations the tiers / tiles / popup audits
found, applied to clx-pack.next.liquid. Same contract: every (old, new) must match exactly once."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import patch_v3 as P

P.E.clear()
edit = P.edit

# ------------------------------------------------------------------ revert: TC re-bounces on EVERY re-entry (cp 50-62)
edit("beh", "CTA bounce: TC re-adds it every time the header scrolls back in (verified in TCustomPack source)",
"""  /* TC bounces the CTA twice the first time it scrolls into view */
  (function () {
    var cta = $('[data-pk-cta]');
    if (!cta || typeof IntersectionObserver === 'undefined') return;
    new IntersectionObserver(function (entries, obs) {
      entries.forEach(function (en) {
        if (!en.isIntersecting) return;
        en.target.classList.add('is-visible'); obs.unobserve(en.target);
      });
    }, { threshold: 0.5 }).observe(cta);
  }());""",
"""  /* TC bounces the CTA twice (1.5s delay) every time it scrolls back into view - TCustomPack re-adds the class */
  (function () {
    var cta = $('[data-pk-cta]');
    if (!cta || typeof IntersectionObserver === 'undefined') return;
    new IntersectionObserver(function (entries) {
      entries.forEach(function (en) {
        if (!en.isIntersecting) { en.target.classList.remove('is-visible'); return; }
        en.target.classList.remove('is-visible'); void en.target.offsetWidth; en.target.classList.add('is-visible');
      });
    }, { threshold: 0.5 }).observe(cta);
  }());""")

# ------------------------------------------------------------------ F1: button states
edit("beh", "F1 renderAtc: out-of-stock count, soft-disabled 'Select A Size'",
"""  var renderAtc = function () {
    var btn = $('[data-pk-atc]'), label = 'Add To Cart', disabled = false;
    if (S.mode === 'bundle' && !bundleComplete()) { label = 'Choose ' + NOUN.charAt(0).toUpperCase() + NOUN.slice(1) + ' Sizes'; disabled = true; }
    else if (!mainSize() && S.mode !== 'bundle') { label = 'Select A Size'; disabled = true; }   /* TC: disabled, opacity .5 */
    else {
      var items = currentItems(), sold = items.some(function (it) { return it.size && !buyable(it.colour, it.len, it.size); });
      if (sold) { label = 'Sold Out'; disabled = true; }
    }
    btn.textContent = label;
    btn.disabled = disabled;""",
"""  var renderAtc = function () {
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
    if (soft) btn.setAttribute('aria-disabled', 'true'); else btn.removeAttribute('aria-disabled');""")

edit("beh", "F1 shakeSize helper (TC ProductForm highlight-me)",
"""  /* --------------------------------------------------------- colour data */""",
"""  /* TC ProductForm: a click on the disabled submit with no size checked adds variant-selects.highlight-me for 500ms
     (.3s horizontal-shake) and does nothing else - no toast, no scroll, no submit */
  var shakeTimer = null;
  var shakeSize = function () {
    var lbl = document.getElementById('pdp-size-label-' + SID), blk = lbl && lbl.closest('.pdp-size-option-block');
    if (!blk) return;
    blk.classList.remove('clx-pk-highlight'); void blk.offsetWidth; blk.classList.add('clx-pk-highlight');
    clearTimeout(shakeTimer); shakeTimer = setTimeout(function () { blk.classList.remove('clx-pk-highlight'); }, 500);
  };

  /* --------------------------------------------------------- colour data */""")

edit("beh", "F1 clicks on a disabled / soft-disabled button shake the size picker, never submit",
"""    var atc = t.closest('[data-pk-atc]');
    if (atc) {
      sync();""",
"""    var buyRow = $('.clx-pk__buy'), atcBtn = $('[data-pk-atc]');
    if ((t === buyRow || t.closest('[data-pk-atc]')) && (atcBtn.disabled || atcBtn.getAttribute('aria-disabled') === 'true')) {
      if (!mainSize()) shakeSize();
      return;
    }
    var atc = t.closest('[data-pk-atc]');
    if (atc) {
      sync();""")

edit("beh", "F1 CSS: soft-disabled look + TC's horizontal-shake on the size block",
"""  .clx-pk__atc:hover { background: #323232; }
  .clx-pk__atc:disabled { opacity: .5; pointer-events: none; }""",
"""  .clx-pk__atc:hover { background: #323232; }
  .clx-pk__atc:disabled { opacity: .5; pointer-events: none; }
  .clx-pk__atc[aria-disabled="true"], .clx-pk__atc[aria-disabled="true"]:hover { opacity: .5; background: var(--clx-ink); cursor: default; }
  /* TC authored: .highlight-me { animation: .3s ease horizontal-shake } on the size picker */
  @keyframes clx-size-shake { 0%, 100% { transform: translateX(0); } 25% { transform: translateX(5px); } 50% { transform: translateX(-5px); } 75% { transform: translateX(5px); } }
  .pdp-size-option-block.clx-pk-highlight { animation: clx-size-shake .3s ease; }
  /* TC syncMainSizeFromBundle: mixed bundle sizes -> "Mixed Sizes", no size highlighted */
  .pdp-size-option-block.clx-pk-mixed .pdp-size-btn.active, .pdp-size-option-block.clx-pk-mixed .pdp-option-selector.active { border-color: #ddd !important; box-shadow: none !important; }""")

# ------------------------------------------------------------------ F2: "Mixed Sizes"
edit("beh", "F2 syncMainFromBundle (TC ProductInfo.syncMainSizeFromBundle)",
"""  /* ---------------------------------------------------------- the popup */""",
"""  /* TC ProductInfo.syncMainSizeFromBundle: over the FILLED slots, one shared size (all sized) -> that size in the main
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

  /* ---------------------------------------------------------- the popup */""")

edit("beh", "F2 render(): sync the main picker after the button",
"""    renderPrice();
    renderAtc();
    sync();
  };""",
"""    renderPrice();
    renderAtc();
    syncMainFromBundle();
    rove($('[data-pk-swatches]')); rove($('[data-pk-tiles]'));
    sync();
  };""")

# ------------------------------------------------------------------ F3: reveal + keep sizes
edit("beh", "F3 Customize / Custom Pack scroll the bundle to centre; re-customize keeps slot sizes",
"""  var customizePreset = function (id) {
    var p = presetById(id); if (!p) return;
    S.preset = id; S.mode = 'bundle';
    var len = mainLength(), size = mainSize();
    S.sel = cycle(p.colours, S.qty).map(function (c) { return { colour: c, len: len, size: size }; });
    render();
  };
  var buildOwn = function () { S.mode = 'bundle'; S.sel = []; render(); };""",
"""  /* TC revealTCustomPack / revealTCustomPackEmpty: wrapper.scrollIntoView({ behavior: 'smooth', block: 'center' }) */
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
  var buildOwn = function () { S.mode = 'bundle'; S.sel = []; render(); revealBundle(); };""")

# ------------------------------------------------------------------ F4: free-shipping basis counts the units (BXGY-aware)
edit("beh", "F4 ships-free basis = what the cart will charge for the chosen quantity",
"""    var basis = S.promo ? t.code : t.total, sf = $('[data-pk-shipfree]'), free = basis >= SHIP_MIN;""",
"""    /* the row stays per item (TC), but the badge must be true for the cart: N singles are priced by the BXGY
       (every 3rd free), and the code comes off afterwards - Shopify tests the threshold on the discounted subtotal */
    var units = S.qty === 1 ? (parseInt($('[data-pk-qtyselect]').value, 10) || 1) : 1;
    var cartTotal = units > 1 ? t.unit * (units - Math.floor(units / 3)) : t.total;
    var basis = S.promo ? afterCode(cartTotal) : cartTotal, sf = $('[data-pk-shipfree]'), free = basis >= SHIP_MIN;""")

# ------------------------------------------------------------------ F6: keep "Hide" across tile changes
edit("beh", "F6 TC keeps 'Hide' across tile changes (collapses only when leaving the bundle)",
"""  var choosePreset = function (id) {
    S.mode = 'preset'; S.preset = id; S.colorsOpen = false;""",
"""  var choosePreset = function (id) {
    var tile = ROOT.querySelector('[data-pk-preset="' + id + '"]');
    if (tile && tile.getAttribute('aria-disabled') === 'true') return;   /* sold out at this size (TC: disabled radio) */
    if (S.mode === 'bundle') S.colorsOpen = false;   /* TC setupToggleColors keeps an existing "Hide" */
    S.mode = 'preset'; S.preset = id;""")

# ------------------------------------------------------------------ F8: keyboard + ARIA
edit("beh", "F8 swatch row is a radiogroup",
"""    <div class="clx-pk__swatches" data-pk-swatches data-limit="9"></div>""",
"""    <div class="clx-pk__swatches" data-pk-swatches data-limit="9" role="radiogroup" aria-label="Color"></div>""")
edit("beh", "F8 popup swatch row is a radiogroup",
"""        <div class="clx-pk__swatches clx-pk-sheet__swatches" data-pk-sheet-swatches data-limit="9"></div>""",
"""        <div class="clx-pk__swatches clx-pk-sheet__swatches" data-pk-sheet-swatches data-limit="9" role="radiogroup" aria-label="Color"></div>""")
edit("beh", "F8 'More' carries aria-expanded",
"""    if (names.length > limit) html += '<button type="button" class="clx-pk__more" data-pk-more>' + (allOpen ? 'Less' : 'More') + '</button>';""",
"""    if (names.length > limit) html += '<button type="button" class="clx-pk__more" data-pk-more aria-expanded="' + (allOpen ? 'true' : 'false') + '">' + (allOpen ? 'Less' : 'More') + '</button>';""")
edit("beh", "F8 roving tabindex helper (TC: one tab stop per native radio group)",
"""  var swatchHtml = function (name, checked, off, hiddenByLimit) {""",
"""  /* TC's tiles, swatches and size chips are native radio groups: one tab stop per group, arrows move + select */
  var rove = function (box) {
    if (!box) return;
    var items = Array.prototype.filter.call(box.querySelectorAll('[role="radio"]'), function (el) { return !el.hasAttribute('data-pk-byo'); });
    if (!items.length) return;
    var on = items.filter(function (el) { return el.getAttribute('aria-checked') === 'true'; })[0] || items[0];
    items.forEach(function (el) { el.setAttribute('tabindex', el === on ? '0' : '-1'); });
  };

  var swatchHtml = function (name, checked, off, hiddenByLimit) {""")
edit("beh", "F8 popup groups rove too",
"""    var ready = !!(sh.colour && sh.size && buyable(sh.colour, sh.len, sh.size));
    var c = $o('[data-pk-confirm]');""",
"""    rove($o('[data-pk-lens]')); rove($o('[data-pk-sizes]')); rove($o('[data-pk-sheet-swatches]'));
    var ready = !!(sh.colour && sh.size && buyable(sh.colour, sh.len, sh.size));
    var c = $o('[data-pk-confirm]');""")
edit("beh", "F8 arrow keys move + select inside each radio group",
"""  ROOT.addEventListener('keydown', function (e) {
    if ((e.key === 'Enter' || e.key === ' ') && e.target.matches('[role="radio"][tabindex]')) { e.preventDefault(); e.target.click(); }
  });""",
"""  ROOT.addEventListener('keydown', function (e) {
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
    var sel = key ? '[' + key + '="' + String(next.getAttribute(key)).replace(/"/g, '\\\\"') + '"]' : null;
    var scope = group.closest('.clx-pk-sheet') ? OV : ROOT;
    e.preventDefault();
    next.click();
    setTimeout(function () { var again = sel && scope.querySelector(sel); (again || next).focus(); }, 80);
  };
  ROOT.addEventListener('keydown', arrowNav);
  OV.addEventListener('keydown', arrowNav);""")

# ------------------------------------------------------------------ F10: sold-out packs
edit("beh", "F10 tiles: unavailable at the chosen size -> struck, Customize inert (TC updateProductAvailableState)",
"""      var extra = i >= 3;
      var checked = S.mode !== 'single' && S.mode !== 'bundle' && S.preset === p.id;""",
"""      var extra = i >= 3;
      var checked = S.mode !== 'single' && S.mode !== 'bundle' && S.preset === p.id;
      var off = !!mainSize() && p.colours.some(function (c) { return !buyable(c, mainLength(), mainSize()); });""")
edit("beh", "F10 tile markup carries the state",
"""      html += '<div class="clx-pk__tile' + (extra ? ' is-extra' : '') + '">'
            + (p.badge ? '<pk-t class="clx-pk__badge"><pk-t aria-hidden="true">&#x1F525;</pk-t>' + esc(p.badge) + '</pk-t>' : '')
            + '<div class="clx-pk__tile-btn" role="radio" tabindex="0" aria-checked="' + (checked ? 'true' : 'false') + '" aria-label="' + esc(S.qty + '-Pack: ' + cycle(p.colours, S.qty).join(', ')) + '" data-pk-preset="' + p.id + '">'""",
"""      html += '<div class="clx-pk__tile' + (extra ? ' is-extra' : '') + (off ? ' is-off' : '') + '">'
            + (p.badge ? '<pk-t class="clx-pk__badge"><pk-t aria-hidden="true">&#x1F525;</pk-t>' + esc(p.badge) + '</pk-t>' : '')
            + '<div class="clx-pk__tile-btn" role="radio" tabindex="0" aria-checked="' + (checked ? 'true' : 'false') + '"' + (off ? ' aria-disabled="true"' : '') + ' aria-label="' + esc(S.qty + '-Pack: ' + cycle(p.colours, S.qty).join(', ')) + '" data-pk-preset="' + p.id + '">'""")
edit("beh", "F10 a selected pack that sold out at the size switches to the editor, pre-filled (TC updateFormState)",
"""  var render = function (opts) {
    opts = opts || {};""",
"""  var render = function (opts) {
    opts = opts || {};
    if (S.mode === 'preset' && mainSize() && presetById(S.preset) && currentItems().some(function (it) { return !buyable(it.colour, it.len, it.size); })) { customizePreset(S.preset, true); return; }""")
edit("beh", "F10 CSS: TC's strikethrough tile",
"""  .clx-pk__tile-btn.is-custom { background: linear-gradient(90deg, #e1e1e0, #d7d7d7); container-type: inline-size; }""",
"""  .clx-pk__tile-btn.is-custom { background: linear-gradient(90deg, #e1e1e0, #d7d7d7); container-type: inline-size; }
  /* TC: a pack unavailable at the chosen size - image .5, a white X over the middle 50%, Customize .5 and inert */
  .clx-pk__tile.is-off .clx-pk__tile-media { opacity: .5; }
  .clx-pk__tile.is-off .clx-pk__tile-btn { cursor: default; }
  .clx-pk__tile.is-off .clx-pk__tile-btn::after {
    content: ""; position: absolute; top: 50%; left: 50%; z-index: 1; width: 50%; aspect-ratio: 1 / 1; transform: translate(-50%, -50%); pointer-events: none;
    background: linear-gradient(45deg, transparent calc(50% - 1px), #fff calc(50% - 1px), #fff calc(50% + 1px), transparent calc(50% + 1px)),
                linear-gradient(-45deg, transparent calc(50% - 1px), #fff calc(50% - 1px), #fff calc(50% + 1px), transparent calc(50% + 1px));
  }
  .clx-pk__tile.is-off .clx-pk__tile-edit { opacity: .5; pointer-events: none; }""")

# ------------------------------------------------------------------ F12: the tier in the URL
edit("beh", "F12 the tier rides in the URL (?pack=3|6) so a shared or ad link opens the pack",
"""      if (S.mode === 'preset') { var p = presetById(S.preset); if (p) pushMain(CA + 1, p.colours[0]); }
    }
    render();
  };""",
"""      if (S.mode === 'preset') { var p = presetById(S.preset); if (p) pushMain(CA + 1, p.colours[0]); }
    }
    /* TC's tiers are separate product URLs; here the tier rides in ?pack= (replaceState: no history entry) */
    try { var u = new URL(location.href); if (q > 1) u.searchParams.set('pack', String(q)); else u.searchParams.delete('pack'); history.replaceState(history.state, '', u.toString()); } catch (e) {}
    render();
  };""")

# ------------------------------------------------------------------ entrance animations (tiers T-09, tiles T-12, popup F16)
edit("beh", "TC anim-slide-up CSS",
"""  /* block rhythm: TC children carry 20px (--pdp-ui-gap), and the bundle, price,""",
"""  /* TC's .anim-slide-up on its buy-box blocks (tiers, colours, bundle, price row): rise 40px and fade in over .6s the
     first time each one scrolls into view; the tiers wait 500ms on desktop (data-animate-delay). The class is added from
     JS only, so nothing is ever hidden without the observer that reveals it. */
  @media (prefers-reduced-motion: no-preference) {
    .clx-pk-anim { opacity: 0; transform: translateY(40px); transition: opacity .6s, transform .6s; }
    .clx-pk-anim.is-visible { opacity: 1; transform: none; }
  }

  /* block rhythm: TC children carry 20px (--pdp-ui-gap), and the bundle, price,""")
edit("beh", "TC anim-slide-up JS + boot ?pack=",
"""  render();
  });
}());
</script>""",
"""  (function () {
    if (typeof IntersectionObserver === 'undefined' || (window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches)) return;
    var desk = window.matchMedia && matchMedia('(min-width: 769px)').matches;
    var io = new IntersectionObserver(function (es) {
      es.forEach(function (en) {
        if (!en.isIntersecting) return;
        io.unobserve(en.target);
        var el = en.target;
        setTimeout(function () { el.classList.add('is-visible'); }, desk && el.classList.contains('clx-pk__qty') ? 500 : 0);
      });
    });
    ['.clx-pk__qty', '.clx-pk__colors', '.clx-pk__bundle-inner', '.clx-pk__price-row'].forEach(function (s) {
      var el = $(s); if (el) { el.classList.add('clx-pk-anim'); io.observe(el); }
    });
  }());

  var pq = parseInt(new URLSearchParams(location.search).get('pack'), 10);
  if (pq === 3 || pq === 6) setQty(pq);
  render();
  });
}());
</script>""")

if __name__ == "__main__":
    P.main()
