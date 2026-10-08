"""Second batch: JS + config changes from the tiles / popup / buy audits, applied to clx-pack.next.liquid.
Same contract as patch_v3.py: every (old, new) must match exactly once."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import patch_v3 as P

P.E.clear()
edit = P.edit

# ------------------------------------------------------------------ config: per-tier line-ups + images
edit("js", "config: presets6, custom images, curated defaults per product",
"""      "fallbackImage": {{ pk_p.featured_image | image_url: width: 400 | json }},
      "presets": {{ pk_p.metafields.custom.pack_config.value.presets | default: pk_p.metafields.pack.presets.value | json }}
    }""",
"""      "fallbackImage": {{ pk_p.featured_image | image_url: width: 400 | json }},
      "presets": {{ pk_p.metafields.custom.pack_config.value.presets | default: pk_p.metafields.pack.presets.value | json }},
      "presets6": {{ pk_p.metafields.custom.pack_config.value.presets6 | json }},
      "customImage": {{ pk_p.metafields.custom.pack_config.value.custom_image | json }},
      "customImage6": {{ pk_p.metafields.custom.pack_config.value.custom_image6 | json }},
      {%- comment -%}
        The curated line-up per product, used until custom.pack_config is set: True Classic's tiers are
        separate products, each with its own curated packs (3-Pack: 6 packs, 6-Pack: 5, the 6-Pack Top
        Seller being six DIFFERENT colours). These are the same packs the pack-hero photo kit generates,
        so the photos drop in by adding "image" to each entry in custom.pack_config.
      {%- endcomment -%}
      "defaults": {%- case pk_p.handle -%}
        {%- when 'ultrasculpt-everyday-legging-b2g1f-49-95' -%}
        {"presets": [
          {"colours": ["Black", "Mood Indigo", "Hot Fudge"], "badge": "Top Seller"},
          {"colours": ["Black"]},
          {"colours": ["Black", "Volcanic Ash", "Almond Milk"]},
          {"colours": ["Black", "Carbon", "Deep Woodland Green"]},
          {"colours": ["Black", "Carbon", "Almond Milk"]},
          {"colours": ["Hot Fudge", "Dawn Brown", "Almond Milk"]}],
         "presets6": [
          {"colours": ["Black", "Carbon", "Mood Indigo", "Hot Fudge", "Volcanic Ash", "Almond Milk"], "badge": "Top Seller"},
          {"colours": ["Black", "Black", "Black", "Almond Milk", "Almond Milk", "Almond Milk"]},
          {"colours": ["Black"]},
          {"colours": ["Black", "Black", "Carbon", "Carbon", "Almond Milk", "Almond Milk"]},
          {"colours": ["Chocolate Torte", "Hot Fudge", "Thick Earthy Brown", "Dawn Brown", "Buckskin", "Almond Milk"]}]}
        {%- when 'lamour-ultrasculpt-high-waisted-scrunch-butt-lifting-tummy-control-pocket-shaping-training-leggings' -%}
        {"presets": [
          {"colours": ["Black", "Mood Indigo", "Hot Fudge"], "badge": "Top Seller"},
          {"colours": ["Black"]},
          {"colours": ["Black", "Volcanic Ash", "Blue Flower Gray"]},
          {"colours": ["Black", "Carbon", "Deep Woodland Green"]},
          {"colours": ["Black", "Carbon", "Blue Flower Gray"]},
          {"colours": ["Hot Fudge", "Dawn Brown", "Thick Earthy Brown"]}],
         "presets6": [
          {"colours": ["Black", "Carbon", "Mood Indigo", "Hot Fudge", "Volcanic Ash", "Blue Flower Gray"], "badge": "Top Seller"},
          {"colours": ["Black", "Black", "Black", "Blue Flower Gray", "Blue Flower Gray", "Blue Flower Gray"]},
          {"colours": ["Black"]},
          {"colours": ["Black", "Black", "Carbon", "Carbon", "Volcanic Ash", "Volcanic Ash"]},
          {"colours": ["Hot Fudge", "Hot Fudge", "Thick Earthy Brown", "Thick Earthy Brown", "Dawn Brown", "Dawn Brown"]}]}
        {%- else -%}null
      {%- endcase %}
    }""")

edit("js", "custom brand wordmark stays legible",
"""  .clx-pk__custom-brand { font-size: 5.5cqw; }""",
"""  .clx-pk__custom-brand { font-size: max(6px, 5.5cqw); }""")

# ------------------------------------------------------------------ presets per tier
edit("js", "presets: per-tier line-ups (3-Pack / 6-Pack), images",
"""  var PRESETS = (function () {
    var raw = CFG.presets;
    if (raw && typeof raw === 'string') { try { raw = JSON.parse(raw); } catch (e) { raw = null; } }
    var names = COLOURS.map(function (c) { return c.name; });
    if (Array.isArray(raw) && raw.length) {
      var out = raw.map(function (p, i) {
        var cs = (p.colours || p.colors || []).filter(function (c) { return names.indexOf(c) !== -1; });
        return cs.length ? { id: 'p' + i, colours: cs, badge: p.badge || (i === 0 ? 'Top Seller' : '') } : null;
      }).filter(Boolean);
      if (out.length) return out;
    }
    var C = names, list = [];
    if (C.length >= 3) list.push({ id: 'p0', colours: [C[0], C[1], C[2]], badge: 'Top Seller' });
    else if (C.length) list.push({ id: 'p0', colours: [C[0]], badge: 'Top Seller' });
    if (C.length) list.push({ id: 'p1', colours: [C[0]], badge: '' });
    if (C.length >= 6) list.push({ id: 'p2', colours: [C[3], C[4], C[5]], badge: '' });
    if (C.length >= 9) list.push({ id: 'p3', colours: [C[6], C[7], C[8]], badge: '' });
    if (C.length >= 12) list.push({ id: 'p4', colours: [C[9], C[10], C[11]], badge: '' });
    if (C.length >= 15) list.push({ id: 'p5', colours: [C[12], C[13], C[14]], badge: '' });
    return list;
  }());
  var presetById = function (id) { for (var i = 0; i < PRESETS.length; i++) if (PRESETS[i].id === id) return PRESETS[i]; return null; };""",
"""  /* TC's tiers are separate products, each with its OWN curated line-up (its 6-Pack Top Seller is six different
     colours, not the 3-Pack doubled). Order of precedence per tier: custom.pack_config (presets / presets6), then
     this product's curated defaults (the packs the hero photos are made for), then packs derived from the colour
     order so a new product needs no data entry. Each preset may carry "image": one pack photo for its tile. */
  var NAMES = COLOURS.map(function (c) { return c.name; });
  var mapPresets = function (raw, tag) {
    if (raw && typeof raw === 'string') { try { raw = JSON.parse(raw); } catch (e) { raw = null; } }
    if (!Array.isArray(raw)) return [];
    return raw.map(function (p, i) {
      var cs = (p.colours || p.colors || []).filter(function (c) { return NAMES.indexOf(c) !== -1; });
      return cs.length ? { id: tag + i, colours: cs, badge: p.badge != null ? p.badge : (i === 0 ? 'Top Seller' : ''), img: p.image || '' } : null;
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
  var presetById = function (id) { var all = PRESETS3.concat(PRESETS6); for (var i = 0; i < all.length; i++) if (all[i].id === id) return all[i]; return null; };""")

edit("js", "state: first 3-Pack preset",
"""    preset: PRESETS.length ? PRESETS[0].id : null,""",
"""    preset: PRESETS3.length ? PRESETS3[0].id : null,""")

edit("js", "currentItems: fall back to this tier's first preset",
"""      var p = presetById(S.preset) || PRESETS[0];""",
"""      var p = presetById(S.preset) || presetsFor(n)[0];""")

# ------------------------------------------------------------------ swatches: no native tooltip (T-13)
edit("js", "T-13 swatch tooltip removed",
"""         + ' role="radio" aria-checked="' + (checked ? 'true' : 'false') + '" aria-label="' + esc(name) + '" title="' + esc(name) + '" data-pk-sw="' + esc(name) + '">'""",
"""         + ' role="radio" aria-checked="' + (checked ? 'true' : 'false') + '" aria-label="' + esc(name) + '" data-pk-sw="' + esc(name) + '">'""")

# ------------------------------------------------------------------ colours line with counts (T-01)
edit("js", "T-01 colours line: TC's 'Nx' counts",
"""    var seen = Object.create(null), names = [];
    currentItems().forEach(function (it) { if (it.colour && !seen[it.colour]) { seen[it.colour] = 1; names.push(it.colour); } });
    if (names.length <= 2) { val.textContent = names.join(', '); tog.hidden = true; return; }
    tog.hidden = false;
    if (S.colorsOpen) { val.textContent = names.join(', '); tog.textContent = 'Hide'; tog.setAttribute('aria-expanded', 'true'); }
    else { val.textContent = names.slice(0, 2).join(', '); tog.textContent = '+' + (names.length - 2) + ' More'; tog.setAttribute('aria-expanded', 'false'); }""",
"""    /* TC (read live 2026-10-06): count each colour and prefix "Nx " when it repeats.
       <= 2 colours: the counted list, no toggle ("3x White", "3x Black, 3x White", "6x Black").
       >  2 colours: the first two names WITHOUT counts + "+N More"; expanded: all WITH counts. */
    var count = Object.create(null), names = [];
    currentItems().forEach(function (it) { if (!it.colour) return; if (!count[it.colour]) { count[it.colour] = 0; names.push(it.colour); } count[it.colour]++; });
    var full = names.map(function (n) { return (count[n] > 1 ? count[n] + 'x ' : '') + n; }).join(', ');
    if (names.length <= 2) { val.textContent = full; tog.hidden = true; return; }
    tog.hidden = false;
    if (S.colorsOpen) { val.textContent = full; tog.textContent = 'Hide'; tog.setAttribute('aria-expanded', 'true'); }
    else { val.textContent = names.slice(0, 2).join(', '); tog.textContent = '+' + (names.length - 2) + ' More'; tog.setAttribute('aria-expanded', 'false'); }""")

# ------------------------------------------------------------------ tiles (T-02/T-03/T-04/T-06)
edit("js", "T-03 single-colour packs still show three garments",
"""    return uniq.slice(0, 3).map(function (c) { return '<img src="' + esc(imgFor(c)) + '" alt="" loading="lazy" decoding="async">'; }).join('');""",
"""    /* TC's single-colour packs still show three garments ("3x White" = three white tees) */
    return (uniq.length >= 3 ? uniq.slice(0, 3) : cycle(uniq, 3)).map(function (c) { return '<img src="' + esc(imgFor(c)) + '" alt="" loading="lazy" decoding="async">'; }).join('');""")

edit("js", "renderTiles: this tier's line-up, pack photo, glyph, pill spacing, custom image",
"""    var box = $('[data-pk-tiles]');
    var html = '';
    PRESETS.forEach(function (p, i) {
      /* TC's --4 grid: preset 1, the Custom Pack tile, presets 2-3, then "+"; the rest are extras */
      var extra = i >= 3;
      var checked = S.mode !== 'single' && S.mode !== 'bundle' && S.preset === p.id;
      html += '<div class="clx-pk__tile' + (extra ? ' is-extra' : '') + '">'
            + (p.badge ? '<pk-t class="clx-pk__badge"><pk-t aria-hidden="true">&#x1F525;</pk-t> ' + esc(p.badge) + '</pk-t>' : '')
            + '<div class="clx-pk__tile-btn" role="radio" tabindex="0" aria-checked="' + (checked ? 'true' : 'false') + '" aria-label="' + esc(S.qty + '-Pack: ' + p.colours.join(', ')) + '" data-pk-preset="' + p.id + '">'
            + '<pk-t class="clx-pk__tile-media">' + tileMedia(p.colours) + '</pk-t>'
            + '<button type="button" class="clx-pk__tile-edit" data-pk-edit="' + p.id + '" aria-label="Customize pack">' + PENCIL + '<pk-t>Customize</pk-t></button>'
            + '</div></div>';
      if (i === 0) {
        var stack = cycle(COLOURS.slice(0, 4).map(function (c) { return (SW[c.name] || {}).bg || '#ccc'; }), 4)
          .map(function (bg) { return '<pk-t style="background:' + bg + '"></pk-t>'; }).join('');
        html += '<div class="clx-pk__tile">'
              + '<div class="clx-pk__tile-btn is-custom" role="radio" tabindex="0" aria-checked="' + (S.mode === 'bundle' ? 'true' : 'false') + '" aria-label="Build your own pack" data-pk-byo>'
              + '<pk-t class="clx-pk__custom-art"><pk-t class="clx-pk__custom-brand">Celeste L&rsquo;Amour</pk-t><pk-t class="clx-pk__custom-stack">' + stack + '</pk-t><pk-t class="clx-pk__custom-label">Custom Pack</pk-t></pk-t>'
              + '</div></div>';
      }
    });
    if (PRESETS.length > 3) html += '<button type="button" class="clx-pk__plus" data-pk-plus aria-label="Show more packs" aria-expanded="' + (S.tilesOpen ? 'true' : 'false') + '"><pk-t aria-hidden="true">+</pk-t></button>';
    box.innerHTML = html;
    /* never hide the shopper's own pick behind "+" */
    var idx = -1; PRESETS.forEach(function (p, i) { if (p.id === S.preset) idx = i; });""",
"""    var box = $('[data-pk-tiles]');
    var html = '', LIST = presetsFor(S.qty);
    var customImg = S.qty === 6 ? (CFG.customImage6 || CFG.customImage) : CFG.customImage;
    LIST.forEach(function (p, i) {
      /* TC's --4 grid: preset 1, the Custom Pack tile, presets 2-3, then "+"; the rest are extras */
      var extra = i >= 3;
      var checked = S.mode !== 'single' && S.mode !== 'bundle' && S.preset === p.id;
      var media = p.img
        ? '<pk-t class="clx-pk__tile-media is-pack"><img src="' + esc(p.img) + '" alt="" loading="lazy" decoding="async"></pk-t>'
        : '<pk-t class="clx-pk__tile-media">' + tileMedia(p.colours) + '</pk-t>';
      html += '<div class="clx-pk__tile' + (extra ? ' is-extra' : '') + '">'
            + (p.badge ? '<pk-t class="clx-pk__badge"><pk-t aria-hidden="true">&#x1F525;</pk-t>' + esc(p.badge) + '</pk-t>' : '')
            + '<div class="clx-pk__tile-btn" role="radio" tabindex="0" aria-checked="' + (checked ? 'true' : 'false') + '" aria-label="' + esc(S.qty + '-Pack: ' + cycle(p.colours, S.qty).join(', ')) + '" data-pk-preset="' + p.id + '">'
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
    var idx = -1; LIST.forEach(function (p, i) { if (p.id === S.preset) idx = i; });""")

# ------------------------------------------------------------------ slots: solid pencil on hover (F19)
edit("js", "F19 solid pencil glyph",
"""  var CHECK = '<svg viewBox="0 0 12 12" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M2.2 6.3l2.4 2.4 5.2-5.4"/></svg>';""",
"""  var CHECK = '<svg viewBox="0 0 12 12" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M2.2 6.3l2.4 2.4 5.2-5.4"/></svg>';
  /* TC's slot-hover edit icon is a solid pencil (Material "edit", Apache-2.0) */
  var PENCIL_SOLID = '<svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M3 17.25V21h3.75L17.81 9.94l-3.75-3.75L3 17.25zM20.71 7.04a1 1 0 0 0 0-1.41l-2.34-2.34a1 1 0 0 0-1.41 0l-1.83 1.83 3.75 3.75 1.83-1.83z"/></svg>';
  /* TC's "Ships Free" tick: filled, in an 11x8 box (own artwork) */
  var TICK = '<svg viewBox="0 0 11 8" fill="currentColor" aria-hidden="true"><path d="M0.5 4.1L1.7 2.9L4 5.2L9.3 0L10.5 1.2L4 7.7Z"/></svg>';""")
edit("js", "F19 slot hover uses the solid pencil",
"""              + '<pk-t class="clx-pk__slot-hover" aria-hidden="true"><pk-t>' + PENCIL + '</pk-t></pk-t>'""",
"""              + '<pk-t class="clx-pk__slot-hover" aria-hidden="true"><pk-t>' + PENCIL_SOLID + '</pk-t></pk-t>'""")

# ------------------------------------------------------------------ pricing (B-02, B-14, B-04)
edit("js", "B-02 Singles row stays per-unit (TC ignores the quantity select)",
"""    if (q === 1) total = unit * (parseInt($('[data-pk-qtyselect]').value, 10) || 1);""",
"""    if (q === 1) total = unit;   /* TC: the quantity select feeds the form only; the row stays per-unit */""")
edit("js", "B-14 Singles show the price alone; drop the dead is-code-on toggle",
"""    tot.textContent = money(t.total);
    pi.classList.toggle('is-code-on', S.promo);
    if (q === 1) {
      per.hidden = true;
      var qs = parseInt($('[data-pk-qtyselect]').value, 10) || 1;
      if (t.cmp > t.unit) { was.textContent = money(t.cmp * qs); was.hidden = false; } else was.hidden = true;
    } else {""",
"""    tot.textContent = money(t.total);
    if (q === 1) {
      /* TC's singles show the price alone (no compare-at); a struck $54.95 here would also sit on a different
         basis from the packs' struck N x price */
      per.hidden = true; was.hidden = true;
    } else {""")
edit("js", "B-04 ships-free badge: shown at/above the threshold, invisible below (TC)",
"""    var basis = S.promo ? t.code : t.total, sf = $('[data-pk-shipfree]');
    if (basis >= SHIP_MIN) { sf.setAttribute('data-state', 'free'); sf.innerHTML = CHECK + '<pk-t>Ships Free</pk-t>'; }
    else { sf.setAttribute('data-state', 'add'); sf.textContent = 'Add ' + money(SHIP_MIN - basis) + ' for Free Shipping'; }""",
"""    var basis = S.promo ? t.code : t.total, sf = $('[data-pk-shipfree]'), free = basis >= SHIP_MIN;
    if (!sf.firstChild) sf.innerHTML = TICK + '<pk-t>Ships Free</pk-t>';
    sf.setAttribute('data-state', free ? 'free' : '');
    sf.classList.toggle('is-hidden', !free);
    sf.setAttribute('aria-hidden', free ? 'false' : 'true');""")

# ------------------------------------------------------------------ button (B-01) + sticky label (B-10)
edit("js", "B-01 no size: disabled 'Select A Size'; sticky reads TC's 'Add To Cart'",
"""    else if (!mainSize() && S.mode !== 'bundle') label = 'Select a Size';
    else {
      var items = currentItems(), sold = items.some(function (it) { return it.size && !buyable(it.colour, it.len, it.size); });
      if (sold) { label = 'Sold Out'; disabled = true; }
    }
    btn.textContent = label;
    btn.disabled = disabled;""",
"""    else if (!mainSize() && S.mode !== 'bundle') { label = 'Select A Size'; disabled = true; }   /* TC: disabled, opacity .5 */
    else {
      var items = currentItems(), sold = items.some(function (it) { return it.size && !buyable(it.colour, it.len, it.size); });
      if (sold) { label = 'Sold Out'; disabled = true; }
    }
    btn.textContent = label;
    btn.disabled = disabled;
    /* TC's sticky bar always reads "Add To Cart" */
    var sb = document.getElementById('pp-sticky-atc-btn-' + SID);
    if (sb && sb.textContent !== 'Add To Cart') sb.textContent = 'Add To Cart';""")

# ------------------------------------------------------------------ tier change (T-10)
edit("js", "T-10 tier change: collapse, and each tier opens on its own Top Seller",
"""  var setQty = function (q) {
    S.qty = q;
    if (q === 1) S.mode = 'single';
    else {
      if (S.mode === 'single') { S.mode = 'preset'; S.preset = S.preset || (PRESETS[0] && PRESETS[0].id); }""",
"""  var setQty = function (q) {
    var prev = S.qty;
    /* TC: every tier is its own page, so expanders start collapsed and the tier opens on its own first pack */
    if (q !== prev) { S.tilesOpen = false; S.colorsOpen = false; S.swAll = false; }
    S.qty = q;
    if (q === 1) S.mode = 'single';
    else {
      if (S.mode === 'single' || (S.mode === 'preset' && q !== prev)) { S.mode = 'preset'; var L = presetsFor(q); S.preset = L[0] ? L[0].id : null; }""")

# ------------------------------------------------------------------ popup (F03, F09, F10, F11)
edit("js", "F03 'Choose a size.' placeholder",
"""    $o('[data-pk-size-display]').textContent = sh.size || '';""",
"""    $o('[data-pk-size-display]').textContent = sh.size || 'Choose a size.';   /* TC; the live value once picked is ours */""")

edit("js", "F08/F11 gallery slides + skeleton + desktop zoom source",
"""        var map = Object.create(null), sized = function (src) { return src + (src.indexOf('?') > -1 ? '&' : '?') + 'width=600'; };""",
"""        var w = window.innerWidth >= 768 ? 900 : 600;   /* desktop zooms 3x on hover, as TC's does */
        var map = Object.create(null), sized = function (src) { return src + (src.indexOf('?') > -1 ? '&' : '?') + 'width=' + w; };""")
edit("js", "F08 gallery markup: slides with a skeleton",
"""      strip.innerHTML = list.slice(0, 8).map(function (u, i) { return '<img src="' + esc(u) + '" alt="' + esc(name + ' ' + (i + 1)) + '" loading="' + (i < 3 ? 'eager' : 'lazy') + '">'; }).join('');
      strip.scrollLeft = 0; progress();""",
"""      strip.innerHTML = list.slice(0, 8).map(function (u, i) { return '<pk-t class="clx-pk-sheet__slide"><img src="' + esc(u) + '" alt="' + esc(name + ' ' + (i + 1)) + '" loading="' + (i < 3 ? 'eager' : 'lazy') + '"></pk-t>'; }).join('');
      Array.prototype.forEach.call(strip.querySelectorAll('img'), function (im) {
        var done = function () { im.parentNode && im.parentNode.classList.add('is-loaded'); };
        if (im.complete && im.naturalWidth) done(); else { im.addEventListener('load', done, { once: true }); im.addEventListener('error', done, { once: true }); }
      });
      strip.scrollLeft = 0; progress();""")

edit("js", "F09 progress = (index + 1) / N, TC's swiper progress bar",
"""  var progress = function () {
    var strip = $o('[data-pk-strip]'), bar = $o('[data-pk-progress]');
    var max = strip.scrollWidth - strip.clientWidth;
    var frac = strip.clientWidth / Math.max(strip.scrollWidth, 1);
    bar.style.width = Math.min(100, (frac + (max > 0 ? (strip.scrollLeft / max) * (1 - frac) : 1 - frac)) * 100) + '%';
  };""",
"""  var progress = function () {
    var strip = $o('[data-pk-strip]'), bar = $o('[data-pk-progress]'), sl = strip.children, n = sl.length;
    if (!n) { bar.style.width = '0'; return; }
    var step = n > 1 ? (sl[1].offsetLeft - sl[0].offsetLeft) : strip.clientWidth;
    var i = Math.min(n - 1, Math.round(strip.scrollLeft / Math.max(step, 1)));
    bar.style.width = ((i + 1) / n * 100) + '%';
  };""")

edit("js", "F10 desktop arrows (TC's swiper loops)",
"""    if (t.closest('[data-pk-confirm]')) { confirmSheet(); return; }""",
"""    if (t.closest('[data-pk-confirm]')) { confirmSheet(); return; }
    var arw = t.closest('[data-pk-arrow]');
    if (arw) {
      var st = $o('[data-pk-strip]'), sl = st.children, max = st.scrollWidth - st.clientWidth;
      var step = sl.length > 1 ? sl[1].offsetLeft - sl[0].offsetLeft : st.clientWidth;
      var to = st.scrollLeft + step * parseInt(arw.getAttribute('data-pk-arrow'), 10);
      st.scrollTo({ left: to > max + 1 ? 0 : (to < -1 ? max : to), behavior: 'smooth' });
      return;
    }""")

edit("js", "F11 hover zoom follows the pointer (desktop)",
"""  $o('[data-pk-strip]').addEventListener('scroll', progress, { passive: true });""",
"""  $o('[data-pk-strip]').addEventListener('scroll', progress, { passive: true });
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
  }());""")

# ------------------------------------------------------------------ Apply Code (B-15/16/17)
edit("js", "B-17 applied button disabled; aria-busy cleared",
"""      b.disabled = false; b.classList.remove('is-loading');
      $('[data-pk-dc-btn-text]').textContent = on ? ('Getting ' + PCT + '% OFF with ' + CODE) : 'Apply Code';""",
"""      b.disabled = !!on; b.classList.remove('is-loading'); b.removeAttribute('aria-busy');
      $('[data-pk-dc-btn-text]').textContent = on ? ('Getting ' + PCT + '% OFF with ' + CODE) : 'Apply Code';""")
edit("js", "B-15/B-16 loading aria-busy; copy the code like TC",
"""      b.disabled = true; b.classList.add('is-loading'); status.hidden = true;""",
"""      b.disabled = true; b.classList.add('is-loading'); b.setAttribute('aria-busy', 'true'); status.hidden = true;
      if (navigator.clipboard && navigator.clipboard.writeText) navigator.clipboard.writeText(CODE).catch(function () {});   /* TC copies the code */""")
edit("js", "B-15 failure clears aria-busy",
"""          b.disabled = false; b.classList.remove('is-loading');
          status.textContent = "We couldn't apply this discount code. Please try again."; status.hidden = false;""",
"""          b.disabled = false; b.classList.remove('is-loading'); b.removeAttribute('aria-busy');
          status.textContent = "We couldn't apply this discount code. Please try again."; status.hidden = false;""")

# ------------------------------------------------------------------ CTA bounce once (popup note)
edit("js", "CTA bounces twice the FIRST time it is seen, then never again",
"""    new IntersectionObserver(function (entries) {
      entries.forEach(function (en) {
        if (!en.isIntersecting) { en.target.classList.remove('is-visible'); return; }
        en.target.classList.remove('is-visible'); void en.target.offsetWidth; en.target.classList.add('is-visible');
      });
    }, { threshold: 0.5 }).observe(cta);""",
"""    new IntersectionObserver(function (entries, obs) {
      entries.forEach(function (en) {
        if (!en.isIntersecting) return;
        en.target.classList.add('is-visible'); obs.unobserve(en.target);
      });
    }, { threshold: 0.5 }).observe(cta);""")

# ------------------------------------------------------------------ hide block + sticky bar (B-09, B-03/B-10)
edit("js", "B-09 zero the hidden Add-to-Bag block past the theme's !important; B-03/B-10 TC's sticky bar",
"""      '[data-hl-block="add_to_bag"]:has(#pdp-add-to-bag-' + CSS.escape(SID) + '){height:0!important;min-height:0!important;margin:0!important;padding:0!important;border:0!important;overflow:visible!important;visibility:hidden!important;pointer-events:none!important}';
    document.head.appendChild(css);""",
"""      'body.hl-pdp-page #MainContent .shopdev [data-hl-block="add_to_bag"]:has(#pdp-add-to-bag-' + CSS.escape(SID) + '),[data-hl-block="add_to_bag"]:has(#pdp-add-to-bag-' + CSS.escape(SID) + '){height:0!important;min-height:0!important;margin:0!important;padding:0!important;border:0!important;overflow:visible!important;visibility:hidden!important;pointer-events:none!important}' +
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
      '@media (min-width:768px){' + SB + '.pp-sticky-atc,' + SB + '.pp-sticky-atc.visible{display:none!important}}';
    document.head.appendChild(css);""")

if __name__ == "__main__":
    P.main()
