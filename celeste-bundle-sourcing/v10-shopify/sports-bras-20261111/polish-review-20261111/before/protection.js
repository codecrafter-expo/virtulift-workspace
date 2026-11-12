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
      '<div class="sb-protection__details" data-sb-protection-details hidden><strong>Optional, one-time protection</strong><p>' + money(Number(PROTECTION.price)) + ' per order. Celeste L’Amour handles claims for damage, loss or theft in transit. Contact <a href="mailto:celestelamourvirtue@gmail.com">celestelamourvirtue@gmail.com</a>. This does not replace your existing rights or standard order support.</p></div>' +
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
