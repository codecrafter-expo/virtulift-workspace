/* hl-checkout.js: the two Halara-style pre-checkout steps in sections/hl-checkout.liquid (/cart?view=hl-checkout).
   Step A writes the buyer's email, phone and US shipping address onto THIS cart with the tokenless Storefront API
   (cartBuyerIdentityUpdate + cartDeliveryAddressesAdd/Replace). Step B reads the real shipping options from the same
   cart (cartSelectedDeliveryOptionsUpdate) and applies coupon codes (cartDiscountCodesUpdate), then hands over to
   Shopify's own secure checkout.

   Rules this file keeps (reference/audit/checkout-research.md §4):
   - Personal data goes out by POST only. It is never put in a URL, never written to localStorage or sessionStorage,
     and never sent to analytics or pixels. What the buyer types lives in one in-memory object for this page view.
   - No card fields, no order creation. The last button navigates to cart.checkoutUrl (or /checkout).
   - ?hl_test=1 relaxes ONLY the "email required" and "phone required" checks, so an end-to-end test can run without
     creating an abandoned checkout. Formats are still validated, and nothing else changes. */
(() => {
  const root = document.querySelector('[data-hl-co]');
  if (!root || root.__hlCheckout) return;
  root.__hlCheckout = true;

  const cfgEl = root.querySelector('[data-hl-co-config]');
  const cfg = cfgEl ? JSON.parse(cfgEl.textContent) : {};
  const S = cfg.strings || {};
  const TEST = new URLSearchParams(location.search).get('hl_test') === '1';
  const API = `/api/${cfg.apiVersion || '2026-07'}/graphql.json`;

  const $ = (sel, scope) => (scope || root).querySelector(sel);
  const $$ = (sel, scope) => Array.from((scope || root).querySelectorAll(sel));

  const steps = {
    address: $('[data-hl-step="address"]'),
    confirm: $('[data-hl-step="confirm"]')
  };
  if (!steps.address) return;

  const els = {
    hdrTitle: $('[data-hl-hdr-title]'),
    back: $('[data-hl-back]'),
    form: $('[data-hl-form]'),
    formError: $('[data-hl-form-error]'),
    continue: $('[data-hl-continue]'),
    live: $('[data-hl-live]'),
    toast: $('[data-hl-toast]'),
    sheet: $('[data-hl-state-sheet]'),
    stateValue: $('[data-hl-state-value]'),
    statePlaceholder: $('[data-hl-state-placeholder]'),
    stateSearch: $('[data-hl-state-search]'),
    stateList: $('[data-hl-state-list]'),
    stateIndex: $('[data-hl-state-index]'),
    stateEmpty: $('[data-hl-state-empty]'),
    addrName: $('[data-hl-addr-name]'),
    addrPhone: $('[data-hl-addr-phone]'),
    addrLines: $('[data-hl-addr-lines]'),
    editAddress: $('[data-hl-edit-address]'),
    ship: $('[data-hl-ship]'),
    shipLoading: $('[data-hl-ship-loading]'),
    shipNote: $('[data-hl-ship-note]'),
    coupon: $('[data-hl-coupon]'),
    couponApply: $('[data-hl-coupon-apply]'),
    // Round 11 (2026-09-22): there are TWO of each now - the coupon card on step B and the compact
    // acknowledgement line above the address form on step A - written by the same code from the same state.
    couponMsg: $$('[data-hl-coupon-msg]'),
    couponApplied: $$('[data-hl-coupon-applied]'),
    codeLines: $$('[data-hl-code-line]'),
    subtotal: $('[data-hl-subtotal]'),
    shipping: $('[data-hl-shipping]'),
    shippingRow: $('[data-hl-row="shipping"]'),
    itemSavings: $('[data-hl-item-savings]'),
    itemSavingsRow: $('[data-hl-row="item-savings"]'),
    total: $('[data-hl-total]'),
    barTotal: $('[data-hl-bar-total]'),
    pay: $('[data-hl-pay]'),
    payError: $('[data-hl-pay-error]'),
    trustTrack: $('[data-hl-trust-track]')
  };

  // in-memory only: cleared when the page is left or reloaded
  const state = {
    step: 'address',
    address: null,
    email: '',
    phone: '',
    cartId: null,
    checkoutUrl: null,
    groupId: null,
    options: [],
    selected: null,
    cost: null,
    savedCents: cfg.savedCents || 0,     // refreshed from /cart.js after every cart change (was page-load only)
    discountRows: null,                  // [{title, cents}] from /cart.js; null until it has answered (the Liquid rows stand)
    originalCents: 0,                    // bag total before any discount; 0 until /cart.js has answered
    compareCents: 0                      // the same bag at its was-prices; 0 until /cart.js has answered
  };

  /* ── helpers ────────────────────────────────────────────────────────────── */
  const money = (amount, currency) => {
    const n = Number(amount);
    if (!isFinite(n)) return '';
    try {
      // Round 8: Halara (and the bag) drop the cents on a whole dollar: "Saved : $10", not "$10.00".
      return new Intl.NumberFormat('en-US', { style: 'currency', currency: currency || cfg.currency || 'USD' })
        .format(n).replace(/\.00$/, '');
    } catch (e) {
      return `$${n.toFixed(2)}`.replace(/\.00$/, '');
    }
  };

  const escapeHtml = (s) => String(s == null ? '' : s).replace(/[&<>"']/g, (c) => (
    { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));

  const announce = (text) => { if (els.live) els.live.textContent = text; };

  let toastTimer;
  const toast = (text) => {
    if (!els.toast) return;
    els.toast.textContent = text;
    els.toast.hidden = false;
    clearTimeout(toastTimer);
    toastTimer = setTimeout(() => { els.toast.hidden = true; }, 3200);
  };

  async function gql(query, variables) {
    const res = await fetch(API, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ query, variables: variables || {} })
    });
    let json = null;
    try { json = await res.json(); } catch (e) { /* non-JSON: handled below */ }
    if (!res.ok || !json || json.errors) {
      const msg = json && json.errors ? json.errors.map((e) => e.message).join(' ') : `HTTP ${res.status}`;
      const err = new Error(msg);
      err.graphql = true;
      err.status = res.status;
      throw err;
    }
    return json.data;
  }

  async function cartId() {
    if (state.cartId) return state.cartId;
    const cart = await fetch('/cart.js', { headers: { Accept: 'application/json' } }).then((r) => r.json());
    state.cartId = `gid://shopify/Cart/${cart.token}`;
    return state.cartId;
  }

  // Journey audit 2026-09-19 (round 4): the bag as Shopify itself reports it. Used for the money lines that the
  // Storefront cart cannot answer plainly, and for naming the offer already on the bag when a code is refused.
  async function jsCart() {
    try {
      const c = await fetch('/cart.js', { headers: { Accept: 'application/json' } }).then((r) => r.json());
      // A throttled or error reply can still be valid JSON. Anything that is not plainly a cart counts as no
      // answer at all: what the shopper is reading must never be rewritten from a half-reply.
      return c && Array.isArray(c.items) && typeof c.total_price === 'number' ? c : null;
    } catch (e) {
      return null;
    }
  }

  // Round 7: the hand-over attribute written by the bag (assets/hl-bag.js stripCode). Bare code list, nothing else.
  // Round 10: _hl_code_off is the other half - the codes the shopper REMOVED on this page. assets/hl-bag.js still
  // strips such a code off the cart (a /discount cookie can re-attach it) but no longer parks it, and the boot
  // auto-apply below skips it, so a removal survives the hop back to the bag and forward again. off === undefined
  // leaves that attribute alone; off === '' clears it, because a code typed again by hand is wanted again.
  const setAttrs = (attrs) => fetch('/cart/update.js', { method: 'POST', keepalive: true,
    headers: { 'Content-Type': 'application/json', Accept: 'application/json' },
    body: JSON.stringify({ attributes: attrs }) }).catch(() => {});
  const setHandover = (value, off) => setAttrs(off === undefined
    ? { _hl_code: value || '' }
    : { _hl_code: value || '', _hl_code_off: off || '' });

  const CART_FIELDS = `
    checkoutUrl
    cost { subtotalAmount { amount currencyCode } totalAmount { amount currencyCode } }
    discountCodes { code applicable }
    deliveryGroups(first: 5) {
      nodes { id
              deliveryOptions { handle title description estimatedCost { amount currencyCode } }
              selectedDeliveryOption { handle title estimatedCost { amount currencyCode } } } }`;

  const readCart = async () => (await gql(`query($id: ID!) { cart(id: $id) { ${CART_FIELDS} } }`, { id: await cartId() })).cart;

  /* ── validation ─────────────────────────────────────────────────────────── */
  const digits = (v) => (v || '').replace(/\D+/g, '');
  const nameOk = (v) => v.length >= 2 && v.length <= 32 && /[^\d\s]/.test(v);

  const rules = {
    email(v) {
      if (!v) return TEST ? '' : S.emailRequired;
      return /^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/.test(v) ? '' : S.emailInvalid;
    },
    firstName: (v) => (nameOk(v) ? '' : S.firstName),
    lastName: (v) => (nameOk(v) ? '' : S.lastName),
    phone(v) {
      if (!v) return cfg.phoneRequired && !TEST ? S.phone : '';
      return digits(v).length === 10 ? '' : S.phone;
    },
    address1(v) {
      if (!v || v.length > 200) return S.address1;
      return /^\d+$/.test(v.replace(/\s+/g, '')) ? S.address1Numeric : '';
    },
    address2: (v) => (v.length > 200 ? S.address1 : ''),
    zip: (v) => (/^\d{5}$/.test(v) ? '' : S.zip),
    province: (v) => (v ? '' : S.province),
    city(v) {
      if (!v) return S.city;
      return /^\d+$/.test(v.replace(/\s+/g, '')) ? S.cityNumeric : '';
    }
  };

  const fieldEl = (key) => $(`[data-hl-field="${key}"]`);
  const inputEl = (key) => $(`[data-hl-input="${key}"]`);

  const valueOf = (key) => {
    if (key === 'province') return (els.stateValue && els.stateValue.dataset.code) || '';
    const input = inputEl(key);
    return input ? input.value.trim() : '';
  };

  function setError(key, message) {
    const field = fieldEl(key);
    if (!field) return;
    const err = $('[data-hl-err]', field);
    const input = inputEl(key);
    field.classList.toggle('is-invalid', !!message);
    if (input) input.setAttribute('aria-invalid', message ? 'true' : 'false');
    if (err) {
      err.textContent = message || '';
      err.hidden = !message;
    }
  }

  function validate(keys) {
    const list = keys || Object.keys(rules);
    let first = null;
    list.forEach((key) => {
      const message = rules[key] ? rules[key](valueOf(key)) : '';
      setError(key, message);
      if (message && !first) first = key;
    });
    return first;
  }

  /* ── step A: inputs ─────────────────────────────────────────────────────── */
  $$('[data-hl-input]').forEach((input) => {
    const key = input.dataset.hlInput;
    const clear = $('[data-hl-clear]', input.closest('.hl-f__row'));
    const syncClear = () => { if (clear) clear.hidden = !input.value; };
    syncClear();
    input.addEventListener('input', () => {
      syncClear();
      if (fieldEl(key) && fieldEl(key).classList.contains('is-invalid')) validate([key]);
    });
    input.addEventListener('blur', () => { if (input.value || key === 'email') validate([key]); });
    if (clear) {
      clear.addEventListener('click', () => {
        input.value = '';
        syncClear();
        setError(key, '');
        input.focus();
      });
    }
  });

  /* ── state/province sheet ───────────────────────────────────────────────── */
  let sheetOpener = null;

  function openSheet(opener) {
    if (!els.sheet) return;
    sheetOpener = opener || null;
    els.sheet.hidden = false;
    document.documentElement.classList.add('hl-co-lock');
    if (els.stateSearch) {
      els.stateSearch.value = '';
      filterStates('');
      els.stateSearch.focus();
    }
  }

  function closeSheet() {
    if (!els.sheet) return;
    els.sheet.hidden = true;
    document.documentElement.classList.remove('hl-co-lock');
    if (sheetOpener) sheetOpener.focus();
  }

  function filterStates(term) {
    const q = (term || '').trim().toLowerCase();
    let shown = 0;
    $$('[data-hl-state-opt]', els.stateList).forEach((btn) => {
      const match = !q || btn.dataset.name.toLowerCase().includes(q) || btn.dataset.code.toLowerCase() === q;
      btn.closest('li').hidden = !match;
      if (match) shown += 1;
    });
    $$('[data-hl-letter]', els.stateList).forEach((li) => {
      const letter = li.dataset.hlLetter;
      const any = $$('[data-hl-state-opt]', els.stateList).some(
        (b) => b.dataset.name.charAt(0).toUpperCase() === letter && !b.closest('li').hidden);
      li.hidden = !any;
    });
    if (els.stateEmpty) els.stateEmpty.hidden = shown > 0;
    if (els.stateIndex) els.stateIndex.hidden = !!q;
  }

  function pickState(code, name) {
    if (els.stateValue) {
      els.stateValue.dataset.code = code;
      els.stateValue.textContent = name;
    }
    if (els.statePlaceholder) els.statePlaceholder.hidden = true;
    $$('[data-hl-state-opt]', els.stateList).forEach((b) => b.setAttribute('aria-selected', String(b.dataset.code === code)));
    setError('province', '');
    closeSheet();
  }

  if (els.stateList) {
    els.stateList.addEventListener('click', (e) => {
      const btn = e.target.closest('[data-hl-state-opt]');
      if (btn) pickState(btn.dataset.code, btn.dataset.name);
    });
    // A-Z jump index, built from the letters actually in the list
    if (els.stateIndex) {
      const letters = $$('[data-hl-letter]', els.stateList).map((li) => li.dataset.hlLetter);
      els.stateIndex.innerHTML = letters
        .map((l) => `<button type="button" data-jump="${l}" aria-label="Jump to ${l}">${l}</button>`).join('');
      els.stateIndex.addEventListener('click', (e) => {
        const btn = e.target.closest('[data-jump]');
        if (!btn) return;
        const target = $(`[data-hl-letter="${btn.dataset.jump}"]`, els.stateList);
        if (target) els.stateList.scrollTop = target.offsetTop - els.stateList.offsetTop;
      });
    }
  }
  $$('[data-hl-state-open]').forEach((btn) => btn.addEventListener('click', () => openSheet(btn)));
  $$('[data-hl-sheet-close]').forEach((btn) => btn.addEventListener('click', closeSheet));
  if (els.stateSearch) els.stateSearch.addEventListener('input', () => filterStates(els.stateSearch.value));
  document.addEventListener('keydown', (e) => {
    if (e.key === 'Escape' && els.sheet && !els.sheet.hidden) closeSheet();
  });

  /* ── step machine ───────────────────────────────────────────────────────── */
  const stepUrl = (step) => {
    const url = new URL(location.href);
    if (step === 'confirm') url.searchParams.set('step', 'confirm');
    else url.searchParams.delete('step');
    return url.pathname + url.search;
  };

  function show(step, push, moveFocus) {
    state.step = step;
    Object.keys(steps).forEach((key) => {
      if (steps[key]) steps[key].hidden = key !== step;
    });
    paintCoupons();   // Round 11 (2026-09-22): the Remove chip belongs on the step that is on screen
    if (els.hdrTitle) els.hdrTitle.textContent = (cfg.titles || {})[step] || '';
    if (push) history.pushState({ hlStep: step }, '', stepUrl(step));
    if (moveFocus !== false) {
      const heading = steps[step] && steps[step].querySelector('.hl-co__h1');
      if (heading) heading.focus({ preventScroll: true });
      window.scrollTo(0, 0);
    }
  }

  window.addEventListener('popstate', (e) => {
    const step = (e.state && e.state.hlStep) || 'address';
    if (step === 'confirm' && !state.address) {
      show('address', false);
      history.replaceState({ hlStep: 'address' }, '', stepUrl('address'));
      return;
    }
    show(step, false);
  });

  if (els.back) {
    els.back.addEventListener('click', () => {
      if (state.step === 'confirm') history.back();
      else location.assign(cfg.bagUrl || '/cart?view=halara');
    });
  }
  if (els.editAddress) els.editAddress.addEventListener('click', () => history.back());

  /* ── step A: submit ─────────────────────────────────────────────────────── */
  const busy = (button, on) => {
    if (!button) return;
    button.classList.toggle('is-busy', on);
    button.disabled = on;
    button.setAttribute('aria-busy', on ? 'true' : 'false');
  };

  const ADDRESS_MUTATION = `mutation($id: ID!, $addresses: [CartSelectableAddressInput!]!) {
    %NAME%(cartId: $id, addresses: $addresses) {
      cart { id }
      userErrors { field message }
      warnings { code message } } }`;

  async function writeAddress(id, address) {
    const payload = [{ address: { deliveryAddress: address }, selected: true, validationStrategy: 'COUNTRY_CODE_ONLY' }];
    // Replace keeps exactly one address on the cart when the buyer comes back and edits; Add is the proven fallback.
    const names = state.addressWritten ? ['cartDeliveryAddressesReplace', 'cartDeliveryAddressesAdd']
      : ['cartDeliveryAddressesAdd'];
    let lastError = null;
    for (const name of names) {
      try {
        const data = await gql(ADDRESS_MUTATION.replace('%NAME%', name), { id, addresses: payload });
        const out = data[name];
        if (out && out.userErrors && out.userErrors.length) {
          lastError = new Error(out.userErrors.map((e) => e.message).join(' '));
          continue;
        }
        state.addressWritten = true;
        return out;
      } catch (err) {
        lastError = err;
      }
    }
    throw lastError || new Error('address write failed');
  }

  async function submitAddress(e) {
    if (e) e.preventDefault();
    const firstBad = validate();
    if (firstBad) {
      const target = inputEl(firstBad) || $('[data-hl-state-open]', fieldEl(firstBad));
      if (target) target.focus();
      if (els.formError) {
        els.formError.textContent = S.formError;
        els.formError.hidden = false;
      }
      announce(S.formError);
      return;
    }
    if (els.formError) els.formError.hidden = true;

    const address = {
      firstName: valueOf('firstName'),
      lastName: valueOf('lastName'),
      address1: valueOf('address1'),
      address2: valueOf('address2'),
      city: valueOf('city'),
      provinceCode: valueOf('province'),
      countryCode: 'US',
      zip: valueOf('zip')
    };
    const email = valueOf('email');
    const phoneDigits = digits(valueOf('phone'));
    const phone = phoneDigits.length === 10 ? `+1${phoneDigits}` : '';
    if (phone) address.phone = phone;

    busy(els.continue, true);
    try {
      const id = await cartId();
      const buyerIdentity = { countryCode: 'US' };
      if (email) buyerIdentity.email = email;
      if (phone) buyerIdentity.phone = phone;
      const identity = await gql(`mutation($id: ID!, $b: CartBuyerIdentityInput!) {
        cartBuyerIdentityUpdate(cartId: $id, buyerIdentity: $b) {
          cart { id } userErrors { field message } } }`, { id, b: buyerIdentity });
      const idErrors = identity.cartBuyerIdentityUpdate.userErrors;
      if (idErrors && idErrors.length) {
        const emailError = idErrors.find((x) => (x.field || []).join('.').includes('email'));
        if (emailError) {
          setError('email', emailError.message);
          inputEl('email').focus();
          busy(els.continue, false);
          return;
        }
        throw new Error(idErrors.map((x) => x.message).join(' '));
      }

      await writeAddress(id, address);

      const previousChoice = state.selected;
      state.address = address;
      state.email = email;
      state.phone = phone;
      renderAddressCard();
      show('confirm', true);
      loadDelivery(previousChoice);
    } catch (err) {
      if (els.formError) {
        els.formError.textContent = S.apiError;
        els.formError.hidden = false;
      }
      announce(S.apiError);
    } finally {
      busy(els.continue, false);
    }
  }

  if (els.form) els.form.addEventListener('submit', submitAddress);

  /* ── step B ─────────────────────────────────────────────────────────────── */
  function renderAddressCard() {
    const a = state.address || {};
    if (els.addrName) els.addrName.textContent = `${a.firstName || ''} ${a.lastName || ''}`.trim();
    if (els.addrPhone) els.addrPhone.textContent = state.phone ? state.phone.replace(/^\+1/, '') : '';
    if (els.addrLines) {
      const line2 = [a.city, a.provinceCode, a.zip].filter(Boolean).join(', ');
      els.addrLines.textContent = [[a.address1, a.address2].filter(Boolean).join(', '), line2, 'United States']
        .filter(Boolean).join('\n');
    }
  }

  function renderOptions() {
    if (!els.ship) return;
    if (els.shipLoading) els.shipLoading.hidden = true;
    const interactive = cfg.shippingRadios !== false;
    els.ship.setAttribute('role', interactive ? 'radiogroup' : 'list');
    if (els.shipNote) els.shipNote.hidden = interactive;
    if (!state.options.length) {
      els.ship.innerHTML = `<p class="hl-co-ship__loading">${S.shippingNone || ''}</p>`;
      return;
    }
    els.ship.innerHTML = state.options.map((opt) => {
      const free = Number(opt.estimatedCost.amount) === 0;
      const price = free ? (S.shippingFree || 'Free') : money(opt.estimatedCost.amount, opt.estimatedCost.currencyCode);
      const checked = state.selected === opt.handle;
      const tag = interactive ? 'button' : 'div';
      const attrs = interactive
        ? `type="button" role="radio" aria-checked="${checked}" data-hl-opt="${opt.handle}"`
        : `role="listitem"`;
      return `<${tag} class="hl-co-opt${interactive ? '' : ' hl-co-opt--static'}" ${attrs}>
        ${interactive ? '<span class="hl-co-opt__radio" aria-hidden="true"></span>' : ''}
        <span class="hl-co-opt__text">
          <span class="hl-co-opt__title">${escapeHtml(opt.title)}</span>
          ${opt.description ? `<span class="hl-co-opt__desc">${escapeHtml(opt.description)}</span>` : ''}
        </span>
        <span class="hl-co-opt__price${free ? ' hl-co-opt__price--free' : ''}">${price}</span>
      </${tag}>`;
    }).join('');
  }

  function renderTotals() {
    const cost = state.cost;
    if (!cost) return;
    const currency = (cost.totalAmount && cost.totalAmount.currencyCode) || cfg.currency;
    const total = Number(cost.totalAmount.amount);
    const option = state.options.find((o) => o.handle === state.selected);
    const shipping = option ? Number(option.estimatedCost.amount) : null;
    // Journey audit 2026-09-19 (round 4): Subtotal and Saved come from /cart.js, not from the Storefront cost.
    // cost.subtotalAmount is net of product discounts but gross of order discounts, so on one bag it read $80.92
    // with no code and $89.90 with one; and cfg.savedCents froze whatever the bag saved when the page was built,
    // which was then added on top of a cart-level figure and double-counted. Until /cart.js has answered, the
    // Liquid-rendered Subtotal (cart.original_total_price) stands, which is the same number.
    // Journey audit 2026-09-19 (round 5): two named lines. Subtotal is the was-price total the shopper saw, Item
    // savings the part of it that is simply not charged, Discounts what Shopify takes off on top, so the block
    // reads Subtotal - Item savings - Discounts + Shipping = Total. With no compare-at anywhere in the bag,
    // compare equals the prices charged and the Item savings row never appears.
    const compare = state.compareCents > 0 ? state.compareCents : state.originalCents;
    // Round 12: the gift's was-price is inside `compare` (Retail Price shows it) but nothing was discounted, so it
    // must come back out here or this step's "Discount" and the bag's differ by exactly the gift's was-price.
    const itemSavings = Math.max(0, compare - state.originalCents - (state.giftCents || 0));
    if (els.subtotal && state.originalCents > 0) els.subtotal.textContent = money(compare / 100, currency);
    if (els.itemSavingsRow) els.itemSavingsRow.hidden = itemSavings <= 0;
    if (els.itemSavings) els.itemSavings.textContent = `- ${money(itemSavings / 100, currency)}`;
    if (els.shipping) {
      els.shipping.textContent = shipping == null
        ? els.shipping.textContent
        : (shipping === 0 ? (S.shippingFree || 'Free') : money(shipping, currency));
    }
    // Round 7: one named row per discount, rebuilt from /cart.js (state.discountRows); the Liquid rows stand until then.
    if (state.discountRows && els.shippingRow) {
      root.querySelectorAll('[data-hl-row="discount"]').forEach((r) => r.remove());
      state.discountRows.filter((r) => r.cents > 0).forEach((r) => {
        const div = document.createElement('div');
        div.setAttribute('data-hl-row', 'discount'); div.setAttribute('data-hl-discount-title', r.title);
        div.innerHTML = `<dt>${escapeHtml(r.title)} :</dt><dd class="hl-co-red" data-hl-discount>- ${escapeHtml(money(r.cents / 100, currency))}</dd>`;
        // Round 10: the rebuilt rows must land exactly where Liquid puts them - ABOVE the protection row, the
        // Subtotal row and Shipping. Anchoring on protection || shipping alone dropped every JS-applied discount
        // BELOW the Subtotal it is already inside, so the block read "109.90, - 20, Subtotal 76.42, - 13.48" and
        // did not add up top to bottom (codes verifier case 3b). Same order as sections/hl-checkout.liquid.
        // Round 12: gift FIRST, because sections/hl-checkout.liquid renders the Free Gift row ABOVE protection and a
        // rebuilt discount row must land above both. (After piece 1 the protection selector is permanently null -
        // that row is never rendered - so without this the chain silently shifted down to "goods".)
        const before = root.querySelector('[data-hl-row="gift"]')
          || root.querySelector('[data-hl-row="protection"]')
          || root.querySelector('[data-hl-row="goods"]')
          || els.shippingRow;
        before.parentNode.insertBefore(div, before);
      });
    }
    const giftEl = root.querySelector('[data-hl-co-gift]');
    if (giftEl) {
      giftEl.textContent = `- ${money((state.giftCents || 0) / 100, currency)}`;
      const giftRow = giftEl.closest('[data-hl-row="gift"]');
      if (giftRow) giftRow.hidden = !(state.giftCents > 0);
    }
    const protectEl = root.querySelector('[data-hl-co-protection]');
    if (protectEl) {
      protectEl.textContent = `+ ${money((state.protectionCents || 0) / 100, currency)}`;
      const protectRow = protectEl.closest('[data-hl-row="protection"]');
      if (protectRow) protectRow.hidden = !(state.protectionCents > 0);
    }
    // Round 9 (decision 7): the payable goods amount carries the bag's word. /cart.js is the source; before it
    // has answered, derive it from the Storefront total minus the chosen rate so the row is never stale.
    const goodsEl = root.querySelector('[data-hl-co-goods]');
    if (goodsEl) {
      const goods = state.goodsCents != null ? state.goodsCents / 100 : (shipping == null ? total : total - shipping);
      goodsEl.textContent = money(goods, currency);
    }
    if (els.total) els.total.textContent = money(total, currency);
    if (els.barTotal) els.barTotal.textContent = money(total, currency);
  }

  // Re-read what the bag really costs and really saves. Cheap, same-origin, and only after a cart change.
  // Journey audit 2026-09-19 (round 5): /cart.js carries no compare-at price, so the was-prices arrive from Liquid as
  // "variantId:cents" pairs and are applied to whatever the bag holds now - which keeps the block right after a
  // quantity change or a removal. A variant missing from the map, or whose compare-at is not above the price
  // charged, contributes its own line price and therefore no item savings. A was-price is never inferred.
  const compareAt = {};
  String(cfg.compareAt || '').split(',').forEach((pair) => {
    const bits = String(pair).split(':');
    const id = String(bits[0] || '').trim();
    const cents = parseInt(bits[1], 10);
    if (id && isFinite(cents) && cents > 0) compareAt[id] = cents;
  });

  // Journey audit 2026-09-19 (round 6): the Items list is rendered once by Liquid, so a code applied on this page left
  // it frozen - the shopper read "Coupon applied" and saw "$89.90 x2" sitting there unchanged. These are the same
  // four figures Liquid renders, refreshed from the /cart.js read this function already makes. Round 7 onwards the
  // line total is final_line_price and the unit is final_price - Shopify's own figures, with an ORDER-level code
  // left out on purpose because that code is its own named row in the price block.
  function renderItemRows(c) {
    const cur = cfg.currency || 'USD';
    const items = c.items || [];
    // A line's key changes when a discount code is applied, so the key cannot identify a row. This page cannot
    // add or reorder lines, and the Items list is rendered in cart order, so a row is paired by position and
    // confirmed by variant; if the positions have shifted, the variant finds it.
    const rows = Array.from(root.querySelectorAll('[data-hl-co-line]'));
    rows.forEach((row, index) => {
      const want = String(row.dataset.variant || '');
      let item = items[Number(row.dataset.line != null ? row.dataset.line : index)] || items[index];
      if (!item || String(item.variant_id) !== want) {
        item = items.find((i) => String(i.variant_id) === want);
      }
      if (!item) {
        if (!items.length) return;            // an empty answer is not a reason to empty the page
        const li = row.closest('.hl-co-item');
        if (li) li.remove();
        return;
      }
      const qty = Number(item.quantity) || 0;
      const effLine = Number(item.final_line_price) || 0;
      const unit = Number(item.final_price) || 0;
      const origUnit = Number(item.original_price) || 0;
      const was = compareAt[String(item.variant_id)] || (unit > 0 && unit < origUnit ? origUnit : 0);
      const put = (sel, text) => { const el = row.querySelector(sel); if (el) el.textContent = text; };
      const struck = was > origUnit || (was && was > unit) ? was : 0;
      put('[data-hl-co-unit]', money(unit / 100, cur));
      put('[data-hl-co-was]', struck ? money(struck / 100, cur) : '');
      const unitEl = row.querySelector('[data-hl-co-unit]');
      if (unitEl) unitEl.classList.toggle('is-struck', struck > 0);   // decision 4, same rule as the bag
      const wasLabel = row.querySelector('[data-hl-co-was-label]');   // Round 9 (a11y): the spoken "was" follows the <s>
      if (wasLabel) wasLabel.hidden = !(struck > 0);
      put('[data-hl-co-qty]', String(cfg.itemTimesLabel || 'x[qty]').replace('[qty]', String(qty)));
      put('[data-hl-co-line-total]', money(effLine / 100, cur));
    });
  }

  // Round 10 (codes verifier 6b): one chip per code the CART is carrying, applicable or not, each with its own
  // Remove. Built from /cart.js rather than from Liquid, because Liquid cannot see a refused code at all and the
  // list has to be right after an auto-apply, a manual apply and a removal as well as on load.
  let codesOnCart = [];

  function renderCoupons(c) {
    codesOnCart = ((c && c.discount_codes) || []).map((d) => String((d && d.code) || '').trim()).filter(Boolean);
    paintCoupons();
  }

  // Round 11 (2026-09-22): the chips are painted into the list belonging to the step the shopper is looking at, and
  // only that one. Both lists carry data-hl-coupon-remove and both work, but a Remove control inside a hidden
  // step is a control nobody can press - and two of them for one code would be two answers to one question.
  function paintCoupons() {
    const label = String(S.couponRemoveLabel || 'Remove');
    els.couponApplied.forEach((list) => {
      const codes = list.closest('[data-hl-step][hidden]') ? [] : codesOnCart;
      list.innerHTML = codes.map((code) => `<li class="hl-co-coupon__chip">`
        + `<span class="hl-co-coupon__code">${escapeHtml(code)}</span>`
        + `<button type="button" class="hl-co-coupon__remove" data-hl-coupon-remove="${escapeHtml(code)}"`
        + ` aria-label="${escapeHtml(label + ' ' + code)}">${escapeHtml(label)}</button></li>`).join('');
      list.hidden = codes.length === 0;
    });
    showCodeLine();
  }

  // The compact line on step A only takes up room when it has something to say.
  function showCodeLine() {
    els.codeLines.forEach((line) => {
      const msg = line.querySelector('[data-hl-coupon-msg]');
      const list = line.querySelector('[data-hl-coupon-applied]');
      line.hidden = !((msg && !msg.hidden && msg.textContent.trim()) || (list && !list.hidden));
    });
  }

  async function refreshBagTotals() {
    const c = await jsCart();
    if (!c) return;
    renderCoupons(c);
    renderItemRows(c);
    state.savedCents = Number(c.total_discount) || 0;
    state.goodsCents = Number(c.total_price) || 0;   // Round 9: the payable goods amount (the bag's Subtotal)
    // Round 7: the named rows, one per title. A code is reported per line AND at the cart level; counted once, by name.
    const rows = new Map();
    const addRow = (title, cents) => { const k = String(title || '').trim(); if (!k) return; rows.set(k, (rows.get(k) || 0) + (Number(cents) || 0)); };
    (c.items || []).forEach((i) => (i.discounts || []).forEach((d) => addRow(d.title, d.amount)));
    (c.cart_level_discount_applications || []).forEach((d) => { const k = String(d.title || d.description || '').trim(); if (!rows.has(k)) addRow(k, d.total_allocated_amount); });
    state.discountRows = Array.from(rows, ([title, cents]) => ({ title, cents }));
    // Round 8: the protection line is not merchandise. Retail Price is the goods at their was-prices on BOTH screens;
    // protection has its own "+" row, exactly as in the bag's price details.
    const isProtect = (i) => cfg.protectionProduct && Number(i.product_id) === Number(cfg.protectionProduct);
    // Round 12: the free gift IS merchandise (it ships, it is in Retail Price on both screens), but its was-price
    // is not a "Discount" - nobody was charged it and nothing was taken off. giftCents is that was-price total.
    const isGift = (i) => cfg.giftProduct && Number(i.product_id) === Number(cfg.giftProduct);
    state.giftCents = (c.items || []).filter(isGift).reduce((sum, i) => {
      const was = compareAt[String(i.variant_id)] || 0;
      return sum + (was > (Number(i.original_price) || 0) ? was * (Number(i.quantity) || 0) : 0);
    }, 0);
    state.protectionCents = (c.items || []).filter(isProtect).reduce((sum, i) => sum + (Number(i.final_line_price) || 0), 0);
    state.originalCents = (Number(c.original_total_price) || 0)
      - (c.items || []).filter(isProtect).reduce((sum, i) => sum + (Number(i.original_line_price) || 0), 0);
    state.compareCents = (c.items || []).filter((i) => !isProtect(i)).reduce((sum, i) => {
      const charged = Number(i.original_line_price) || 0;        // what this line really costs, before cart discounts
      const unit = Number(i.original_price) || 0;
      const was = compareAt[String(i.variant_id)] || 0;
      return sum + (was > unit ? was * (Number(i.quantity) || 0) : charged);
    }, 0);
    renderTotals();
  }

  function applyCart(cart) {
    if (!cart) return;
    state.checkoutUrl = cart.checkoutUrl || state.checkoutUrl;
    state.cost = cart.cost || state.cost;
    const group = (cart.deliveryGroups && cart.deliveryGroups.nodes && cart.deliveryGroups.nodes[0]) || null;
    if (group) {
      state.groupId = group.id;
      state.options = group.deliveryOptions || [];
      // the cart decides which option is selected: a radio that disagrees with the cart would be a lie, because
      // Shopify checkout follows the cart (writing a new address resets the selection to the default rate)
      const chosen = group.selectedDeliveryOption && group.selectedDeliveryOption.handle;
      state.selected = chosen && state.options.some((o) => o.handle === chosen) ? chosen : null;
    }
    renderOptions();
    renderTotals();
    refreshBagTotals();          // Journey audit 2026-09-19 (round 4): Saved/Subtotal follow the cart, not the page load
  }

  async function selectOption(handle, quiet) {
    const previous = state.selected;
    state.selected = handle;                 // optimistic, corrected by applyCart below
    renderOptions();
    try {
      const data = await gql(`mutation($id: ID!, $sel: [CartSelectedDeliveryOptionInput!]!) {
        cartSelectedDeliveryOptionsUpdate(cartId: $id, selectedDeliveryOptions: $sel) {
          cart { ${CART_FIELDS} } userErrors { field message } } }`,
      { id: await cartId(), sel: [{ deliveryGroupId: state.groupId, deliveryOptionHandle: handle }] });
      const out = data.cartSelectedDeliveryOptionsUpdate;
      if (out.userErrors && out.userErrors.length) throw new Error(out.userErrors[0].message);
      applyCart(out.cart);
      const option = state.options.find((o) => o.handle === state.selected);
      if (option && !quiet) announce(`${option.title} selected`);
      return true;
    } catch (err) {
      state.selected = previous;
      renderOptions();
      if (!quiet) toast(S.apiError);
      return false;
    }
  }

  async function loadDelivery(preferHandle) {
    try {
      let cart = await readCart();
      // carrier rates can take a moment to come back on a cart that has just been given an address
      for (let i = 0; i < 4; i += 1) {
        const group = cart.deliveryGroups.nodes[0];
        if (group && group.deliveryOptions && group.deliveryOptions.length) break;
        await new Promise((r) => setTimeout(r, 1200));
        cart = await readCart();
      }
      applyCart(cart);
      // writing a delivery address resets the cart's selected rate, so put the buyer's earlier choice back
      if (cfg.shippingRadios !== false && preferHandle && preferHandle !== state.selected
          && state.options.some((o) => o.handle === preferHandle)) {
        await selectOption(preferHandle, true);
      }
    } catch (err) {
      if (els.shipLoading) els.shipLoading.textContent = S.shippingNone || '';
    }
  }

  if (els.ship) {
    els.ship.addEventListener('click', (e) => {
      const btn = e.target.closest('[data-hl-opt]');
      if (!btn || cfg.shippingRadios === false) return;
      if (btn.dataset.hlOpt !== state.selected) selectOption(btn.dataset.hlOpt);
    });
  }

  /* Journey audit 2026-09-19 (round 3): a refused code used to read "That code is not valid for this order.", which is
     both unhelpful and, for the Klaviyo welcome codes, untrue - the code is fine. Those codes are set to not combine
     with product discounts and the automatic multi-buy offers ARE product discounts, so Shopify refuses the
     combination. The Cart API only answers discountCodes:[{code, applicable:false}] with no reason, but /cart.js
     does carry the reason: items[].discounts[] holds the offer's own title and what it takes off. The message below
     is built from that, plus the tier ladder in the section settings for the "add one more item" step. Nothing here
     claims to know what the refused code was worth - the Cart API never says, so we never guess. */
  if (els.couponApply) {
    // "2:10:Buy 2, Save 10%|3:15:..." -> [{qty, pct, title}], smallest first. Display only; it changes no price.
    const tiers = String(cfg.couponTiers || '').split('|').map((raw) => {
      const bits = String(raw).split(':');
      return { qty: parseInt(bits[0], 10), pct: parseFloat(bits[1]), title: bits.slice(2).join(':').trim() };
    }).filter((t) => isFinite(t.qty) && t.qty > 0 && isFinite(t.pct) && t.pct > 0).sort((a, b) => a.qty - b.qty);

    const fill = (text, vars) => String(text || '').replace(/\[(\w+)\]/g, (m, k) => (k in vars ? String(vars[k]) : m));
    const sentences = (...parts) => parts.map((t) => String(t == null ? '' : t).trim()).filter(Boolean).join(' ');
    const same = (a, b) => String(a || '').trim().toLowerCase() === String(b || '').trim().toLowerCase();

    // The offer the bag already earns, straight from /cart.js: its own title, what it takes off, how many items
    // earn it and what those items cost before the offer. One extra request, only when a code is refused.
    // Journey audit 2026-09-19 (round 4): only AUTOMATIC offers belong in this message - "your bag already has X,
    // codes can't be combined with it" is nonsense when X is the shopper's own code. /cart.js reports an applied
    // code in items[].discounts[] AND again in cart_level_discount_applications (type "discount_code"), which both
    // doubled its amount and dressed it up as an offer, so codes are skipped by name and a title already counted
    // per line is never added a second time. An automatic offer appears only per line, so nothing real is lost.
    async function autoOffer() {
      const cart = await jsCart();
      if (!cart) return null;
      const codeNames = (cart.discount_codes || []).map((c) => c.code).filter(Boolean);
      const rows = new Map();
      const add = (title, cents, qty, original) => {
        const key = String(title == null ? '' : title).trim();
        if (!key || codeNames.some((c) => same(c, key))) return;
        const row = rows.get(key) || { title: key, cents: 0, qty: 0, original: 0 };
        row.cents += Number(cents) || 0;
        row.qty += Number(qty) || 0;
        row.original += Number(original) || 0;
        rows.set(key, row);
      };
      (cart.items || []).forEach((item) => (item.discounts || []).forEach(
        (d) => add(d.title, d.amount, item.quantity, item.original_line_price)));
      (cart.cart_level_discount_applications || []).forEach((d) => {
        const key = String(d.title || d.description || '').trim();
        if (d.type === 'discount_code' || rows.has(key)) return;
        add(key, d.total_allocated_amount, 0, 0);
      });
      const best = Array.from(rows.values()).sort((a, b) => b.cents - a.cents)[0];
      return best && best.cents > 0 ? best : null;
    }

    function autoMessage(offer, kept) {
      const cur = cfg.currency || 'USD';
      const head = fill(S.couponAuto, { offer: offer.title, amount: money(offer.cents / 100, cur) });
      // Journey audit 2026-09-19 (round 4): "did I just lose my code?" outranks "add one more item", so when a code
      // survived it replaces the tail instead of being piled on after it.
      if (kept && kept.length) return sentences(head, fill(S.couponKept, { kept: kept.join(' and ') }));
      const unit = offer.qty > 0 ? offer.original / offer.qty : 0;   // cents per item before the offer
      const next = tiers.find((t) => t.qty > offer.qty);
      // Only nudge when the RATE improves. The ladder's 3 and 4+ steps are both 20%, so telling a shopper with
      // three that a fourth "takes about $35.96 off" would be selling a bigger basket, not a better deal.
      const curTier = tiers.filter((t) => t.qty <= offer.qty).pop();
      if (!next || !unit || (curTier && next.pct <= curTier.pct)) return sentences(head, S.couponAutoBest);
      const more = next.qty - offer.qty;
      // Shopify takes the percentage off each item and rounds down per item, so the estimate is worked out the
      // same way. "about" in the copy covers a bag whose items are not all the same price.
      const cents = Math.floor((unit * next.pct) / 100) * next.qty;
      return sentences(head, fill(S.couponAutoMore, {
        add: more === 1 ? S.couponAddOne : fill(S.couponAddMany, { n: more }),
        offer: next.title || (next.pct + '%'),
        amount: money(cents / 100, cur)
      }));
    }

    // three states, each with its own shape in the CSS as well as its own colour (never colour alone)
    const setMsg = (text, tone) => {
      els.couponMsg.forEach((el) => {
        el.textContent = text;
        el.hidden = !text;
        el.classList.toggle('is-ok', tone === 'ok');
        el.classList.toggle('is-info', tone === 'info');
      });
      showCodeLine();
    };
    // Journey audit 2026-09-19 (round 4): a code that survived the attempt is the first thing a shopper wants to
    // hear about, so it takes the place of the follow-on line rather than being added after it.
    const refused = (code, kept) => sentences(fill(S.couponBad, { code: code.slice(0, 32) }),
      kept && kept.length ? fill(S.couponKept, { kept: kept.join(' and ') }) : S.couponBadNext);

    // Journey audit 2026-09-21 (round 7): one path for a typed code and for a code handed over by the bag.
    // opts.auto: applied on page load (wording couponAutoApplied / couponRetry); opts.extra: other codes to keep in
    // the union (a second stashed code, codes Shopify already holds on the cart, applicable or not).
    async function applyCode(code, opts) {
      opts = opts || {};
      if (!code) { setMsg(S.couponEmpty, 'bad'); els.coupon.focus(); return { applied: false }; }
      busy(els.couponApply, true);
      let msg = '';
      let tone = 'bad';
      let applied = false;
      try {
        // Journey audit 2026-09-19 (round 4): cartDiscountCodesUpdate REPLACES the code list, so sending just the new
        // code threw away a code the shopper had already applied. Read what is on the cart and send the union.
        let existing = [];
        try {
          existing = ((await readCart()).discountCodes || []).map((c) => c.code).filter(Boolean);
        } catch (e) { /* first code on this cart, or the read failed: carry on with the new code alone */ }
        const extra = (opts.extra || []).filter((c) => c && !same(c, code) && !existing.some((e) => same(e, c)));
        const union = existing.filter((c) => !same(c, code)).concat(extra, [code]);
        const data = await gql(`mutation($id: ID!, $codes: [String!]!) {
          cartDiscountCodesUpdate(cartId: $id, discountCodes: $codes) {
            cart { ${CART_FIELDS} } userErrors { field message } } }`,
        { id: await cartId(), codes: union });
        const out = data.cartDiscountCodesUpdate;
        const onCart = out.cart.discountCodes || [];
        // only the code the shopper just typed decides the message; another code being applicable is not a yes
        const typed = onCart.find((c) => same(c.code, code));
        applied = typed ? typed.applicable : false;
        const keep = onCart.filter((c) => c.applicable).map((c) => c.code);
        let cart = out.cart;
        if (keep.length !== onCart.length) {
          // take back off whatever Shopify refused, and keep everything that still works
          const cleaned = await gql(`mutation($id: ID!, $codes: [String!]!) {
            cartDiscountCodesUpdate(cartId: $id, discountCodes: $codes) {
              cart { ${CART_FIELDS} } userErrors { message } } }`,
          { id: await cartId(), codes: keep });
          cart = (cleaned.cartDiscountCodesUpdate && cleaned.cartDiscountCodesUpdate.cart) || cart;
        }
        if (!applied) {
          const kept = keep.filter((c) => !same(c, code) && existing.some((e) => same(e, c)));
          const offer = await autoOffer();
          msg = offer ? autoMessage(offer, kept) : refused(code, kept);
          tone = offer ? 'info' : 'bad';
          // remembered for the next visit: a bag that later drops to two items gets it applied then
          if (opts.auto) setHandover([code].concat(keep.filter((c) => !same(c, code))).join(','));
        } else {
          msg = opts.auto ? fill(S.couponAutoApplied, { code }) : S.couponOk;
          tone = 'ok';
          els.coupon.value = '';
          // round 10: a code the shopper types again is wanted again, so it comes off the removed list; an
          // automatic re-apply at boot leaves that list exactly as it is.
          setHandover('', opts.auto ? undefined : '');
        }
        applyCart(cart);
      } catch (err) {
        if (err.status === 429 || !err.graphql) {
          msg = fill(S.couponRetry, { code: code.slice(0, 32) });   // attribute kept; the shopper can retry
          els.coupon.value = code;
        } else {
          msg = refused(code, []);
        }
        tone = 'bad';
      } finally {
        setMsg(msg, tone);
        announce(msg);
        busy(els.couponApply, false);
      }
      return { applied, msg, tone };
    }

    els.couponApply.addEventListener('click', () => applyCode((els.coupon.value || '').trim(), {}));

    // Round 10 (codes verifier 6b). cartDiscountCodesUpdate REPLACES the list, so the removal is "send everything
    // except this one". The removed code is parked in _hl_code_off in the same write that clears the hand-over,
    // so neither this page nor the bag puts it back. Same transport, same message element, same three tones.
    async function removeCode(code, btn) {
      if (!code) return;
      busy(btn, true);
      let msg = '';
      let tone = 'info';
      try {
        let existing = [];
        try {
          existing = ((await readCart()).discountCodes || []).map((c) => c.code).filter(Boolean);
        } catch (e) { existing = [code]; }
        const keep = existing.filter((c) => !same(c, code));
        const data = await gql(`mutation($id: ID!, $codes: [String!]!) {
          cartDiscountCodesUpdate(cartId: $id, discountCodes: $codes) {
            cart { ${CART_FIELDS} } userErrors { field message } } }`,
        { id: await cartId(), codes: keep });
        const out = data.cartDiscountCodesUpdate;
        // { cart: null, userErrors: [] } is a failure, not a quiet success - the same trap the bag's strip hit
        if (!out || !out.cart || (out.userErrors && out.userErrors.length)) throw new Error('not removed');
        setHandover(keep.join(','), code);
        msg = fill(S.couponRemoved, { code: code.slice(0, 32) });
        tone = 'info';
        applyCart(out.cart);
      } catch (err) {
        msg = fill(S.couponRemoveFail, { code: code.slice(0, 32) });
        tone = 'bad';
      } finally {
        setMsg(msg, tone);
        announce(msg);
        busy(btn, false);
      }
    }

    els.couponApplied.forEach((list) => {
      list.addEventListener('click', (e) => {
        const btn = e.target.closest('[data-hl-coupon-remove]');
        if (btn) removeCode(btn.getAttribute('data-hl-coupon-remove'), btn);
      });
    });

    // Round 7: a code the bag carried over (attribute _hl_code), or one Shopify already holds on the cart
    // (applicable or refused: a refused one is invisible to Liquid), is applied here at boot, before step A's
    // "Continue to checkout" link can hand Shopify the cart. Idempotent: the union keeps a code that already works.
    (async () => {
      // round 10: a code listed in _hl_code_off was taken off by the shopper on this page. It is never applied
      // again on its own - only by being typed in again, which clears it from that list.
      const off = String(cfg.codeOff || '').split(',').map((v) => v.trim().toLowerCase()).filter(Boolean);
      const wanted = (v) => !!v && off.indexOf(String(v).trim().toLowerCase()) === -1;
      const handover = String(cfg.handoverCode || '').split(',').map((c) => c.trim()).filter(wanted);
      const c = await jsCart();
      renderCoupons(c);   // a code already on the cart gets its Remove chip even when nothing is auto-applied
      const onCart = ((c && c.discount_codes) || []).map((d) => ({ code: String(d.code || '').trim(), applicable: !!d.applicable })).filter((d) => wanted(d.code));
      const first = handover[0] || (onCart.find((d) => !d.applicable) || onCart[0] || {}).code;
      if (!first) return;
      const extra = handover.slice(1).concat(onCart.map((d) => d.code));
      const intl = $('[data-hl-intl]');
      if (intl) intl.setAttribute('aria-busy', 'true');
      try { await applyCode(first, { auto: true, extra }); } finally { if (intl) intl.removeAttribute('aria-busy'); }
    })();
  }

  if (els.pay) {
    els.pay.addEventListener('click', async () => {
      busy(els.pay, true);
      if (els.payError) els.payError.hidden = true;
      try {
        // Shopify recalculates the rates a moment after an address is written and resets the cart's chosen one,
        // so the cart is re-read here and the buyer's choice re-applied. What they saw is what checkout gets.
        const wanted = state.selected;
        const cart = await readCart();
        applyCart(cart);
        // Re-send the buyer's choice even when the read says the cart already agrees: the write is the barrier that
        // makes it stick (a selection written before the last address write is dropped by checkout).
        if (cfg.shippingRadios !== false && wanted && state.options.some((o) => o.handle === wanted)) {
          await selectOption(wanted, true);
        }
      } catch (err) { /* fall through: Shopify checkout shows its own rates */ }
      setHandover('', '');   // round 7/10: hand-over and removal list are both done with; never an attribute on the order
      const url = state.checkoutUrl || cfg.checkoutUrl || '/checkout';
      location.assign(url);
    });
  }

  /* ── marketing pop-ups ──────────────────────────────────────────────────────
     A pop-up over a checkout step traps the buyer and hides the CONTINUE button. The section's CSS already switches
     the known ones off, but JustUno re-shows its frame with an inline !important style that a stylesheet cannot beat,
     so it is hidden here as well, on this page only. Shopify's own cookie-consent banner is never touched. */
  const POPUP = '[id^="_jst-"], iframe[id^="_jst"], div[class*="kl-private-reset-css"], .klaviyo-form';
  function hidePopups(scope) {
    (scope || document).querySelectorAll(POPUP).forEach((el) => {
      if (el.tagName === 'SCRIPT' || el.tagName === 'LINK' || el.tagName === 'STYLE') return;
      if (el.style.getPropertyValue('display') !== 'none') el.style.setProperty('display', 'none', 'important');
    });
    document.documentElement.classList.remove('klaviyo-prevent-body-scroll');
    document.body.classList.remove('klaviyo-prevent-body-scroll');
    if (!document.documentElement.classList.contains('hl-co-lock')) {
      ['overflow', 'position', 'top'].forEach((prop) => {
        if (document.body.style.getPropertyValue(prop)) document.body.style.removeProperty(prop);
      });
    }
  }
  hidePopups();
  // debounced: this page sits under third-party scripts that churn the DOM constantly, and an un-throttled
  // observer callback (a querySelectorAll per mutation) locks up the main thread
  let popupTimer = null;
  const schedulePopupHide = () => {
    if (popupTimer) return;
    popupTimer = setTimeout(() => { popupTimer = null; hidePopups(); }, 300);
  };
  new MutationObserver((records) => {
    for (let i = 0; i < records.length; i += 1) {
      const target = records[i].target;
      if (target && target.closest && target.closest('hl-checkout')) continue;   // our own updates
      schedulePopupHide();
      break;
    }
  }).observe(document.documentElement, { childList: true, subtree: true });

  /* ── trust rotator ──────────────────────────────────────────────────────── */
  if (els.trustTrack && els.trustTrack.children.length > 1) {
    let index = 0;
    const height = 35;
    setInterval(() => {
      index = (index + 1) % els.trustTrack.children.length;
      els.trustTrack.style.transform = `translateY(-${index * height}px)`;
    }, 3200);
  }

  /* ── boot ───────────────────────────────────────────────────────────────── */
  const url = new URL(location.href);
  if (url.searchParams.get('step')) {
    url.searchParams.delete('step');
    history.replaceState({ hlStep: 'address' }, '', url.pathname + url.search);
  } else {
    history.replaceState({ hlStep: 'address' }, '', location.pathname + location.search);
  }
  show('address', false, false);

  /* ── parity item 1: the one-field email gate ─────────────────────────────
     Halara asks for the email first, on its own, and focuses it. Only JS switches this on, so a no-JS shopper keeps
     the full form. A shopper who already has an email (logged in, or returning to the step) is never gated. */
  (() => {
    const step = $('[data-hl-step="address"]');
    const email = $('[data-hl-input="email"]');
    const gateBtn = $('[data-hl-gate-continue]');
    if (!step || !email || !gateBtn) return;
    const ungate = (focusNext) => {
      step.removeAttribute('data-hl-gated');
      gateBtn.hidden = true;
      if (focusNext) {
        const next = $('[data-hl-input="first_name"]') || $('.hl-co-card--form [data-hl-input]');
        if (next) { try { next.focus({ preventScroll: true }); } catch (e) { next.focus(); } }
      }
    };
    const gate = () => {
      step.setAttribute('data-hl-gated', '1');
      gateBtn.hidden = false;
      setTimeout(() => { try { email.focus({ preventScroll: true }); } catch (e) { email.focus(); } }, 60);
    };
    const tryContinue = () => {
      const bad = validate(['email']);
      if (bad) {
        // Halara drops focus on the button here and leaves the error above the shopper; keep them in the field.
        try { email.focus({ preventScroll: true }); } catch (e) { email.focus(); }
        return;
      }
      ungate(true);
    };
    gateBtn.addEventListener('click', tryContinue);
    email.addEventListener('keydown', (e) => {
      if (e.key !== 'Enter' || step.getAttribute('data-hl-gated') !== '1') return;
      e.preventDefault();
      tryContinue();
    });
    if ((email.value || '').trim()) ungate(false); else gate();
  })();

  if (TEST) root.dataset.hlTest = '1';
  root.dataset.hlReady = '1';
})();
