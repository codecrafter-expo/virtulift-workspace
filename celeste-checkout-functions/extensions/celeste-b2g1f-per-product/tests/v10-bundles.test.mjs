import { test } from 'node:test';
import assert from 'node:assert/strict';
import { cartLinesDiscountsGenerateRun as run } from '../src/run.mjs';
import { cartLinesDiscountsGenerateRun as original } from '../src/cart_lines_discounts_generate_run.js';
import { mixmatch } from '../src/mixmatch.mjs';
import { V10_PRODUCT } from '../src/v10-bundles.mjs';

const input = (lines, rate = '1') => ({ presentmentCurrencyRate: rate, discount: { discountClasses: ['PRODUCT'] }, cart: { lines } });
function group(tier, name = 'v10-test', amount = '64.95', currencyCode = 'USD') {
  return Array.from({ length: tier * 2 }, (_, slot) => ({
    id: `gid://shopify/CartLine/${name}-${slot}`, quantity: 1,
    v10Bundle: { value: name }, v10Tier: { value: String(tier) }, v10Slot: { value: String(slot) },
    cost: { amountPerQuantity: { amount, currencyCode } },
    merchandise: { __typename: 'ProductVariant', product: { id: V10_PRODUCT, inOfferCollection: true } },
  }));
}
function legacy(id, quantity, amount, product = 'other', mixGroup = null) {
  return { id, quantity, bundle: mixGroup ? { value: mixGroup } : null,
    cost: { amountPerQuantity: { amount, currencyCode: 'USD' } },
    merchandise: { __typename: 'ProductVariant', product: { id: 'gid://shopify/Product/' + product, inOfferCollection: true } } };
}
const candidates = result => result.operations.flatMap(op => op.productDiscountsAdd?.candidates || []);
function charges(lines, result, factor = 100) {
  const totals = new Map(lines.map(l => [l.id, Math.round(Number(l.cost.amountPerQuantity.amount) * factor) * l.quantity]));
  for (const candidate of candidates(result)) {
    const value = candidate.value.fixedAmount;
    for (const target of candidate.targets) {
      totals.set(target.cartLine.id, totals.get(target.cartLine.id) - Math.round(Number(value.amount) * factor) * target.cartLine.quantity);
    }
  }
  return [...totals.values()];
}
function oldRun(data) {
  const mixed = mixmatch(data);
  const previous = original({ ...data, cart: { ...data.cart, lines: mixed.remainingLines } });
  const all = [...mixed.candidates, ...candidates(previous)];
  return { operations: all.length ? [{ productDiscountsAdd: { candidates: all, selectionStrategy: 'ALL' } }] : [] };
}

for (const [tier, expected] of [[1,[6495,0]],[2,[4998,0,4997,0]],[3,[4332,0,4332,0,4331,0]]]) {
  test(`tier ${tier} charges exact total and genuinely zeroes free pairs`, () => {
    const lines = group(tier), result = run(input(lines));
    assert.deepEqual(charges(lines, result), expected);
    assert.equal(result.operations[0].productDiscountsAdd.selectionStrategy, 'ALL');
    assert.ok(candidates(result).every(c => c.targets[0].cartLine.quantity === 1 && c.value.fixedAmount.appliesToEachItem === true));
  });
}

test('color/size variants and cart line order cannot change the result', () => {
  const lines = group(3);
  lines.forEach((line, slot) => { line.merchandise.id = `gid://shopify/ProductVariant/${slot % 2}`; });
  const shuffled = [lines[5], lines[1], lines[4], lines[2], lines[0], lines[3]];
  assert.deepEqual(run(input(shuffled)), run(input(lines)));
});

test('multiple complete bundles receive their own chosen totals', () => {
  const a = group(1, 'a'), b = group(2, 'b'), c = group(3, 'c');
  assert.equal(charges([...a,...b,...c], run(input([...a,...b,...c]))).reduce((s,n) => s+n, 0), 29485);
});

test('separate incomplete groups never pool into a valid offer', () => {
  const lines = [group(1, 'a')[0], group(1, 'b')[1]];
  assert.deepEqual(run(input(lines)), { operations: [] });
});

test('removing a free or paid pair invalidates that entire group', () => {
  for (let slot = 0; slot < 6; slot++) assert.deepEqual(run(input(group(3).filter((_,i) => i !== slot))), { operations: [] });
});

test('extra items cannot create an unadvertised tier', () => {
  const lines = group(2); lines.push({ ...lines[0], id: 'extra' });
  assert.deepEqual(run(input(lines)), { operations: [] });
});

test('duplicate slots or line IDs invalidate the group rather than double-discount it', () => {
  const duplicateSlot = group(2); duplicateSlot[3].v10Slot.value = '1';
  assert.deepEqual(run(input(duplicateSlot)), { operations: [] });
  const duplicateId = group(2); duplicateId[3].id = duplicateId[0].id;
  assert.deepEqual(run(input(duplicateId)), { operations: [] });
});

test('quantity edits fail closed rather than leave extra free units', () => {
  for (const quantity of [0,2,10,-1,1.5,'1']) {
    const lines = group(2); lines[3].quantity = quantity;
    assert.deepEqual(run(input(lines)), { operations: [] });
  }
});

