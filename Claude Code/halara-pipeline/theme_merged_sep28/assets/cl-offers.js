/* ==========================================================================================
   CL-OFFERS — collection-page offer strip + floating free-shipping ring.

   Two widgets, one controller, because they read the same thing: /cart.js.

   WHAT "CLAIM" MEANS HERE, AND WHY IT IS NOT WHAT THE REFERENCE DOES.
   The reference site claims a benefit server-side with one call that covers every offer on the
   page, because its backend expands ONE code into a threshold ladder. Shopify cannot do that:
   a cart carries exactly ONE discount code, and a code is a single flat rule. So Claim here
   picks the best code the cart currently qualifies for and attaches it with
   POST /cart/update.js {"discount": CODE} — the mechanism measured in
   discount-governance/coupon-autoapply-mechanism.md (M6), the only one that attaches without a
   redirect or a checkout round-trip and is visible in /cart.js on the next read.

   THE HONESTY GUARD (read this before changing anything below).
   Every code on this store is discountClass ORDER with combinesWith.productDiscounts:false, and
   every live automatic (volume breaks, BXGY) is PRODUCT. Shopify applies whichever is larger and
   silently discards the other, so on a volume-break cart an attached coupon is worth $0. This
   controller therefore NEVER claims a saving it has not verified: after attaching, it re-reads
   the cart and checks that cart_level_discount_applications actually allocated money. If it did
   not, the shopper is told the cart's existing discount is already better — which is true — and
   the code is removed again so it cannot sit there looking applied while doing nothing.
   Delete that check only after the codes are made combinable.
   ========================================================================================== */
