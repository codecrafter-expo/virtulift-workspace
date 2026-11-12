import {test} from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {TANK_TRIO_CONFIG as config} from '../src/tank-trio-config.mjs';
import {cartLinesDiscountsGenerateRun as run} from '../src/run.mjs';

const clone = JSON.parse(readFileSync(new URL('../../draft-clone.json', import.meta.url), 'utf8').replace(/^\uFEFF/, ''));
const source = JSON.parse(readFileSync(new URL('../../tank-catalog.json', import.meta.url), 'utf8').replace(/^\uFEFF/, ''));
const dims = v => Object.fromEntries(v.selectedOptions.map(o => [o.name.toLowerCase(), o.value]));

test('trusted catalog exactly matches all 99 dedicated-clone variants and no source variants', () => {
  assert.equal(config.productId, 'gid://shopify/Product/8065696399411');
  assert.equal(clone.id, config.productId);
  assert.equal(clone.status, 'DRAFT');
  assert.equal(Object.keys(config.variants).length, 99);
  assert.equal(clone.variants.nodes.length, 99);
  for (const v of clone.variants.nodes) {
    assert.deepEqual(config.variants[v.id], dims(v));
    assert.equal(v.price, '39.95');
    assert.equal(v.compareAtPrice, null);
  }
  for (const v of source.variants.nodes) {
    assert.equal(config.variants[v.id], undefined);
    assert.equal(v.price, '19.95');
  }
});

test('default production signature uses actual clone IDs and discounts only slots 2 and 3', () => {
  const selected = ['Black', 'Carbon', 'Evening Red'].map(color => {
    const found = clone.variants.nodes.find(v => dims(v).color === color && dims(v).size === 'M');
    assert.ok(found);
    return found;
  });
  const lines = selected.map((v, i) => ({
    id: `actual-${i+1}`, quantity: 1,
    tankTrio: {value: 'actual-catalog-check'}, tankSlot: {value: String(i+1)},
    cost: {amountPerQuantity: {amount: v.price, currencyCode: 'USD'}},
    merchandise: {__typename: 'ProductVariant', id: v.id, product: {id: clone.id, inOfferCollection: true}},
  }));
  const result = run({presentmentCurrencyRate: '1', discount: {discountClasses: ['PRODUCT']}, cart: {lines}});
  assert.equal(result.operations.length, 1);
  const candidates = result.operations[0].productDiscountsAdd.candidates;
  assert.deepEqual(candidates.map(c => c.targets[0].cartLine.id), ['actual-2', 'actual-3']);
  assert.deepEqual(candidates.map(c => c.value.fixedAmount.amount), ['39.95', '39.95']);
  assert.equal(3 * 3995 - 2 * 3995, 3995);
});

test('fulfillment source and clone share exact color/size dimensions, not inferred nearest matches', () => {
  const keys = nodes => nodes.map(v => JSON.stringify(dims(v))).sort();
  assert.deepEqual(keys(source.variants.nodes), keys(clone.variants.nodes));
  assert.equal(source.variants.nodes.length, 99);
});
