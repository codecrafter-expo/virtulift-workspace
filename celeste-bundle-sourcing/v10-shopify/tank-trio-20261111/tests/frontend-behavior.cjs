/* Local-only behavior QA. No browser, network, Shopify mutation or checkout.
 * Run: node tests/frontend-behavior.cjs [optional-results-json-path]
 * The VM executes the staged asset's real functions; only DOM and fetch are
 * fixtures. Transaction results are simulations, not server-pricing proof. */
'use strict';
const fs = require('node:fs');
const path = require('node:path');
const vm = require('node:vm');
const assert = require('node:assert/strict');
const crypto = require('node:crypto');

const base = path.resolve(__dirname, '..');
const assetPath = path.join(base, 'after/assets/sb-cart.js');
const source = fs.readFileSync(assetPath, 'utf8');
const marker = '  /* -------------------------------------------------------------- wiring */';
assert(source.includes(marker), 'Staged asset wiring boundary changed; update the harness.');
const clone = value => JSON.parse(JSON.stringify(value));
const tests = [];
const TRIO_PRODUCT = 8065696399411;
const LEG_PRODUCT = 8057659490355;

function node() {
  return { textContent: '', innerHTML: '', hidden: false, disabled: false, attrs: {}, style: {},
    classList: { toggle() {}, contains() { return false; }, add() {}, remove() {} },
    setAttribute(k, v) { this.attrs[k] = v; }, removeAttribute(k) { delete this.attrs[k]; },
    hasAttribute() { return false; }, querySelector() { return null; } };
}

function catalog() {
  let id = 100;
  return ['Black', 'Carbon', 'Dawn Brown', 'Blue Flower Gray', 'Evening Red', 'Grass Grey Green']
    .flatMap(color => ['XS', 'S', 'M', 'L', 'XL'].map(size => ({
      id: id++, color, size, price: 3995, compare: 0, available: true,
      inventoryPolicy: 'DENY', inventoryQuantity: 20,
      image: `/fixture/${color.replaceAll(' ', '-')}-${size}.jpg`
    })));
}

function leg(color, slot, count = 4, size = 'M', group = 'leggings-A') {
  return { key: `${group}-${slot}`, id: 5000 + slot, variant_id: 5000 + slot,
    product_id: LEG_PRODUCT, product_title: 'UltraSculpt Leggings', quantity: 1,
    original_price: 6495, final_price: slot % 2 ? 3000 : 0,
    options_with_values: [{ name: 'Color', value: color }, { name: 'Size', value: size }],
    properties: { _sb_set: group, _sb_pair: String(slot), _clx_v10_bundle: group,
      _clx_v10_tier: String(count / 2) } };
}

function legItems(colors, size = 'M', group = 'leggings-A') {
  return colors.map((color, i) => leg(color, i + 1, colors.length, size, group));
}

function tank(slot, final = slot === 1 ? 3995 : 0, group = 'trio-A') {
  return { key: `${group}-${slot}`, id: 100 + slot, variant_id: 100 + slot,
    product_id: TRIO_PRODUCT, product_title: 'UltraSculpt Twist Tank', quantity: 1,
    original_price: 3995, final_price: final, options_with_values: [],
    properties: { _sb_addon: '1', _sb_set: group, _sb_pair: String(slot),
      _clx_tank_trio: group, _clx_tank_slot: String(slot) } };
}

function cartOf(items) {
  return { items: clone(items), item_count: items.reduce((n, i) => n + i.quantity, 0),
    total_price: items.reduce((n, i) => n + i.quantity * i.final_price, 0) };
}

