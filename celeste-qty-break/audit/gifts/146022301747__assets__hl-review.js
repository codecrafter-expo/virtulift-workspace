/* assets/hl-review.js — behaviour for the Order Confirmation step (sections/hl-review.liquid).

   THE GOVERNING RULE OF THIS BUILD APPLIES HERE TOO: money renders only from Shopify cart data.
   Nothing in this file computes a discount or a total. It attaches a code through /cart/update.js
   and then re-reads /cart.js; every figure painted comes back out of that payload.

   The coupon selection is the SAME rule the bag uses, and for the same measured reason: a richer
   coupon can knock out a product offer in order to reach its own minimum and then hand back less
   than it took. So every tier is priced against the same baseline and the cheapest result wins,
   ties going to whichever keeps the most product-offer money on the cart.
*/
(function () {
  'use strict';

  var root = document.querySelector('[data-hl-review]');
  if (!root) return;

  var ADDR_KEY = 'hl-review-address';
  var money = function (cents) {
    var v = (cents / 100).toFixed(2).replace(/\.00$/, '');
    return '$' + v;
  };
  var $ = function (sel, el) { return (el || root).querySelector(sel); };
  var $$ = function (sel, el) { return Array.prototype.slice.call((el || root).querySelectorAll(sel)); };

  // Config lives in a <script type="application/json"> block, never an attribute: merchant copy
  // containing an apostrophe would otherwise close the attribute and silently break the parse.
  var CFG = {};
  try {
    var cfgEl = document.querySelector('[data-hl-review-config]');
    if (cfgEl) CFG = JSON.parse(cfgEl.textContent || '{}');
  } catch (e) { CFG = {}; }
  var TIERS = Array.isArray(CFG.tiers) ? CFG.tiers : [];
  var STR = CFG.strings || {};
  // richest first, so a tie on price still prefers the bigger headline
  TIERS.sort(function (a, b) { return b.min - a.min; });
  /* THE STORE RUNS A SECOND LADDER, AND THE SHOPPER SHOULD GET WHICHEVER IS WORTH MORE.
     FRE100/FRE139/FRE159/FRE179 are fixed-amount codes alongside the campaign's CELESTE30/50.
     Both sets are priced together, the declared band winner is attached, and every code the
     basket qualifies for is a card the shopper can choose instead. Verified against the Admin API:
     FRE100 $8 (no minimum), FRE139 $12 (min $139), FRE159 $15 (min $159), FRE179 $20 (min $179),
     all ALL-ITEMS fixed amounts - which is exactly what they pay out.
     Parsed from "CODE:minimum-in-dollars:reward-label|...". */
  var ALT = String(CFG.altTiers || '').split('|').map(function (row) {
    var p = String(row).trim().split(':');
    if (p.length < 3 || !p[0]) return null;
    return { code: String(p[0]).trim().toUpperCase(),
             min: Math.round(parseFloat(p[1] || 0) * 100) || 0,
             reward: String(p[2]).trim(), alt: true };
  }).filter(Boolean);

  // Richest first. face() reads the dollar figure out of the reward label so the two ladders can
  // be ranked against each other before any of them costs a cart write.
  function face(t) {
    var m = /(\d+(?:\.\d+)?)/.exec(String(t.reward || ''));
    return m ? parseFloat(m[1]) : 0;
  }
  var ALL_TIERS = TIERS.concat(ALT).sort(function (a, b) { return face(b) - face(a); });

  /* EVERY CODE PRICED IS ONE CART WRITE, AND SHOPIFY THROTTLES RAPID CART MUTATION WITH A
     CHALLENGE PAGE - which renders instead of the bag and looks exactly like the site being
     broken. Six codes plus a restore is enough to trip it. Tried richest-first, three covers
     every realistic winner on this catalogue: a cheaper code can only win by preserving a product
     offer a richer one destroys, and the offer guard below already measures that. */
  var PRICE_LIMIT = Math.max(1, parseInt(CFG.priceLimit, 10) || 3);

  /* THE BEST DEAL IS DECLARED, NOT INFERRED.
     Which coupon headlines a basket is a merchandising decision, so it is stated outright rather
     than derived from the amounts. Read highest band first: at or above $199 it is CELESTE50,
     above $179 FRE179, above $159 CELESTE30. Format "minimum-in-dollars:CODE|...".
     Note what the $179 band costs: FRE179 is a $20 code and CELESTE30 a $30 one, so that band
     hands the shopper $10 less than the cheapest code available to them. Declared on purpose. */
  var BANDS = String(CFG.bandLadder || '').split('|').map(function (row) {
    var p = String(row).trim().split(':');
    if (p.length < 2 || !p[1]) return null;
    return { min: Math.round(parseFloat(p[0] || 0) * 100) || 0, code: String(p[1]).trim().toUpperCase() };
  }).filter(Boolean).sort(function (a, b) { return b.min - a.min; });

  function bandBest(sub) {
    for (var i = 0; i < BANDS.length; i += 1) if (sub >= BANDS[i].min) return BANDS[i].code;
    return null;
  }

  /* THE CAMPAIGN COUPONS ARE CLAIMED; THE LADDER IS NOT.
     CELESTE30/50 belong to a shopper who pressed Claim in the bag - that press is what starts the
     countdown and what makes the coupon theirs. Handing one out automatically to someone who never
     claimed it gives the campaign away and makes the timer meaningless. The FRE ladder has no such
     gate: it is there for anyone, including a first-time visitor who has claimed nothing.
     The claim lives in localStorage, written by the bag. That is per-browser and can be blocked
     outright, so it is mirrored into a cart attribute - the same treatment the shipping address
     needed for exactly the same reason. Tapping a campaign card HERE also counts as claiming it:
     the shopper is choosing that coupon, which is the whole meaning of the press. */
  var CLAIM_KEY = 'hl-coupon-claimed-at';
  function claimedAt() {
    try {
      var v = parseInt(localStorage.getItem(CLAIM_KEY) || '', 10);
      if (isFinite(v) && v > 0) return v;
    } catch (e) { /* storage denied; fall through to the cart mirror */ }
    var a = state.cart && state.cart.attributes && state.cart.attributes._hl_coupon_claimed;
    var m = parseInt(a || '', 10);
    return isFinite(m) && m > 0 ? m : 0;
  }
  function isClaimed() { return claimedAt() > 0; }
  function markClaimed() {
    var now = Date.now();
    try { localStorage.setItem(CLAIM_KEY, String(now)); } catch (e) { /* chrome only */ }
    return post('/cart/update.js', { attributes: { _hl_coupon_claimed: String(now) } })
      .catch(function () { return null; });
  }
  // A campaign code needs a claim; anything on the alternative ladder does not.
  function needsClaim(code) {
    var u = String(code).toUpperCase();
    return TIERS.some(function (t) { return String(t.code).toUpperCase() === u; });
  }
  function allowed(code) { return !needsClaim(code) || isClaimed(); }
  // 'earned'  - the alternative ladder is compared only once a campaign coupon is in reach
  // 'always'  - it is always compared, which discounts baskets that qualify for nothing
  var ALT_AUTO = String(CFG.altAuto || 'earned');

  // Codes this page manages. A code in here may be swapped for a BETTER one; anything else is the
  // shopper's own and is never touched, only named.
  var CODES = ALL_TIERS.map(function (t) { return String(t.code).toUpperCase(); });
  var FREE_SHIP = CFG.freeShip || 0;
  var LOGGED_IN = CFG.loggedIn === true;

  /* priced: what each candidate ACTUALLY did to this cart, keyed by code -
       { total, save }. Written by bestTier(), read by paint(). baseline is the cart with no code,
       so `save` is the figure the shopper would recognise. bestCode is the lowest TOTAL, which is
       not the same as the largest `save` - see the header comment. */
  var state = { cart: null, shipping: null, rates: [], priced: {}, baseline: null,
               bestCode: null, scrolledToBest: false };

  /* ---------------- plumbing ---------------- */

  function post(url, body) {
    return fetch(url, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json', Accept: 'application/json' },
      body: JSON.stringify(body)
    }).then(function (r) { return r.json(); });
  }
  /* PAINT FROM /cart.js, NEVER FROM A MUTATION RESPONSE.
     Measured: POST /cart/update.js returns cart_level_discount_applications with
     total_allocated_amount = 0, while GET /cart.js returns the real 5000 on the same cart. paint()
     derives the Coupon ledger row and the -$50 chip from that sum, so painting the mutation
     response hid both - the shopper saw the right Total with no line explaining it. It looked
     intermittent because a page load goes through autoApply, which re-reads, while tapping a card
     went through applyByHand, which did not. */
  function refresh() {
    return cartJson().then(function (c) { state.cart = c; paint(); return c; });
  }

  function cartJson() {
    return fetch('/cart.js', { headers: { Accept: 'application/json' } }).then(function (r) { return r.json(); });
  }
  // The value of every NON-code allocation: the product offers a coupon can displace.
  function productDiscount(cart) {
    return (cart.items || []).reduce(function (sum, i) {
      return sum + (i.line_level_discount_allocations || []).filter(function (a) {
        return a.discount_application && a.discount_application.type !== 'discount_code';
      }).reduce(function (n, a) { return n + (a.amount || 0); }, 0);
    }, 0);
  }
  function ourCodesOn(cart) {
    return (cart.discount_codes || []).map(function (d) { return String(d.code || '').toUpperCase(); })
      .filter(function (c) { return CODES.indexOf(c) !== -1; });
  }
  function foreignCodeOn(cart) {
    return (cart.discount_codes || []).some(function (d) {
      return CODES.indexOf(String(d.code || '').toUpperCase()) === -1;
    });
  }

  var toastEl = null;
  function toast(msg, ms) {
    if (!msg) return;
    if (!toastEl) {
      toastEl = document.createElement('div');
      toastEl.className = 'hl-rv__toast';
      toastEl.setAttribute('role', 'status');
      document.body.appendChild(toastEl);
    }
    toastEl.textContent = msg;
    toastEl.classList.add('is-on');
    clearTimeout(toastEl._t);
    toastEl._t = setTimeout(function () { toastEl.classList.remove('is-on'); }, ms || 2600);
  }

  /* ---------------- coupon ---------------- */

  /* HOW MUCH CHEAPER A COUPON MUST BE BEFORE IT IS ALLOWED TO DESTROY A PRODUCT OFFER.
  A coupon that can only clear its own minimum by dropping a Buy-2-Get-1-Free allocation puts the
  cart back to full retail and then hands some of it back. Sometimes that is genuinely better for
  the shopper; sometimes it wins by pennies and all they see is the word FREE disappearing.
  Measured on this catalogue: at four leggings the coupon wins by $0.05 and costs a $49.95 free
  unit; at five, six and eight the offer and the coupon stack and there is no trade at all.
  So an offer-preserving outcome wins unless a coupon beats it by MORE than this. Set 0 for
  cheapest-always. It can never cost a shopper more than this amount. */
  var OFFER_GUARD_CENTS = 100;

  // Cheapest wins, except that an outcome preserving more product-offer money wins any
  // comparison it loses by no more than OFFER_GUARD_CENTS.
  function pickCandidate(cands) {
    if (!cands.length) return null;
    var cheapest = cands.reduce(function (a, b) { return b.total < a.total ? b : a; });
    var near = cands.filter(function (c) { return c.total - cheapest.total <= OFFER_GUARD_CENTS; });
    near.sort(function (a, b) { return (b.offers - a.offers) || (a.total - b.total); });
    var pick = near[0];
    return pick.code ? pick : null;           // '' means: attach nothing, keep the offers
  }

  // Price every tier against the same baseline; keep the best genuine improvement.
  function bestTier() {
    return cartJson().then(function (before) {
      state.cart = before;
      // RULE 1 — never disturb a code the shopper brought themselves.
      if (foreignCodeOn(before)) return null;
      var baseline = before.total_price;
      var already = ourCodesOn(before);
      if (already.length) {
        // Nothing re-priced, so the only honest claim is that what is on the cart is the winner.
        // It stays even if unclaimed: it is already attached, and silently stripping a discount a
        // shopper can see would be worse than the gate it would be enforcing.
        state.bestCode = String(already[0]).toUpperCase();
        return { code: already[0], total: baseline, skip: true };
      }
      // The do-nothing outcome is a candidate like any other, and it is the one that keeps the
      // product offers the shopper has already been shown.
      var cands = [{ code: '', total: baseline, offers: productDiscount(before) }];
      state.priced = {}; state.baseline = baseline; state.bestCode = null;
      var sub = before.items_subtotal_price;

      /* THE ALTERNATIVE LADDER JOINS THE AUTOMATIC PICK ONLY ONCE A CAMPAIGN COUPON IS EARNED.
         FRE100 carries no minimum, so including it unconditionally handed $8 to every basket -
         $99.90 became $91.90 - on carts that qualify for nothing and where nobody asked for a
         discount. The ask was about the thresholds: reach $159 or $199 and you get whichever of
         the two ladders is worth more. Below them the cards still render and are still tappable;
         the page simply does not push one on the shopper.
         A code they are already holding stays in the comparison at any basket size, so we never
         quietly drop something they arrived with. */
      var earned = TIERS.some(function (t) { return sub >= (t.min || 0); });
      var held = (before.discount_codes || []).map(function (d) { return String(d.code || '').toUpperCase(); });
      var pool = ALL_TIERS.filter(function (t) {
        if (sub < (t.min || 0)) return false;
        if (!t.alt) return true;
        if (ALT_AUTO === 'always' || earned) return true;
        return held.indexOf(String(t.code).toUpperCase()) !== -1;
      });
      /* A coupon the shopper has not claimed is not theirs to be given automatically. Drop the
         campaign codes from the AUTOMATIC pick until Claim has been pressed; the cards stay on
         screen and tapping one claims it. */
      pool = pool.filter(function (t) { return allowed(t.code); });

      /* The declared band winner goes first, so the code that headlines this basket is the one
         actually tried - and, when it holds, the one attached. Everything else is a fallback for
         when Shopify refuses it. */
      var want = bandBest(sub);
      if (want) {
        pool.sort(function (a, b) {
          var av = String(a.code).toUpperCase() === want ? 1 : 0;
          var bv = String(b.code).toUpperCase() === want ? 1 : 0;
          return bv - av;
        });
      }
      var queue = pool.slice(0, PRICE_LIMIT);
      var i = 0;
      function step() {
        /* A PROMISE, ALWAYS - even when there is nothing to price.
           Returning the bare array made `step().then(...)` throw "is not a function" on every
           basket below $159, where no code qualifies and the queue is empty. autoApply's catch
           swallowed it, so paint() never ran: the $99.90 cart kept the server-rendered "$50 OFF"
           and "Best Deal" on a coupon it cannot use, no tick was ever cleared, and the ledger row
           was never reconciled. Silent, and only visible on the small baskets nobody tests. */
        if (i >= queue.length) return Promise.resolve(cands);
        var t = queue[i]; i += 1;
        var code = String(t.code).toUpperCase();
        return post('/cart/update.js', { discount: code }).then(function (next) {
          var live = (next.discount_codes || []).some(function (d) {
            return String(d.code || '').toUpperCase() === code && d.applicable;
          });
          if (live) {
            cands.push({ code: code, total: next.total_price, offers: productDiscount(next) });
            state.priced[code] = { total: next.total_price, save: baseline - next.total_price };
          }
          return step();
        });
      }
      return step().then(function (all) {
        /* THE DECLARED WINNER TAKES PRECEDENCE OVER THE MEASURED ONE, when it is allowed and
           Shopify accepted it. The bands are a merchandising decision and pricing is only there to
           confirm the code works and to fill in the real figures on the cards. If the band code is
           locked behind an unpressed claim, or Shopify refused it, fall back to the cheapest of
           what is left - the shopper still gets the best thing actually available to them. */
        var win = null;
        if (want && allowed(want) && state.priced[want]) {
          win = all.filter(function (c) { return String(c.code).toUpperCase() === want; })[0] || null;
        }
        if (!win) win = pickCandidate(all);
        state.bestCode = win ? String(win.code).toUpperCase() : null;
        return post('/cart/update.js', { discount: win ? win.code : '' }).then(function () { return win; });
      });
    });
  }

  /* WHY AN OPT-OUT KEY EXISTS. REMOVE posted {discount:''} and nothing else, so the very next load
     of this page ran autoApply and put the same coupon straight back. The shopper had said no and
     the page overruled them one navigation later. sessionStorage, not localStorage: declining a
     coupon is a decision about THIS order, not a standing preference. */
  var OPTOUT_KEY = 'hl-review-coupon-off';
  function optedOut() {
    try { return sessionStorage.getItem(OPTOUT_KEY) === '1'; } catch (e) { return false; }
  }

  function autoApply() {
    /* The campaign is over: attach nothing. windowOpen is computed in Liquid against the shop
       clock, because the campaign end used to be printed on the cards and compared to nothing. */
    /* Both early exits are guarded to match the one on the third, below. cartJson() rejects on a
       failed fetch AND on r.json() over a non-JSON body - Shopify's throttle challenge page and its
       HTML error pages are exactly that (see the throttle note at the top of this file). Unguarded,
       a rejection here escaped into the boot chain and took loadRates with it. */
    if (CFG.windowOpen === false) {
      return cartJson().then(function (c) { state.cart = c; paint(); }).catch(function () {});
    }
    if (optedOut()) {
      return cartJson().then(function (c) { state.cart = c; paint(); }).catch(function () {});
    }
    return bestTier().then(function (win) {
      return cartJson().then(function (cart) {
        state.cart = cart;
        paint();
        if (win && !win.skip) toast(STR.applied);
        return cart;
      });
    }).catch(function () { /* the cart on screen is still Shopify's own */ });
  }

  function applyByHand(code) {
    // Typing a code or tapping a card is asking for one, which retracts any earlier REMOVE.
    try { sessionStorage.removeItem(OPTOUT_KEY); } catch (e) { /* chrome only */ }
    var err = $('[data-hl-cp-error]');
    var field = $('[data-hl-cp-field]');
    if (!code) return;
    return cartJson().then(function (before) {
      state.cart = before;
      /* ALREADY ON? THEN THERE IS NOTHING TO DO, AND CERTAINLY NOTHING TO COMPLAIN ABOUT.
         Tapping the card that is already selected used to re-POST the same code and then compare
         the result against a baseline that ALREADY CONTAINED IT, so the totals were identical and
         the page printed "*That code is valid but does not lower this order." underneath a working
         -$50. Seen on a real phone with CELESTE50 applied and the ledger reading -$50. */
      var live0 = (before.discount_codes || []).some(function (d) {
        return String(d.code || '').toUpperCase() === code.toUpperCase() && d.applicable;
      });
      if (live0) {
        if (err) err.hidden = true;
        if (field) field.value = '';
        state.cart = before; paint();
        return before;
      }
      // Choosing a campaign coupon IS claiming it - that press is the whole meaning of the control.
      var claimFirst = needsClaim(code) && !isClaimed() ? markClaimed() : Promise.resolve(null);
      /* THE BASELINE IS THE CART WITH NO CODE AT ALL, not the cart as it stands.
         Measured against the standing total, deliberately choosing a SMALLER coupon - which this
         page now invites, since both ladders are offered - looked like a failure: swapping
         CELESTE50 for FRE139 raises the total, so the shopper was told their valid choice "does
         not lower this order". Against a code-free baseline it plainly does. */
      var baseline = before.total_price + (before.cart_level_discount_applications || [])
        .reduce(function (n, d) { return n + (d.total_allocated_amount || 0); }, 0);
      return claimFirst.then(function () {
        return post('/cart/update.js', { discount: code });
      }).then(function (next) {
        var live = (next.discount_codes || []).some(function (d) {
          return String(d.code || '').toUpperCase() === code.toUpperCase() && d.applicable;
        });
        if (!live) {
          /* RULE 1. Restore whatever was on the cart, not just the codes WE know about. This read
             ourCodesOn(before), which only ever returns CELESTE30/CELESTE50, so a failed attempt
             posted {discount:''} and DELETED a code the shopper had arrived with. WELCOME15 is live
             on this store, so that was real money quietly removed from someone's cart. */
          var prevAll = (before.discount_codes || []).map(function (d) { return d.code; });
          return post('/cart/update.js', { discount: prevAll.length ? prevAll[0] : '' }).then(function () {
            if (err) { err.textContent = '*This code has expired or is not valid for this order.'; err.hidden = false; }
            return refresh();
          });
        }
        if (err) err.hidden = true;
        if (field) field.value = '';
        if (next.total_price >= baseline) {
          // Accepted by Shopify, but it bought the shopper nothing — say so rather than imply a saving.
          if (err) { err.textContent = '*That code is valid but does not lower this order.'; err.hidden = false; }
        }
        // Re-read: the mutation response carries a ZERO allocation amount, so painting it here is
        // what made the "Coupon -$50" row vanish on the first tap.
        return refresh();
      });
    });
  }

  function removeCoupon() {
    // Remember the refusal, or the next load re-applies the coupon they just took off.
    try { sessionStorage.setItem(OPTOUT_KEY, '1'); } catch (e) { /* chrome only */ }
    return post('/cart/update.js', { discount: '' }).then(function () {
      var err = $('[data-hl-cp-error]'); if (err) err.hidden = true;
      return refresh();          // same zero-allocation trap as applyByHand
    });
  }

  /* ---------------- shipping ---------------- */

  function currentAddress() {
    if (LOGGED_IN) {
      var z = $('[data-hl-addr-zip]'), c = $('[data-hl-addr-country]'), p = $('[data-hl-addr-province]');
      if (z && z.value) {
        return { zip: z.value, country: c ? c.value : '', province: p ? p.value : '' };
      }
      /* FALL THROUGH RATHER THAN GIVE UP.
         LOGGED_IN is `{% if customer %}` - true for ANY signed-in shopper - but these hidden inputs
         are rendered only inside `customer and customer.default_address`. A signed-in shopper with
         no saved account address therefore used to hit `if (!z) return null;`, and this page never
         looked at the address they had just typed into the inline form even though that form
         writes the same localStorage key and the same cart mirror a guest uses. Nothing recovered
         it - not a reload, not re-saving - because the reader was asking the wrong place. */
    }
    return storedAddress();
  }

  /* THE STATES OF THIS CARD, AND WHY EACH ONE EXISTS.

     Reported 2026-09-29: the address was filled in and visible, and the Shipping Method card still
     read "Enter your address to see delivery options." Measured against this store the same day,
     /cart/shipping_rates.json answers a bad address with 422 and a shopper-ready explanation:
         province ''        {"province":["Select a state"]}
         province 'Ill'     {"province":["State is not a valid state in United States"]}
         zip ''             {"zip":["Enter a ZIP code"]}
         zip 99999 for IL   {"zip":["Enter a valid ZIP code for Illinois, United States"]}
         country ''         {"country":["Select a country/region"]}
     `r.ok ? r.json() : null` threw every one of those away, so all of them rendered the same
     prompt telling a shopper to do the thing they had just done. The State field on this page is
     free text, so a typo is the ordinary case, not the exotic one.

     A 200 carrying ZERO rates is a different fact again - it means nothing can be shipped to that
     address - and it used to render that same prompt too.

     So: no address at all keeps the merchant's prompt; an address we cannot price shows Shopify's
     own words; an address nothing ships to says so; a network failure offers a retry. */
  function shipEsc(s) {
    return String(s == null ? '' : s).replace(/[&<>"']/g, function (ch) {
      return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[ch];
    });
  }
  var SHIP_PROMPT = null;
  function shipPrompt() {
    if (SHIP_PROMPT === null) {
      var el = $('[data-hl-ship-empty]');
      SHIP_PROMPT = el ? el.textContent.trim() : 'Enter your address to see delivery options.';
    }
    return SHIP_PROMPT;
  }
  function shipMsg(html) {
    var list = $('[data-hl-ship-list]');
    if (list) list.innerHTML = '<p class="hl-rv__muted" data-hl-ship-empty>' + html + '</p>';
  }
  /* Shopify answers 422 with {"field":["message", ...]}. Its wording is better than anything this
     file could invent, because it names the actual field and the actual state. */
  function rateErrors(j) {
    var out = [];
    if (j && typeof j === 'object' && !j.shipping_rates) {
      Object.keys(j).forEach(function (k) {
        var v = j[k];
        if (Object.prototype.toString.call(v) === '[object Array]') {
          v.forEach(function (m) { if (m) out.push(String(m)); });
        } else if (typeof v === 'string' && v) { out.push(v); }
      });
    }
    return out;
  }

  /* Every call takes a ticket. A shopper who corrects their address twice quickly would otherwise
     be shown whichever response happened to land last, which is not necessarily the newest one. */
  var ratesSeq = 0;
  var ratesMirrorTried = false;
  function loadRates() {
    var a = currentAddress();
    var list = $('[data-hl-ship-list]');
    if (!list) return Promise.resolve();
    if (!a || !a.zip) {
      /* loadRates and loadMirror are two unsynchronised chains. loadRates sits at the end of a
         three-round-trip boot chain so the mirror normally lands first, but "normally" is not a
         guarantee, and losing that race renders the shopper's own address above an empty shipping
         card. If there is nothing to price, wait for the mirror ONCE and look again. The flag stops
         this recursing. */
      if (!ratesMirrorTried) {
        ratesMirrorTried = true;
        return loadMirror().catch(function () { return null; }).then(function () {
          var again = currentAddress();
          if (again && again.zip) return loadRates();
          shipMsg(shipEsc(shipPrompt()));
        });
      }
      shipMsg(shipEsc(shipPrompt()));
      return Promise.resolve();
    }
    var seq = ratesSeq + 1;
    ratesSeq = seq;
    shipMsg(shipEsc(STR.shipLoading || 'Checking delivery options...'));
    var q = '/cart/shipping_rates.json?shipping_address%5Bzip%5D=' + encodeURIComponent(a.zip) +
            '&shipping_address%5Bcountry%5D=' + encodeURIComponent(a.country || 'United States') +
            '&shipping_address%5Bprovince%5D=' + encodeURIComponent(a.province || '');
    return fetch(q, { headers: { Accept: 'application/json' } })
      .then(function (r) {
        // The 422 body is the useful half, so it is read whatever the status says.
        return r.json().catch(function () { return null; }).then(function (j) {
          return { status: r.status, j: j };
        });
      })
      .then(function (res) {
        if (seq !== ratesSeq) return;              // a newer address has already been asked for
        var j = res.j;
        var rates = (j && j.shipping_rates) || [];
        state.rates = rates;
        if (!rates.length) {
          state.shipping = null;
          var errs = rateErrors(j);
          if (errs.length) {
            shipMsg(shipEsc(errs.join(' ')) +
              ' <button type="button" class="hl-rv__linkbtn" data-hl-ship-edit>Edit address</button>');
            var ed = $('[data-hl-ship-edit]');
            if (ed) ed.addEventListener('click', function () {
              var b = $('[data-bsc-rv-edit]');
              if (b) { b.click(); return; }
              /* No navigation to /cart?view=address: that step is gone. Fall back to the inline
                 form, which is on this page for every shopper. */
              var f = $('.bsc-rv-form');
              if (f) { f.classList.remove('is-done'); f.scrollIntoView({ block: 'center' }); }
            });
          } else {
            shipMsg(shipEsc(STR.shipNone ||
              'We do not currently ship to this address. Please try a different one.'));
          }
          paint();
          return;
        }
        // Shopify's OWN configured rates. Nothing here is invented and nothing is re-priced.
        list.innerHTML = rates.map(function (r, i) {
          var cents = Math.round(parseFloat(r.price) * 100);
          var isFree = cents === 0;
          /* The struck price beside a free rate is the price this shopper would otherwise pay -
             measured on this store: Standard is $7.99 below the free-shipping bar and $0.00 above
             it. It comes from a setting rather than being invented here, and an empty setting
             renders no strike, because a saving nobody would have been charged is not a saving. */
          var wasHtml = '';
          if (isFree && CFG.freeWas) {
            var wasCents = Math.round(parseFloat(CFG.freeWas) * 100);
            if (wasCents > 0) wasHtml = '<s class="hl-rv__opt-was">' + money(wasCents) + '</s>';
          }
          return '<label class="hl-rv__opt">' +
            '<input type="radio" name="hl-ship" value="' + i + '"' + (i === 0 ? ' checked' : '') + ' data-hl-ship>' +
            '<span class="hl-rv__opt-main">' +
              '<span class="hl-rv__opt-name">' + r.presentment_name + '</span>' +
              (function () {
                /* The merchant's own transit window, turned into dates, above their own note. */
                var bits = [];
                var eta = etaText(r.presentment_name || r.name);
                if (eta) bits.push('<span class="hl-rv__opt-eta">' + shipEsc(eta) + '</span>');
                if (r.description) bits.push('<span class="hl-rv__opt-sub">' + shipEsc(r.description) + '</span>');
                return bits.join('');
              })() +
            '</span>' +
            '<span class="hl-rv__opt-price' + (isFree ? ' hl-rv__red' : '') + '">' +
              (isFree ? 'Free' : money(cents)) + wasHtml +
            '</span>' +
          '</label>';
        }).join('') + '<p class="hl-rv__note">' + (STR.estimate || '') + '</p>';
        state.shipping = rates[0];
        bindShipping();
        paint();
      }).catch(function () {
        if (seq !== ratesSeq) return;
        /* A network failure is not the shopper's fault and is not permanent, so say so and give
           them the one control that can fix it. Silence here read as "you have no address". */
        shipMsg(shipEsc(STR.shipRetry || 'Could not load delivery options.') +
          ' <button type="button" class="hl-rv__linkbtn" data-hl-ship-retry>Try again</button>');
        var rb = $('[data-hl-ship-retry]');
        if (rb) rb.addEventListener('click', function () { loadRates(); });
      });
  }

  /* ---------------- delivery estimate ----------------

     Shopify gives this store NO usable date: every rate comes back with delivery_date and
     delivery_range null, and delivery_days is wrong where it is set at all - "Express Shipping
     (2 business days)" reports [1,2] while "Expedited Shipping (1 business day)" reports [3,5].
     Measured against /cart/shipping_rates.json on this store, 2026-09-29.

     The only trustworthy window is the one the merchant wrote into the rate's own name, so that
     is what is parsed. A rate whose name states no window gets NO date rather than a guessed one.

     Counting starts from the next business day when it is a weekend or past the midday cutoff the
     Expedited rate states on this store ("Orders placed after 12:00 PM local time or on weekends
     & holidays will ship the next business day"), and weekends are skipped. Public holidays are
     not known to the theme, so this is shown as an estimate and the real figure is confirmed at
     checkout. */
  var ETA_DAYS = ['Sun', 'Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat'];
  var ETA_MONS = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun',
                  'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'];

  function etaWindow(name) {
    var m = /(\d+)\s*(?:-|–|to)\s*(\d+)\s*business\s*day/i.exec(name || '');
    if (m) return [parseInt(m[1], 10), parseInt(m[2], 10)];
    m = /(\d+)\s*business\s*day/i.exec(name || '');
    if (m) return [parseInt(m[1], 10), parseInt(m[1], 10)];
    return null;
  }

  function etaAddBusinessDays(from, n) {
    var d = new Date(from.getTime());
    var added = 0;
    while (added < n) {
      d.setDate(d.getDate() + 1);
      if (d.getDay() !== 0 && d.getDay() !== 6) added += 1;
    }
    return d;
  }

  function etaShipFrom() {
    var now = new Date();
    var d = new Date(now.getFullYear(), now.getMonth(), now.getDate());
    var late = now.getHours() >= 12;
    if (late || d.getDay() === 0 || d.getDay() === 6) {
      do { d.setDate(d.getDate() + 1); } while (d.getDay() === 0 || d.getDay() === 6);
    }
    return d;
  }

  function etaFmt(d) {
    return ETA_DAYS[d.getDay()] + ', ' + ETA_MONS[d.getMonth()] + ' ' + d.getDate();
  }

  function etaText(name) {
    var w = etaWindow(name);
    if (!w) return '';
    var from = etaShipFrom();
    var a = etaAddBusinessDays(from, w[0]);
    var b = etaAddBusinessDays(from, w[1]);
    var when = (w[0] === w[1]) ? etaFmt(a) : (etaFmt(a) + ' – ' + etaFmt(b));
    return (STR.etaPrefix || 'Estimated delivery') + ' ' + when;
  }

  function bindShipping() {
    $$('[data-hl-ship]').forEach(function (el) {
      el.addEventListener('change', function () {
        state.shipping = state.rates[parseInt(el.value, 10)] || null;
        paint();
      });
    });
  }

  /* ---------------- address ---------------- */

  /* The address is COLLECTED on its own step (sections/hl-address.liquid) and only READ here.
     Two forms editing one address is two chances for them to disagree, and the gated email capture
     only exists on the dedicated step. If nothing is stored, this page offers the way there
     instead of quietly rendering an empty summary. */
  /* Reads localStorage first, then the cart mirror written by the address step. The mirror exists
     because a shopper with site data blocked otherwise reached this page with no address and no way
     forward - PLACE ORDER sent them back to the address step, which sent them here again. */
  var mirroredAddress = null;
  function storedAddress() {
    try {
      var raw = localStorage.getItem(ADDR_KEY);
      if (raw) return JSON.parse(raw);
    } catch (e) { /* storage denied; fall through to the mirror */ }
    return mirroredAddress;
  }
  function loadMirror() {
    return cartJson().then(function (cart) {
      var a = cart && cart.attributes && cart.attributes._hl_addr;
      if (!a) return null;
      try { mirroredAddress = JSON.parse(a); } catch (e) { mirroredAddress = null; }
      return mirroredAddress;
    }).catch(function () { return null; });
  }
  var mirroredEmail = '';
  function storedEmail() {
    try {
      var v = localStorage.getItem('hl-review-email');
      if (v) return v;
    } catch (e) { /* storage denied */ }
    return mirroredEmail;
  }

  function renderAddressSummary(a) {
    var view = $('[data-hl-addr-view]');
    var add = $('[data-hl-addr-add]');
    if (!view) return;
    if (!a || !a.address1) {
      view.hidden = true;
      if (add) add.hidden = false;
      return;
    }
    var n = $('[data-hl-addr-summary-name]');
    var l = $('[data-hl-addr-summary-lines]');
    var e = $('[data-hl-addr-summary-email]');
    if (n) n.innerHTML = (a.first_name || '') + ' ' + (a.last_name || '') +
      (a.phone ? ' <span>' + a.phone + '</span>' : '');
    if (l) l.innerHTML = (a.address1 || '') + (a.address2 ? ', ' + a.address2 : '') + '<br>' +
      (a.city || '') + ', ' + (a.province || '') + ' ' + (a.zip || '') + ', ' + (a.country || '');
    if (e) e.textContent = storedEmail();
    view.hidden = false;
    if (add) add.hidden = true;
  }

  function bindAddress() {
    /* Gate on what Liquid ACTUALLY rendered, not on sign-in state. The account address is only
       printed inside `customer and customer.default_address`; in the else branch
       [data-hl-addr-view] is an empty shell for this function to fill, and returning early on
       LOGGED_IN left a signed-in shopper with no saved address staring at a blank card. The hidden
       zip input exists in exactly the branch where Liquid did the work, so it is the honest test. */
    if (LOGGED_IN && $('[data-hl-addr-zip]')) return;
    renderAddressSummary(storedAddress());
  }

  /* ---------------- paint ---------------- */

  function paint() {
    var c = state.cart;
    if (!c) return;
    var sub = $('[data-hl-rv-sub]'); if (sub) sub.textContent = money(c.items_subtotal_price);

    var codeRow = $('[data-hl-rv-couponrow]');
    var codeAmt = $('[data-hl-rv-coupon]');
    var codeLbl = $('[data-hl-rv-couponcode]');
    var cart_level = (c.cart_level_discount_applications || []);
    var codeCents = cart_level.reduce(function (n, d) { return n + (d.total_allocated_amount || 0); }, 0);
    var codeName = (c.discount_codes || []).filter(function (d) { return d.applicable; })
      .map(function (d) { return d.code; })[0] || '';
    if (codeRow) codeRow.hidden = !(codeCents > 0);
    if (codeAmt) codeAmt.textContent = '-' + money(codeCents);
    if (codeLbl) codeLbl.textContent = codeName ? ' (Code:' + codeName + ')' : '';

    /* A CODE THE SHOPPER BROUGHT IS NOT SILENTLY OVERRIDDEN - BUT IT IS NOT SILENT EITHER.
       bestTier() returns null when a foreign code is on the cart, which is the right call: we do
       not delete something we did not attach. What was wrong is that nothing then said so. The bag
       had just advertised a $50 coupon, this page skipped the auto-apply because LABORDAY20 was
       sitting there, and the shopper paid up to $50 more with no coupon row and no explanation.
       Measured: control $169.80, treatment $219.80, same basket.
       Now the blocking code is named and the swap is a button they press. Still nothing automatic. */
    var swapBox = $('[data-hl-cp-swap]');
    if (swapBox) {
      var foreign = (c.discount_codes || [])
        .map(function (d) { return String(d.code || '').toUpperCase(); })
        .filter(function (x) { return CODES.indexOf(x) === -1; });
      var showSwap = foreign.length > 0 && CFG.windowOpen !== false && !optedOut();
      swapBox.hidden = !showSwap;
      if (showSwap) {
        var swapMsg = $('[data-hl-cp-swapmsg]', swapBox);
        if (swapMsg) {
          swapMsg.textContent = String(STR.swap ||
            '[code] is on your order, so our coupon cannot also apply.').replace('[code]', foreign[0]);
        }
      }
    }

    var amtChip = $('[data-hl-cp-amount]');
    if (amtChip) {
      amtChip.hidden = !(codeCents > 0);
      amtChip.textContent = '-' + money(codeCents);
    }
    var rm = $('[data-hl-cp-remove]'); if (rm) rm.hidden = !(codeCents > 0);
    var field = $('[data-hl-cp-field]');
    if (field && codeName) field.placeholder = codeName;

    /* CARDS PRINT WHAT WAS MEASURED, AND NOTHING WHEN NOTHING WAS MEASURED.
       The configured label is only a hint for ordering; the ladder codes do not take their face
       value ON A GIVEN CART - a fixed amount is capped by what is left to discount, and an
       order-level code cannot coexist with the Buy-2-Get-1-Free allocation - so printing the
       configured figure would promise money the code may not give. And the winner is the LOWEST TOTAL, not
       the biggest headline: CELESTE50 takes $50 and still leaves the shopper $9.95 worse off than
       CELESTE30, because it cannot coexist with the free unit. */
    $$('[data-hl-cp-card]').forEach(function (card) {
      var code = String(card.getAttribute('data-code') || '').toUpperCase();
      var hit = state.priced[code];
      var off = $('.hl-rv__cp-off', card);
      if (off) {
        if (hit && hit.save > 0) {
          off.textContent = money(hit.save) + ' ' + (STR.off || 'OFF');
          card.classList.remove('is-untried');
        } else if (hit) {
          off.textContent = STR.noSaving || 'No saving on this order';
          card.classList.remove('is-untried');
        } else if (off.getAttribute('data-untried') === '1') {
          off.textContent = STR.untried || 'Tap to apply';
          card.classList.add('is-untried');
        }
      }
      /* The Best Deal badge follows the DECLARED band, not what happened to be attached. It is
         what this basket is being offered; the tick says what is actually on. A campaign coupon
         still unclaimed keeps its badge - it is genuinely the best thing here, the shopper just has
         to take it - and the card is tappable, which claims it. */
      var bandCode = bandBest(c.items_subtotal_price);
      var isBest = bandCode ? (code === bandCode) : (!!state.bestCode && code === state.bestCode);
      card.classList.toggle('is-locked', needsClaim(code) && !isClaimed());
      card.classList.toggle('is-best', isBest);
      /* OPEN THE CAROUSEL ON THE CARD THAT WON, not on whatever happens to be first.
         The cards are ordered richest-first, so a $179.80 basket opened on a DIMMED $50 card it
         cannot use and the shopper had to swipe to find the coupon actually applied to their
         order. Once only - after that the scroll position is theirs, and re-centring it under
         them on every repaint would be worse than the problem. */
      if (isBest && !state.scrolledToBest) {
        state.scrolledToBest = true;
        var rail = card.parentElement;
        if (rail && rail.scrollWidth > rail.clientWidth) {
          rail.scrollLeft = Math.max(0, card.offsetLeft - rail.offsetLeft);
        }
      }
      var badge = $('[data-hl-cp-badge]', card);
      if (!badge) return;
      if (isBest) {
        badge.textContent = STR.badgeBest || 'Best Deal';
        badge.className = 'hl-rv__cp-badge hl-rv__cp-badge--best';
      } else {
        var kind = card.getAttribute('data-kind') === 'alt' ? 'alt' : 'new';
        badge.textContent = kind === 'alt' ? (STR.badgeAlt || 'Also available') : (STR.badgeNew || 'New');
        badge.className = 'hl-rv__cp-badge hl-rv__cp-badge--' + kind;
      }
    });

    // Tick the card whose code is on the cart; dim any tier this basket cannot reach.
    $$('[data-hl-cp-card]').forEach(function (card) {
      var tick = $('[data-hl-cp-tick]', card);
      var on = card.getAttribute('data-code') === codeName;
      if (tick) tick.hidden = !on;
      card.classList.toggle('is-on', on);
      var min = parseInt(card.getAttribute('data-min') || '0', 10);
      card.classList.toggle('is-out', c.items_subtotal_price < min);
    });

    var shipCell = $('[data-hl-rv-ship]');
    var shipCents = state.shipping ? Math.round(parseFloat(state.shipping.price) * 100) : null;
    var shipKnown = shipCents !== null && isFinite(shipCents);
    /* UNKNOWN IS NOT ZERO. When no rate has loaded - no address yet, or an address Shopify would
       not price - this cell used to keep whatever it happened to say and the total below silently
       added nothing, so a shopper could be shown a final-looking Total that omits a cost nobody has
       established. Say plainly that it is not worked out yet. */
    if (shipCell) {
      shipCell.textContent = shipKnown
        ? (shipCents === 0 ? 'Free' : money(shipCents))
        : (STR.shipTbd || 'Calculated at the next step');
    }
    // toggle, not add: every other conditional class in paint() toggles, and this one is the
    // page's saving colour, so a paid rate chosen after a free one kept rendering as a discount.
    if (shipCell) shipCell.classList.toggle('hl-rv__red', shipKnown && shipCents === 0);

    // TOTAL. cart.total_price is Shopify's figure; shipping is added only once a real rate is chosen,
    // and it is the rate Shopify itself returned for this postcode.
    var total = c.total_price + (shipKnown ? shipCents : 0);
    var totalEl = $('[data-hl-rv-total]'); if (totalEl) totalEl.textContent = money(total);
  }

  /* ---------------- gift ladder ----------------

     THE BAG WAS THE ONLY PLACE THAT RAN THIS. A cart changed anywhere else - a second tab, the
     browser back button, a stale link, an /cart/add.js from a product page - could therefore carry
     an unearned gift, or two of them, straight past this step and into Shopify checkout. This page
     is the last thing between the cart and the order, so it re-checks the same three rules the bag
     enforces: at most one gift, it must be the rung the merchandise actually earned, quantity 1.

     Measured on cart.items_subtotal_price MINUS the gift lines themselves, for two reasons: a $0
     gift must not help lift the cart over the next rung, and this is the same basis the bag now
     uses, so a coupon attaching on this very page can never revoke a gift the merchandise earned.

     Everything here is best-effort. A shopper must never be stuck at checkout because a gift
     reconcile failed, so any error leaves the cart exactly as Shopify has it. */
  function giftTiers() {
    return String(CFG.giftTiers || '').split('|').map(function (row) {
      var p = String(row).split(':');
      if (p.length < 2) return null;
      var min = Math.round(parseFloat(p[0]) * 100);
      var vid = String(p[1]).trim();
      return (min > 0 && vid) ? { min: min, vid: vid } : null;
    }).filter(Boolean).sort(function (a, b) { return a.min - b.min; });
  }

  function reconcileGift() {
    var tiers = giftTiers();
    if (!tiers.length) return Promise.resolve(null);
    return cartJson().then(function (cart) {
      var ids = tiers.map(function (t) { return t.vid; });
      var base = cart.items_subtotal_price;
      (cart.items || []).forEach(function (i) {
        if (ids.indexOf(String(i.variant_id)) !== -1) base -= i.final_line_price;
      });
      var earned = null;
      tiers.forEach(function (t) { if (base >= t.min) earned = t; });

      var updates = {};
      var present = [];
      (cart.items || []).forEach(function (i) {
        var v = String(i.variant_id);
        if (ids.indexOf(v) === -1) return;
        present.push(v);
        if (!earned || v !== earned.vid) updates[v] = 0;        // not earned, or the wrong rung
        else if (i.quantity !== 1) updates[v] = 1;              // duplicated
      });
      var needAdd = !!earned && present.indexOf(earned.vid) === -1;
      if (!Object.keys(updates).length && !needAdd) return null;

      /* ADD BEFORE REMOVING, AND NEVER REMOVE ON A FAILED ADD.
         The first cut removed the wrong-rung gift and then added the earned one. Measured 1 run in
         5, the add did not land - Shopify throttles rapid cart mutation and this step already
         spends writes pricing coupons - and the shopper was left with NO gift at all: the tote
         gone, the belt bag never arrived. Losing an earned gift is the worst outcome this function
         can produce, and it was the one a failure produced.
         Reversed, a failure leaves an EXTRA gift instead of none: over-generous for one page view,
         and swept on the next load. The add is verified by re-reading the cart rather than trusting
         the response, retried once, and if it still has not landed the removals are abandoned so
         the shopper keeps whatever gift they already had. */
      function removals() {
        if (!Object.keys(updates).length) return Promise.resolve(null);
        return post('/cart/update.js', { updates: updates });
      }
      function landed(vid) {
        return cartJson().then(function (c) {
          return (c.items || []).some(function (i) { return String(i.variant_id) === vid; });
        });
      }
      if (!needAdd) {
        return removals().then(function () {
          return cartJson().then(function (c2) { state.cart = c2; paint(); return c2; });
        });
      }
      return post('/cart/add.js', { items: [{ id: earned.vid, quantity: 1 }] })
        .then(function () { return landed(earned.vid); })
        .then(function (ok) {
          if (ok) return true;
          // One retry. Throttling is transient and a second attempt costs one write.
          return post('/cart/add.js', { items: [{ id: earned.vid, quantity: 1 }] })
            .then(function () { return landed(earned.vid); });
        })
        .then(function (ok) {
          if (!ok) return null;     // ABANDON the removals - better an extra gift than none
          // The earned gift is in now, so its own id must not be removed by a stale instruction.
          delete updates[earned.vid];
          return removals();
        })
        .then(function () {
          return cartJson().then(function (c2) { state.cart = c2; paint(); return c2; });
        });
    }).catch(function () { return null; });
  }

  /* ---------------- hand-off ---------------- */

  function placeOrder() {
    /* Measured 2026-09-26, fresh checkout session, back to back:
         POST body to /cart with checkout[shipping_address][...]  -> fields arrive EMPTY
         GET /checkout?checkout[shipping_address][...]            -> fields prefill
       Only the query string works. So: location.replace(), which keeps it out of browser history,
       and only for a guest — a signed-in shopper's address is already on their Shopify account and
       prefills with nothing passed from here. */
    if (LOGGED_IN) { window.location.assign('/checkout'); return; }
    var a = currentAddress();
    if (!a || !a.zip) {
      /* Mory, 2026-09-30: this used to navigate to /cart?view=address. That step is out of the
         journey and nothing links to it any more, so sending a shopper there mid-checkout was a
         dead end. The address is collected on THIS page now, so open that form instead. */
      var edit = document.querySelector('[data-bsc-rv-edit]');
      if (edit) { edit.click(); }
      var form = document.querySelector('.bsc-rv-form');
      if (form) {
        form.classList.remove('is-done');
        form.scrollIntoView({ block: 'center', behavior: 'smooth' });
        var first = form.querySelector('input:not([type="hidden"])');
        if (first) setTimeout(function () { first.focus(); }, 300);
      }
      return;
    }
    var p = new URLSearchParams();
    var map = {
      first_name: a.first_name, last_name: a.last_name, address1: a.address1,
      address2: a.address2, city: a.city, province: a.province, zip: a.zip,
      country: a.country || 'United States', phone: a.phone
    };
    Object.keys(map).forEach(function (k) {
      if (map[k]) p.append('checkout[shipping_address][' + k + ']', map[k]);
    });
    // The email the shopper gave on the address step, so Shopify has somewhere to send the receipt.
    var em = storedEmail();
    if (em) p.append('checkout[email]', em);
    window.location.replace('/checkout?' + p.toString());
  }

  /* ---------------- boot ---------------- */

  // Pull the mirror before first paint so a storage-denied shopper sees their address, not a blank.
  loadMirror().then(function () {
    return cartJson().then(function (c) {
      mirroredEmail = (c && c.attributes && c.attributes.Email) || '';
    }).catch(function () {});
  }).then(function () { bindAddress(); });
  var applyBtn = $('[data-hl-cp-apply]');
  if (applyBtn) applyBtn.addEventListener('click', function () {
    var f = $('[data-hl-cp-field]');
    applyByHand(f ? f.value.trim() : '');
  });
  var field = $('[data-hl-cp-field]');
  if (field) field.addEventListener('keydown', function (ev) {
    if (ev.key === 'Enter') { ev.preventDefault(); applyByHand(field.value.trim()); }
  });
  var swapBtn = $('[data-hl-cp-swapbtn]');
  if (swapBtn) swapBtn.addEventListener('click', function () {
    // They asked for the swap. Drop their code, run the normal auto-apply, repaint from Shopify.
    try { sessionStorage.removeItem(OPTOUT_KEY); } catch (e) { /* chrome only */ }
    swapBtn.disabled = true;
    post('/cart/update.js', { discount: '' })
      .then(function () { return autoApply(); })
      .then(function () { swapBtn.disabled = false; },
            function () { swapBtn.disabled = false; });
  });

  var rmBtn = $('[data-hl-cp-remove]');
  if (rmBtn) rmBtn.addEventListener('click', removeCoupon);
  $$('[data-hl-cp-card]').forEach(function (card) {
    card.addEventListener('click', function () {
      if (card.classList.contains('is-out')) return;
      applyByHand(card.getAttribute('data-code'));
    });
  });
  var place = $('[data-hl-rv-place]');
  if (place) place.addEventListener('click', placeOrder);

  /* THE CONTRACT snippets/bsc-review-address.liquid ALREADY EXPECTS.
     That form collects the address ON this page and then does:
         document.dispatchEvent(new CustomEvent('hl:address-saved', ...))
         if (window.HLReview && typeof window.HLReview.refresh === 'function') HLReview.refresh();
         else location.reload();
     Neither the object nor the listener existed, so every inline save fell through to a full page
     reload - and a reload cannot fix an address Shopify will not price, which is how a shopper
     ended up staring at "Enter your address to see delivery options" above their own address.
     Publishing it refreshes the summary, the totals and the rates in place. */
  window.HLReview = window.HLReview || {};
  window.HLReview.loadRates = loadRates;
  window.HLReview.refresh = function () {
    if (!LOGGED_IN) { try { renderAddressSummary(storedAddress()); } catch (e) {} }
    return refresh().then(loadRates);
  };
  document.addEventListener('hl:address-saved', function (ev) {
    /* Take the address off the event. The inline form writes localStorage inside a try/catch and
       carries on when it is refused, so for a storage-denied shopper neither localStorage nor the
       cached mirror holds anything yet - and simply clearing mirroredAddress here would have left
       that shopper the same dead shipping card this whole change exists to remove. What the event
       carries is the freshest copy in existence, and it exists whether or not storage accepted it. */
    var saved = ev && ev.detail && ev.detail.address;
    if (saved && saved.zip) mirroredAddress = saved;
    else mirroredAddress = null;
    window.HLReview.refresh();
  });

  /* Gift first: the ladder decides what is in the cart, and only then is a coupon priced on it.
     Every step is isolated. The shipping options are not downstream of gift reconciliation or
     coupon pricing in any way a shopper would recognise, so a failure in either must not be able
     to delete them - which is precisely what an un-caught rejection here used to do, leaving the
     card showing "Enter your address to see delivery options." with no request ever sent. */
  var hlSwallow = function () { return null; };

  /* RATES START IMMEDIATELY, NOT AFTER THE COUPON WORK.
     loadRates used to be the last link in this chain, so it waited on reconcileGift and autoApply -
     several cart writes - before it even asked. Adding the accelerated wallet buttons put another
     script in that same window and pushed it later still: measured on the preview, the Shipping
     Method card sat on its "enter your address" prompt for seconds on a cart that could be priced
     the whole time.
     Shipping rates depend on the address and the cart's contents, not on which coupon is attached,
     so there is no reason to wait. Ask at once for a fast first paint, then ask again once the
     chain settles in case reconcileGift changed what is in the cart (it can add or remove a free
     gift). ratesSeq already discards a stale response, so the later answer always wins and the two
     cannot render out of order. A rate lookup is a GET and mutates nothing. */
  loadRates().catch(hlSwallow);
  reconcileGift().catch(hlSwallow)
    .then(autoApply).catch(hlSwallow)
    .then(loadRates).catch(hlSwallow);
})();
