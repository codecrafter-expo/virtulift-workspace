# -*- coding: utf-8 -*-
"""
Four follow-ups to the universal-cart cutover, applied to one theme.

1. THE BAG ICON OPENS THE BAG AGAIN.  assets/theme.js binds [data-cart-toggle] on
   document and, because the theme's cart type is 'drawer', calls preventDefault()
   and dispatches `cart-drawer:open` rather than letting the <a href="/cart">
   navigate.  The cutover disabled <cart-drawer>, so nothing answered the event and
   the header bag went dead - no drawer, no navigation, no console error.
   snippets/sb-cart-router.liquid now answers it.

2. PER-PRODUCT LINE NAME.  The clean cart name was one hard-coded product id.  It is
   a setting now, so a second product does not mean a second edit here.

3. PER-PRODUCT OFFER BADGE.  A line can say which offer it is on, next to its own
   remove control.  Per product, because the discount behind it is per product.

4. THE FREE-SHIPPING THRESHOLD IS SCOPED, AND VISIBLE BEFORE IT IS EARNED.  The bag
   claimed FREE over $75 on every product, including products whose rate card ships
   free at any amount (the V10 is on AutoDS Free Shipping) and products with no free
   tier at all.  The threshold now applies to a named list - the products that really
   do have it - and those bags get a countdown instead of silence.

5. THE SPORTS BRA CARD IN EVERY BAG.  It was gated on the bag holding one of the two
   leggings ids.  Every other product in the store got no upsell at all.

Backs every file up byte-for-byte before writing, refuses a MAIN theme without
--i-know-this-is-live, aborts if any anchor is not found exactly once, and checks
userErrors on every write (themeFilesUpsert reports HTTP 200 for a file it refused).
"""
import argparse, datetime, io, json, os, sys

sys.path.insert(0, os.environ.get("MR_LIB_DIR", ""))
import mr_lib as M

JS   = "assets/sb-cart.js"
CSS  = "assets/sb-cart.css"
SEC  = "sections/sb-cart.liquid"
RTR  = "snippets/sb-cart-router.liquid"

# --------------------------------------------------------------- sb-cart.js

