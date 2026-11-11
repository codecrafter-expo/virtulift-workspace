(function (win) {
  'use strict';
  if (win.CelesteV10Cart) return;
  const totals = [6495, 11495, 15995];
  let pending = false;
  const doc = win.document;
  const wait = ms => new Promise(resolve => win.setTimeout(resolve, ms));
  const prop = (item, name) => String((item.properties || {})[name] || '');
  const groupItems = (cart, id) => (cart.items || []).filter(item => prop(item, '_clx_v10_bundle') === id);
  const route = name => {
    const root = win.Shopify && win.Shopify.routes && win.Shopify.routes.root;
    return (typeof root === 'string' && /^\/(?!\/)/.test(root) ? root.replace(/\/?$/, '/') : '/') + name;
  };

  function message(section, text, error) {
    let el = section.querySelector('[data-v10-cart-message]');
    if (!el) {
      el = doc.createElement('p');
      el.setAttribute('data-v10-cart-message', '');
      el.className = 'v10-cart-message';
      el.style.cssText = 'margin:10px 0;font:inherit;font-size:14px;line-height:1.4;';
      const button = section.querySelector('[data-clx-atc]');
      if (button) button.insertAdjacentElement('afterend', el);
      else section.appendChild(el);
    }
    el.hidden = !text;
    el.setAttribute('role', error ? 'alert' : 'status');
    el.setAttribute('aria-live', error ? 'assertive' : 'polite');
    el.style.color = error ? '#a32020' : '#095946';
    el.textContent = text;
    return el;
  }

  async function request(fetcher, path, data) {
    const response = await fetcher(route(path), {
      method: data ? 'POST' : 'GET',
      credentials: 'same-origin',
      cache: 'no-store',
      headers: { Accept: 'application/json', ...(data ? { 'Content-Type': 'application/json' } : {}) },
      ...(data ? { body: JSON.stringify(data) } : {})
    });
    let body;
    try { body = await response.json(); } catch (_) { throw new Error('Shopify returned an unreadable response.'); }
    if (!response.ok) {
      const detail = body.description || body.message || 'Please try again later.';
      throw new Error(typeof detail === 'string' ? detail : 'Shopify could not add this bundle.');
    }
    return body;
  }

  function validate(pairs, n, selection) {
    for (const key of ['length', 'size']) {
      if (!selection || !selection[key]) {
        const error = new Error('Please select a ' + key + ' for your bundle.');
        error.optionPosition = key === 'length' ? 2 : 3;
        throw error;
      }
    }
    const currency = win.Shopify && win.Shopify.currency && win.Shopify.currency.active;
    if (currency && currency !== 'USD') throw new Error('This bundle is priced in USD. Please switch your store currency to USD before adding it.');
    if (![1, 2, 3].includes(n) || !Array.isArray(pairs) || pairs.length !== n * 2) {
      throw new Error('Please select an offer and a colour for every pair.');
    }
    pairs.forEach((pair, index) => {
      const v = pair && pair.variant;
      if (!pair || !pair.colour || !v || !Number.isSafeInteger(Number(v.id)) || Number(v.id) <= 0 || !v.option2 || !v.option3) {
        throw new Error('Please choose a colour, length and size for pair ' + (index + 1) + '.');
      }
      if (v.available !== true) throw new Error('Pair ' + (index + 1) + ' is unavailable in that colour and size. Please choose another option.');
      if (String(v.option2) !== String(selection.length) || String(v.option3) !== String(selection.size)) {
        throw new Error('Please reselect the length and size for pair ' + (index + 1) + '.');
      }
      if (Array.isArray(v.options) && !v.options.includes(pair.colour)) throw new Error('Please reselect the colour for pair ' + (index + 1) + '.');
    });
  }

  function verify(cart, id, pairs, n) {
    if (!cart || cart.currency !== 'USD') return false;
    const added = groupItems(cart, id);
    if (added.length !== pairs.length) return false;
    const slots = new Set();
    let sum = 0, free = 0;
    for (const item of added) {
      const slotText = prop(item, '_clx_v10_slot');
      const slot = Number(slotText);
      const cents = item.final_line_price;
      if (!/^\d+$/.test(slotText) || slot < 0 || slot >= pairs.length || slots.has(slot) || item.quantity !== 1 ||
          String(item.variant_id || item.id) !== String(pairs[slot].variant.id) ||
          prop(item, '_clx_v10_tier') !== String(n) || prop(item, '_sb_set') !== id ||
          !Number.isInteger(cents) || cents < 0) return false;
      slots.add(slot); sum += cents;
      if (cents === 0) free++;
      if (slot % 2 === 1 && cents !== 0) return false;
    }
    return sum === totals[n - 1] && free === n;
  }

  async function readVerified(fetcher, id, pairs, n) {
    let cart = null;
    for (const delay of [0, 250, 750]) {
      if (delay) await wait(delay);
      cart = await request(fetcher, 'cart.js');
      if (verify(cart, id, pairs, n)) return cart;
    }
    return null;
  }

  async function removeOwnGroup(fetcher, id) {
    const before = await request(fetcher, 'cart.js');
    const own = groupItems(before, id);
    if (!own.length) return true;
    const updates = {};
    own.forEach(item => { if (typeof item.key !== 'string' || !item.key) throw new Error('Could not identify this bundle safely.'); updates[item.key] = 0; });
    await request(fetcher, 'cart/update.js', { updates });
    const after = await request(fetcher, 'cart.js');
    return groupItems(after, id).length === 0;
  }

  win.CelesteV10Cart = {
    async add({ section, pairs, n, fetcher, selection }) {
      if (pending) { if (fetcher && typeof fetcher.drop === 'function') fetcher.drop(); return { ok: false, busy: true }; }
      if (!section || typeof section.querySelector !== 'function') { if (fetcher && typeof fetcher.drop === 'function') fetcher.drop(); return { ok: false, error: 'Missing product section.' }; }
      const call = typeof fetcher === 'function' ? fetcher : fetcher && fetcher.call;
      try {
        validate(pairs, n, selection);
        if (typeof call !== 'function') throw new Error('Your bag could not be opened. Please refresh the page and try again.');
      } catch (error) {
        message(section, error.message, true);
        if (error.optionPosition) {
          const choice = section.querySelector('.pdp-option-selector[data-option-position="' + error.optionPosition + '"]:not([disabled]):not([aria-disabled="true"])');
          if (choice) { choice.scrollIntoView({ behavior: 'smooth', block: 'center' }); choice.focus({ preventScroll: true }); }
        }
        if (fetcher && typeof fetcher.drop === 'function') fetcher.drop();
        return { ok: false, error: error.message };
      }
      pending = true;
      const buttons = [...section.querySelectorAll('[data-clx-atc], .pp-sticky-btn')].map(button => ({ button, disabled: button.disabled, busy: button.getAttribute('aria-busy') }));
      buttons.forEach(({ button }) => { button.disabled = true; button.setAttribute('aria-busy', 'true'); });
      const id = 'v10-' + (win.crypto && win.crypto.randomUUID ? win.crypto.randomUUID() : Date.now().toString(36) + '-' + Math.random().toString(36).slice(2));
      // Freeze the selection while the customer may continue browsing colours.
      pairs = pairs.map(pair => ({ colour: pair.colour, variant: { ...pair.variant } }));
      const items = pairs.map((pair, slot) => ({ id: Number(pair.variant.id), quantity: 1, properties: {
        _clx_v10_bundle: id, _clx_v10_tier: String(n), _clx_v10_slot: String(slot),
        _sb_set: id, _sb_pair: String(slot + 1), _sb_name: 'UltraSculpt Leggings - Buy ' + n + ', Get ' + n + ' FREE', _sb_cmp: '6495'
      } }));
      let attempted = false;
      try {
        message(section, 'Adding your ' + (n * 2) + '-pair bundle...', false);
        attempted = true;
        await request(call, 'cart/add.js', { items });
        const cart = await readVerified(call, id, pairs, n);
        if (!cart) throw new Error('The bundle price or free pairs could not be confirmed.');
        message(section, 'Your ' + (n * 2) + '-pair bundle has been added to your bag.', false);
        if (win.SBCart && typeof win.SBCart.open === 'function') {
          try { win.SBCart.open(); } catch (_) { win.location.assign(route('cart')); }
        } else win.location.assign(route('cart'));
        return { ok: true, bundleId: id, total: totals[n - 1], cart };
      } catch (error) {
        let cleaned = !attempted;
        if (attempted) { try { cleaned = await removeOwnGroup(call, id); } catch (_) { cleaned = false; } }
        const text = cleaned
          ? error.message + ' No new bundle was kept. Your existing bag was not changed.'
          : 'We could not confirm your bundle. Please check your bag before trying again; it may contain this attempt.';
        const el = message(section, text, true);
        if (!cleaned) {
          const link = doc.createElement('a'); link.href = route('cart'); link.textContent = ' View bag'; el.appendChild(link);
        }
        return { ok: false, error: text, cleanupConfirmed: cleaned };
      } finally {
        buttons.forEach(({ button, disabled, busy }) => { button.disabled = disabled; if (busy == null) button.removeAttribute('aria-busy'); else button.setAttribute('aria-busy', busy); });
        if (fetcher && typeof fetcher.drop === 'function') fetcher.drop();
        pending = false;
      }
    }
  };
})(window);
