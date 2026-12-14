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
  // Isolated tank-trio configuration is absent/disabled in legacy carts.
  var TRIO = UP.trio || {};
  var BRA = UP.braPack || {};
  var PROTECTION = CFG.protection || {};
  var protectionFlight = null, protectionBusy = false, protectionUnverified = false, protectionChoice = null;
  var braPackId = "", braSize = "", braSource = "", braPending = "", braCheckoutBlocked = false;
  var braModal = null, braModalReturn = null, braModalOverflow = "", braPanelInert = false;
  var trioSize = '';
  var trioSizeChosen = false;
  var trioSource = '';
  var trioCheckoutBlocked = false;
  var trioUnverifiedGroup = '';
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
    scroll: root.querySelector('[data-sb-lines]'),
    foot: root.querySelector('[data-sb-foot]'),
    saved: root.querySelector('[data-sb-saved]'),
    protection: root.querySelector('[data-sb-protection]'),
    total: root.querySelector('[data-sb-total]'),
    compare: root.querySelector('[data-sb-compare]'),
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

  /* WHICH PRODUCTS THE BAG TREATS AS THE LEGGINGS.

     This was the V10 product id, written out seven times. The V3 template
     sells a different product (8021469331507), so on a V3 bag none of it
     applied: no sports-bra card, the raw product title instead of the clean
     one, and not the approved Black cart photo. The two bags were not the
     same bag.

     It is a list from the config now, so the next template is a setting
     rather than another seven edits. The V10 id stays as the fallback, so a
     theme whose section has not been re-saved behaves exactly as before. */
  var LEGGINGS = String(CFG.leggingsProductIds || '8057659490355')
    .split(',').map(function (id) { return String(id).trim(); })
    .filter(Boolean);

  function isLeggings(item) {
    return !!item && LEGGINGS.indexOf(String(item.product_id)) !== -1;
  }

  /* PER-PRODUCT CART COPY.

     The clean line name used to be one product id written into this file, and the
     offer a line is on could not be said at all. Both are per-product facts, and
     the bag now carries two small tables for them rather than a branch each:

       8057659490355|UltraSculpt(tm) Leggings
       7844806524979|Buy 2, Get 1 Free

     one per line, id before the pipe. A product that is not listed renders exactly
     as it did before. */
  function pairMap(raw) {
    var out = {};
    String(raw || '').split(/[\r\n]+/).forEach(function (line) {
      var cut = line.indexOf('|');
      if (cut < 1) return;
      var id = line.slice(0, cut).trim(), text = line.slice(cut + 1).trim();
      if (id && text) out[id] = text;
    });
    return out;
  }
  var LINE_NAMES = pairMap(CFG.lineNames);
  var OFFER_LABELS = pairMap(CFG.offerLabels);
  var OFFER_TIERS = CFG.offerTiers || {};

  /* WHICH PRODUCTS ACTUALLY HAVE A FREE-SHIPPING THRESHOLD.

     The threshold was applied to every bag, which made it wrong twice over. The
     V10 sits on the AutoDS Free Shipping profile and ships free at any amount, so
     a countdown on a V10 bag would be an invented hurdle. The scrunch legging sits
     on its own profile, which until today had no free tier at all, so "FREE over
     $75" there was a promise the rate table did not keep.

     So the threshold is a list of the products whose OWN rate card has it. A bag
     with none of them is judged exactly as before. Add a product here when its
     delivery profile gains the tier, not before. */
  var THRESHOLD_IDS = String(CFG.thresholdProductIds || '')
    .split(',').map(function (id) { return String(id).trim(); }).filter(Boolean);

  function thresholdApplies(rows) {
    if (!THRESHOLD_IDS.length) return false;
    return rows.some(function (r) {
      return THRESHOLD_IDS.indexOf(String(r.item.product_id)) !== -1;
    });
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

  function tankTrioLine(item) {
    return TRIO.enabled === true && String(item.product_id) === String(TRIO.productId) &&
      prop(item, '_clx_tank_trio') && prop(item, '_clx_tank_trio') === prop(item, '_sb_set') &&
      /^[123]$/.test(prop(item, '_clx_tank_slot'));
  }

  function tankTrioItems(c, group) {
    return (c && c.items || []).filter(function (i) {
      return prop(i, '_clx_tank_trio') === group || prop(i, '_sb_set') === group;
    });
  }

  function validTankTrio(c, group, variants) {
    var lines = tankTrioItems(c, group);
    if (lines.length !== 3) return false;
    var slots = {};
    return lines.every(function (i) {
      var slot = prop(i, '_clx_tank_slot');
      if (!tankTrioLine(i) || i.quantity !== 1 || slots[slot] || i.original_price !== Number(TRIO.price)) return false;
      if (variants && String(i.variant_id || i.id) !== String(variants[Number(slot) - 1].id)) return false;
      slots[slot] = true;
      return i.final_price === (slot === '1' ? Number(TRIO.price) : 0);
    });
  }

  // Compare-at is the whole offer's reference value, never three times $69.99.
  // Only show the reference when Shopify has actually priced a complete trio.
  function pricedTankTrio(item) {
    return tankTrioLine(item) && validTankTrio(CART_NOW, prop(item, '_clx_tank_trio'));
  }

  /* A bra pack is three real cart lines, one per colour of the supplier trio,
     each carrying the trio's ASIN. Shopify's Buy 1 Get 2 Free discount is what
     makes two of them free; this page never prices anything.

     So "is this group valid" means "did that discount actually apply": one line
     at the pack price and two at zero. If it did not, three undiscounted lines
     are $119.85 for a pack we sell at $39.95, which is why a group that fails
     this test keeps checkout shut rather than being drawn as free anyway. */
  function braSingleLine(item) {
    return BRA.enabled === true && String(item.product_id) === String(BRA.singleProductId) &&
      prop(item, '_pack_group') && prop(item, '_pack_group') === prop(item, '_sb_set') &&
      /^[123]$/.test(prop(item, '_pack_index'));
  }

  function braGroupItems(c, group) {
    return (c && c.items || []).filter(function (i) {
      return prop(i, '_pack_group') === group || prop(i, '_sb_set') === group;
    });
  }

  function validBraGroup(c, group, singles) {
    var group_lines = braGroupItems(c, group);
    if (group_lines.length !== 3) return false;
    var slots = {}, asin = null, paid = 0, free = 0;
    var intact = group_lines.every(function (i) {
      var slot = prop(i, '_pack_index');
      if (!braSingleLine(i) || i.quantity !== 1 || slots[slot]) return false;
      if (Number(i.original_price) !== Number(BRA.price)) return false;
      if (singles && String(i.variant_id || i.id) !== String(singles[Number(slot) - 1])) return false;
      /* One pack is one supplier ASIN. Three lines claiming different ones are
         not a pack, and nothing downstream could fulfil them as one. */
      if (asin === null) asin = prop(i, '_pack_asin');
      if (!asin || prop(i, '_pack_asin') !== asin) return false;
      slots[slot] = true;
      if (Number(i.final_price) === Number(BRA.price)) paid++;
      else if (Number(i.final_price) === 0) free++;
      else return false;
      return true;
    });
    return intact && paid === 1 && free === 2;
  }

  /* Compare-at is the whole pack's reference value, never three times $69.99,
     and it is only shown once Shopify has really priced a complete pack. */
  function pricedBraGroup(item) {
    return braSingleLine(item) && validBraGroup(CART_NOW, prop(item, '_pack_group'));
  }

  function braGroupPack(item) {
    var id = prop(item, '_clx_bra_pack');
    return braPacks().filter(function (p) { return p.id === id; })[0] || null;
  }

  // Both bundles keep their three lines together and in slot order.
  function setSlot(item) {
    return Number(prop(item, '_clx_tank_slot') || prop(item, '_pack_index') || 9);
  }

  function guardTankTrioCheckout(c) {
    if (TRIO.enabled !== true) return;
    var invalid = !!trioUnverifiedGroup || (c.items || []).some(function (i) {
      return String(i.product_id) === String(TRIO.productId) && prop(i, '_clx_tank_trio') &&
        !validTankTrio(c, prop(i, '_clx_tank_trio'));
    });
    // This also recovers after a reload or a successful manual bundle removal.
    if (invalid || trioCheckoutBlocked) {
      trioCheckoutBlocked = invalid;
      el.go.disabled = invalid;
      if (invalid) {
        el.go.setAttribute('aria-disabled', 'true');
        fail(new Error('Please remove the incomplete tank offer before checkout.'));
      } else {
        el.go.removeAttribute('aria-disabled');
      }
    }
  }

  function verifyPendingTankTrio(c) {
    if (!c || !Array.isArray(c.items)) return;
    if (trioUnverifiedGroup && (!tankTrioItems(c, trioUnverifiedGroup).length || validTankTrio(c, trioUnverifiedGroup))) {
      trioUnverifiedGroup = '';
    }
  }

  function read(item) {
    var qty = item.quantity || 1;
    var cmp = parseInt(prop(item, '_sb_cmp'), 10);
    if (!cmp || cmp < item.original_price) cmp = item.original_price;
    if (braInfo(item)) cmp = Number(item.final_price) === Number(BRA.price) ? Number(BRA.compare) : item.original_price;
    if (braSingleLine(item)) cmp = pricedBraGroup(item)
      ? (prop(item, '_pack_index') === '1' ? Number(BRA.compare) : 0)
      : item.original_price;
    if (tankTrioLine(item)) cmp = pricedTankTrio(item)
      ? (prop(item, '_clx_tank_slot') === '1' ? Number(TRIO.compare) : 0)
      : item.original_price;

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
    if (protectionLine(item)) cmp = Number(item.final_price);
    var effective = item.final_price * qty;
    var free = effective === 0;

    return {
      item: item,
      qty: qty,
      free: free,
      pair: prop(item, '_sb_pair'),
      set: prop(item, '_sb_set'),
      /* The offer used to be welded onto the line name, so a row read
         "UltraSculpt Leggings - Buy 2, Get 2 FREE" above a badge saying the same
         thing again. New adds carry the clean name; this takes the suffix off the
         bags that already hold the old one, so nobody has to empty their bag. */
      name: LINE_NAMES[String(item.product_id)] ||
        (String(item.product_id) === '8057659490355' ? 'UltraSculpt™ Leggings' : (prop(item, '_sb_name') || item.product_title || ''))
        .replace(/\s*[-–—]\s*Buy\s*\d+\s*,\s*Get\s*\d+\s*FREE\s*$/i, ''),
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
    var addons = rows.filter(function (r) { return r.addon; });
    var addonSets = {};
    addons.forEach(function (r) {
      if (!tankTrioLine(r.item) && !braSingleLine(r.item)) { out.push(r); return; }
      if (addonSets[r.set]) return;
      addonSets[r.set] = true;
      out = out.concat(addons.filter(function (x) { return x.set === r.set; })
        .sort(function (a, b) { return setSlot(a.item) - setSlot(b.item); }));
    });
    return out;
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
    var t = CFG.freeShippingThreshold || 0;
    /* A bag holding a product that really has the threshold is judged by the
       threshold and nothing else: that product does not ship free because an offer
       line happens to be in the bag, and the rate table is what charges. */
    if (thresholdApplies(rows)) return t > 0 && total >= t;
    if (rows.some(function (r) { return r.set && !tankTrioLine(r.item) && !braSingleLine(r.item); })) return true;
    return t > 0 && total >= t;
  }

  /* THE BAR, BEFORE IT IS EARNED AS WELL AS AFTER.

     The unlocked banner only ever appeared once the bag had already qualified, so
     a shopper under the threshold was told nothing at all - the one moment the
     number is worth saying. The countdown is the same component with a different
     sentence, and it is shown ONLY where the threshold is real, so no bag ever
     invents a hurdle its rate card does not have. */
  var SHIP_ICON = '<svg viewBox="0 0 24 24" fill="none" aria-hidden="true"><path d="M3 5h11v12H3V5Zm11 5h4l3 4v3h-7V10Z" stroke="currentColor" stroke-width="1.6" stroke-linejoin="round"/><circle cx="7" cy="18" r="2" fill="#edf7f4" stroke="currentColor" stroke-width="1.6"/><circle cx="18" cy="18" r="2" fill="#edf7f4" stroke="currentColor" stroke-width="1.6"/></svg>';

  function shippingBannerHtml(freeShip, rows, total) {
    if (freeShip) {
      return '<div class="sb-cart__shipping-unlocked" role="status">' +
        '<div class="sb-cart__shipping-unlocked-title">' + SHIP_ICON +
        '<span>You&#39;ve unlocked <strong>FREE SHIPPING!</strong></span></div>' +
        '<div class="sb-cart__shipping-track" aria-hidden="true"><span></span></div></div>';
    }
    var t = CFG.freeShippingThreshold || 0;
    if (!(t > 0) || !thresholdApplies(rows)) return '';
    var short = Math.max(0, t - Math.max(0, total));
    if (!short) return '';
    var pct = Math.max(2, Math.min(100, Math.round((Math.max(0, total) / t) * 100)));
    return '<div class="sb-cart__shipping-unlocked sb-cart__shipping-unlocked--progress" role="status">' +
      '<div class="sb-cart__shipping-unlocked-title">' + SHIP_ICON +
      '<span>You&#39;re <strong>' + money(short) + '</strong> away from <strong>FREE SHIPPING</strong></span></div>' +
      '<div class="sb-cart__shipping-track" aria-hidden="true"><span style="width:' + pct + '%"></span></div></div>';
  }

  function totals(rows) {
    var compare = 0, sum = 0;
    rows.forEach(function (r) { compare += r.compare; sum += r.effective; });
    // In 'cart' mode the cart's own total is authoritative: it already carries
    // every automatic discount and Function result, which per-line prices do not.
    if (MODE === 'cart' || protectionEnabled()) sum = cart.total_price;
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

  function nearestUpsellColour(sourceColour) {
    var from = (CFG.sourceHex || {})[sourceColour];
    var map = UP.hex || {};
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
  function pickUpsell(rows) {
    /* The bras used to be offered only to a bag holding one of the two leggings
       ids, so every other product in the store got no upsell at all. The card is
       catalogue data, not legging data - the pack ranking just falls back to the
       catalogue order when it has no colour to match. */
    if (BRA.enabled === true) {
      var bras = pickBraPack(rows);
      if (bras) return bras;
    }
    if (!UP.enabled || !UP.variants || !UP.variants.length) return null;
    if (rows.some(function (r) { return r.addon; })) return null;
    if (TRIO.enabled === true && rows.some(function (r) { return isLeggings(r.item); })) {
      return pickTankTrio(rows);
    }

    var lead = null;
    for (var i = 0; i < rows.length; i++) {
      if (rows[i].item.product_id === UP.excludeProductId) continue;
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

    var pool = UP.variants;
    // A sellable variant beats an exact one that cannot be added.
    var best = function (list) {
      if (!list.length) return null;
      return list.filter(function (v) { return v.available; })[0] || list[0];
    };
    var byColourAndSize = function (colour) {
      return best(pool.filter(function (v) { return v.color === colour && v.size === want.size; }));
    };

    return byColourAndSize(want.color)
      || byColourAndSize(nearestUpsellColour(want.color))
      || byColourAndSize(UP.fallbackColor)
      || best(pool.filter(function (v) { return v.size === want.size; }))
      || best(pool)
      || pool[0];
  }

  function optionValue(item, name) {
    var found = (item.options_with_values || []).filter(function (o) {
      var n = String(o.name).toLowerCase();
      return n === name || (name === 'color' && n === 'colour');
    })[0];
    return found ? String(found.value) : '';
  }

  function pickTankTrio(rows) {
    var legs = rows.filter(function (r) {
      return isLeggings(r.item) && !r.addon;
    });
    if (!legs.length) return null;
    var firstSet = legs[0].set;
    legs = legs.filter(function (r) { return r.set === firstSet; });
    if (legs.length < 2) return null;
    var source = [legs[0], legs[1], legs[2] || legs[0]];
    var pool = TRIO.variants || [];
    var aliases = TRIO.colorMap || { 'Hot Fudge': 'Dawn Brown', 'Volcanic Ash': 'Blue Flower Gray' };
    var sourceColors = source.map(function (r) { return optionValue(r.item, 'color'); });
    var colors = sourceColors.map(function (color) {
      var exact = pool.filter(function (v) { return String(v.color).toLowerCase() === color.toLowerCase(); })[0];
      return exact ? exact.color : (aliases[color] || color);
    });
    var sizes = ['XS', 'S', 'M', 'L', 'XL'];
    function variantsFor(size) {
      var variants = colors.map(function (color) {
        return pool.filter(function (v) { return v.color === color && v.size === size && v.available === true; })[0] || null;
      });
      if (variants.some(function (v) { return !v; })) return null;
      var counts = {};
      variants.forEach(function (v) { counts[v.id] = (counts[v.id] || 0) + 1; });
      if (variants.some(function (v) {
        return v.inventoryPolicy !== 'CONTINUE' && typeof v.inventoryQuantity === 'number' && v.inventoryQuantity < counts[v.id];
      })) return null;
      return variants;
    }
    var availableSizes = sizes.filter(function (size) { return !!variantsFor(size); });
    var signature = firstSet + '|' + sourceColors.join('|');
    if (signature !== trioSource) {
      trioSource = signature;
      if (!trioSizeChosen) {
        var legSize = optionValue(source[0].item, 'size');
        trioSize = availableSizes.indexOf(legSize) !== -1 ? legSize : '';
      }
    }
    var variants = variantsFor(trioSize);
    var leadImage = (variants && variants[0].image) || (pool.filter(function (v) { return v.color === colors[0] && v.image; })[0] || {}).image || '';
    return { trio: true, colors: colors, sourceColors: sourceColors, parent: firstSet,
      size: trioSize, sizes: sizes, availableSizes: availableSizes, variants: variants,
      image: leadImage, price: Number(TRIO.price), compare: Number(TRIO.compare),
      available: !!variants && !!TRIO.productId };
  }

  /* --------------------------------------------------------------- paint */

  function paint() {
    if (!cart) return;
    guardTankTrioCheckout(cart);
    guardBraCheckout(cart);
    var allRows = ordered((cart.items || []).map(read));
    var rows = allRows.filter(function (r) { return !protectionLine(r.item); });
    rowsNow = rows;
    var t = totals(allRows);
    guardProtectionCheckout(cart);
    renderProtection(cart);
    if (el.compare) {
      var showCompare = rows.length > 0 && Number.isFinite(t.compare) && Number.isFinite(t.total) && t.compare > t.total && t.saved > 0;
      el.compare.hidden = !showCompare;
      el.compare.textContent = showCompare ? money(t.compare) : '';
    }

    el.title.textContent = (S.title || 'Your bag') + ' (' + ((cart.item_count || 0) - protectionItems(cart).reduce(function (n, i) { return n + i.quantity; }, 0) + (cart.items || []).reduce(function (n, i) { return n + (braInfo(i) ? 2 * i.quantity : 0); }, 0)) + ')';

    /* WHAT THE THRESHOLD IS MEASURED AGAINST.

       The $2.99 package protection used to be subtracted before the comparison, so a bag
       could read "$1.50 away" while Shopify's own rate condition - which reads the cart
       subtotal, and protection IS a line in it - had already cleared. The bag was the
       pessimistic one of the two, which is the quieter way to be wrong but wrong all the
       same: a shopper turning protection ON is moving toward free shipping, and the bag
       told them they had not moved. Same number as the rate card now. */
    var shipBasis = t.total;
    var freeShip = qualifiesForFreeShipping(rows, shipBasis);

    if (el.ship) el.ship.textContent = freeShip
      ? (S.shipping_free || 'FREE')
      : (S.shipping_else || 'Calculated at checkout');
    if (el.shipRow) el.shipRow.classList.toggle('sb-cart__row--free', freeShip);

    if (!rows.length) {
      el.scroll.innerHTML = '<p class="sb-cart__empty">' + esc(S.empty || 'Your bag is empty.') + '</p>';
      el.foot.hidden = true;
      return;
    }
    el.foot.hidden = false;

    var html = shippingBannerHtml(freeShip, rows, shipBasis);
    html += rows.map(lineHtml).join('');
    var up = pickUpsell(rows);
    if (up) html += upsellHtml(up);
    el.scroll.innerHTML = html;
    fitLineTitles();

    if (el.saved) el.saved.textContent = Number.isFinite(t.saved) && t.saved > 0 ? '−' + money(t.saved) : money(0);
    el.total.textContent = money(t.total);
    el.go.textContent = 'Checkout Securely';
  }

  /* ONE LINE, WHATEVER THE DEVICE.

     "UltraSculpt(tm) Tummy Control Leggings" is 35 characters in a column that is about
     200px wide on a phone, so it wrapped to two. No fixed font-size fixes that: the column
     is what is left after the thumbnail and the price, so its width moves with the
     viewport, with the price's digit count, and with whether the row is a bundle row
     (which re-grids the whole line). So measure rather than guess - the CSS makes the
     title nowrap and clip, and this steps the size down until the text fits the box it is
     actually in, stopping at a floor so it can never shrink to unreadable.

     Run after every paint, on open (a bag painted while closed measures 0 and cannot be
     fitted), and on resize and rotate. */
  var TITLE_MAX_STEPS = 48, TITLE_MIN_PX = 9.5;

  /* MEASURE THE TEXT, NOT THE BOX IT WAS CUT TO FIT.

     The first version compared scrollWidth with clientWidth. On an element carrying
     text-overflow: ellipsis that comparison is unreliable - once the text is ellipsized
     the browser can report scrollWidth as the CLIPPED width, so the two are equal and
     the loop exits on its first pass. The title then stays at full size and simply gets
     cut, which is the exact thing this function exists to prevent, while any check built
     the same way agrees that it fits. It measured the symptom away.

     So measure the string itself, off to one side, in the same font at the candidate
     size, where nothing is clipping anything. */
  var measurer = null;
  function titleTextWidth(t, size) {
    if (!measurer) {
      measurer = document.createElement('span');
      measurer.setAttribute('aria-hidden', 'true');
      measurer.style.cssText = 'position:absolute;left:-9999px;top:0;white-space:nowrap;visibility:hidden;padding:0;margin:0';
      document.body.appendChild(measurer);
    }
    var cs = window.getComputedStyle(t);
    measurer.style.fontFamily = cs.fontFamily;
    measurer.style.fontWeight = cs.fontWeight;
    measurer.style.fontStyle = cs.fontStyle;
    measurer.style.letterSpacing = cs.letterSpacing;
    measurer.style.fontSize = size + 'px';
    measurer.textContent = t.textContent;
    return measurer.getBoundingClientRect().width;
  }

  function fitLineTitles() {
    if (!el.scroll) return;
    var titles = el.scroll.querySelectorAll('.sb-line__t');
    for (var i = 0; i < titles.length; i++) {
      var t = titles[i];
      t.style.fontSize = '';
      // Hidden, or not laid out yet: nothing to measure, and guessing would be worse.
      var box = t.clientWidth;
      if (!box) continue;
      var size = parseFloat(window.getComputedStyle(t).fontSize) || 15;
      var steps = 0;
      while (titleTextWidth(t, size) > box - 1 && size > TITLE_MIN_PX && steps++ < TITLE_MAX_STEPS) {
        size -= 0.25;
      }
      t.style.fontSize = size + 'px';
    }
  }

  var fitPending = null;
  function fitLineTitlesSoon() {
    if (fitPending) return;
    fitPending = requestAnimationFrame(function () {
      fitPending = null;
      fitLineTitles();
    });
  }
  window.addEventListener('resize', fitLineTitlesSoon);
  window.addEventListener('orientationchange', fitLineTitlesSoon);

  /* HOW MANY, NOT JUST HOW MUCH.

     The bag had no quantity anywhere, so a line holding two pairs looked exactly like a
     line holding one - same photo, same name, same colour and size - and only the price
     gave it away. That is how "$31.40" reads as a wrong price for one pair rather than
     the right price for two. It is easy to land on: take a 3-pair bag (2 paid + 1 free)
     and drop one pair, and Shopify un-discounts the free one and merges what is left
     into a SINGLE line of two. Nothing was mispriced; the bag just never said two.

     Only shown above one, where it is news. */
  function qtyLabel(r) {
    return r.qty > 1 ? ' <span class="sb-line__qty">Qty ' + esc(String(r.qty)) + '</span>' : '';
  }

  /* WHICH TIER TO SAY.

     A tiered offer earns a different sentence at different quantities: one pair of the
     Everyday legging should be told "Buy 2, 10% Off", because that is the next thing worth
     doing; two or more should be told "Buy 3, 20% Off". Both strings come from cl-offer -
     the bag picks between them, it does not write them.

     Counted across the WHOLE bag, not down one line: a Buy-X offer splits into two cart
     lines the moment it fires, so a line's own quantity is not how many the shopper has. */
  function productQty(pid) {
    var c = CART_NOW || cart;
    if (!c || !c.items) return 0;
    var n = 0;
    for (var i = 0; i < c.items.length; i++) {
      if (String(c.items[i].product_id) === String(pid)) n += Number(c.items[i].quantity) || 0;
    }
    return n;
  }

  function offerLabelFor(it) {
    var pid = String(it.product_id);
    var tiers = OFFER_TIERS[pid];
    if (tiers && tiers.length) {
      var i = Math.min(productQty(pid), tiers.length) - 1;
      return tiers[i < 0 ? 0 : i];
    }
    return OFFER_LABELS[pid] || '';
  }

  function lineHtml(r) {
    if (braInfo(r.item)) return braRowsHtml(r);
    var it = r.item;
    var right = r.free
      ? (r.compare > 0 ? '<s class="sb-line__was">' + money(r.compare / r.qty) + '</s>' : '') +
        '<b class="sb-line__now sb-line__now--free">' + money(0) + '</b>'
      : (r.compare > r.effective
          ? '<s class="sb-line__was">' + money(r.compare / r.qty) + '</s>' : '') +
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
    // V10 offers are indivisible 2/4/6-pair sets, priced by Shopify's Function.
    // Retain the legacy renderer unchanged for all other product IDs.
    var v10 = isLeggings(it) &&
      prop(it, '_clx_v10_bundle') === r.set && r.set &&
      /^[123]$/.test(prop(it, '_clx_v10_tier'));
    // Cart thumbnail only: use the approved walking pose for V10 Black.
    // Do not mutate the cart item, variant media, main gallery or upsell images.
    var cartImage = it.image;
    if (String(it.product_id) === '8057659490355' && (it.options_with_values || []).some(function (option) {
      return /^(color|colour)$/i.test(String(option.name).trim()) &&
        /^black$/i.test(String(option.value).trim());
    })) {
      cartImage = 'https://cdn.shopify.com/s/files/1/0670/5181/4963/files/clx-v8-black-walking-reference.png?v=1793964678';
    }
    if (braSingleLine(it)) {
      /* The single-bra product carries no media of its own, so the trio's own
         per-colour cart photo is the honest image for this line. */
      var braPack = braGroupPack(it), braSlotIndex = setSlot(it) - 1;
      if (braPack) cartImage = (braPack.images || [])[braSlotIndex] || braPack.image || cartImage;
      under = '<div class="sb-line__meta sb-line__meta--v10">' +
        (r.free ? '<span class="sb-line__tag">BUY 1, GET 2 FREE</span>' : '<span class="sb-line__pair">Buy 1, Get 2 FREE</span>') +
        '<button type="button" class="sb-line__rm" data-sb-remove-set="' + esc(r.set) + '">Remove bundle</button></div>';
    } else if (tankTrioLine(it)) {
      under = '<div class="sb-line__meta sb-line__meta--v10">' +
        (r.free ? '<span class="sb-line__tag">BUY 1, GET 2 FREE</span>' : '<span class="sb-line__pair">Buy 1, Get 2 FREE</span>') +
        '<button type="button" class="sb-line__rm" data-sb-remove-set="' + esc(r.set) + '">Remove bundle</button></div>';
    } else if (v10) {
      /* The FREE pairs wear the same red badge the rest of the bag uses for a free
         line - sb-line__tag - rather than the muted sentence the paid pairs get, so
         "this one costs nothing" reads at a glance instead of being spelled out. The
         tier comes from the line itself, so a 4-pair bag says GET 2 and a 6-pair bag
         says GET 3. Remove bundle stays on every row of the set: a V10 bundle is
         indivisible and any row has to be able to take the whole thing out. */
      var tier = prop(it, '_clx_v10_tier');
      var v10Offer = 'Buy ' + esc(tier) + ', Get ' + esc(tier) + ' FREE';
      under = '<div class="sb-line__meta sb-line__meta--v10">' +
        (r.free
          ? '<span class="sb-line__tag">BUY ' + esc(tier) + ', GET ' + esc(tier) + ' FREE</span>'
          : '<span class="sb-line__pair">' + v10Offer + '</span>') +
        '<button type="button" class="sb-line__rm" data-sb-remove-set="' + esc(r.set) + '">Remove bundle</button>' +
        '</div>';
    } else if (r.free) {
      /* The free line says the offer the PRODUCT is on, not the panel's generic one. A
         Buy 2 Get 1 Free product showed a free pair tagged "BUY 1, GET 1 FREE" directly
         under a paid line reading "Buy 2, Get 1 Free" - the bag disagreeing with itself
         about the offer the shopper had just earned. */
      var freeOffer = offerLabelFor(it);
      under = '<span class="sb-line__tag">' +
        esc(freeOffer ? freeOffer.toUpperCase() : (S.offer_tag || 'BUY 1, GET 1 FREE')) + '</span>';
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
    } else if (offerLabelFor(it)) {
      /* The offer this product is on, said on the line itself, because a shopper
         who cannot see it has no reason to add the second pair. Its own chip, not
         the red sb-line__tag: in this bag red means "this line costs nothing", and
         a paid line wearing it would be the bag contradicting its own prices. */
      under = '<div class="sb-line__meta">' +
        '<span class="sb-line__pair sb-line__pair--offer">' + esc(offerLabelFor(it)) + '</span>' +
        '<button type="button" class="sb-line__rm" data-sb-remove="' + esc(it.key) + '">' +
          esc(S.remove || 'Remove') + '</button></div>';
    } else {
      under = '<button type="button" class="sb-line__rm" data-sb-remove="' + esc(it.key) + '">' +
        esc(S.remove || 'Remove') + '</button>';
    }

    return '' +
      '<div class="sb-line' + (r.free ? ' sb-line--free' : '') + '">' +
        (cartImage ? '<img class="sb-line__img" src="' + esc(img(cartImage, 180)) + '" alt="" loading="lazy" width="76" height="76">' : '') +
        '<div class="sb-line__mid">' +
          '<p class="sb-line__t">' + titleHtml(r.name) + '</p>' +
          '<p class="sb-line__v">' + variantLine(it) + qtyLabel(r) + '</p>' +
          under +
        '</div>' +
        '<div class="sb-line__right">' + right + '</div>' +
      '</div>';
  }

  function upsellHtml(v) {
    if (v.braPack) return braPackHtml(v);
    if (v.trio) return tankTrioHtml(v);
    var was = v.compare > v.price ? '<s>' + money(v.compare) + '</s>' : '';
    return '' +
      '<div class="sb-up">' +
        '<p class="sb-up__k">' + esc(UP.kicker || 'Match your leggings') + '</p>' +
        '<div class="sb-up__row">' +
          (v.image ? '<img class="sb-up__img" src="' + esc(img(v.image, 160)) + '" alt="" loading="lazy" width="54" height="54">' : '') +
          '<div class="sb-up__mid">' +
            '<p class="sb-up__t">' + titleHtml(UP.title) + '</p>' +
            '<p class="sb-up__v">' + esc((UP.in_label || 'In') + ' ' + v.color + ', ' + (UP.size_label || 'size') + ' ' + v.size) + '</p>' +
            '<p class="sb-up__p"><b>' + money(v.price) + '</b> ' + was + '</p>' +
          '</div>' +
          '<button type="button" class="sb-up__add" data-sb-add-upsell="' + v.id + '" data-sb-cmp="' + v.compare + '">' +
            esc(UP.cta || '+ ADD') + '</button>' +
        '</div>' +
      '</div>';
  }

  function tankTrioHtml(v) {
    var options = '<option value=""' + (!v.size ? ' selected' : '') + '>Size</option>' + v.sizes.map(function (size) {
      var available = v.availableSizes.indexOf(size) !== -1;
      return '<option value="' + esc(size) + '"' + (size === v.size ? ' selected' : '') + (!available ? ' disabled' : '') + '>' +
        esc(size + (available ? '' : ' — unavailable')) + '</option>';
    }).join('');
    var colors = v.colors.map(function (color, index) {
      var hex = (UP.hex || {})[color] || '#777777';
      if (!/^#[0-9a-f]{6}$/i.test(hex)) hex = '#777777';
      return '<span class="sb-trio__color" title="' + esc(color + (index === 0 ? ' — paid tank' : ' — free tank')) + '">' +
        '<i style="background:' + hex + '" aria-hidden="true"></i>' + esc(color) + '</span>';
    }).join('');
    return '<div class="sb-up sb-up--trio">' +
      '<p class="sb-up__k">' + esc(UP.kicker || 'Match your leggings') + '</p>' +
      '<div class="sb-trio__grid">' +
        (v.image ? '<img class="sb-up__img sb-trio__image" src="' + esc(img(v.image, 160)) + '" alt="' + esc(v.colors[0] + ' tank') + '" width="54" height="54">' : '') +
        '<p class="sb-up__t sb-trio__title">' + titleHtml(UP.title) + '</p>' +
        '<div class="sb-trio__details"><span class="sb-trio__lead" title="' + esc(v.colors[0]) + '">In ' + esc(v.colors[0]) + '</span>' +
          '<label class="sb-trio__size">size <select data-sb-trio-size aria-label="Size for all three tanks">' + options + '</select></label></div>' +
        '<p class="sb-trio__price"><b>' + money(v.price) + '</b> <s>' + money(v.compare) + '</s></p>' +
        '<span class="sb-line__tag sb-trio__promo">BUY 1, GET 2 FREE</span>' +
        '<button type="button" class="sb-up__add sb-trio__add" data-sb-add-trio' + (!v.available ? ' disabled' : '') +
          ' aria-label="Add three matching tanks for ' + esc(money(v.price)) + '">+ ADD 3</button>' +
      '</div>' +
      '<div class="sb-trio__colors" aria-label="Three tank colours, first paid and next two free">' + colors + '</div>' +
      (!v.available ? '<p class="sb-trio__note">' + (v.availableSizes.length ? (v.size ? 'This size is unavailable for this colour combination.' : 'Choose one size for all three tanks.') : 'This colour combination is currently unavailable.') + '</p>' : '') +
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
      .then(reconcileProtection)
      .then(function (c) { verifyPendingTankTrio(c); verifyPendingBra(c); cart = c; CART_NOW = c; paint(); document.dispatchEvent(new CustomEvent('sb:cart:painted', { detail: { cart: c } })); return c; })
      .catch(fail);
  }

  function change(key, qty) {
    if (busy || protectionBusy) return;
    busy = true;
    el.err.textContent = '';
    fetch('/cart/change.js', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json', Accept: 'application/json' },
      body: JSON.stringify({ id: key, quantity: qty })
    })
      .then(function (r) { return r.json().then(function (d) { if (!r.ok) throw new Error(d.description || d.message); return d; }); })
      .then(reconcileProtection)
      .then(function (c) { verifyPendingTankTrio(c); verifyPendingBra(c); cart = c; CART_NOW = c; paint(); })
      .catch(fail)
      .then(function () { busy = false; guardProtectionCheckout(cart); renderProtection(cart); });
  }

  /* Take a whole set out in ONE request.

     Two calls to /cart/change.js would repaint an incoherent bag in between -
     a free pair with nothing paid for above it, priced at zero - and if the
     second call failed that is where the shopper would be left. /cart/update.js
     takes a map of line keys and applies them together. */
  function removeSet(set) {
    if (busy || protectionBusy || !cart) return;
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
      .then(reconcileProtection)
      .then(function (c) { verifyPendingTankTrio(c); verifyPendingBra(c); cart = c; CART_NOW = c; paint(); })
      .catch(fail)
      .then(function () { busy = false; guardProtectionCheckout(cart); renderProtection(cart); });
  }

  function addUpsell(btn) {
    if (busy || protectionBusy) return;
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
      .then(function () { busy = false; guardProtectionCheckout(cart); renderProtection(cart); btn.removeAttribute('aria-busy'); });
  }

  function addTankTrio(btn) {
    if (busy || protectionBusy) return;
    if (trioCheckoutBlocked) {
      fail(new Error('Please reopen your bag and remove the incomplete tank offer before trying again.'));
      return;
    }
    if (TRIO.checkoutReady !== true) {
      fail(new Error('This three-tank offer is available for preview only.'));
      return;
    }
    var selection = pickTankTrio(rowsNow);
    if (!selection || !selection.available) { paint(); return; }
    busy = true;
    btn.disabled = true;
    btn.setAttribute('aria-busy', 'true');
    el.err.textContent = '';
    var group = 'tank-trio-' + Date.now() + '-' + Math.random().toString(36).slice(2, 10);
    var items = selection.variants.map(function (variant, index) {
      return { id: Number(variant.id), quantity: 1, properties: {
        _sb_addon: '1', _sb_set: group, _sb_pair: String(index + 1), _sb_name: UP.title,
        _clx_tank_trio: group, _clx_tank_slot: String(index + 1), _clx_tank_parent: selection.parent
      } };
    });
    fetch('/cart/add.js', {
      method: 'POST', headers: { 'Content-Type': 'application/json', Accept: 'application/json' },
      body: JSON.stringify({ items: items })
    }).then(function (r) {
      return r.json().then(function (data) { if (!r.ok) throw new Error(data.description || data.message); return data; });
    }).then(function () {
      return fetch('/cart.js', { headers: { Accept: 'application/json' } });
    }).then(function (r) {
      if (!r.ok) throw new Error('The tank offer could not be verified.');
      return r.json();
    }).then(function (c) {
      if (!validTankTrio(c, group, selection.variants)) throw new Error('The tank offer price could not be verified.');
      cart = c; CART_NOW = c; paint();
      document.dispatchEvent(new CustomEvent('sb:cart:painted', { detail: { cart: c } }));
    }).catch(function () {
      // An add error can still leave partial lines in Shopify. Remove only the
      // unique attempted group, then confirm none survived before unblocking.
      return rollbackTankTrio(group).then(function (c) {
        verifyPendingTankTrio(c); verifyPendingBra(c);
        cart = c; CART_NOW = c; paint();
        document.dispatchEvent(new CustomEvent('sb:cart:painted', { detail: { cart: c } }));
        fail(new Error('The three-tank offer could not be added at ' + money(Number(TRIO.price)) + '. No tanks from this attempt were kept. Please try again.'));
      }).catch(function () {
        trioUnverifiedGroup = group;
        trioCheckoutBlocked = true;
        el.go.disabled = true;
        el.go.setAttribute('aria-disabled', 'true');
        fail(new Error('We could not verify or remove the tank offer. Reopen your bag and remove the tank bundle before checkout.'));
      });
    }).then(function () {
      busy = false; guardProtectionCheckout(cart); renderProtection(cart);
      btn.disabled = false;
      btn.removeAttribute('aria-busy');
    });
  }

  function rollbackTankTrio(group) {
    return fetch('/cart.js', { headers: { Accept: 'application/json' } }).then(function (r) {
      if (!r.ok) throw new Error('Could not check the tank offer.');
      return r.json();
    }).then(function (c) {
      if (!c || !Array.isArray(c.items)) throw new Error('Invalid cart response.');
      var attempted = tankTrioItems(c, group);
      if (!attempted.length) return c;
      var updates = {};
      attempted.forEach(function (i) {
        if (!i.key) throw new Error('The tank offer could not be removed.');
        updates[i.key] = 0;
      });
      return fetch('/cart/update.js', {
        method: 'POST', headers: { 'Content-Type': 'application/json', Accept: 'application/json' },
        body: JSON.stringify({ updates: updates })
      }).then(function (r) {
        if (!r.ok) throw new Error('The tank offer could not be removed.');
        return r.json();
      }).then(function (remaining) {
        if (!remaining || !Array.isArray(remaining.items) || tankTrioItems(remaining, group).length) {
          throw new Error('The tank offer removal could not be confirmed.');
        }
        return remaining;
      });
    });
  }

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
  // A size is offerable only once the catalog names all three of its singles
  // and the ASIN they are fulfilled as.
  function braVariant(pack, size) {
    return (pack && pack.variants || []).filter(function (v) {
      return String(v.size).toUpperCase() === size && v.available === true &&
        Array.isArray(v.singles) && v.singles.length === 3 && !!v.asin;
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
    if (BRA.enabled !== true || rows.some(function (r) { return braInfo(r.item) || braSingleLine(r.item); })) return null;
    var legs = rows.filter(function (r) { return isLeggings(r.item) && !r.addon; });
    /* No leggings in the bag is no longer a reason to show nothing: rank the packs
       against whatever IS in it, which still matches on colour where it can. */
    if (!legs.length) {
      legs = rows.filter(function (r) {
        return !r.addon && !braInfo(r.item) && !braSingleLine(r.item);
      });
    }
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
      '<div class="sb-bras__kicker"><span>MATCH YOUR LEGGINGS</span><span class="sb-bras__event">Winter Sale</span></div>' +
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
    return braGroupItems(c, attempt);
  }
  function validBraAttempt(c, attempt, singles) {
    return validBraGroup(c, attempt, singles);
  }
  function guardBraCheckout(c) {
    if (BRA.enabled !== true) return;
    braCheckoutBlocked = !!braPending || (c.items || []).some(function (i) {
      /* A group whose discount has not applied, or that has lost a line, must
         not reach checkout: it would charge for bras the bag shows as free. */
      if (prop(i, '_pack_group') && String(i.product_id) === String(BRA.singleProductId)) {
        return !validBraGroup(c, prop(i, '_pack_group'));
      }
      // Legacy packs added as one native line, still sitting in older bags.
      return prop(i, '_clx_bra_attempt') && String(i.product_id) === String(BRA.productId) &&
        (!braInfo(i) || i.quantity !== 1 || Number(i.original_price) !== Number(BRA.price) ||
          Number(i.final_price) !== Number(BRA.price));
    });
    el.go.disabled = braCheckoutBlocked || trioCheckoutBlocked;
    if (el.go.disabled) el.go.setAttribute('aria-disabled', 'true');
    else el.go.removeAttribute('aria-disabled');
  }
  function verifyPendingBra(c) {
    if (!braPending || !c || !Array.isArray(c.items)) return;
    if (!braGroupItems(c, braPending).length || validBraGroup(c, braPending)) braPending = '';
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
    if (busy || protectionBusy || braCheckoutBlocked) return Promise.resolve();
    var selection = pickBraPack(rowsNow);
    if (!selection || !selection.variant) { repaintBra('[data-sb-bra-size]'); return Promise.resolve(); }
    var pack = selection.pack, size = selection.variant;
    busy = true; btn.disabled = true; btn.setAttribute('aria-busy', 'true'); el.err.textContent = '';
    var group = 'bra-pack-' + Date.now() + '-' + Math.random().toString(36).slice(2, 10);
    braPending = group; guardBraCheckout(cart);
    /* Three lines, one per colour, all stamped with the one ASIN they are
       fulfilled as. No price is sent and none is implied: the bag reads back
       what Shopify charged, and refuses to continue if the discount missed. */
    var items = size.singles.map(function (variantId, index) {
      return { id: Number(variantId), quantity: 1, properties: {
        _sb_addon: '1', _sb_set: group, _sb_pair: String(index + 1),
        _pack_group: group, _pack_index: String(index + 1), _pack_asin: String(size.asin),
        _clx_bra_attempt: group, _clx_bra_pack: pack.id, _clx_bra_size: String(size.size),
        _clx_bra_parent: selection.parent
      } };
    });
    return braCartRequest('cart/add.js', { items: items })
      .then(function () { return braCartRequest('cart.js'); }).then(function (c) {
      if (!validBraGroup(c, group, size.singles)) throw new Error('The pack price could not be verified.');
      braPending = ''; cart = c; CART_NOW = c; paint();
      document.dispatchEvent(new CustomEvent('sb:cart:painted', { detail: { cart: c } }));
    }).catch(function () {
      return rollbackBraPack(group).then(function (c) {
        braPending = ''; cart = c; CART_NOW = c; paint();
        fail(new Error('The sports bra pack could not be added at ' + money(Number(BRA.price)) + '. No bras from this attempt were kept. Please try again.'));
      }).catch(function () {
        braPending = group; braCheckoutBlocked = true; el.go.disabled = true; el.go.setAttribute('aria-disabled', 'true');
        fail(new Error('We could not verify or remove the sports bra pack. Reopen your bag and remove this pack before checkout.'));
      });
    }).then(function () { busy = false; guardProtectionCheckout(cart); renderProtection(cart); btn.removeAttribute('aria-busy'); if (btn.isConnected) btn.disabled = false; });
  }

  /* One optional, native protection line. The server is the only price source. */
  function protectionEnabled() {
    return PROTECTION.enabled === true && Number(PROTECTION.productId) > 0 &&
      Number(PROTECTION.variantId) > 0 && Number(PROTECTION.price) === 299;
  }
  function protectionLine(item) {
    return protectionEnabled() && String(item.product_id) === String(PROTECTION.productId);
  }
  function protectionItems(c) {
    return (c && c.items || []).filter(protectionLine);
  }
  function otherProtectionPresent(c) {
    return (c && c.items || []).some(function (item) {
      return String(item.product_id) === '7920198287411' || String(item.handle || '').toLowerCase() === 'kaching-cart-toggle';
    });
  }
  function protectionMerchandise(c) {
    return (c && c.items || []).filter(function (i) { return !protectionLine(i); });
  }
  function protectionCharge(c) {
    return protectionItems(c).reduce(function (sum, i) { return sum + Number(i.final_price) * Number(i.quantity); }, 0);
  }
  function protectionValid(c) {
    var lines = protectionItems(c);
    return lines.length === 1 && Number(lines[0].variant_id || lines[0].id) === Number(PROTECTION.variantId) &&
      Number(lines[0].quantity) === 1 && Number(lines[0].original_price) === 299 && Number(lines[0].final_price) === 299 &&
      (lines[0].final_line_price == null || Number(lines[0].final_line_price) === 299);
  }
  function protectionPreference(c) {
    if (protectionChoice !== null) return protectionChoice;
    var attribute = c && c.attributes && c.attributes.clx_package_protection;
    if (attribute === 'off' || attribute === 'on') return attribute === 'on';
    try {
      var stored = window.localStorage.getItem('clxProtection:' + PROTECTION.variantId);
      if (stored === 'off' || stored === 'on') return stored === 'on';
    } catch (e) {}
    return true;
  }
  function rememberProtection(choice) {
    protectionChoice = choice;
    try { window.localStorage.setItem('clxProtection:' + PROTECTION.variantId, choice ? 'on' : 'off'); } catch (e) {}
  }
  function protectionRequest(path, data) {
    var prefix = window.Shopify && window.Shopify.routes && window.Shopify.routes.root || '/';
    return fetch(prefix + path, data ? {
      method: 'POST', headers: { 'Content-Type': 'application/json', Accept: 'application/json' }, body: JSON.stringify(data)
    } : { headers: { Accept: 'application/json' } }).then(function (r) {
      return r.json().then(function (body) {
        if (!r.ok) throw new Error(body.description || body.message || 'Unable to update package protection.');
        return body;
      });
    });
  }
  function protectionCart(c) {
    if (!c || !Array.isArray(c.items) || !Number.isFinite(Number(c.total_price))) throw new Error('Unable to verify your bag.');
    return c;
  }
  function removeProtection(c, preference) {
    var updates = {};
    protectionItems(c).forEach(function (i) { if (!i.key) throw new Error('Unable to verify protection.'); updates[i.key] = 0; });
    var value = preference ? 'on' : 'off';
    if (!Object.keys(updates).length && ((c.attributes || {}).clx_package_protection === value || protectionChoice === null)) return Promise.resolve(c);
    return protectionRequest('cart/update.js', { updates: updates, attributes: { clx_package_protection: value } })
      .then(protectionCart).then(function (next) {
        if (protectionItems(next).length) throw new Error('Unable to remove package protection.');
        return next;
      });
  }
  function reconcileProtection(c) {
    if (!protectionEnabled()) return Promise.resolve(c);
    if (protectionFlight) return protectionFlight;
    protectionCart(c);
    protectionBusy = true;
    guardProtectionCheckout(c);
    renderProtection(c);
    var desired = protectionPreference(c) && PROTECTION.available === true && protectionMerchandise(c).length > 0 && !otherProtectionPresent(c);
    var wasAdding = false;
    protectionFlight = Promise.resolve(c).then(function (current) {
      if (!desired) return removeProtection(current, protectionPreference(current));
      var lines = protectionItems(current);
      if (lines.length) {
        if (lines.some(function (i) { return Number(i.variant_id || i.id) !== Number(PROTECTION.variantId) || Number(i.original_price) !== 299 || Number(i.final_price) !== 299; })) {
          throw new Error('Package protection is not available at the displayed price.');
        }
        var updates = {};
        lines.forEach(function (i, index) { if (index || i.quantity !== 1) updates[i.key] = index ? 0 : 1; });
        var explicitOn = protectionChoice === true && (current.attributes || {}).clx_package_protection !== 'on';
        if (!Object.keys(updates).length && !explicitOn) return current;
        return protectionRequest('cart/update.js', { updates: updates, attributes: { clx_package_protection: 'on' } });
      }
      wasAdding = true;
      return protectionRequest('cart/add.js', { items: [{ id: Number(PROTECTION.variantId), quantity: 1,
        properties: { _clx_package_protection: '1' } }] })
        .then(function () { return protectionRequest('cart.js'); })
        .then(protectionCart).then(function (added) {
          if (!protectionValid(added)) throw new Error('Unable to verify the protection price.');
          if (protectionChoice === true && (added.attributes || {}).clx_package_protection !== 'on') {
            return protectionRequest('cart/update.js', { attributes: { clx_package_protection: 'on' } });
          }
          return added;
        });
    }).then(protectionCart).then(function (next) {
      if (desired && !protectionValid(next)) throw new Error('Unable to verify package protection.');
      protectionUnverified = false;
      return next;
    }).catch(function () {
      // Optional-service failures never silently leave a fee or retry an add.
      rememberProtection(false);
      return protectionRequest('cart.js').then(protectionCart).then(function (fresh) {
        return removeProtection(fresh, false);
      }).then(function (safe) {
        protectionUnverified = false;
        fail(new Error(wasAdding ? 'Package protection was not added. Continue without it, or try again.' : 'Package protection is off. Please try again if you want to add it.'));
        return safe;
      }).catch(function () {
        protectionUnverified = true;
        throw new Error('We could not confirm removal of package protection. Refresh your bag before checkout.');
      });
    }).then(function (next) {
      protectionBusy = false; protectionFlight = null;
      guardProtectionCheckout(next);
      return next;
    }, function (error) {
      protectionBusy = false; protectionFlight = null;
      guardProtectionCheckout(c);
      renderProtection(c);
      throw error;
    });
    return protectionFlight;
  }
  function guardProtectionCheckout(c) {
    if (!protectionEnabled()) return;
    var invalid = protectionItems(c).length > 0 && !protectionValid(c);
    el.go.disabled = !!(protectionMerchandise(c).length === 0 || busy || protectionBusy || protectionUnverified || invalid || braCheckoutBlocked || braPending || trioCheckoutBlocked);
    if (el.go.disabled) el.go.setAttribute('aria-disabled', 'true');
    else el.go.removeAttribute('aria-disabled');
  }
  function renderProtection(c) {
    if (!el.protection) return;
    var visible = protectionEnabled() && protectionMerchandise(c).length > 0 && !otherProtectionPresent(c);
    el.protection.hidden = !visible;
    if (!visible) { el.protection.innerHTML = ''; return; }
    var checked = protectionValid(c);
    var disabled = protectionBusy || busy || PROTECTION.available !== true;
    el.protection.innerHTML = '<div class="sb-protection__main"><div class="sb-protection__copy">' +
      '<div class="sb-protection__heading"><strong>' + (checked ? 'Package Protected' : 'Add package protection') + '</strong>' +
      '<button type="button" class="sb-protection__info" data-sb-protection-info aria-label="Package protection details" aria-expanded="false">i</button></div>' +
      '<p>Covers damage, loss &amp; theft in transit.</p></div>' +
      '<span class="sb-protection__price">' + money(Number(PROTECTION.price)) + '</span>' +
      '<button type="button" class="sb-protection__toggle" data-sb-protection-toggle role="switch" aria-label="Package protection, ' + esc(money(Number(PROTECTION.price))) + ' one time" aria-checked="' + checked + '"' +
      (disabled ? ' disabled' : '') + (protectionBusy ? ' aria-busy="true"' : '') + '><span></span></button></div>' +
      '<div class="sb-protection__details" data-sb-protection-details hidden><strong>We&#39;ve Got You Covered</strong><p>For loss, damage, theft, missing or wrong items, return to sender, and other carrier mistakes.</p><strong>No-Hassle Replacements</strong><p>Get fast replacements on easily approved claims.</p></div>' +
      (PROTECTION.available !== true ? '<p class="sb-protection__unavailable">Package protection is currently unavailable.</p>' : '');
  }
  function toggleProtection() {
    if (!protectionEnabled() || protectionBusy || busy || !cart || PROTECTION.available !== true) return Promise.resolve();
    rememberProtection(!protectionValid(cart));
    el.err.textContent = '';
    return reconcileProtection(cart).then(function (c) {
      cart = c; CART_NOW = c; paint();
      var toggle = root.querySelector('[data-sb-protection-toggle]');
      if (toggle && toggle.focus) toggle.focus({ preventScroll: true });
      document.dispatchEvent(new CustomEvent('sb:cart:painted', { detail: { cart: c } }));
    }).catch(fail);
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
    requestAnimationFrame(function () {
      requestAnimationFrame(function () { root.classList.add('is-in'); fitLineTitles(); });
    });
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
  /* Return to the last product, retaining its selected variant and preview URL.
     The global theme tracker covers product pages without this cart section. */
  (function () {
    var back = root.querySelector('.sb-cart__back');
    if (!back) return;
    function safeProductPath(value) {
      if (!value) return '';
      try {
        var url = new URL(value, window.location.origin);
        if (url.origin !== window.location.origin) return '';
        if (!/^(?:\/[a-z]{2}(?:-[a-z]{2})?)?(?:\/collections\/[^/]+)?\/products\/[^/]+\/?$/i.test(url.pathname)) return '';
        return url.pathname + url.search + url.hash;
      } catch (e) { return ''; }
    }
    function updateReturnLink() {
      var destination = '';
      if (window.CelesteLastProduct) {
        destination = window.CelesteLastProduct.resolve();
      } else {
        destination = safeProductPath(document.referrer);
        if (!destination) {
          try { destination = safeProductPath(window.sessionStorage.getItem('clxLastProduct')); } catch (e) {}
        }
      }
      // Direct cart visits without product history have a neutral browse fallback.
      back.setAttribute('href', destination || '/collections/all');
    }
    updateReturnLink();
    window.addEventListener('pageshow', updateReturnLink);
    back.addEventListener('click', updateReturnLink);
  })();


  if (el.close) el.close.addEventListener('click', shut);
  document.addEventListener('keydown', function (e) {
    if (!braModal && e.key === 'Escape' && root.classList.contains('is-open')) shut();
  });

  // Focus stays inside the panel while it is open.
  el.panel.addEventListener('keydown', function (e) {
    if (braModal || e.key !== 'Tab') return;
    var f = el.panel.querySelectorAll('button, [href], select, input, [tabindex]:not([tabindex="-1"])');
    if (!f.length) return;
    var first = f[0], last = f[f.length - 1];
    if (e.shiftKey && document.activeElement === first) { e.preventDefault(); last.focus(); }
    else if (!e.shiftKey && document.activeElement === last) { e.preventDefault(); first.focus(); }
  });

  el.scroll.addEventListener('click', function (e) {
    var braChart = e.target.closest('[data-sb-bra-chart]');
    if (braChart) { openBraChart(braChart); return; }
    var braAdd = e.target.closest('[data-sb-add-bra]');
    if (braAdd) { addBraPack(braAdd); return; }
    var rmSet = e.target.closest('[data-sb-remove-set]');
    if (rmSet) { removeSet(rmSet.getAttribute('data-sb-remove-set')); return; }
    var rm = e.target.closest('[data-sb-remove]');
    if (rm) { change(rm.getAttribute('data-sb-remove'), 0); return; }
    var trioAdd = e.target.closest('[data-sb-add-trio]');
    if (trioAdd) { addTankTrio(trioAdd); return; }
    var add = e.target.closest('[data-sb-add-upsell]');
    if (add) addUpsell(add);
  });

  el.scroll.addEventListener('change', function (e) {
    if (e.target.matches('[data-sb-bra-pack]')) { braPackId = e.target.value; repaintBra('[data-sb-bra-pack]'); return; }
    if (e.target.matches('[data-sb-bra-size]')) { braSize = e.target.value; repaintBra('[data-sb-bra-size]'); return; }
    if (!e.target.matches('[data-sb-trio-size]')) return;
    trioSize = e.target.value;
    trioSizeChosen = true;
    var scrollTop = el.scroll.scrollTop;
    paint();
    el.scroll.scrollTop = scrollTop;
    var select = el.scroll.querySelector('[data-sb-trio-size]');
    if (select) select.focus({ preventScroll: true });
  });

  root.addEventListener('click', function (e) {
    var toggle = e.target.closest('[data-sb-protection-toggle]');
    if (toggle) { toggleProtection(); return; }
    var info = e.target.closest('[data-sb-protection-info]');
    if (info) {
      var details = root.querySelector('[data-sb-protection-details]');
      if (details) { details.hidden = !details.hidden; info.setAttribute('aria-expanded', String(!details.hidden)); }
    }
  });

  el.go.addEventListener('click', function () {
    if (protectionEnabled() && (!cart || busy || protectionBusy || protectionUnverified || (protectionItems(cart).length && !protectionValid(cart)))) {
      fail(new Error('Please wait while your bag is updated.')); return;
    }
    if (braCheckoutBlocked || braPending) { fail(new Error('Please remove the unverified sports bra pack before checkout.')); return; }
    if (trioCheckoutBlocked) {
      fail(new Error('Please remove the incomplete tank offer before checkout.'));
      return;
    }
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