JS_EDITS = [
("J1 per-product copy maps + threshold scope",
 """  function isLeggings(item) {
    return !!item && LEGGINGS.indexOf(String(item.product_id)) !== -1;
  }""",
 """  function isLeggings(item) {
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
    String(raw || '').split(/[\\r\\n]+/).forEach(function (line) {
      var cut = line.indexOf('|');
      if (cut < 1) return;
      var id = line.slice(0, cut).trim(), text = line.slice(cut + 1).trim();
      if (id && text) out[id] = text;
    });
    return out;
  }
  var LINE_NAMES = pairMap(CFG.lineNames);
  var OFFER_LABELS = pairMap(CFG.offerLabels);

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
  }"""),

("J2 line name from the table",
 """      name: String(item.product_id) === '8057659490355' ? 'UltraSculpt\u2122 Leggings' : (prop(item, '_sb_name') || item.product_title || '')""",
 """      name: LINE_NAMES[String(item.product_id)] ||
        (String(item.product_id) === '8057659490355' ? 'UltraSculpt\u2122 Leggings' : (prop(item, '_sb_name') || item.product_title || ''))"""),

("J3 free shipping judged per product",
 """  function qualifiesForFreeShipping(rows, total) {
    if (rows.some(function (r) { return r.set && !tankTrioLine(r.item) && !braSingleLine(r.item); })) return true;
    var t = CFG.freeShippingThreshold || 0;
    return t > 0 && total >= t;
  }""",
 """  function qualifiesForFreeShipping(rows, total) {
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
  }"""),

("J4 paint uses the banner builder",
 """    var html = freeShip ? '<div class="sb-cart__shipping-unlocked" role="status">' +
      '<div class="sb-cart__shipping-unlocked-title"><svg viewBox="0 0 24 24" fill="none" aria-hidden="true"><path d="M3 5h11v12H3V5Zm11 5h4l3 4v3h-7V10Z" stroke="currentColor" stroke-width="1.6" stroke-linejoin="round"/><circle cx="7" cy="18" r="2" fill="#edf7f4" stroke="currentColor" stroke-width="1.6"/><circle cx="18" cy="18" r="2" fill="#edf7f4" stroke="currentColor" stroke-width="1.6"/></svg>' +
      '<span>You&#39;ve unlocked <strong>FREE SHIPPING!</strong></span></div>' +
      '<div class="sb-cart__shipping-track" aria-hidden="true"><span></span></div></div>' : '';""",
 """    var html = shippingBannerHtml(freeShip, rows, t.total - protectionCharge(cart));"""),

("J5 offer badge on a plain line",
 """    } else {
      under = '<button type="button" class="sb-line__rm" data-sb-remove="' + esc(it.key) + '">' +
        esc(S.remove || 'Remove') + '</button>';
    }""",
 """    } else if (OFFER_LABELS[String(it.product_id)]) {
      /* The offer this product is on, said on the line itself, because a shopper
         who cannot see it has no reason to add the second pair. Its own chip, not
         the red sb-line__tag: in this bag red means "this line costs nothing", and
         a paid line wearing it would be the bag contradicting its own prices. */
      under = '<div class="sb-line__meta">' +
        '<span class="sb-line__pair sb-line__pair--offer">' + esc(OFFER_LABELS[String(it.product_id)]) + '</span>' +
        '<button type="button" class="sb-line__rm" data-sb-remove="' + esc(it.key) + '">' +
          esc(S.remove || 'Remove') + '</button></div>';
    } else {
      under = '<button type="button" class="sb-line__rm" data-sb-remove="' + esc(it.key) + '">' +
        esc(S.remove || 'Remove') + '</button>';
    }"""),

("J5b the free line wears the product's own offer",
 """    } else if (r.free) {
      under = '<span class="sb-line__tag">' + esc(S.offer_tag || 'BUY 1, GET 1 FREE') + '</span>';""",
 """    } else if (r.free) {
      /* The free line says the offer the PRODUCT is on, not the panel's generic one. A
         Buy 2 Get 1 Free product showed a free pair tagged "BUY 1, GET 1 FREE" directly
         under a paid line reading "Buy 2, Get 1 Free" - the bag disagreeing with itself
         about the offer the shopper had just earned. */
      var freeOffer = OFFER_LABELS[String(it.product_id)];
      under = '<span class="sb-line__tag">' +
        esc(freeOffer ? freeOffer.toUpperCase() : (S.offer_tag || 'BUY 1, GET 1 FREE')) + '</span>';"""),

("J6 bra card is offered in every bag",
 """    if (BRA.enabled === true && rows.some(function (r) { return isLeggings(r.item); })) return pickBraPack(rows);""",
 """    /* The bras used to be offered only to a bag holding one of the two leggings
       ids, so every other product in the store got no upsell at all. The card is
       catalogue data, not legging data - the pack ranking just falls back to the
       catalogue order when it has no colour to match. */
    if (BRA.enabled === true) {
      var bras = pickBraPack(rows);
      if (bras) return bras;
    }"""),

("J7 bra pack ranks against whatever is in the bag",
 """    var legs = rows.filter(function (r) { return isLeggings(r.item) && !r.addon; });
    if (!legs.length) return null;
    var lead = legs[0], source = lead.set || lead.item.key;""",
 """    var legs = rows.filter(function (r) { return isLeggings(r.item) && !r.addon; });
    /* No leggings in the bag is no longer a reason to show nothing: rank the packs
       against whatever IS in it, which still matches on colour where it can. */
    if (!legs.length) {
      legs = rows.filter(function (r) {
        return !r.addon && !braInfo(r.item) && !braSingleLine(r.item);
      });
    }
    if (!legs.length) return null;
    var lead = legs[0], source = lead.set || lead.item.key;"""),
]