function harness({ enabled = true, checkoutReady = false, items = [] } = {}) {
  const variants = catalog();
  const cfg = { pricingMode: 'cart', moneyFormat: '${{amount}}', freeShippingThreshold: 7500,
    upsell: { enabled: true, title: 'UltraSculpt\u2122 Twist Tank', variants, hex: { Black: '#000000' },
      trio: { enabled, checkoutReady, productId: TRIO_PRODUCT, price: 3995, compare: 6999, variants } } };
  const els = {};
  const root = { querySelector(selector) {
    return selector === '[data-sb-cart-config]' ? { textContent: JSON.stringify(cfg) }
      : (els[selector] ||= node());
  }, hasAttribute() { return false; } };
  const requests = [];
  let server = cartOf(items);
  const modes = { add: 'valid', getFails: false, removeFails: false, removePartial: false };
  const response = (data, ok = true) => Promise.resolve({ ok, json: () => Promise.resolve(clone(data)) });
  const context = { console, window: {}, document: { querySelector: () => root, dispatchEvent() {} },
    CustomEvent: function (name, details) { this.type = name; this.detail = details.detail; },
    fetch(url, options = {}) {
      const body = options.body ? JSON.parse(options.body) : null;
      requests.push({ url, method: options.method || 'GET', body });
      if (url === '/cart/add.js') {
        if (modes.add === 'fail-before') return response({ description: 'Unavailable' }, false);
        let adds = body.items;
        if (modes.add === 'partial-error') adds = adds.slice(0, 2);
        server.items.push(...adds.map((add, index) => {
          const variant = variants.find(v => v.id === add.id);
          return { ...tank(index + 1), key: `${add.properties._sb_set}-${index + 1}`,
            id: add.id, variant_id: add.id, quantity: add.quantity, properties: add.properties,
            final_price: modes.add === 'unpriced' ? 3995 : (index === 0 ? 3995 : 0),
            options_with_values: [{ name: 'Color', value: variant.color }, { name: 'Size', value: variant.size }] };
        }));
        server = cartOf(server.items);
        return response(modes.add === 'partial-error' ? { description: 'Partial stock failure' } : { items: adds }, modes.add !== 'partial-error');
      }
      if (url === '/cart.js') {
        if (modes.getFails) return Promise.reject(new Error('Simulated network failure'));
        return response(server);
      }
      if (url === '/cart/update.js') {
        if (modes.removeFails) return response({ description: 'Simulated removal failure' }, false);
        const keys = Object.keys(body.updates);
        const remove = modes.removePartial ? keys.slice(0, 1) : keys;
        server = cartOf(server.items.filter(item => !remove.includes(item.key)));
        return response(server);
      }
      throw new Error(`Unexpected mocked request: ${url}`);
    } };
  const expose = `
window.test = { pickTankTrio, pickUpsell, tankTrioHtml, read, ordered, lineHtml, totals,
  validTankTrio, pricedTankTrio, tankTrioItems, addTankTrio, rollbackTankTrio, removeSet,
  qualifiesForFreeShipping, guardTankTrioCheckout, verifyPendingTankTrio, paint, refresh,
  setCart(c) { cart = c; CART_NOW = c; rowsNow = ordered(c.items.map(read)); },
  rows() { return rowsNow; }, setSize(s) { trioSize = s; trioSizeChosen = true; },
  state() { return { busy, trioCheckoutBlocked, trioUnverifiedGroup }; }, trio: TRIO
};})();`;
  vm.runInNewContext(source.slice(0, source.indexOf(marker)) + expose, context, { filename: assetPath });
  const api = context.window.test;
  api.setCart(clone(server));
  return { api, els, requests, modes, btn: node(),
    rows(input) { const c = cartOf(input); api.setCart(c); return api.rows(); },
    server() { return clone(server); }, setServer(input) { server = cartOf(input); } };
}

async function settled(h) {
  for (let i = 0; i < 50; i++) {
    await new Promise(resolve => setImmediate(resolve));
    if (!h.api.state().busy) return;
  }
  throw new Error('Transaction did not settle.');
}

async function test(name, fn) {
  try { await fn(); tests.push({ name, status: 'passed' }); }
  catch (error) { tests.push({ name, status: 'failed', error: error.stack }); }
}

