// Contract test: the PDP preview and the discount Function must agree to the cent.
//
// Three parties have to compute the same number - the allocator module, the Function that wraps
// it, and the generated browser asset the widget loads. This file runs all three over the same
// randomised baskets. If any of them drifts, a shopper is shown a price Shopify will not honour,
// so this is a release gate, not a nice-to-have.
import {test} from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync, existsSync} from 'node:fs';
import {dirname, join} from 'node:path';
import {fileURLToPath} from 'node:url';
import vm from 'node:vm';

// Objects built inside a vm sandbox carry that realm's prototypes, so deepStrictEqual would
// reject them even when every value matches. Compare structure, not realm.
const plainly = v => JSON.parse(JSON.stringify(v));
import {allocateFree, freeUnitCount, offerLabel} from './free_allocator.mjs';
import {mixmatch, eligible} from './mixmatch.mjs';

const ROOT = join(dirname(fileURLToPath(import.meta.url)), '..');
const ASSET = join(ROOT, 'theme', 'assets', 'clx-free-allocator.js');

// --- the generated browser copy, loaded the way a browser would ---------------------------
function loadAsset() {
  if (!existsSync(ASSET)) {
    throw new Error('missing ' + ASSET + ' - run: node tools/build_allocator_asset.mjs');
  }
  const sandbox = {window: {}};
  vm.createContext(sandbox);
  vm.runInContext(readFileSync(ASSET, 'utf8'), sandbox);
  return sandbox.window.ClxFreeAllocator;
}

// --- deterministic basket generator -------------------------------------------------------
function mulberry32(a) {
  return function () {
    a |= 0; a = (a + 0x6D2B79F5) | 0;
    let t = Math.imul(a ^ (a >>> 15), 1 | a);
    t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}

const PRODUCTS = [...eligible];
const PRICES = [0, 1995, 2395, 2995, 3495, 3995, 4495, 4995, 5999, 12000];

function basket(rnd) {
  const n = 1 + Math.floor(rnd() * 5);
  const lines = [];
  for (let i = 0; i < n; i++) {
    lines.push({
      id: 'l' + i,
      qty: 1 + Math.floor(rnd() * 4),
      cents: PRICES[Math.floor(rnd() * PRICES.length)],
      product: PRODUCTS[Math.floor(rnd() * PRODUCTS.length)],
    });
  }
  return lines;
}

const toCartLine = l => ({
  id: l.id, quantity: l.qty, bundle: {value: 'g1'},
  cost: {amountPerQuantity: {amount: (l.cents / 100).toFixed(2)}},
  merchandise: {__typename: 'ProductVariant', product: {id: l.product}},
});

const functionSavingsCents = lines => Math.round(
  mixmatch({discount: {discountClasses: ['PRODUCT']}, cart: {lines: lines.map(toCartLine)}})
    .candidates.reduce((s, c) => s + Number(c.value.fixedAmount.amount) * c.targets[0].cartLine.quantity, 0) * 100);

// --- the gate -------------------------------------------------------------------------------
test('200 random baskets: Function, allocator and browser asset agree to the cent', () => {
  const browser = loadAsset();
  const rnd = mulberry32(20261012);
  for (let i = 0; i < 200; i++) {
    const lines = basket(rnd);
    const plain = lines.map(({id, qty, cents}) => ({id, qty, cents}));

    const expected = allocateFree(plain).freeCents;
    assert.equal(functionSavingsCents(lines), expected,
      'Function disagreed with the allocator on basket ' + i + ': ' + JSON.stringify(plain));
    assert.deepEqual(plainly(browser.allocateFree(plain)), plainly(allocateFree(plain)),
      'browser asset disagreed with the allocator on basket ' + i + ': ' + JSON.stringify(plain));
  }
});

test('browser asset reports the same tier and label as the module', () => {
  const browser = loadAsset();
  for (let q = 0; q <= 40; q++) {
    assert.equal(browser.freeUnitCount(q), freeUnitCount(q), 'free count at qty ' + q);
    assert.equal(browser.offerLabel(q), offerLabel(q), 'label at qty ' + q);
  }
});

// --- the rule, stated as examples -------------------------------------------------------------
test('the ladder: 2 earns nothing, 3 earns one, 5 earns two', () => {
  assert.equal(freeUnitCount(2), 0);
  assert.equal(freeUnitCount(3), 1);
  assert.equal(freeUnitCount(4), 1);
  assert.equal(freeUnitCount(5), 2);
  assert.equal(freeUnitCount(8), 3);   // five then three
  assert.equal(freeUnitCount(10), 4);  // never better than two fives
});

test('the free items are the cheapest, never the dearest', () => {
  const r = allocateFree([{id: 'legging', qty: 3, cents: 4995}, {id: 'tank', qty: 2, cents: 2995}]);
  assert.equal(r.freeCents, 5990);
  assert.deepEqual(r.freeUnits, [{id: 'tank', qty: 2, cents: 2995}]);
});

test('a shopper cannot make the two dearest items free by padding with cheap ones', () => {
  const r = allocateFree([{id: 'coat', qty: 2, cents: 12000}, {id: 'tank', qty: 3, cents: 2995}]);
  assert.equal(r.freeCents, 5990);  // two tanks, not two coats
});