# ----------------------------------------------------------- sb-cart.liquid

SEC_EDITS = [
("S1 publish the new tables into the config",
 """      "leggingsProductIds": {{ section.settings.leggings_product_ids | default: '8057659490355,8021469331507' | json }},""",
 """      "leggingsProductIds": {{ section.settings.leggings_product_ids | default: '8057659490355,8021469331507' | json }},
      "lineNames": {{ section.settings.line_names | default: '' | json }},
      "offerLabels": {{ section.settings.offer_labels | default: '' | json }},
      "thresholdProductIds": {{ section.settings.threshold_product_ids | default: '' | json }},"""),

("S2 three settings, with defaults that survive a static render",
 """    { "type": "checkbox", "id": "upsell_on", "label": "Offer the matching tank", "default": true },""",
 """    { "type": "header", "content": "Per product" },
    { "type": "textarea", "id": "line_names", "label": "Cart line names",
      "default": "8057659490355|UltraSculpt\u2122 Leggings\\n7844806524979|UltraSculpt\u2122 Tummy Control Leggings",
      "info": "One per line, product id then a pipe then the name the BAG should show. A product left out keeps its own title, which on some products runs to three lines." },
    { "type": "textarea", "id": "offer_labels", "label": "Offer badge on the line",
      "default": "7844806524979|Buy 2, Get 1 Free",
      "info": "One per line, product id then a pipe then the badge. Only list a product whose discount is actually ACTIVE - this is a promise the bag makes on the line, and the checkout is what keeps it." },
    { "type": "text", "id": "threshold_product_ids", "label": "Free shipping threshold applies to",
      "default": "7844806524979",
      "info": "Comma-separated product ids. ONLY the products whose own delivery profile really has the free-over-X tier. A bag holding one of them gets the countdown and the unlock; every other bag is judged as before. The V10 ships free at any amount, so it must NOT be listed." },

    { "type": "checkbox", "id": "upsell_on", "label": "Offer the matching tank", "default": true },"""),
]

# --------------------------------------------------------------- sb-cart.css

CSS_EDITS = [
("C1 countdown + offer chip",
 """.sb-cart .sb-cart__shipping-track span { display: block; width: 100%; height: 100%; background: #08715d; }""",
 """.sb-cart .sb-cart__shipping-track span { display: block; width: 100%; height: 100%; background: #08715d; }
/* The countdown is the unlocked banner before it is earned. Deliberately quieter -
   the green belongs to the moment the shipping actually becomes free, and spending
   it on the hurdle leaves nothing to mark the reward with. */
.sb-cart .sb-cart__shipping-unlocked--progress { border-color: #ddd; background: #f6f6f6; color: #333; }
.sb-cart .sb-cart__shipping-unlocked--progress .sb-cart__shipping-track { background: #e4e4e4; }
.sb-cart .sb-cart__shipping-unlocked--progress .sb-cart__shipping-track span { background: #244317; transition: width .2s ease; }
.sb-cart .sb-cart__shipping-unlocked--progress svg circle { fill: #f6f6f6; }
/* The offer a paid line is on. Not the red tag: red is "this line is free". */
.sb-cart .sb-line__pair--offer { display: inline-block; padding: 2px 7px; border-radius: 3px; background: #244317; color: #fff; font-size: 11px; font-weight: 700; letter-spacing: .02em; text-transform: uppercase; }"""),
]

EDITS = {JS: JS_EDITS, SEC: SEC_EDITS, CSS: CSS_EDITS}

# ---------------------------------------------------- 2026-12-14, second round