test('missing, mixed, out-of-range and noncanonical tiers are rejected', () => {
  for (const tier of [undefined,'0','4','2.0',' 2','02',2,'3']) {
    const lines = group(2); lines[2].v10Tier = tier === undefined ? null : { value: tier };
    assert.deepEqual(run(input(lines)), { operations: [] });
  }
});

test('missing, negative, out-of-range and noncanonical slots are rejected', () => {
  for (const slot of [undefined,'-1','6','4','2.0','02',' 2','NaN',2]) {
    const lines = group(2); lines[2].v10Slot = slot === undefined ? null : { value: slot };
    assert.deepEqual(run(input(lines)), { operations: [] });
  }
});

test('malformed or absent group properties never fall through to the old B2G1 offer', () => {
  for (const name of [undefined,'',' ','<group>','a'.repeat(129)]) {
    const lines = group(3); lines.forEach(l => { l.v10Bundle = name === undefined ? null : { value: name }; });
    assert.deepEqual(run(input(lines)), { operations: [] });
  }
});

test('client-supplied prices, free flags and target totals are ignored', () => {
  const lines = group(2), expected = run(input(lines));
  lines.forEach(l => { l.price = '0'; l.targetTotal = '0.01'; l.free = true; l.properties = { _clx_v10_total: '1', _free: 'true' }; });
  assert.deepEqual(run(input(lines)), expected);
});

test('unexpected base prices, nonfinite money and inconsistent currency fail closed', () => {
  for (const amount of ['49.95','0','NaN','Infinity','-1','64.96']) {
    const lines = group(2); lines[0].cost.amountPerQuantity.amount = amount;
    assert.deepEqual(run(input(lines)), { operations: [] });
  }
  const lines = group(2); lines[1].cost.amountPerQuantity.currencyCode = 'EUR';
  assert.deepEqual(run(input(lines)), { operations: [] });
});

test('wrong product cannot be used to complete a V10 bundle', () => {
  const lines = group(2); lines[3].merchandise.product.id = 'gid://shopify/Product/imposter';
  lines[3].merchandise.product.inOfferCollection = false;
  assert.deepEqual(run(input(lines)), { operations: [] });
});

test('V10 properties on another product do not change that product legacy behavior', () => {
  const line = legacy('other',3,'49.95');
  const plain = run(input([line]));
  Object.assign(line, { v10Bundle: { value: 'forged' }, v10Tier: { value: '1' }, v10Slot: { value: '1' } });
  assert.deepEqual(run(input([line])), plain);
});

test('an invalid group does not disable another complete group', () => {
  const good = group(1, 'good'), bad = group(2, 'bad').slice(1);
  assert.deepEqual(run(input([...good,...bad])), run(input(good)));
});

test('valid V10, existing mixmatch and legacy B2G1 operate independently', () => {
  const v10 = group(2), old = legacy('jeans',3,'59.95','jean');
  const mixed = [legacy('mixA',3,'49.95','8007036370995','mix'),legacy('mixB',2,'29.95','7846886309939','mix')];
  const output = run(input([...v10,old,...mixed]));
  assert.deepEqual(candidates(output), [...candidates(run(input(v10))), ...candidates(oldRun(input([old,...mixed])))]);
});

test('all non-V10 input preserves the previous composed Function exactly', () => {
  for (let quantity = 1; quantity <= 10; quantity++) {
    const data = input([legacy('a',quantity,'49.95','8007036370995','mix'),legacy('b',quantity,'29.95','7846886309939','mix'),legacy('c',quantity,'59.95','jean')]);
    assert.deepEqual(run(data), oldRun(data));
  }
});

test('EUR presentment rate preserves exact converted total and free slots', () => {
  const lines = group(2,'euro','58.46','EUR');
  assert.deepEqual(charges(lines, run(input(lines,'0.9'))), [4498,0,4498,0]);
});

test('zero-decimal presentment allocates whole yen, not fractional yen', () => {
  const lines = group(2,'yen','9743','JPY');
  assert.deepEqual(charges(lines, run(input(lines,'150')),1), [7497,0,7496,0]);
  assert.ok(candidates(run(input(lines,'150'))).every(c => !c.value.fixedAmount.amount.includes('.')));
});

test('three-decimal presentment preserves the smallest currency unit', () => {
  const lines = group(2,'kuwait','19.940','KWD');
  assert.deepEqual(charges(lines, run(input(lines,'0.307')),1000), [15343,0,15342,0]);
});

test('missing or invalid conversion rates disable only V10, preserving old rules', () => {
  for (const rate of [undefined,null,'0','-1','NaN','Infinity']) {
    const old = legacy('old',3,'49.95'), data = input([...group(2),old],rate);
    if (rate === undefined) delete data.presentmentCurrencyRate;
    assert.deepEqual(run(data), oldRun(input([old])));
  }
});

test('currency and merchandise type must be valid', () => {
  const a = group(2); delete a[0].cost.amountPerQuantity.currencyCode;
  const b = group(2); b[0].merchandise.__typename = 'CustomProduct';
  assert.deepEqual(run(input(a)), { operations: [] });
  assert.deepEqual(run(input(b)), { operations: [] });
});

test('an invocation without PRODUCT discounts is inert', () => {
  const data = input(group(3)); data.discount.discountClasses = ['ORDER'];
  assert.deepEqual(run(data), { operations: [] });
});
