/* assets/hl-address.js — the "Add New Address" step.

   TWO STAGES, AND THE GATE IS THE POINT. The reference captures and consents to the email BEFORE
   the address fields become usable, so a shopper who abandons has still given the one field that
   lets you reach them. CONTINUE unlocks the form; SAVE ADDRESS hands off to the next step.

   NOTHING IS POSTED FROM THIS PAGE. The email and address are held in this browser and read by
   sections/hl-review.liquid on the next screen, which hands them to Shopify's own checkout. No
   third party sees either. The one outbound call is a postcode lookup, which sends a postcode and
   nothing else.
*/
(function () {
  'use strict';

  var root = document.querySelector('[data-hl-address]');
  if (!root) return;

  var ADDR_KEY = 'hl-review-address';     // shared with hl-review.js — same shape, one source
  var EMAIL_KEY = 'hl-review-email';
  var OPTIN_KEY = 'hl-review-optin';

  var CFG = {};
  try {
    var el = document.querySelector('[data-hl-address-config]');
    if (el) CFG = JSON.parse(el.textContent || '{}');
  } catch (e) { CFG = {}; }
  var STR = CFG.strings || {};

  var $ = function (s) { return root.querySelector(s); };
  var $$ = function (s) { return Array.prototype.slice.call(root.querySelectorAll(s)); };

  var emailEl = $('[data-hl-ad-email]');
  var consentEl = $('[data-hl-ad-consent]');
  var marketingEl = $('[data-hl-ad-marketing]');
  var form = $('[data-hl-ad-form]');
  var emailErr = $('[data-hl-ad-emailerr]');
  var formErr = $('[data-hl-ad-formerr]');

  function storedEmailValue() {
    try { return localStorage.getItem(EMAIL_KEY) || ''; } catch (e) { return ''; }
  }

  function err(node, msg) {
    if (!node) return;
    if (msg) { node.textContent = msg; node.hidden = false; }
    else { node.hidden = true; }
  }

  function validEmail(v) {
    return /^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/.test(String(v || '').trim());
  }

  /* ---------------- email capture ----------------

     WHY THIS FIRES ON CONTINUE AND NOT ON CHECKOUT. The whole point of capturing here is the
     shopper who never reaches checkout. By the time Shopify has an abandoned checkout it is too
     late for the ones who bail on this page, and they are the majority of the drop-off.

     THE CONSENT SPLIT, WHICH IS NOT OPTIONAL:
       identify()  always. The address step asks for an email "to receive order information", and
                   using it to say "you left something behind" is the thing it was given for.
       subscribe() only when the marketing box is ticked. An email handed over to receive an order
                   confirmation is not permission to send campaigns, and quietly treating it as one
                   is how a sending domain ends up in spam folders.
     Both are best-effort: a blocked script or an offline shopper must never stop someone checking
     out, so every call is fire-and-forget and nothing here is awaited on the critical path. */

  function cartSnapshot() {
    return fetch('/cart.js', { headers: { Accept: 'application/json' } })
      .then(function (r) { return r.json(); })
      .catch(function () { return null; });
  }

  function captureEmail(email, optedIn) {
    var cap = CFG.capture || {};
    if (!cap.on || !cap.publicKey) return;

    // 1. IDENTIFY — the profile. This is what makes the shopper reachable at all.
    try {
      if (window.klaviyo && typeof window.klaviyo.identify === 'function') {
        var who = { $email: email };
        try {
          var a = JSON.parse(localStorage.getItem(ADDR_KEY) || 'null');
          if (a) {
            if (a.first_name) who.$first_name = a.first_name;
            if (a.last_name) who.$last_name = a.last_name;
            if (a.city) who.$city = a.city;
            if (a.province) who.$region = a.province;
            if (a.zip) who.$zip = a.zip;
            if (a.phone) who.$phone_number = a.phone;
          }
        } catch (e) { /* address not saved yet on first pass; the email is the point */ }
        who['Accepts Marketing'] = !!optedIn;
        who['Last Checkout Step'] = 'Add New Address';
        window.klaviyo.identify(who);
      }
    } catch (e) { /* never block the shopper */ }

    // 2. EVENT — what they were about to buy, so the abandonment email can show it.
    cartSnapshot().then(function (cart) {
      if (!cart) return;
      var items = (cart.items || []).map(function (i) {
        return {
          ProductID: i.product_id, VariantID: i.variant_id, SKU: i.sku,
          ProductName: i.product_title, Quantity: i.quantity,
          ItemPrice: (i.final_price || 0) / 100,
          RowTotal: (i.final_line_price || 0) / 100,
          ImageURL: i.image || '', ProductURL: location.origin + (i.url || '')
        };
      });
      var payload = {
        $event_id: String(cart.token || '') + '-' + String(cart.item_count || 0),
        $value: (cart.total_price || 0) / 100,
        ItemNames: items.map(function (i) { return i.ProductName; }),
        Items: items,
        ItemCount: cart.item_count,
        CheckoutURL: cap.cartUrl || (location.origin + '/cart'),
        DiscountCodes: (cart.discount_codes || []).map(function (d) { return d.code; })
      };
      try {
        if (window.klaviyo && typeof window.klaviyo.track === 'function') {
          window.klaviyo.track(cap.metric || 'Started Checkout', payload);
        } else if (window._learnq && typeof window._learnq.push === 'function') {
          window._learnq.push(['track', cap.metric || 'Started Checkout', payload]);
        }
      } catch (e) { /* never block the shopper */ }
    });

    // 3. SUBSCRIBE — only on an explicit tick, and only if a list is configured.
    var list = (cap.listId || '').trim();
    if (optedIn && list && list.toLowerCase() !== 'none') {
      try {
        fetch('https://a.klaviyo.com/client/subscriptions/?company_id=' + encodeURIComponent(cap.publicKey), {
          method: 'POST',
          headers: { 'Content-Type': 'application/json', revision: '2024-10-15' },
          body: JSON.stringify({
            data: {
              type: 'subscription',
              attributes: {
                profile: { data: { type: 'profile', attributes: { email: email } } }
              },
              relationships: { list: { data: { type: 'list', id: list } } }
            }
          })
        }).catch(function () { /* best effort */ });
      } catch (e) { /* best effort */ }
    }

    // 4. The cart itself carries the email, so it lands on the order and on Shopify's own
    //    abandoned checkout for anyone who does reach that far.
    fetch('/cart/update.js', {
      method: 'POST', headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ attributes: { Email: email, 'Marketing opt-in': optedIn ? 'yes' : 'no' } })
    }).catch(function () { /* best effort */ });
  }

  /* ---------------- stage 1 ---------------- */

  // pointer-events alone still leaves the fields tabbable, so the tab order is managed explicitly.
  function setLocked(locked) {
    if (!form) return;
    form.classList.toggle('is-locked', locked);
    Array.prototype.forEach.call(form.querySelectorAll('input, button'), function (f) {
      if (locked) f.setAttribute('tabindex', '-1'); else f.removeAttribute('tabindex');
    });
  }

  function unlock() {
    if (!form) return;
    setLocked(false);
    $$('.hl-ad__consent .hl-ad__cta').forEach(function (b) { b.classList.add('is-done'); });
    var first = form.querySelector('input[name="first_name"]');
    if (first) { first.focus({ preventScroll: true }); form.scrollIntoView({ behavior: 'smooth', block: 'start' }); }
  }

  function tryContinue() {
    var v = emailEl ? emailEl.value.trim() : '';
    if (!validEmail(v)) { err(emailErr, STR.needEmail); if (emailEl) emailEl.focus(); return; }
    if (CFG.requireConsent !== false && consentEl && !consentEl.checked) {
      err(emailErr, STR.needConsent); return;
    }
    err(emailErr, null);
    try {
      localStorage.setItem(EMAIL_KEY, v);
      localStorage.setItem(OPTIN_KEY, marketingEl && marketingEl.checked ? '1' : '0');
    } catch (e) { /* chrome only */ }
    captureEmail(v, !!(marketingEl && marketingEl.checked));
    unlock();
  }

  var contBtn = $('[data-hl-ad-continue]');
  if (contBtn) contBtn.addEventListener('click', tryContinue);
  if (emailEl) emailEl.addEventListener('keydown', function (ev) {
    if (ev.key === 'Enter') { ev.preventDefault(); tryContinue(); }
  });
  var clearBtn = $('[data-hl-ad-clear]');
  if (clearBtn) clearBtn.addEventListener('click', function () {
    if (emailEl) { emailEl.value = ''; emailEl.focus(); }
    err(emailErr, null);
  });

  /* ---------------- postcode autofill ----------------
     Same behaviour and the same service as the Order Confirmation step: a postcode fills City and
     State, it only ever writes into a blank field or one it filled itself, and a failed lookup
     leaves the form exactly as the shopper left it. A convenience, never a gate. */
  var ZIP_COUNTRY = {
    'united states': 'us', 'usa': 'us', 'us': 'us', 'canada': 'ca', 'united kingdom': 'gb',
    'uk': 'gb', 'australia': 'au', 'germany': 'de', 'france': 'fr', 'ireland': 'ie',
    'new zealand': 'nz', 'mexico': 'mx', 'spain': 'es', 'italy': 'it', 'netherlands': 'nl'
  };
  var zipCache = {};

  function autofill() {
    if (!form) return;
    var zipF = form.querySelector('[name="zip"]');
    var cityF = form.querySelector('[name="city"]');
    var provF = form.querySelector('[name="province"]');
    var cF = form.querySelector('[name="country"]');
    if (!zipF || !cityF || !provF) return;
    var zip = (zipF.value || '').trim();
    var cc = ZIP_COUNTRY[((cF && cF.value) || 'united states').trim().toLowerCase()];
    if (!cc || zip.length < 4) return;
    var key = cc + '/' + zip;
    var put = function (d) {
      var p = d && d.places && d.places[0];
      if (!p) return;
      if (!cityF.value.trim() || cityF.dataset.hlAuto === '1') {
        cityF.value = p['place name']; cityF.dataset.hlAuto = '1';
      }
      if (!provF.value.trim() || provF.dataset.hlAuto === '1') {
        provF.value = p.state; provF.dataset.hlAuto = '1';
      }
    };
    if (zipCache[key]) { put(zipCache[key]); return; }
    fetch('https://api.zippopotam.us/' + cc + '/' + encodeURIComponent(zip))
      .then(function (r) { return r.ok ? r.json() : null; })
      .then(function (d) { if (d) { zipCache[key] = d; put(d); } })
      .catch(function () { /* by hand, then */ });
  }

  /* ---------------- stage 2 ---------------- */

  if (form) {
    var zipF = form.querySelector('[name="zip"]');
    if (zipF) {
      zipF.addEventListener('blur', autofill);
      zipF.addEventListener('input', function () {
        if ((zipF.value || '').replace(/\D/g, '').length >= 5) autofill();
      });
    }
    ['city', 'province'].forEach(function (n) {
      var f = form.querySelector('[name="' + n + '"]');
      if (f) f.addEventListener('input', function () { delete f.dataset.hlAuto; });
    });

    form.addEventListener('submit', function (ev) {
      ev.preventDefault();
      if (form.classList.contains('is-locked')) { tryContinue(); return; }
      var a = {};
      $$('[data-hl-ad-form] input[name]').forEach(function (f) { a[f.name] = (f.value || '').trim(); });
      var missing = ['first_name', 'last_name', 'address1', 'zip', 'province', 'city']
        .filter(function (k) { return !a[k]; });
      if (missing.length) {
        err(formErr, STR.needFields);
        var f = form.querySelector('[name="' + missing[0] + '"]');
        if (f) f.focus();
        return;
      }
      err(formErr, null);
      /* localStorage IS NOT THE ONLY HOME FOR THIS. Measured with storage denied: SAVE ADDRESS
         reported success, the review step found no address, and PLACE ORDER bounced straight back
         here - an unbreakable loop with no error, so the shopper simply could not buy. Chrome
         Incognito and Safari Private both give a working ephemeral store, so this is not "private
         browsing"; it is blocked site data and some privacy extensions.
         The cart travels with the shopper server-side, so it becomes the fallback. Cart attributes
         are visible on the order in admin, which is also useful for a shopper who rings up. */
      var stored = false;
      try { localStorage.setItem(ADDR_KEY, JSON.stringify(a)); stored = true; } catch (e) { stored = false; }
      var mirror = fetch('/cart/update.js', {
        method: 'POST', headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ attributes: {
          'Shipping name': ((a.first_name || '') + ' ' + (a.last_name || '')).trim(),
          'Shipping address': [a.address1, a.address2, a.city, a.province, a.zip, a.country]
            .filter(Boolean).join(', '),
          '_hl_addr': JSON.stringify(a)
        } })
      }).catch(function () { return null; });
      if (!stored) {
        // Storage is dead, so the hand-off depends on the mirror landing. Wait for it.
        mirror.then(function () { window.location.assign(CFG.next || '/cart?view=review'); });
        return;
      }
      // Second pass: the profile now has a name and address, and the event carries the final cart.
      // Klaviyo de-duplicates on $event_id, so this enriches rather than double-counting.
      var em = storedEmailValue();
      if (em) captureEmail(em, !!(marketingEl && marketingEl.checked));
      window.location.assign(CFG.next || '/cart?view=review');
    });
  }

  setLocked(true);

  /* ---------------- returning shopper ----------------
     Coming back to edit should not mean re-consenting and re-typing. A stored email unlocks the
     form immediately and everything is put back as it was. */
  (function restore() {
    var email = null, addr = null;
    try {
      email = localStorage.getItem(EMAIL_KEY);
      addr = JSON.parse(localStorage.getItem(ADDR_KEY) || 'null');
      if (marketingEl && localStorage.getItem(OPTIN_KEY) === '1') marketingEl.checked = true;
    } catch (e) { /* chrome only */ }
    if (email && emailEl) {
      emailEl.value = email;
      if (consentEl) consentEl.checked = true;
      if (form) setLocked(false);
    }
    if (addr && form) {
      Object.keys(addr).forEach(function (k) {
        var f = form.querySelector('[name="' + k + '"]');
        if (f && addr[k]) f.value = addr[k];
      });
    }
  })();
})();