JS_EDITS += [
("K1 the protection line counts toward the threshold",
 """    var freeShip = qualifiesForFreeShipping(rows, t.total - protectionCharge(cart));""",
 """    /* WHAT THE THRESHOLD IS MEASURED AGAINST.

       The $2.99 package protection used to be subtracted before the comparison, so a bag
       could read "$1.50 away" while Shopify's own rate condition - which reads the cart
       subtotal, and protection IS a line in it - had already cleared. The bag was the
       pessimistic one of the two, which is the quieter way to be wrong but wrong all the
       same: a shopper turning protection ON is moving toward free shipping, and the bag
       told them they had not moved. Same number as the rate card now. */
    var shipBasis = t.total;
    var freeShip = qualifiesForFreeShipping(rows, shipBasis);"""),

("K2 the bar is measured against the same number",
 """    var html = shippingBannerHtml(freeShip, rows, t.total - protectionCharge(cart));""",
 """    var html = shippingBannerHtml(freeShip, rows, shipBasis);"""),

("K3 the line title fits on one line at any width",
 """    el.scroll.innerHTML = html;""",
 """    el.scroll.innerHTML = html;
    fitLineTitles();"""),

("K4 the auto-fit itself",
 """  function lineHtml(r) {""",
 """  /* ONE LINE, WHATEVER THE DEVICE.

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

  function fitLineTitles() {
    if (!el.scroll) return;
    var titles = el.scroll.querySelectorAll('.sb-line__t');
    for (var i = 0; i < titles.length; i++) {
      var t = titles[i];
      t.style.fontSize = '';
      // Hidden, or not laid out yet: nothing to measure, and guessing would be worse.
      if (!t.clientWidth) continue;
      var size = parseFloat(window.getComputedStyle(t).fontSize) || 15;
      var steps = 0;
      while (t.scrollWidth > t.clientWidth + 1 && size > TITLE_MIN_PX && steps++ < TITLE_MAX_STEPS) {
        size -= 0.25;
        t.style.fontSize = size + 'px';
      }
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

  function lineHtml(r) {"""),

("K5 fit once the bag is actually on screen",
 """    requestAnimationFrame(function () { requestAnimationFrame(function () { root.classList.add('is-in'); }); });""",
 """    requestAnimationFrame(function () {
      requestAnimationFrame(function () { root.classList.add('is-in'); fitLineTitles(); });
    });"""),
]

CSS_EDITS += [
("K6 titles clip rather than wrap, so they can be measured",
 """.sb-line__t { font-family: var(--sb-head); font-size: 15px; font-weight: 700; line-height: 1.25; }""",
 """/* nowrap + hidden is what makes scrollWidth meaningful, which is what fitLineTitles()
   measures. The ellipsis is the floor's safety net: a name too long to fit even at the
   smallest size is cut, never wrapped. */
.sb-line__t { font-family: var(--sb-head); font-size: 15px; font-weight: 700; line-height: 1.25; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }"""),
]

SEC_EDITS += [
("K7 threshold 75 -> 74",
 """    { "type": "number", "id": "free_shipping_threshold", "label": "Free shipping over", "default": 75,""",
 """    { "type": "number", "id": "free_shipping_threshold", "label": "Free shipping over", "default": 74,"""),
]

EDITS = {JS: JS_EDITS, SEC: SEC_EDITS, CSS: CSS_EDITS}

CSS_EDITS += [
("K8 give the title room back on a small phone",
 """.sb-line__mid { flex: 1 1 auto; min-width: 0; }""",
 """.sb-line__mid { flex: 1 1 auto; min-width: 0; }
/* UNDER 391px THE NAME COLUMN IS THE ONE THAT PAYS.
   At 360px the row spends 40 on padding, 28 on gaps, 76 on the thumbnail and 55 on the
   price, leaving 161 for the name - not enough for "UltraSculpt(tm) Tummy Control
   Leggings" even at fitLineTitles()' floor, so it clipped. Buying back 32px here (a
   smaller thumbnail, tighter padding and gap) lets the auto-fit land near 11px and show
   the whole name instead of an ellipsis. The price column is left alone: a truncated
   price would be worse than a truncated name. */
@media (max-width: 390px) {
  .sb-line { padding-left: 14px; padding-right: 14px; gap: 10px; }
  .sb-line__img { width: 64px; height: 64px; }
}"""),
]

