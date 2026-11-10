// Pure client contract tests. These make no Shopify requests and do not prove checkout pricing.
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const vm = require('node:vm');
const source = fs.readFileSync(path.join(__dirname, 'src/clx-v10-cart.js'), 'utf8');
const copy = value => JSON.parse(JSON.stringify(value));
const selection = { length: '7/8 Length', size: 'M' };

function setup(options = {}) {
  const requests = [], nodes = [];
  let uid = 0, opened = 0, dropped = 0, release;
  const gate = options.holdAdd ? new Promise(resolve => { release = resolve; }) : null;
  const cart = { currency: options.cartCurrency || 'USD', items: [
    { key: 'unrelated:keep', variant_id: 999, quantity: 2, final_line_price: 4000, properties: { note: 'unchanged' } }
  ] };
  function element() {
    const attrs = {};
    return { attrs, style: {}, textContent: '', hidden: false, disabled: false, children: [],
      setAttribute(k, v) { attrs[k] = String(v); }, getAttribute(k) { return attrs[k] ?? null; },
      removeAttribute(k) { delete attrs[k]; }, appendChild(n) { this.children.push(n); },
      insertAdjacentElement(_at, n) { nodes.push(n); }, focus() { this.focused = true; }, scrollIntoView() {}
    };
  }
  const button = element(), size = element(), length = element();
  const section = {
    querySelector(q) {
      if (q === '[data-clx-atc]') return button;
      if (q === '[data-v10-cart-message]') return nodes.find(n => n.attrs['data-v10-cart-message'] !== undefined) || null;
      if (q.includes('position="2"')) return length;
      if (q.includes('position="3"')) return size;
      return null;
    }, querySelectorAll() { return [button]; }, appendChild(n) { nodes.push(n); }
  };
  const response = (body, ok = true) => ({ ok, async json() { return copy(body); } });
  const fetcher = async (url, init) => {
    const body = init.body ? JSON.parse(init.body) : null;
    requests.push({ url, method: init.method, body });
    if (url.endsWith('cart/add.js')) {
      if (gate) await gate;
      const n = body.items.length / 2;
      const total = [6495, 11495, 15995][n - 1] + (options.wrongPrice ? 100 : 0);
      body.items.forEach((item, slot) => {
        const paidIndex = Math.floor(slot / 2);
        cart.items.push({ key: item.id + ':' + item.properties._clx_v10_bundle + ':' + slot,
          variant_id: item.id, quantity: 1, properties: item.properties,
          final_line_price: slot % 2 ? (options.nonfree ? 1 : 0) : Math.floor(total / n) + (paidIndex < total % n ? 1 : 0) });
      });
      if (options.ambiguousAdd) throw new Error('Network interrupted');
      if (options.rejectedAdd) return response({ description: 'That size has sold out.' }, false);
      return response({ items: cart.items.slice(1) });
    }
    if (url.endsWith('cart/update.js')) {
      if (options.failCleanup) throw new Error('Network interrupted');
      for (const [key, value] of Object.entries(body.updates)) {
        assert.equal(value, 0); assert.notEqual(key, 'unrelated:keep');
        cart.items = cart.items.filter(item => item.key !== key);
      }
      return response(cart);
    }
    if (url.endsWith('cart.js')) return response(cart);
    throw new Error('Unexpected route: ' + url);
  };
  const win = { document: { createElement: element, addEventListener() {}, querySelector() { return null; } },
    Shopify: { currency: { active: options.currency || 'USD' }, routes: { root: '/en/' } },
    crypto: { randomUUID: () => 'test-' + ++uid }, setTimeout: callback => setImmediate(callback),
    SBCart: { open() { opened++; } }, location: { assign() { throw new Error('Unexpected navigation'); } }
  };
  vm.runInNewContext(source, { window: win, console });
  const pairs = n => Array.from({ length: n * 2 }, (_, i) => ({ colour: !options.repeatVariant && i % 2 ? 'Brown' : 'Black',
    variant: { id: options.repeatVariant ? 101 : 101 + i, available: true, option2: '7/8 Length', option3: 'M',
      options: [!options.repeatVariant && i % 2 ? 'Brown' : 'Black', '7/8 Length', 'M'] } }));
  const add = (n, changes = {}) => win.CelesteV10Cart.add({ section, pairs: pairs(n), n, selection,
    fetcher: { call: fetcher, drop() { dropped++; } }, ...changes });
  return { add, pairs, requests, cart, section, size, length, button, release: () => release(),
    get opened() { return opened; }, get dropped() { return dropped; } };
}

(async () => {
  let tests = 0;
  for (const n of [1, 2, 3]) {
    const h = setup({ repeatVariant: true });
    const result = await h.add(n);
    assert.equal(result.ok, true); assert.equal(result.total, [6495, 11495, 15995][n - 1]);
    assert.equal(h.opened, 1); assert.equal(h.dropped, 1);
    assert.equal(h.requests.filter(r => r.url.endsWith('cart/add.js')).length, 1);
    const items = h.requests[0].body.items;
    assert.equal(items.length, n * 2);
    assert.equal(new Set(items.map(i => i.properties._clx_v10_slot)).size, n * 2);
    assert.equal(h.cart.items[0].key, 'unrelated:keep'); assert.equal(h.button.disabled, false); tests++;
  }
  for (const key of ['length', 'size']) {
    const h = setup(); const result = await h.add(2, { selection: { ...selection, [key]: '' } });
    assert.equal(result.ok, false); assert.equal(h.requests.length, 0); assert.equal(h[key].focused, true); tests++;
  }
  {
    const h = setup(); const pairs = h.pairs(2); pairs[2].variant.available = false;
    assert.equal((await h.add(2, { pairs })).ok, false); assert.equal(h.requests.length, 0); tests++;
  }
  for (const field of ['option2', 'option3']) {
    const h = setup(); const pairs = h.pairs(2); pairs[2].variant[field] = 'different';
    assert.equal((await h.add(2, { pairs })).ok, false); assert.equal(h.requests.length, 0); tests++;
  }
  {
    const h = setup({ currency: 'CAD' }); assert.equal((await h.add(1)).ok, false);
    assert.equal(h.requests.length, 0); tests++;
  }
  {
    const h = setup({ holdAdd: true }); const first = h.add(2); const second = await h.add(2);
    assert.equal(second.busy, true); h.release(); assert.equal((await first).ok, true);
    assert.equal(h.requests.filter(r => r.url.endsWith('cart/add.js')).length, 1); assert.equal(h.dropped, 2); tests++;
  }
  for (const failure of ['wrongPrice', 'nonfree', 'rejectedAdd', 'ambiguousAdd']) {
    const h = setup({ [failure]: true }); const before = copy(h.cart.items[0]);
    const result = await h.add(3); assert.equal(result.ok, false); assert.equal(result.cleanupConfirmed, true);
    assert.deepEqual(h.cart.items, [before]); assert.equal(h.opened, 0);
    assert.equal(h.requests.filter(r => r.url.endsWith('cart/add.js')).length, 1); tests++;
  }
  {
    const h = setup({ wrongPrice: true, failCleanup: true }); const result = await h.add(1);
    assert.equal(result.ok, false); assert.equal(result.cleanupConfirmed, false);
    assert.match(result.error, /check your bag before trying again/i); assert.equal(h.cart.items.length, 3); tests++;
  }
  console.log(JSON.stringify({ passed: tests, mode: 'mocked client contracts; no real Shopify/cart/checkout calls' }));
})().catch(error => { console.error(error); process.exitCode = 1; });