(function () {
  'use strict';
  if (window.__clOffers) return;
  window.__clOffers = true;

  var CFG = window.CL_OFFERS || {};
  var OFFERS = (CFG.offers || []).slice().filter(function (o) { return o && o.code; });
  var SHIP = Number(CFG.shipThreshold || 0) * 100;   // cents
  var COPY = CFG.copy || {};
  var DEBUG = !!CFG.debug;

  function log() { if (DEBUG) try { console.log.apply(console, ['[cl-offers]'].concat([].slice.call(arguments))); } catch (e) {} }

  /* ---------------------------------------------------------------- money + cart */
  function money(cents) {
    var s = (Math.abs(cents) / 100).toFixed(2);
    if (/\.00$/.test(s)) s = s.slice(0, -3);
    return '$' + s;
  }
  function getCart() {
    return fetch('/cart.js', { headers: { Accept: 'application/json' }, credentials: 'same-origin' })
      .then(function (r) { return r.json(); });
  }
  function setDiscount(code) {
    return fetch('/cart/update.js', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json', Accept: 'application/json' },
      credentials: 'same-origin',
      body: JSON.stringify({ discount: code })
    }).then(function (r) { return r.json(); });
  }

  /* The subtotal the thresholds are measured against. items_subtotal_price is after line-level
     (PRODUCT) discounts, which is what the shopper sees as "your cart is worth X" — and it is the
     figure Shopify itself compares an ORDER-level minimum against. */
  function basis(cart) {
    return typeof cart.items_subtotal_price === 'number' ? cart.items_subtotal_price : cart.total_price;
  }

  /* Best offer for this cart: highest value among those whose minimum is met.
     If none is met, the one with the LOWEST minimum, so the strip can say how far away it is. */
  function pickOffer(cents) {
    var met = OFFERS.filter(function (o) { return cents >= Number(o.min) * 100; });
    if (met.length) {
      return met.sort(function (a, b) { return Number(b.amount) - Number(a.amount); })[0];
    }
    return OFFERS.slice().sort(function (a, b) { return Number(a.min) - Number(b.min); })[0] || null;
  }

  /* Did an attached code actually move money? */
  function allocatedFor(cart, code) {
    var apps = cart.cart_level_discount_applications || [];
    for (var i = 0; i < apps.length; i++) {
      var a = apps[i];
      if ((a.title || '').toUpperCase() === String(code).toUpperCase()) {
        return Number(a.total_allocated_amount || 0);
      }
    }
    return 0;
  }
  function codeOnCart(cart) {
    var dc = cart.discount_codes || [];
    for (var i = 0; i < dc.length; i++) if (dc[i].code) return dc[i];
    return null;
  }

  /* ---------------------------------------------------------------- toast */
  var ICO_OK = '<path d="m5 13 4 4L19 7"/>';
  var ICO_WARN = '<path d="M12 8v5"/><path d="M12 16.5v.01"/>';
  var toastEl = null, toastMsg = null, toastIco = null, toastTimer = null;

  function toast(msg, tone) {
    if (!toastEl) {
      toastEl = document.createElement('div');
      toastEl.className = 'cl-toast';
      toastEl.setAttribute('role', 'status');
      toastEl.setAttribute('aria-live', 'polite');
      toastIco = document.createElement('span');
      toastIco.className = 'cl-toast__ico';
      toastIco.setAttribute('aria-hidden', 'true');
      toastMsg = document.createElement('span');
      toastEl.appendChild(toastIco);
      toastEl.appendChild(toastMsg);
      document.body.appendChild(toastEl);
    }
    toastMsg.textContent = msg;
    toastIco.innerHTML = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.6" '
      + 'stroke-linecap="round" stroke-linejoin="round">' + (tone === 'warn' ? ICO_WARN : ICO_OK) + '</svg>';
    toastEl.setAttribute('data-tone', tone || 'ok');
    toastEl.classList.add('is-on');
    clearTimeout(toastTimer);
    toastTimer = setTimeout(function () { toastEl.classList.remove('is-on'); }, 3000);
  }

  /* ---------------------------------------------------------------- the strip */
  function strip() { return document.querySelector('[data-cl-offers]'); }

  function paintStrip(cart) {
    var el = strip();
    if (!el) return;
    var cents = basis(cart);
    var on = codeOnCart(cart);
    var claimedCode = on ? on.code : null;
    var alloc = claimedCode ? allocatedFor(cart, claimedCode) : 0;

    var link = el.querySelector('[data-cl-claim]');
    var linkText = el.querySelector('[data-cl-claim-text]');
    var note = el.querySelector('[data-cl-note]');

    /* A code is only "claimed" in the shopper-visible sense if it is one of OURS. Another code
       the shopper typed at checkout is none of this widget's business. */
    var ours = claimedCode && OFFERS.some(function (o) { return o.code.toUpperCase() === claimedCode.toUpperCase(); });

    if (link) {
      if (ours) {
        if (linkText) linkText.textContent = COPY.claimed || 'Claimed';
        link.setAttribute('data-state', 'claimed');
        link.setAttribute('aria-disabled', 'true');
      } else {
        if (linkText) linkText.textContent = COPY.claim || 'Claim';
        link.setAttribute('data-state', 'idle');
        link.removeAttribute('aria-disabled');
      }
    }

    /* Per-ticket state: how close the cart is, whether the threshold is met, and whether THIS
       ticket's code is the one currently on the cart. The bar is what turns an advert into a
       nudge, so it is painted even when the ticket is far from qualifying. */
    [].forEach.call(el.querySelectorAll('[data-cl-tile]'), function (tile) {
      var min = Number(tile.getAttribute('data-min') || 0) * 100;
      var code = (tile.getAttribute('data-code') || '').toUpperCase();
      var gapEl = tile.querySelector('[data-cl-gap]');
      var fillEl = tile.querySelector('[data-cl-fill]');
      var met = min > 0 ? cents >= min : true;
      var pct = min > 0 ? Math.max(0, Math.min(1, cents / min)) : 1;

      tile.setAttribute('data-met', met ? '1' : '0');
      tile.setAttribute('data-claimed', (ours && code && code === String(claimedCode).toUpperCase()) ? '1' : '0');
      if (fillEl) fillEl.style.setProperty('--cl-progress', (pct * 100).toFixed(1) + '%');
      if (gapEl) {
        gapEl.textContent = met ? (COPY.tileMet || 'Ready to use')
          : (COPY.tileGap || 'Add [a] more').replace('[a]', money(min - cents));
      }
    });

    if (note) {
      if (ours && alloc > 0) {
        note.textContent = (COPY.noteApplied || 'Saving [a] at checkout.').replace('[a]', money(alloc));
        note.setAttribute('data-tone', 'ok');
      } else if (ours && alloc === 0) {
        note.textContent = COPY.noteBeaten || "Your cart's current offer is already worth more, so it's being used instead.";
        note.setAttribute('data-tone', 'warn');
      } else {
        note.textContent = '';
        note.removeAttribute('data-tone');
      }
    }
  }

  function claim(ev) {
    if (ev) ev.preventDefault();
    var el = strip();
    if (!el) return;
    var link = el.querySelector('[data-cl-claim]');
    if (link && link.getAttribute('data-state') === 'busy') return;
    if (link && link.getAttribute('data-state') === 'claimed') return;
    if (link) link.setAttribute('data-state', 'busy');

    getCart().then(function (cart) {
      var cents = basis(cart);
      var offer = pickOffer(cents);
      if (!offer) throw new Error('no offers configured');
      log('claiming', offer.code, 'basis', cents);

      return setDiscount(offer.code).then(function () {
        return getCart();
      }).then(function (after) {
        var alloc = allocatedFor(after, offer.code);
        var on = codeOnCart(after);
        var applicable = on && on.applicable !== false;

        if (!applicable) {
          /* The code did not stick at all - wrong minimum, expired, usage cap. Remove it so the
             cart is not left carrying a dead code, and say so plainly. */
          return setDiscount('').then(function () {
            toast((COPY.toastNotYet || 'Add [a] more to unlock this offer.')
              .replace('[a]', money(Math.max(0, Number(offer.min) * 100 - cents))), 'warn');
            return getCart();
          });
        }

        if (alloc === 0) {
          /* THE HONESTY GUARD. Attached and applicable, but Shopify gave it $0 because a PRODUCT
             discount on this cart is larger and the two cannot combine. Remove it and tell the
             truth rather than showing a claimed coupon that saves nothing. */
          return setDiscount('').then(function () {
            toast(COPY.toastBeaten || "Your cart's current offer already saves more — keeping that one.", 'warn');
            return getCart();
          });
        }

        toast((COPY.toastClaimed || 'Offer claimed — [a] off at checkout.').replace('[a]', money(alloc)), 'ok');
        try { localStorage.setItem('cl_offer_claimed', offer.code); } catch (e) {}
        document.dispatchEvent(new CustomEvent('cl:offer-claimed', { detail: { code: offer.code, amount: alloc } }));
        return getCart();
      });
    }).then(function (cart) {
      paintStrip(cart); paintRing(cart);
    }).catch(function (err) {
      log('claim failed', err);
      toast(COPY.toastError || 'Could not claim that offer. Please try again.', 'warn');
      if (link) link.setAttribute('data-state', 'idle');
    });
  }

  /* ---------------------------------------------------------------- the ring */
  function ring() { return document.getElementById('cl-ship-ring'); }

  var wasEarned = null;

  function paintRing(cart) {
    var el = ring();
    if (!el || !SHIP) return;
    var cents = basis(cart);
    var pct = Math.max(0, Math.min(1, cents / SHIP));
    var earned = cents >= SHIP;

    el.style.setProperty('--cl-pct', (pct * 360).toFixed(1) + 'deg');
    el.setAttribute('data-earned', earned ? '1' : '0');

    /* One celebratory beat, and only on the CROSSING - not on every repaint, and not on first
       paint for a cart that already qualified. Crossing the free-shipping line is the only moment
       in this widget that is actually news. */
    if (wasEarned === false && earned) {
      el.classList.add('is-celebrating');
      setTimeout(function () { el.classList.remove('is-celebrating'); }, 700);
    }
    wasEarned = earned;

    var label = el.querySelector('[data-cl-ring-label]');
    if (label) {
      label.textContent = earned
        ? (COPY.ringEarned || 'Free Shipping')
        : (COPY.ringAway || '[a] away').replace('[a]', money(SHIP - cents));
    }
    var count = el.querySelector('[data-cl-ring-count]');
    if (count) {
      count.textContent = cart.item_count > 0 ? String(cart.item_count) : '';
      count.hidden = !(cart.item_count > 0);
    }
    el.setAttribute('aria-label',
      (earned ? (COPY.ringEarned || 'Free Shipping') : (COPY.ringAway || '[a] away').replace('[a]', money(SHIP - cents)))
      + ' — ' + (COPY.ringToBag || 'To Bag'));
    el.hidden = false;
  }

  /* navigator.clipboard needs a secure context and is refused inside some in-app browsers
     (Instagram, TikTok), which is exactly where this traffic comes from. */
  function fallbackCopy(text, done) {
    try {
      var ta = document.createElement('textarea');
      ta.value = text;
      ta.setAttribute('readonly', '');
      ta.style.cssText = 'position:fixed;top:-1000px;opacity:0';
      document.body.appendChild(ta);
      ta.select();
      document.execCommand('copy');
      document.body.removeChild(ta);
      done();
    } catch (e) {
      toast(COPY.toastError || 'Could not copy that code.', 'warn');
    }
  }

  /* ---------------------------------------------------------------- wiring */
  function refresh() { return getCart().then(function (c) { paintStrip(c); paintRing(c); return c; }).catch(function () {}); }

  function bind() {
    var el = strip();
    if (el && !el.__bound) {
      el.__bound = true;
      var link = el.querySelector('[data-cl-claim]');
      if (link) {
        link.addEventListener('click', claim);
        link.addEventListener('keydown', function (e) {
          if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); claim(e); }
        });
      }

      /* Tap-to-copy on each code chip. A shopper who wants to paste the code at checkout rather
         than let Claim attach it should not have to select 9 characters on a phone. */
      [].forEach.call(el.querySelectorAll('[data-cl-copy]'), function (btn) {
        btn.addEventListener('click', function () {
          var code = btn.getAttribute('data-cl-copy') || '';
          var label = btn.querySelector('[data-cl-copy-text]');
          var done = function () {
            btn.setAttribute('data-copied', '1');
            if (label) label.textContent = COPY.copied || 'Copied';
            toast((COPY.toastCopied || 'Code [a] copied.').replace('[a]', code), 'ok');
            setTimeout(function () {
              btn.removeAttribute('data-copied');
              if (label) label.textContent = code;
            }, 1800);
          };
          if (navigator.clipboard && navigator.clipboard.writeText) {
            navigator.clipboard.writeText(code).then(done).catch(function () { fallbackCopy(code, done); });
          } else {
            fallbackCopy(code, done);
          }
        });
      });
    }
    var r = ring();
    if (r && !r.__bound) {
      r.__bound = true;
      var go = function () { window.location.href = CFG.bagUrl || '/cart?view=halara'; };
      r.addEventListener('click', go);
      r.addEventListener('keydown', function (e) {
        if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); go(); }
      });
    }
  }

  /* Re-read the cart whenever anything on this store changes it. hl-bag-router and hl-drawer both
     dispatch cart:updated; the /cart/add interception covers everything else, including apps. */
  document.addEventListener('cart:updated', function () { refresh(); });
  document.addEventListener('hl:cart-added', function () { refresh(); });
  document.addEventListener('cart-drawer:open', function () { refresh(); });

  (function hookAdds() {
    var ADD = /\/cart\/(add|change|update|clear)(\.js)?(\?|$)/;
    var of = window.fetch;
    if (of && !of.__clHooked) {
      var wrapped = function () {
        var args = arguments;
        var url = (args[0] && args[0].url) || args[0] || '';
        return of.apply(this, args).then(function (res) {
          try { if (ADD.test(String(url))) setTimeout(refresh, 250); } catch (e) {}
          return res;
        });
      };
      wrapped.__clHooked = true;
      window.fetch = wrapped;
    }
  })();

  function init() { bind(); refresh(); }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init);
  else init();

  window.CelesteOffers = { refresh: refresh, claim: claim, state: function () { return { offers: OFFERS, ship: SHIP }; } };
})();