EDITS = {JS: JS_EDITS, SEC: SEC_EDITS, CSS: CSS_EDITS}


JS_EDITS += [
("L1 a line says how many it is",
 """          '<p class="sb-line__v">' + variantLine(it) + '</p>' +""",
 """          '<p class="sb-line__v">' + variantLine(it) + qtyLabel(r) + '</p>' +"""),

("L2 the quantity label",
 """  function lineHtml(r) {""",
 """  /* HOW MANY, NOT JUST HOW MUCH.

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

  function lineHtml(r) {"""),
]

CSS_EDITS += [
("L3 the quantity label reads as a fact, not a price",
 """.sb-line__t { font-family: var(--sb-head); font-size: 15px;""",
 """.sb-line__qty { font-weight: 700; color: #333; white-space: nowrap; }
.sb-line__t { font-family: var(--sb-head); font-size: 15px;"""),
]

EDITS = {JS: JS_EDITS, SEC: SEC_EDITS, CSS: CSS_EDITS}


JS_EDITS += [
("M1 measure the text, not the clipped box",
 """  function fitLineTitles() {
    if (!el.scroll) return;
    var titles = el.scroll.querySelectorAll('.sb-line__t');
    for (var i = 0; i < titles.length; i++) {
      var t = titles[i];
      t.style.fontSize = '';
      // Hidden, or not laid out yet: nothing to measure, and guessing would be worse.
      if (!t.clientWidth) continue;
      var size = parseFloat(window.getComputedStyle(t).fontSize) || 15;
      var steps = 0;
      while (t.scrollWidth > t.clientWidth + 1 && size > TITLE_MIN_PX && steps++ < TITLE_MAX_STEPS) {
        size -= 0.25;
        t.style.fontSize = size + 'px';
      }
    }
  }""",
 """  /* MEASURE THE TEXT, NOT THE BOX IT WAS CUT TO FIT.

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
  }"""),
]

EDITS = {JS: JS_EDITS, SEC: SEC_EDITS, CSS: CSS_EDITS}


SEC_EDITS += [
("N1 build the offer tiers from cl-offer",
 """{%- assign sb_as_page = false -%}""",
 """{%- comment -%}
  THE BAG DOES NOT DECIDE WHAT AN OFFER IS CALLED.

  snippets/cl-offer.liquid is the single source of truth for a product's offer label, and
  it says so in its own header: every surface, the bag included, must render it and print
  what it returns, because the owner's original bug was five surfaces each deriving the
  string their own way and disagreeing. A hand-typed table in this schema would be a sixth.

  So the merchant lists HANDLES and the labels are generated. cl-offer returns one string
  per family, and where a family has tiers it separates them with a pipe - 'volume' returns
  "Buy 2, 10% Off | Buy 3, 20% Off". Splitting on that pipe gives the tiers in order, so the
  bag can show the one that matches what is actually in it without inventing any wording.

  all_products is capped at 20 lookups per render, which is the real limit on this list.
{%- endcomment -%}
{%- assign sb_offer_tiers = '' -%}
{%- assign sb_offer_handles = section.settings.offer_handles | default: '' | split: ',' -%}
{%- for sb_h in sb_offer_handles -%}
  {%- assign sb_hh = sb_h | strip -%}
  {%- unless sb_hh == blank -%}
    {%- assign sb_op = all_products[sb_hh] -%}
    {%- unless sb_op == blank or sb_op.id == blank -%}
      {%- capture sb_lbl %}{% render 'cl-offer', product: sb_op %}{% endcapture -%}
      {%- assign sb_lbl = sb_lbl | strip -%}
      {%- unless sb_lbl == blank -%}
        {%- assign sb_tiers = sb_lbl | split: '|' -%}
        {%- assign sb_tj = '' -%}
        {%- for sb_t in sb_tiers -%}
          {%- assign sb_one = sb_t | strip | json -%}
          {%- assign sb_tj = sb_tj | append: '~~' | append: sb_one -%}
        {%- endfor -%}
        {%- assign sb_tj = sb_tj | remove_first: '~~' | split: '~~' | join: ',' -%}
        {%- capture sb_entry -%}"{{ sb_op.id }}":[{{ sb_tj }}]{%- endcapture -%}
        {%- assign sb_offer_tiers = sb_offer_tiers | append: '~~' | append: sb_entry -%}
      {%- endunless -%}
    {%- endunless -%}
  {%- endunless -%}
{%- endfor -%}
{%- assign sb_offer_tiers = sb_offer_tiers | remove_first: '~~' | split: '~~' | join: ',' -%}

{%- assign sb_as_page = false -%}"""),

("N2 publish them",
 """      "offerLabels": {{ section.settings.offer_labels | default: '' | json }},""",
 """      "offerLabels": {{ section.settings.offer_labels | default: '' | json }},
      "offerTiers": { {{ sb_offer_tiers }} },"""),

("N3 the handle list",
 """    { "type": "text", "id": "threshold_product_ids", "label": "Free shipping threshold applies to",""",
 """    { "type": "textarea", "id": "offer_handles", "label": "Products whose offer the bag should name",
      "default": "lamour-ultrasculpt-high-waisted-scrunch-butt-lifting-tummy-control-pocket-shaping-training-leggings-old-verison,celeste-socinched-high-waisted-butt-lifting-tummy-control-side-pocket-shaping-training-ultrasculpt-leggings",
      "info": "Comma-separated product HANDLES. The badge wording is not typed here - it is generated by snippets/cl-offer.liquid, the one place that decides what a product's offer is called, so the bag can never disagree with the product page. A tiered offer (its label carries a pipe) shows the tier that matches how many of that product the bag holds. At most 20 handles: all_products is capped per render." },
    { "type": "text", "id": "threshold_product_ids", "label": "Free shipping threshold applies to","""),
]

