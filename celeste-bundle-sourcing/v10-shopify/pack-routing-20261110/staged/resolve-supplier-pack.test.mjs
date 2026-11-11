import assert from 'node:assert/strict';
import test from 'node:test';
import {resolveSupplierPack, DISABLED_PACK_CATALOG} from './resolve-supplier-pack.mjs';

// Synthetic test identifiers only; no real Shopify variant or source mapping.
const prices = [6495, 11495, 15995];
function fixture(tier = 1) {
  const colours = ['Black', 'Navy', 'Grey', 'Wine', 'Brown', 'Green'].slice(0, tier * 2);
  const row = {presetId: `test-${tier}`, label: 'Test pack', tier, garments: tier * 2,
    storeColours: colours, mappedToAutoDS: true,
    supplier: {name: 'Amazon US', region: 'US', size: 'Small-Medium', length: 'Supplier standard',
      quantity: 1, childAsin: 'B000000001', childVerified: true},
    shopify: {productId: '101', variantId: '102', sku: `TEST-P${tier * 2}`, available: true,
      ordinaryPack: true, discountIsolationVerified: true, currency: 'USD', priceCents: prices[tier - 1]}};
  row.presentation={v:1,size:row.supplier.size,length:'',pairs:colours.map(colour=>({colour,image:'https://cdn.shopify.com/test.png'}))};
  return {row, catalog: {schemaVersion: 1, enabled: true, rows: [row]},
    selection: {presetId: row.presetId, tier, colours: [...colours], supplierSize: 'Small-Medium',
      supplierLength: 'Supplier standard', currency: 'USD', attemptId: 'test-attempt-123'}};
}
function run(f) { return resolveSupplierPack(f.selection, f.catalog); }

for (const tier of [1, 2, 3]) test(`${tier * 2}-pack gives one ordinary item at the full tier price`, () => {
  const f = fixture(tier), result = run(f);
  assert.equal(result.ok, true);
  assert.equal(result.item.quantity, 1);
  assert.equal(result.expectedTotalCents, prices[tier - 1]);
  assert.equal(result.route.garments, tier * 2);
  assert.equal(result.route.supplierQuantity, 1);
  assert.ok(!Object.keys(result.item.properties).some(key => key.startsWith('_clx_v10_') || key.startsWith('_sb_')));
});
test('disabled production catalog never resolves', () => {
  assert.equal(resolveSupplierPack(fixture().selection, DISABLED_PACK_CATALOG).code, 'NOT_READY');
});
test('preset selection is mandatory; no custom/singles fallback', () => {
  const f = fixture(); delete f.selection.presetId;
  assert.equal(run(f).code, 'PRESET_REQUIRED');
});
test('multiset matching permits reordered contents without changing the pack', () => {
  const f = fixture(3); f.selection.colours.reverse();
  assert.equal(run(f).ok, true);
});
test('repeated-colour counts are preserved', () => {
  const f = fixture(2); f.row.storeColours = ['Black', 'Black', 'Navy', 'Navy'];
  f.selection.colours = ['Navy', 'Black', 'Navy', 'Black'];
  f.row.presentation.pairs=f.row.storeColours.map(colour=>({colour,image:'https://cdn.shopify.com/test.png'}));
  assert.equal(run(f).ok, true);
  f.selection.colours = ['Black', 'Black', 'Black', 'Navy'];
  assert.equal(run(f).code, 'CONTENTS_MISMATCH');
});

