/* ==========================================================================
   SIMPLE BOGO PDP  -  assets/sb-cart.js
   The bag from pages 5 and 6 of the brief.

   It is driven entirely by /cart.js plus the four line properties the PDP
   writes when it adds (_sb_pair, _sb_free, _sb_cmp, _sb_addon), so the panel
   can say "Pair 2 is FREE" and show a was-price without a second round trip
   and without a per-product lookup table living in here.

   The page talks to it through document events only - sb:cart:open and
   sb:cart:changed - so sections/sb-main-product.liquid has no load-order
   dependency on this file.
   ========================================================================== */
(function () {
  'use strict';
  if (window.SBCart) return;

  var root = document.querySelector('[data-sb-cart]');
  if (!root) return;

  var cfgEl = root.querySelector('[data-sb-cart-config]');
  var CFG = {};
  try { CFG = JSON.parse(cfgEl.textContent); } catch (e) { CFG = {}; }

  var S = CFG.strings || {};
  var UP = CFG.upsell || {};
  // Handles this page refuses to carry. See stripRiders().
  var BLOCKED = (CFG.blockedHandles || '').split(',').map(function (h) { return h.trim().toLowerCase(); })
    .filter(Boolean);
  var MONEY = CFG.moneyFormat || '${{amount}}';
  // 'offer' renders the offer as designed (pair 2 at 0). 'cart' renders what
  // Shopify will actually charge. See the section schema for which is set.
  var MODE = CFG.pricingMode === 'cart' ? 'cart' : 'offer';

  var el = {
    panel: root.querySelector('[data-sb-panel]'),
    veil: root.querySelector('[data-sb-veil]'),
    close: root.querySelector('[data-sb-close]'),
    title: root.querySelector('[data-sb-cart-title]'),
    won: root.querySelector('[data-sb-won]'),
    wonText: root.querySelector('[data-sb-won-text]'),
    scroll: root.querySelector('[data-sb-lines]'),
    foot: root.querySelector('[data-sb-foot]'),
    saved: root.querySelector('[data-sb-saved]'),
    total: root.querySelector('[data-sb-total]'),
    go: root.querySelector('[data-sb-go]'),
    ship: root.querySelector('[data-sb-ship]'),
    shipRow: root.querySelector('[data-sb-ship-row]'),
    err: root.querySelector('[data-sb-cart-err]')
  };

  var cart = null;
  /* The rows of the bag as last painted. lineHtml is a map callback and so sees
     one row at a time, but it has to know whether THIS pair has a free twin
     before it offers to remove them together. */
  var rowsNow = [];
  var busy = false;
  var lastFocus = null;

  /* ------------------------------------------------------------ helpers */

  function money(cents) {
    var n = (Math.round(cents) / 100).toFixed(2);
    var parts = n.split('.');
    parts[0] = parts[0].replace(/\B(?=(\d{3})+(?!\d))/g, ',');
    var amount = parts.join('.');
    return MONEY.replace(/\{\{\s*amount[^}]*\}\}/, amount);
  }

  function esc(s) {
    return String(s == null ? '' : s)
      .replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;')
      .replace(/"/g, '&quot;').replace(/'/g, '&#39;');
  }

  // "UltraSculpt(TM) ..." - the trademark is typeset as a superscript in the
  // brief, so it is lifted out of the title string rather than left inline.
  function titleHtml(s) {
    return esc(s).replace(/™/g, '<sup>™</sup>');
  }

  function img(src, w) {
    if (!src) return '';
    return src.indexOf('cdn.shopify.com') === -1 ? src
      : src.replace(/(\.(?:png|jpe?g|webp|gif))(\?|$)/i, '_' + w + 'x$1$2');
  }

  function prop(item, name) {
    var p = item.properties || {};
    return p[name] == null ? '' : String(p[name]);
  }

  /* The brief writes the variant as "Majolica Blue - Size S - 7/8 length":
     colour plain, size prefixed, length lower-cased. */
  function variantLine(item) {
    var ov = item.options_with_values;
    if (!ov || !ov.length) return esc(item.variant_title || '');
    var out = [];
    var byName = {};
    ov.forEach(function (o) { byName[String(o.name).toLowerCase()] = o.value; });
    if (byName.color) out.push(byName.color);
    else if (byName.colour) out.push(byName.colour);
    if (byName.size) out.push('Size ' + byName.size);
    if (byName.length) out.push(String(byName.length).toLowerCase());
    if (!out.length) return esc(item.variant_title || '');
    return esc(out.join(' · '));
  }

  /* -------------------------------------------------------------- totals */

  /* read() judges one line at a time but has to know what else is in the bag to tell a
     free pair from an orphan, so the cart being painted is parked here for it. */
  var CART_NOW = null;

  function read(item) {
    var qty = item.quantity || 1;
    var cmp = parseInt(prop(item, '_sb_cmp'), 10);
    if (!cmp || cmp < item.original_price) cmp = item.original_price;

    /* What this line costs. In 'cart' mode that is whatever Shopify says after
       the automatic discount; in 'offer' mode the line the PDP flagged as pair
       two is zero whether or not a discount exists yet.

       FREE is then read off the PRICE, not off the flag. It matters which way
       round: Shopify decides for itself which of the two lines to zero, and
       with both pairs at the same price that need not be the one the page
       called pair two. Keying the label to the number means the bag always
       says FREE about the line that is actually free. */
    /* THE BAG DOES NOT PRICE ANYTHING. Shopify does, and this reads the answer.
       `_sb_free` is a label describing which half of a pair a line is; it is not a
       price, and it must never be treated as one.

       It was, and it cost us this: Buy 1 Get 1 Free is now a real Shopify BXGY
       discount, so Shopify picks which lines to zero. With four leggings it zeroes
       two - and those need not be the two the page tagged `_sb_free`. The page then
       zeroed its own tagged line ON TOP of Shopify's two, so a four-pair bag showed
       three FREE and a $49.95 total while checkout correctly charged $99.90. Seen
       2026-10-20; tools/repro_orphan_bag.py reproduces it.

       Trusting final_price fixes the orphan case too, which is what the old guard was
       for: a free-tagged line with no paid partner is simply not discounted by
       Shopify, so it now shows what it will actually cost instead of $0.00.

       FREE is read off the PRICE, not off the flag - so the bag always says FREE about
       the line that is actually free, whichever one Shopify chose. */
    var effective = item.final_price * qty;
    var free = effective === 0;

    return {
      item: item,
      qty: qty,
      free: free,
      pair: prop(item, '_sb_pair'),
      set: prop(item, '_sb_set'),
      name: prop(item, '_sb_name') || item.product_title,
      addon: prop(item, '_sb_addon') === '1',
      compare: cmp * qty,
      effective: effective
    };
  }

  /* Pair 1 above pair 2, within each set, in the order the sets were added, and
     anything added from the upsell card last of all.

     Shopify returns cart lines in its own order and makes no promises about it:
     on the first run the free pair came back above the one being paid for, and
     the tank came back above both of them. The brief draws pair 1, then the
     free pair, then the tank, so the order is imposed here rather than trusted.
     A shopper can also buy more than one set, which is why the sets are grouped
     before being sorted - sorting the whole list by pair number would interleave
     them. Lines that are neither ours nor an add-on keep their place. */
  function ordered(rows) {
    var out = [];
    var done = {};
    rows.forEach(function (r) {
      if (r.addon) return;
      if (!r.set) { out.push(r); return; }
      if (done[r.set]) return;
      done[r.set] = true;
      out = out.concat(
        rows.filter(function (x) { return x.set === r.set; })
            .sort(function (a, b) { return (a.pair || '9') > (b.pair || '9') ? 1 : -1; })
      );
    });
    return out.concat(rows.filter(function (r) { return r.addon; }));
  }

  /* WHO ACTUALLY GETS FREE SHIPPING.

     The brief's bag says "you saved $69.95 and shipping is free" because the
     bag it draws is holding the offer - two pairs for $49.95, shipped free.
     That is a promise about THIS offer, not about any bag.

     Removing the pairs and leaving the tank behind is now a reachable state,
     and there the panel was still saying shipping is free on an $19.95 bag,
     which the store's rate table does not do. So the claim is tied to the
     thing that earns it: an offer line in the bag, or a total over the
     threshold the store does give free shipping at.

     The rate table at checkout is what actually charges. This only decides
     what the bag is allowed to say, which is why it must not say more. */
  function qualifiesForFreeShipping(rows, total) {
    if (rows.some(function (r) { return r.set; })) return true;
    var t = CFG.freeShippingThreshold || 0;
    return t > 0 && total >= t;
  }

  function totals(rows) {
    var compare = 0, sum = 0;
    rows.forEach(function (r) { compare += r.compare; sum += r.effective; });
    // In 'cart' mode the cart's own total is authoritative: it already carries
    // every automatic discount and Function result, which per-line prices do not.
    if (MODE === 'cart') sum = cart.total_price;
    return { compare: compare, total: sum, saved: Math.max(0, compare - sum) };
  }

  /* -------------------------------------------------------------- upsell */

  /* COLOUR MATCHING.

     The tank carries 20 colourways against the legging's 29, and only 13 of the
     names are shared - Majolica Blue, the colour this page opens on, is not one
     of them. Falling back to a flat default meant a shopper who picked a navy
     legging was offered a black tank, which is not what "match your leggings"
     promises.

     So: the exact colour when the tank has it, and otherwise the CLOSEST colour
     it does have, compared on the swatch hexes both products now carry in
     custom.pdp_swatch_hex_map.

     DISTANCE IS MEASURED IN CIELAB, NOT RGB. A weighted RGB distance is cheaper
     but it is dominated by lightness, and this palette is mostly dark: it put
     Hot Fudge, a deep brown, against Night's Purple rather than Dawn Brown,
     because both are dark and that outweighed one being brown and the other
     purple. Lab separates lightness from the two colour axes, which is the
     whole point of it, and the arithmetic is a dozen lines. */
  function toRgb(hex) {
    var h = String(hex || '').replace('#', '');
    if (h.length !== 6) return null;
    var n = parseInt(h, 16);
    return isNaN(n) ? null : [(n >> 16) & 255, (n >> 8) & 255, n & 255];
  }

  /* sRGB -> linear -> XYZ (D65) -> L*a*b*. */
  function toLab(hex) {
    var c = toRgb(hex);
    if (!c) return null;
    var lin = c.map(function (v) {
      v /= 255;
      return v <= 0.04045 ? v / 12.92 : Math.pow((v + 0.055) / 1.055, 2.4);
    });
    var x = (lin[0] * 0.4124 + lin[1] * 0.3576 + lin[2] * 0.1805) / 0.95047;
    var y = (lin[0] * 0.2126 + lin[1] * 0.7152 + lin[2] * 0.0722);
    var z = (lin[0] * 0.0193 + lin[1] * 0.1192 + lin[2] * 0.9505) / 1.08883;
    var f = function (t) { return t > 0.008856 ? Math.pow(t, 1 / 3) : (7.787 * t) + 16 / 116; };
    var fx = f(x), fy = f(y), fz = f(z);
    return [(116 * fy) - 16, 500 * (fx - fy), 200 * (fy - fz)];
  }

  function colourDistance(a, b) {
    var x = toLab(a), y = toLab(b);
    if (!x || !y) return Infinity;
    var dl = x[0] - y[0], da = x[1] - y[1], db = x[2] - y[2];
    return Math.sqrt(dl * dl + da * da + db * db);
  }

  function nearestUpsellColour(sourceColour, hexMap) {
    var from = (CFG.sourceHex || {})[sourceColour];
    var map = hexMap || UP.hex || {};
    if (!from) return null;
    var best = null, bestD = Infinity;
    Object.keys(map).forEach(function (name) {
      var d = colourDistance(from, map[name]);
      if (d < bestD) { bestD = d; best = name; }
    });
    return best;
  }

  /* Resolve which tank goes with the leggings already in the bag: the same
     colour when it exists, the nearest colour when it does not, and the same
     size throughout. Sellable variants are preferred at every step. */
  /* WHICH PRODUCT TO OFFER - 2026-10-22.

     The upsell used to be one product, published into the section config with
     its variants, because this bag served one landing page. Site-wide that put
     "Match your leggings - UltraSculpt Twist Tank" on every cart in the store,
     including carts with no leggings in them.

     UP.products is a pool now - the products of the collection set on the
     section, each with its own variants and swatch map. The first candidate the
     shopper does not already have is offered; the single-product config is kept
     as the fallback so an empty or unset collection behaves exactly as before.

     Already-in-the-cart is checked by product_id, so the pool can safely contain
     the thing the shopper is looking at without ever offering it back to them. */
  function pickUpsellProduct(rows) {
    var pool = UP.products || [];
    if (!pool.length) return null;
    var held = {};
    rows.forEach(function (r) { held[r.item.product_id] = true; });
    for (var i = 0; i < pool.length; i++) {
      var p = pool[i];
      if (!p.variants || !p.variants.length) continue;
      if (held[p.id]) continue;
      if (p.id === UP.excludeProductId) continue;
      return p;
    }
    return null;
  }

  function pickUpsell(rows) {
    if (!UP.enabled) return null;
    if (rows.some(function (r) { return r.addon; })) return null;

    var chosen = pickUpsellProduct(rows);
    var pool = chosen ? chosen.variants : UP.variants;
    var hexMap = chosen ? chosen.hex : UP.hex;
    if (!pool || !pool.length) return null;

    var lead = null;
    for (var i = 0; i < rows.length; i++) {
      if (rows[i].item.product_id === UP.excludeProductId) continue;
      if (chosen && rows[i].item.product_id === chosen.id) continue;
      if (rows[i].pair === '1') { lead = rows[i]; break; }
      if (!lead) lead = rows[i];
    }
    if (!lead) return null;

    var want = { color: '', size: '' };
    (lead.item.options_with_values || []).forEach(function (o) {
      var n = String(o.name).toLowerCase();
      if (n === 'color' || n === 'colour') want.color = o.value;
      if (n === 'size') want.size = o.value;
    });

    // A sellable variant beats an exact one that cannot be added.
    var best = function (list) {
      if (!list.length) return null;
      return list.filter(function (v) { return v.available; })[0] || list[0];
    };
    var byColourAndSize = function (colour) {
      return best(pool.filter(function (v) { return v.color === colour && v.size === want.size; }));
    };

    /* The title travels with the variant now, because the card used to print
       UP.title whatever was picked - fine with one product, a lie with a pool. */
    var pickedTitle = chosen ? chosen.title : UP.title;
    var picked = byColourAndSize(want.color)
      || byColourAndSize(nearestUpsellColour(want.color, hexMap))
      || byColourAndSize(UP.fallbackColor)
      || best(pool.filter(function (v) { return v.size === want.size; }))
      || best(pool)
      || pool[0];
    if (!picked) return null;
    return {
      id: picked.id, color: picked.color, size: picked.size,
      price: picked.price, compare: picked.compare,
      available: picked.available, image: picked.image,
      title: pickedTitle
    };
  }

  /* --------------------------------------------------------------- paint */

  function paint() {
    if (!cart) return;
    var rows = ordered((cart.items || []).map(read));
    rowsNow = rows;
    var t = totals(rows);

    el.title.textContent = (S.title || 'Your bag') + ' (' + (cart.item_count || 0) + ')';

    var freeShip = qualifiesForFreeShipping(rows, t.total);

    if (el.ship) el.ship.textContent = freeShip
      ? (S.shipping_free || 'FREE')
      : (S.shipping_else || 'Calculated at checkout');
    if (el.shipRow) el.shipRow.classList.toggle('sb-cart__row--free', freeShip);

    if (t.saved > 0) {
      el.won.hidden = false;
      // The whole claim is bold in the mock; only the trailing clause is not -
      // and the trailing clause is the one about shipping, so it is dropped
      // rather than reworded when the bag has not earned it.
      el.wonText.innerHTML = '<b>' + esc(S.saved_prefix || 'Nice! You saved') + ' ' +
        money(t.saved) + '</b>' +
        (freeShip ? ' ' + esc(S.saved_suffix || 'and shipping is free.') : '');
    } else {
      el.won.hidden = true;
    }

    if (!rows.length) {
      el.scroll.innerHTML = '<p class="sb-cart__empty">' + esc(S.empty || 'Your bag is empty.') + '</p>';
      el.foot.hidden = true;
      return;
    }
    el.foot.hidden = false;

    var html = rows.map(lineHtml).join('');
    var up = pickUpsell(rows);
    if (up) html += upsellHtml(up);
    el.scroll.innerHTML = html;

    el.saved.textContent = money(t.saved);
    el.total.textContent = money(t.total);
    el.go.textContent = (S.checkout || 'Checkout') + ' · ' + money(t.total);
  }

  /* THE QUANTITY SELECT, AND WHICH LINES GET ONE - 2026-10-22.

     This bag was built for a journey where every line is one unit and the
     quantity is the offer, so it rendered no quantity control at all. As the
     store's only cart that left a shopper unable to change a quantity anywhere.
     change(key, qty) already existed and already posts one; nothing rendered a
     control that called it.

     NOT every line gets one, for the same reason the Remove buttons differ:

       - the FREE line is the bonus attached to a paid pair, not a purchase.
         A quantity on it would let a shopper ask for two free pairs;
       - PAIR 1 of a set with a twin is half of a two-line offer. Changing its
         quantity alone desyncs the pair, and nothing downstream re-pairs it.
         "Remove both pairs" owns that line, as it always has.

     Everything else - an ordinary line, the upsell tank, anything a shopper
     arrived with - gets the control. So the BOGO journey renders exactly as it
     does today, and every other cart on the store gains a working quantity.

     1..20 matches the ceiling hl-bag used, with the line's own quantity forced
     into the list when stock or a merchant edit puts it above 20, so the select
     can never silently show a different number from the one in the cart. */
  function qtyHtml(r) {
    var current = r.qty;
    var opts = '';
    var seen = false;
    for (var n = 1; n <= 20; n++) {
      if (n === current) seen = true;
      opts += '<option value="' + n + '"' + (n === current ? ' selected' : '') + '>' + n + '</option>';
    }
    if (!seen) {
      opts += '<option value="' + current + '" selected>' + current + '</option>';
    }
    return '<label class="sb-line__qtyw">' +
      '<span class="sb-line__qtyl">' + esc(S.qty_label || 'Quantity') + '</span>' +
      '<select class="sb-line__qty" data-sb-qty="' + esc(r.item.key) + '"' +
        ' aria-label="' + esc(S.qty_label || 'Quantity') + '">' + opts + '</select>' +
      '</label>';
  }

  function lineHtml(r) {
    var it = r.item;

    /* BOTH FIGURES ARE LINE TOTALS - 2026-10-22.

       The struck price was `r.compare / r.qty`, the price of ONE, printed
       beside `r.effective`, the cost of ALL of them. At quantity 1 those are
       the same number so it never showed. At quantity 3 a $44.95 legging on a
       volume break rendered "$44.95 struck, $107.88" - a unit price struck
       against a line total, which reads as a price going UP. r.compare is
       already cmp * qty, so dropping the division makes both sides the line. */
    var right = r.free
      ? '<s class="sb-line__was">' + money(r.compare) + '</s>' +
        '<b class="sb-line__now sb-line__now--free">' + esc(S.free || 'FREE') + '</b>'
      : (r.compare > r.effective
          ? '<s class="sb-line__was">' + money(r.compare) + '</s>' : '') +
        '<b class="sb-line__now">' + money(r.effective) + '</b>';

    /* WHAT CAN BE TAKEN OUT, AND WHAT GOES WITH IT.

       The free pair is not a second purchase, it is the bonus attached to the
       first one - so it carries no control of its own and the paid line's
       button takes the pair away together. Offering "remove" on the free line
       instead would let a shopper end up paying the full $49.95 for ONE pair,
       which is the same money for half the goods: a trap, not a choice.

       Everything else - the tank, anything a shopper arrived with - removes
       itself alone. A paid pair with no set recorded falls back to the same,
       because there is then nothing to take with it. */
    var under = '';
    if (r.free) {
      under = '<span class="sb-line__tag">' + esc(S.offer_tag || 'BUY 1, GET 1 FREE') + '</span>';
    } else if (r.pair === '1') {
      var twin = r.set && rowsNow.some(function (x) { return x.set === r.set && x.free; });
      under = '<div class="sb-line__meta">' +
        '<span class="sb-line__pair">' + esc(S.pair_one || 'Pair 1') + '</span>' +
        (twin
          ? '<button type="button" class="sb-line__rm" data-sb-remove-set="' + esc(r.set) + '">' +
              esc(S.remove_set || 'Remove both pairs') + '</button>'
          : '<button type="button" class="sb-line__rm" data-sb-remove="' + esc(it.key) + '">' +
              esc(S.remove || 'Remove') + '</button>') +
        '</div>';
    } else {
      under = '<div class="sb-line__meta">' +
        qtyHtml(r) +
        '<button type="button" class="sb-line__rm" data-sb-remove="' + esc(it.key) + '">' +
          esc(S.remove || 'Remove') + '</button>' +
        '</div>';
    }

    return '' +
      '<div class="sb-line' + (r.free ? ' sb-line--free' : '') + '">' +
        (it.image ? '<img class="sb-line__img" src="' + esc(img(it.image, 180)) + '" alt="" loading="lazy" width="76" height="92">' : '') +
        '<div class="sb-line__mid">' +
          '<p class="sb-line__t">' + titleHtml(r.name) + '</p>' +
          '<p class="sb-line__v">' + variantLine(it) + '</p>' +
          under +
        '</div>' +
        '<div class="sb-line__right">' + right + '</div>' +
      '</div>';
  }

  function upsellHtml(v) {
    var was = v.compare > v.price ? '<s>' + money(v.compare) + '</s>' : '';
    return '' +
      '<div class="sb-up">' +
        '<p class="sb-up__k">' + esc(UP.kicker || 'Match your leggings') + '</p>' +
        '<div class="sb-up__row">' +
          (v.image ? '<img class="sb-up__img" src="' + esc(img(v.image, 160)) + '" alt="" loading="lazy" width="54" height="54">' : '') +
          '<div class="sb-up__mid">' +
            '<p class="sb-up__t">' + titleHtml(v.title || UP.title) + '</p>' +
            '<p class="sb-up__v">' + esc((UP.in_label || 'In') + ' ' + v.color + ', ' + (UP.size_label || 'size') + ' ' + v.size) + '</p>' +
            '<p class="sb-up__p"><b>' + money(v.price) + '</b> ' + was + '</p>' +
          '</div>' +
          '<button type="button" class="sb-up__add" data-sb-add-upsell="' + v.id + '" data-sb-cmp="' + v.compare + '">' +
            esc(UP.cta || '+ ADD') + '</button>' +
        '</div>' +
      '</div>';
  }

  /* ----------------------------------------------------------- cart I/O */

  function fail(e) {
    el.err.textContent = (e && e.message) ? e.message : String(e || S.error || 'Something went wrong.');
  }

  /* NOTHING RIDES ALONG INTO THIS BAG.

     The theme's own cart drawer carries a "default-on" shipping-protection
     toggle: sections/cart-drawer.liquid listens for any merchandise add and
     silently posts the $4.95 kaching-cart-toggle variant into the cart unless
     the shopper has switched it off. This page does not render that drawer -
     layout/theme.liquid skips the whole footer group for this template - so the
     listener is not installed and the line does not appear; verified on a clean
     add through the live storefront, which came back with exactly two lines and
     a $49.95 total.

     This is the belt to that braces. If a blocked handle ever does turn up -
     an app, a merchant re-enabling the drawer, a future edit to the layout -
     it is taken straight back out, but ONLY from a cart this page built (one
     with an _sb_set line in it). A cart assembled somewhere else is left alone,
     because there the shopper may well have asked for it. */
  function stripRiders(c) {
    if (!BLOCKED.length || !c || !c.items || !c.items.length) return Promise.resolve(c);
    var ours = c.items.some(function (i) { return prop(i, '_sb_set'); });
    if (!ours) return Promise.resolve(c);
    var rider = c.items.filter(function (i) {
      return BLOCKED.indexOf(String(i.handle || '').toLowerCase()) !== -1;
    })[0];
    if (!rider) return Promise.resolve(c);
    return fetch('/cart/change.js', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json', Accept: 'application/json' },
      body: JSON.stringify({ id: rider.key, quantity: 0 })
    }).then(function (r) { return r.json(); }).catch(function () { return c; });
  }

  function refresh() {
    return fetch(window.Shopify && Shopify.routes && Shopify.routes.root
        ? Shopify.routes.root + 'cart.js' : '/cart.js', { headers: { Accept: 'application/json' } })
      .then(function (r) { return r.json(); })
      .then(stripRiders)
      .then(function (c) { cart = c; CART_NOW = c; paint(); document.dispatchEvent(new CustomEvent('sb:cart:painted', { detail: { cart: c } })); return c; })
      .catch(fail);
  }

  function change(key, qty) {
    if (busy) return;
    busy = true;
    el.err.textContent = '';
    fetch('/cart/change.js', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json', Accept: 'application/json' },
      body: JSON.stringify({ id: key, quantity: qty })
    })
      .then(function (r) { return r.json().then(function (d) { if (!r.ok) throw new Error(d.description || d.message); return d; }); })
      .then(function (c) { cart = c; CART_NOW = c; paint(); })
      .catch(fail)
      .then(function () { busy = false; });
  }

  /* Take a whole set out in ONE request.

     Two calls to /cart/change.js would repaint an incoherent bag in between -
     a free pair with nothing paid for above it, priced at zero - and if the
     second call failed that is where the shopper would be left. /cart/update.js
     takes a map of line keys and applies them together. */
  function removeSet(set) {
    if (busy || !cart) return;
    var updates = {};
    var n = 0;
    (cart.items || []).forEach(function (i) {
      if (prop(i, '_sb_set') === set) { updates[i.key] = 0; n++; }
    });
    if (!n) return;
    busy = true;
    el.err.textContent = '';
    fetch('/cart/update.js', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json', Accept: 'application/json' },
      body: JSON.stringify({ updates: updates })
    })
      .then(function (r) { return r.json().then(function (d) { if (!r.ok) throw new Error(d.description || d.message); return d; }); })
      .then(function (c) { cart = c; CART_NOW = c; paint(); })
      .catch(fail)
      .then(function () { busy = false; });
  }

  function addUpsell(btn) {
    if (busy) return;
    busy = true;
    btn.setAttribute('aria-busy', 'true');
    el.err.textContent = '';
    fetch('/cart/add.js', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json', Accept: 'application/json' },
      body: JSON.stringify({
        items: [{
          id: parseInt(btn.getAttribute('data-sb-add-upsell'), 10),
          quantity: 1,
          properties: { _sb_addon: '1', _sb_cmp: btn.getAttribute('data-sb-cmp') }
        }]
      })
    })
      .then(function (r) { return r.json().then(function (d) { if (!r.ok) throw new Error(d.description || d.message); return d; }); })
      .then(refresh)
      .catch(fail)
      .then(function () { busy = false; btn.removeAttribute('aria-busy'); });
  }

  /* ----------------------------------------------------------- open/shut */

  /* On /cart this section is not a drawer, it is the page. It opens itself,
     stays open, and must not lock the document's scroll - there is nothing
     behind it to stop scrolling. */
  var asPage = root.hasAttribute('data-sb-cart-page');

  function open() {
    lastFocus = document.activeElement;
    root.classList.add('is-open');
    // Two frames: the panel must be laid out at translateX(100%) before the
    // class that animates it to 0 lands, or the browser skips the transition.
    requestAnimationFrame(function () { requestAnimationFrame(function () { root.classList.add('is-in'); }); });
    if (!asPage) {
      document.documentElement.style.overflow = 'hidden';
      if (el.close) el.close.focus();
    }
    refresh();
  }

  function shut() {
    if (asPage) return;          // nothing to shut back to
    root.classList.remove('is-in');
    document.documentElement.style.overflow = '';
    setTimeout(function () { root.classList.remove('is-open'); }, 260);
    if (lastFocus && lastFocus.focus) lastFocus.focus();
  }

  /* -------------------------------------------------------------- wiring */

  /* Both are absent on /cart, where the bag is the page: there is no veil to
     click through and the close cross is a "keep shopping" link instead. Bound
     unguarded, the missing one threw here and took the rest of this file's
     boot with it - including the first refresh(), so the page rendered an
     empty bag. */
  if (el.veil) el.veil.addEventListener('click', shut);
  /* "Keep shopping" should return to the product just left, not to a link chosen in the
     theme editor. The product page writes its own path as it loads. */
  (function () {
    var back = document.querySelector('.sb-cart__back');
    if (!back) return;
    var last = null;
    try { last = sessionStorage.getItem('clxLastProduct'); } catch (e) {}
    if (last && last.indexOf('/products/') === 0) back.setAttribute('href', last);
  })();

  if (el.close) el.close.addEventListener('click', shut);
  document.addEventListener('keydown', function (e) {
    if (e.key === 'Escape' && root.classList.contains('is-open')) shut();
  });

  // Focus stays inside the panel while it is open.
  el.panel.addEventListener('keydown', function (e) {
    if (e.key !== 'Tab') return;
    var f = el.panel.querySelectorAll('button, [href], select, input, [tabindex]:not([tabindex="-1"])');
    if (!f.length) return;
    var first = f[0], last = f[f.length - 1];
    if (e.shiftKey && document.activeElement === first) { e.preventDefault(); last.focus(); }
    else if (!e.shiftKey && document.activeElement === last) { e.preventDefault(); first.focus(); }
  });

  el.scroll.addEventListener('click', function (e) {
    var rmSet = e.target.closest('[data-sb-remove-set]');
    if (rmSet) { removeSet(rmSet.getAttribute('data-sb-remove-set')); return; }
    var rm = e.target.closest('[data-sb-remove]');
    if (rm) { change(rm.getAttribute('data-sb-remove'), 0); return; }
    var add = e.target.closest('[data-sb-add-upsell]');
    if (add) addUpsell(add);
  });

  /* The quantity select. 'change' rather than 'input', so a keyboard user
     arrowing through the list does not fire a cart write per step. change()
     guards on `busy`, so the select is put back to the cart's own number if a
     second one lands while the first is in flight - the alternative is a box
     showing a quantity the cart does not hold. */
  el.scroll.addEventListener('change', function (e) {
    var sel = e.target.closest('[data-sb-qty]');
    if (!sel) return;
    var key = sel.getAttribute('data-sb-qty');
    var want = parseInt(sel.value, 10);
    if (!key || !(want >= 0)) return;
    if (busy) {
      var row = rowsNow.filter(function (r) { return r.item.key === key; })[0];
      if (row) sel.value = row.qty;
      return;
    }
    change(key, want);
  });

  el.go.addEventListener('click', function () {
    el.go.setAttribute('aria-busy', 'true');
    window.location.href = CFG.checkoutUrl || '/checkout';
  });

  document.addEventListener('sb:cart:open', open);
  document.addEventListener('sb:cart:changed', function () { refresh(); });

  window.SBCart = { open: open, close: shut, refresh: refresh, money: money };

  // Paint once on load so the header count and the panel are correct for a
  // shopper arriving with a bag already filled. On /cart the same call also
  // opens it, because there it is the page itself.
  if (asPage) {
    root.classList.add('is-open', 'is-in');
    root.setAttribute('aria-hidden', 'false');
  }
  refresh();
})();