JS_EDITS += [
("N4 the tier table",
 """  var OFFER_LABELS = pairMap(CFG.offerLabels);""",
 """  var OFFER_LABELS = pairMap(CFG.offerLabels);
  var OFFER_TIERS = CFG.offerTiers || {};"""),

("N5 pick the tier the bag has actually reached",
 """  function lineHtml(r) {""",
 """  /* WHICH TIER TO SAY.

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

  function lineHtml(r) {"""),

("N6 the free line uses it",
 """      var freeOffer = OFFER_LABELS[String(it.product_id)];""",
 """      var freeOffer = offerLabelFor(it);"""),

("N7 the paid line uses it",
 """    } else if (OFFER_LABELS[String(it.product_id)]) {""",
 """    } else if (offerLabelFor(it)) {"""),

("N8 and prints it",
 """        '<span class="sb-line__pair sb-line__pair--offer">' + esc(OFFER_LABELS[String(it.product_id)]) + '</span>' +""",
 """        '<span class="sb-line__pair sb-line__pair--offer">' + esc(offerLabelFor(it)) + '</span>' +"""),
]

EDITS = {JS: JS_EDITS, SEC: SEC_EDITS, CSS: CSS_EDITS}


SEC_EDITS += [
("O1 a short bag name for the Everyday legging",
 '      "default": "8057659490355|UltraSculpt™ Leggings\\n7844806524979|UltraSculpt™ Tummy Control Leggings",',
 '      "default": "8057659490355|UltraSculpt™ Leggings\\n7844806524979|UltraSculpt™ Tummy Control Leggings\\n7844806492211|UltraSculpt™ Everyday Leggings",'),
]

EDITS = {JS: JS_EDITS, SEC: SEC_EDITS, CSS: CSS_EDITS}