test('one pack carries enough view metadata for the existing paid/free cart rows',()=>{
  const f=fixture(3),result=run(f),view=JSON.parse(result.item.properties._clx_pack_view);
  assert.equal(view.pairs.length,6);assert.equal(view.size,'Small-Medium');
  assert.deepEqual(view.pairs.map(p=>p.colour),f.row.storeColours);
  assert.equal(result.item.quantity,1);
});
test('missing or inconsistent cart presentation never falls back to a generic pack card',()=>{
  const f=fixture();delete f.row.presentation;
  assert.equal(run(f).code,'PRESENTATION_INCOMPLETE');
  const g=fixture();g.row.presentation.pairs[0].colour='Other';
  assert.equal(run(g).code,'PRESENTATION_INCOMPLETE');
});
test('stale preset and wrong garment count cannot route', () => {
  const f = fixture(); f.selection.colours[1] = 'Brown';
  assert.equal(run(f).code, 'CONTENTS_MISMATCH');
  f.selection.colours = [...f.row.storeColours]; f.row.garments = 6;
  assert.equal(run(f).code, 'CONTENTS_MISMATCH');
});
test('even matching colour arrays must contain exactly the physical pack count', () => {
  for (const count of [0, 1, 3, 5, 6]) {
    const f = fixture(2);
    f.row.storeColours = Array(count).fill('Black');
    f.selection.colours = Array(count).fill('Black');
    assert.equal(run(f).code, 'CONTENTS_MISMATCH');
  }
});
test('S and M never implicitly resolve to Small-Medium', () => {
  for (const size of ['S', 'M', 'Small', 'Medium']) {
    const f = fixture(); f.selection.supplierSize = size;
    assert.equal(run(f).code, 'FIT_UNAVAILABLE');
  }
});
test('7/8 and Full Length never implicitly resolve to unspecified supplier length', () => {
  for (const length of ['7/8 Length', 'Full Length']) {
    const f = fixture(); f.selection.supplierLength = length;
    assert.equal(run(f).code, 'FIT_UNAVAILABLE');
  }
});
test('an installed AutoDS mapping is required', () => {
  for (const value of [false, undefined, 'true']) {
    const f = fixture(); f.row.mappedToAutoDS = value;
    assert.equal(run(f).code, 'MAPPING_INCOMPLETE');
  }
});
test('ambiguous source rows are rejected', () => {
  const f = fixture(); f.catalog.rows.push(structuredClone(f.row));
  assert.equal(run(f).code, 'AMBIGUOUS_ROUTE');
});
test('exact child and one supplier unit are required', () => {
  for (const patch of [{quantity: 6}, {childAsin: ''}, {childVerified: false}, {region: 'UK'}]) {
    const f = fixture(); Object.assign(f.row.supplier, patch);
    assert.equal(run(f).code, 'SOURCE_INVALID');
  }
});
test('supplier research timestamps do not cause an arbitrary storefront expiry', () => {
  const f = fixture();
  f.row.stock = {available: false, checkedAt: '2020-01-01T00:00:00Z', validUntil: '2020-01-02T00:00:00Z'};
  assert.equal(run(f).ok, true);
});
test('wrong-price or converted currency catalog cannot supply the route', () => {
  for (const patch of [{priceCents: 1}, {priceCents: '6495'}, {currency: 'CAD'}]) {
    const f = fixture(); Object.assign(f.row.shopify, patch);
    assert.equal(run(f).code, 'PRICE_MISMATCH');
  }
});
test('missing, unsafe or existing component-product IDs do not route', () => {
  for (const patch of [{variantId: ''}, {variantId: '9007199254740992'}, {productId: '8057659490355'},
    {ordinaryPack: false}, {available: false}, {discountIsolationVerified: false}]) {
    const f = fixture(); Object.assign(f.row.shopify, patch);
    assert.equal(run(f).code, 'VARIANT_UNAVAILABLE');
  }
});
test('no option or unsupported currency is not silently defaulted', () => {
  const f = fixture(); f.selection.supplierSize = '';
  assert.equal(run(f).code, 'SIZE_REQUIRED');
  f.selection.supplierSize = 'Small-Medium'; f.selection.supplierLength = '';
  assert.equal(run(f).code, 'LENGTH_REQUIRED');
  f.selection.supplierLength = 'Supplier standard'; f.selection.currency = 'CAD';
  assert.equal(run(f).code, 'CURRENCY_UNSUPPORTED');
});
test('resolver does not mutate catalog or selection', () => {
  const f = fixture(3), original = structuredClone(f);
  run(f);
  assert.deepEqual(f, original);
});