(async () => {
  await test('two leggings repeat first colour for the third tank', () => {
    const h = harness();
    const v = h.api.pickTankTrio(h.rows(legItems(['Black', 'Carbon'])));
    assert.deepEqual([...v.colors], ['Black', 'Carbon', 'Black']);
    assert.equal(v.variants.length, 3); assert.equal(v.size, 'M');
  });
  await test('four and six leggings use first three ordered slot colours', () => {
    for (const colors of [['Black', 'Carbon', 'Hot Fudge', 'Evening Red'],
      ['Black', 'Carbon', 'Hot Fudge', 'Evening Red', 'Grass Grey Green', 'Volcanic Ash']]) {
      const h = harness();
      const rows = h.rows(legItems(colors).reverse());
      const v = h.api.pickTankTrio(rows);
      assert.deepEqual([...v.colors], ['Black', 'Carbon', 'Dawn Brown']);
      assert.equal(v.image, '/fixture/Black-M.jpg');
    }
  });
  await test('only the first displayed legging group determines the suggestion', () => {
    const h = harness();
    const rows = h.rows([...legItems(['Carbon', 'Black'], 'M', 'first'), ...legItems(['Hot Fudge', 'Evening Red'], 'M', 'second')]);
    assert.deepEqual([...h.api.pickTankTrio(rows).colors], ['Carbon', 'Black', 'Carbon']);
  });
  await test('exact colours win and explicit aliases show actual tank names', () => {
    const h = harness();
    let v = h.api.pickTankTrio(h.rows(legItems(['Volcanic Ash', 'Hot Fudge'])));
    assert.deepEqual([...v.colors], ['Blue Flower Gray', 'Dawn Brown', 'Blue Flower Gray']);
    assert(h.api.tankTrioHtml(v).includes('Blue Flower Gray'));
    h.api.trio.variants.push({ id: 999, color: 'Hot Fudge', size: 'M', available: true, image: '/exact.jpg' });
    v = h.api.pickTankTrio(h.rows(legItems(['Hot Fudge', 'Black'])));
    assert.equal(v.colors[0], 'Hot Fudge'); assert.equal(v.image, '/exact.jpg');
  });
  await test('unavailable and unknown colours never silently substitute', () => {
    const h = harness();
    let v = h.api.pickTankTrio(h.rows(legItems(['Unknown', 'Black'])));
    assert.equal(v.available, false); assert.equal(v.variants, null);
    for (const variant of h.api.trio.variants) if (variant.color === 'Black') variant.available = false;
    v = h.api.pickTankTrio(h.rows(legItems(['Black', 'Carbon'])));
    assert.equal(v.available, false); assert.equal(v.availableSizes.length, 0);
  });
  await test('default size requires availability for all three, then user choice persists', () => {
    const h = harness();
    h.api.trio.variants.find(v => v.color === 'Carbon' && v.size === 'M').available = false;
    let v = h.api.pickTankTrio(h.rows(legItems(['Black', 'Carbon'])));
    assert.equal(v.size, ''); assert.equal(v.available, false);
    h.api.setSize('L'); v = h.api.pickTankTrio(h.api.rows());
    assert.equal(v.available, true); assert(v.variants.every(i => i.size === 'L'));
    v = h.api.pickTankTrio(h.rows(legItems(['Hot Fudge', 'Black'], 'S', 'new')));
    assert.equal(v.size, 'L');
    const x = harness(); v = x.api.pickTankTrio(x.rows(legItems(['Black', 'Carbon'], '3XL')));
    assert.equal(v.size, ''); assert.equal(v.available, false);
  });
  await test('duplicate colours enforce quantity availability', () => {
    const h = harness();
    const variant = h.api.trio.variants.find(v => v.color === 'Black' && v.size === 'M');
    variant.inventoryQuantity = 2;
    const v = h.api.pickTankTrio(h.rows(legItems(['Black', 'Black'])));
    assert.equal(v.available, false); assert(!v.availableSizes.includes('M'));
  });
  await test('draft checkout guard makes no request', () => {
    const h = harness({ items: legItems(['Black', 'Carbon']) });
    h.api.addTankTrio(h.btn);
    assert.equal(h.requests.length, 0);
    assert.match(h.els['[data-sb-cart-err]'].textContent, /preview only/);
  });
  await test('complete actual-priced trio counts reference once and free lines omit strike', () => {
    const h = harness();
    const items = [tank(3), tank(1), tank(2)];
    items.forEach(i => i.properties._sb_cmp = '999999');
    const rows = h.rows(items);
    assert.equal(rows.reduce((n, r) => n + r.compare, 0), 6999);
    assert.equal(rows.reduce((n, r) => n + r.effective, 0), 3995);
    assert.equal(rows.map(r => r.pair).join(','), '1,2,3');
    assert.equal(rows.filter(r => r.free).length, 2);
    assert(!h.api.lineHtml(rows[1]).includes('sb-line__was'));
    assert(h.api.lineHtml(rows[0]).includes('$69.99'));
    assert.equal(h.api.qualifiesForFreeShipping(rows, 3995), false);
  });
  await test('invalid price, quantity, duplicate slots, wrong product and base never qualify', () => {
    const cases = [
      items => { items[1].final_price = 3995; },
      items => { items[1].quantity = 2; },
      items => { items[2].properties._clx_tank_slot = '2'; },
      items => { items[2].product_id = 123; },
      items => { items[0].original_price = 1995; },
      items => { items[1].properties._sb_set = 'wrong'; }
    ];
    for (const change of cases) {
      const h = harness(); const items = [tank(1), tank(2), tank(3)]; change(items);
      h.rows(items); assert.equal(h.api.validTankTrio(cartOf(items), 'trio-A'), false);
      h.api.guardTankTrioCheckout(cartOf(items)); assert.equal(h.api.state().trioCheckoutBlocked, true);
    }
  });
  await test('orphan reference uses actual original price and ignores client compare claims', () => {
    const h = harness(); const item = tank(1); item.properties._sb_cmp = '999999';
    const rows = h.rows([item]); assert.equal(rows[0].compare, 3995);
    h.api.paint(); assert.equal(h.els['[data-sb-go]'].disabled, true);
  });
  await test('valid add is one three-item request with unique grouping and server validation', async () => {
    const h = harness({ checkoutReady: true, items: legItems(['Black', 'Carbon']) });
    h.api.addTankTrio(h.btn); await settled(h);
    const adds = h.requests.filter(r => r.url === '/cart/add.js'); assert.equal(adds.length, 1);
    assert.equal(adds[0].body.items.length, 3);
    assert.equal(adds[0].body.items[0].id, adds[0].body.items[2].id);
    assert.deepEqual(adds[0].body.items.map(i => i.properties._clx_tank_slot), ['1', '2', '3']);
    const group = adds[0].body.items[0].properties._clx_tank_trio;
    assert(adds[0].body.items.every(i => i.quantity === 1 && i.properties._sb_set === group));
    assert.equal(h.api.validTankTrio(h.server(), group), true);
    assert.equal(h.requests.filter(r => r.url === '/cart/update.js').length, 0);
    assert.equal(h.api.state().trioCheckoutBlocked, false);
  });
  for (const mode of ['partial-error', 'unpriced', 'fail-before']) {
    await test(`${mode} add leaves no attempted tanks and retains original leggings`, async () => {
      const leggings = legItems(['Black', 'Carbon']);
      const h = harness({ checkoutReady: true, items: leggings }); h.modes.add = mode;
      h.api.addTankTrio(h.btn); await settled(h);
      assert.deepEqual(h.server().items, leggings);
      const removals = h.requests.filter(r => r.url === '/cart/update.js');
      assert.equal(removals.length, mode === 'fail-before' ? 0 : 1);
      assert.match(h.els['[data-sb-cart-err]'].textContent, /No tanks from this attempt were kept/);
      assert.equal(h.api.state().trioCheckoutBlocked, false);
    });
  }
  await test('rollback targets only attempted group, including partial orphan group', async () => {
    const attempted = [tank(1, 3995, 'attempt'), tank(2, 3995, 'attempt')];
    const keep = [tank(1, 3995, 'existing'), tank(2, 0, 'existing'), tank(3, 0, 'existing'), ...legItems(['Black', 'Carbon'])];
    const h = harness({ items: [...attempted, ...keep] });
    const remaining = await h.api.rollbackTankTrio('attempt');
    assert.deepEqual(remaining.items, keep);
    assert.deepEqual(h.requests[1].body.updates, { 'attempt-1': 0, 'attempt-2': 0 });
  });
  await test('removing any tank removes its entire group in one request', async () => {
    const keep = legItems(['Black', 'Carbon']);
    const h = harness({ items: [...keep, tank(1), tank(2), tank(3)] });
    assert(h.api.lineHtml(h.api.rows().find(r => r.item.key === 'trio-A-2')).includes('data-sb-remove-set="trio-A"'));
    h.api.removeSet('trio-A'); await settled(h);
    assert.equal(h.requests.length, 1);
    assert.deepEqual(h.requests[0].body.updates, { 'trio-A-1': 0, 'trio-A-2': 0, 'trio-A-3': 0 });
    assert.deepEqual(h.server().items, keep);
  });
  await test('failed rollback blocks checkout across stale repaint and clears after confirmed removal', async () => {
    const h = harness({ checkoutReady: true, items: legItems(['Black', 'Carbon']) });
    h.modes.add = 'unpriced'; h.modes.removeFails = true;
    h.api.addTankTrio(h.btn); await settled(h);
    assert.equal(h.api.state().trioCheckoutBlocked, true);
    assert.equal(h.els['[data-sb-go]'].disabled, true);
    h.api.paint(); assert.equal(h.api.state().trioCheckoutBlocked, true);
    await h.api.refresh(); assert.equal(h.api.state().trioCheckoutBlocked, true);
    h.modes.removeFails = false;
    h.api.removeSet(h.api.state().trioUnverifiedGroup); await settled(h);
    assert.equal(h.api.state().trioCheckoutBlocked, false);
    assert.equal(h.els['[data-sb-go]'].disabled, false);
    assert.equal(h.server().items.length, 2);
  });
  await test('network uncertainty blocks checkout until fresh server cart confirms state', async () => {
    const h = harness({ checkoutReady: true, items: legItems(['Black', 'Carbon']) }); h.modes.getFails = true;
    h.api.addTankTrio(h.btn); await settled(h);
    assert.equal(h.api.state().trioCheckoutBlocked, true);
    h.api.paint(); assert.equal(h.api.state().trioCheckoutBlocked, true);
    h.modes.getFails = false; await h.api.refresh();
    assert.equal(h.api.state().trioCheckoutBlocked, false);
    assert.equal(h.server().items.length, 5);
  });
  await test('unconfirmed partial rollback remains blocked', async () => {
    const h = harness({ checkoutReady: true, items: legItems(['Black', 'Carbon']) });
    h.modes.add = 'unpriced'; h.modes.removePartial = true;
    h.api.addTankTrio(h.btn); await settled(h);
    assert.equal(h.api.state().trioCheckoutBlocked, true);
    assert.equal(h.server().items.filter(i => i.product_id === TRIO_PRODUCT).length, 2);
  });
  await test('disabled trio preserves original upsell and existing checkout price repetition', () => {
    const h = harness({ enabled: false, items: legItems(['Black', 'Carbon']) });
    assert(!h.api.pickUpsell(h.api.rows()).trio);
    h.api.paint();
    assert.equal(h.els['[data-sb-total]'].textContent, '$30.00');
    assert.equal(h.els['[data-sb-go]'].textContent, 'Checkout · $30.00');
  });
  const results = { generatedAt: new Date().toISOString(), scope: 'Local Node VM simulation; no network or Shopify writes',
    asset: path.relative(base, assetPath).replaceAll('\\', '/'),
    assetSha256: crypto.createHash('sha256').update(source).digest('hex'),
    passed: tests.filter(t => t.status === 'passed').length,
    failed: tests.filter(t => t.status === 'failed').length, tests };
  fs.writeFileSync(process.argv[2] || path.join(__dirname, 'frontend-behavior-results.json'), JSON.stringify(results, null, 2) + '\n');
  console.log(`${results.passed} passed, ${results.failed} failed. Local simulation only.`);
  for (const failure of tests.filter(t => t.status === 'failed')) console.error(failure.name + '\n' + failure.error);
  process.exitCode = results.failed ? 1 : 0;
})();