JS_EDITS += [
("P1 one row per pair",
 """  function qtyLabel(r) {""",
 """  /* ONE ROW PER PAIR.

     Shopify keeps two pairs of the same variant on ONE cart line of quantity two, and the
     bag used to print that line once with a "Qty 2" beside it. The owner wants what a
     shopper counts: two pairs, two rows. So the line is split for rendering only - each row
     carries the same item but a quantity of one and that one pair's own price, and Remove on
     it takes ONE pair off rather than the whole line.

     Rendering only. Everything that reasons about the bag - the totals, the free-shipping
     basis, which upsell to show, which offer tier the shopper has reached - keeps working on
     the real, unexpanded rows, because those are what Shopify actually holds. Splitting for
     arithmetic would double-count.

     A bundle, a bra pack, a tank trio or the protection line is NOT split: those are one
     thing with an internal quantity, and their Remove takes the whole set. */
  function splittable(r) {
    if (r.qty < 2 || r.addon || r.set) return false;
    var it = r.item;
    return !protectionLine(it) && !braInfo(it) && !braSingleLine(it) && !tankTrioLine(it);
  }

  function expandRows(rows) {
    var out = [];
    for (var i = 0; i < rows.length; i++) {
      var r = rows[i];
      if (!splittable(r)) { out.push(r); continue; }
      for (var n = 0; n < r.qty; n++) {
        var one = {};
        for (var k in r) { if (Object.prototype.hasOwnProperty.call(r, k)) one[k] = r[k]; }
        one.qty = 1;
        // effective and compare are per-line totals; one pair's share is an exact divide.
        one.effective = r.effective / r.qty;
        one.compare = r.compare / r.qty;
        one.split = true;
        out.push(one);
      }
    }
    return out;
  }

  /* Remove on a split row means "one fewer", not "none of these". */
  function rmAttr(r, it) {
    return (r.split ? 'data-sb-dec="' : 'data-sb-remove="') + esc(it.key) + '"';
  }

  function decrement(key) {
    var c = CART_NOW || cart;
    var q = 0;
    if (c && c.items) {
      for (var i = 0; i < c.items.length; i++) {
        if (String(c.items[i].key) === String(key)) { q = Number(c.items[i].quantity) || 0; break; }
      }
    }
    change(key, q > 1 ? q - 1 : 0);
  }

  function qtyLabel(r) {"""),

("P2 render the expanded rows",
 """    html += rows.map(lineHtml).join('');""",
 """    html += expandRows(rows).map(lineHtml).join('');"""),

("P3 pair-1 row",
 """          : '<button type="button" class="sb-line__rm" data-sb-remove="' + esc(it.key) + '">' +
              esc(S.remove || 'Remove') + '</button>') +""",
 """          : '<button type="button" class="sb-line__rm" ' + rmAttr(r, it) + '>' +
              esc(S.remove || 'Remove') + '</button>') +"""),

("P4 offer row",
 """        '<span class="sb-line__pair sb-line__pair--offer">' + esc(offerLabelFor(it)) + '</span>' +
        '<button type="button" class="sb-line__rm" data-sb-remove="' + esc(it.key) + '">' +
          esc(S.remove || 'Remove') + '</button></div>';""",
 """        '<span class="sb-line__pair sb-line__pair--offer">' + esc(offerLabelFor(it)) + '</span>' +
        '<button type="button" class="sb-line__rm" ' + rmAttr(r, it) + '>' +
          esc(S.remove || 'Remove') + '</button></div>';"""),

("P5 plain row",
 """    } else {
      under = '<button type="button" class="sb-line__rm" data-sb-remove="' + esc(it.key) + '">' +
        esc(S.remove || 'Remove') + '</button>';
    }""",
 """    } else {
      under = '<button type="button" class="sb-line__rm" ' + rmAttr(r, it) + '>' +
        esc(S.remove || 'Remove') + '</button>';
    }"""),

("P6 handle the decrement click",
 """    var rm = e.target.closest('[data-sb-remove]');
    if (rm) { change(rm.getAttribute('data-sb-remove'), 0); return; }""",
 """    var dec = e.target.closest('[data-sb-dec]');
    if (dec) { decrement(dec.getAttribute('data-sb-dec')); return; }
    var rm = e.target.closest('[data-sb-remove]');
    if (rm) { change(rm.getAttribute('data-sb-remove'), 0); return; }"""),
]

SEC_EDITS += [
("P7 the Everyday legging gets the bar too",
 """    { "type": "text", "id": "threshold_product_ids", "label": "Free shipping threshold applies to",
      "default": "7844806524979",""",
 """    { "type": "text", "id": "threshold_product_ids", "label": "Free shipping threshold applies to",
      "default": "7844806524979,7844806492211","""),
]

EDITS = {JS: JS_EDITS, SEC: SEC_EDITS, CSS: CSS_EDITS}

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--theme", type=int, required=True)
    ap.add_argument("--router", required=True, help="path to the new sb-cart-router.liquid")
    ap.add_argument("--only", default="",
                    help="comma-separated edit-label prefixes, e.g. J5b. This script is "
                         "one-shot - its anchors are the PRE-change text - so a later fix "
                         "runs on its own rather than re-running the whole set.")
    ap.add_argument("--apply", action="store_true")
    ap.add_argument("--i-know-this-is-live", action="store_true")
    a = ap.parse_args()

    role = ""
    for t in M.themes():
        if int(t["id"]) == a.theme:
            role = t["role"].upper()
            print("theme : %d  %s  [%s]" % (a.theme, t["name"][:46], role))
    if role == "MAIN" and a.apply and not getattr(a, "i_know_this_is_live"):
        sys.exit("REFUSED: that is the LIVE theme. Pass --i-know-this-is-live.")

    names = [JS, SEC, CSS, RTR]
    live = M.read_files(a.theme, names)["files"]
    writes = {}

    only = [x.strip() for x in a.only.split(",") if x.strip()]

    for name in (JS, SEC, CSS):
        raw = live[name]["content"]
        # These three files are CRLF on the theme; the anchors below are written
        # with plain newlines. Normalise, edit, and put the line endings back
        # exactly as they were - a file that changes ending halfway is a diff
        # nobody can read and a merge nobody can land.
        crlf = "\r\n" in raw
        body = raw.replace("\r\n", "\n")
        for label, old, new_text in EDITS[name]:
            if only and not any(label.startswith(x) for x in only):
                continue
            n = body.count(old)
            print("  %-48s found %d" % (label, n))
            if n != 1:
                sys.exit("ABORT: anchor not unique (%d) - %s" % (n, label))
            body = body.replace(old, new_text)
        if body != raw.replace("\r\n", "\n"):
            writes[name] = body.replace("\n", "\r\n") if crlf else body

    router = io.open(a.router, encoding="utf-8", newline="").read()
    if not only and router != live[RTR]["content"]:
        writes[RTR] = router
        print("  %-48s %d -> %d bytes" % ("R1 router answers cart-drawer:open",
                                          len(live[RTR]["content"]), len(router)))

    if not a.apply:
        print("\nDRY RUN - nothing written.")
        return

    stamp = datetime.datetime.utcnow().strftime("%Y%m%dT%H%M%SZ")
    bdir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..",
                        "backup-followups-%d-%s" % (a.theme, stamp))
    bdir = os.path.normpath(bdir)
    os.makedirs(bdir)
    for name in writes:
        io.open(os.path.join(bdir, name.replace("/", "__")), "w",
                encoding="utf-8", newline="").write(live[name]["content"])
    print("\nbackup -> %s" % bdir)

    failed = []
    for name, content in writes.items():
        res = M.upsert_text(a.theme, name, content)
        errs = res.get("userErrors") or []
        got = [f["filename"] for f in (res.get("upsertedThemeFiles") or [])]
        if errs or name not in got:
            failed.append(name)
            print("  !! REFUSED %s -> %s" % (name, json.dumps(errs)))
        else:
            print("  wrote %s (%d bytes)" % (name, len(content)))
    if failed:
        sys.exit("\nINCOMPLETE: %d file(s) refused. Restore from %s." % (len(failed), bdir))
    print("\nDONE")


if __name__ == "__main__":
    main()
