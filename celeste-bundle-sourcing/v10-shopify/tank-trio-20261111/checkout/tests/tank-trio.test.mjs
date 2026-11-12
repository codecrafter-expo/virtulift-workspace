import {test} from 'node:test';
import assert from 'node:assert/strict';
import {tankTrio} from '../src/tank-trio.mjs';
import {cartLinesDiscountsGenerateRun as run} from '../src/run.mjs';
import {cartLinesDiscountsGenerateRun as baseline} from '../../../../../celeste-checkout-functions/extensions/celeste-b2g1f-per-product/src/run.mjs';
import {V10_PRODUCT} from '../src/v10-bundles.mjs';

const ID = 'gid://shopify/Product/999123';
const variant = n => 'gid://shopify/ProductVariant/' + n;
const cfg = {productId: ID, baseUsdCents: 3995, variants: {
  [variant(1001)]: {color: 'Black', size: 'M'},
  [variant(1002)]: {color: 'Carbon', size: 'M'},
  [variant(1003)]: {color: 'Evening Red', size: 'M'},
  [variant(1004)]: {color: 'Black', size: 'S'},
}};
const input = (lines, rate = '1') => ({presentmentCurrencyRate: rate, discount: {discountClasses: ['PRODUCT']}, cart: {lines}});
function group(name = 'tank-test', amount = '39.95', currencyCode = 'USD') {
  return [1,2,3].map(slot => ({
    id: `${name}-${slot}`, quantity: 1, tankTrio: {value: name}, tankSlot: {value: String(slot)},
    cost: {amountPerQuantity: {amount, currencyCode}},
    merchandise: {__typename: 'ProductVariant', id: variant(1000 + slot), product: {id: ID, inOfferCollection: true}},
  }));
}
const candidates = result => result.operations.flatMap(op => op.productDiscountsAdd?.candidates || []);
function charges(lines, result, factor = 100) {
  const due = new Map(lines.map(l => [l.id, Math.round(Number(l.cost.amountPerQuantity.amount) * factor) * l.quantity]));
  for (const c of candidates(result)) for (const t of c.targets) {
    due.set(t.cartLine.id, due.get(t.cartLine.id) - Math.round(Number(c.value.fixedAmount.amount) * factor) * t.cartLine.quantity);
  }
  return [...due.values()];
}
const assertNoDiscount = lines => {
  const isolated = tankTrio(input(lines), cfg);
  assert.deepEqual(isolated.candidates, []);
  assert.deepEqual(run(input(lines), cfg), {operations: []});
};

test('valid trio charges 39.95 for slot 1 and zero for slots 2 and 3', () => {
  const lines = group(), result = run(input(lines), cfg);
  assert.deepEqual(charges(lines, result), [3995, 0, 0]);
  assert.deepEqual(candidates(result).map(c => c.targets[0].cartLine.id), ['tank-test-2','tank-test-3']);
  assert.ok(candidates(result).every(c => c.message === 'Buy 1, Get 2 Free' && c.value.fixedAmount.appliesToEachItem === true));
  assert.equal(result.operations[0].productDiscountsAdd.selectionStrategy, 'ALL');
});
test('all-black identical variants work as three explicit slots', () => {
  const lines = group(); lines.forEach(l => l.merchandise.id = variant(1001));
  assert.deepEqual(charges(lines, run(input(lines), cfg)), [3995,0,0]);
});
test('line order cannot change which slot is paid', () => {
  const [a,b,c] = group(), result = run(input([c,a,b]), cfg);
  assert.deepEqual(charges([c,a,b], result), [0,3995,0]);
});
test('multiple complete tank groups each get the offer', () => {
  const lines = [...group('a'), ...group('b')];
  assert.deepEqual(charges(lines, run(input(lines), cfg)), [3995,0,0,3995,0,0]);
});
test('incomplete groups never pool', () => assertNoDiscount([...group('a').slice(0,2),group('b')[2]]));
test('removing any tank invalidates the incomplete offer', () => {
  for (let removed=0; removed<3; removed++) assertNoDiscount(group().filter((_,i)=>i!==removed));
});
test('four items do not create an unadvertised offer', () => {
  const lines = group(); lines.push({...lines[0], id: 'extra'}); assertNoDiscount(lines);
});
test('duplicate slots or line IDs are rejected', () => {
  const duplicateSlot = group(); duplicateSlot[2].tankSlot.value='2'; assertNoDiscount(duplicateSlot);
  const duplicateId = group(); duplicateId[2].id=duplicateId[1].id; assertNoDiscount(duplicateId);
});
test('noncanonical slots are rejected', () => {
  for (const value of ['0','4','01',' 1',1,null]) {
    const lines=group(); lines[0].tankSlot.value=value; assertNoDiscount(lines);
  }
});
test('quantity edits are rejected, not converted into free extra units', () => {
  for (const quantity of [0,2,-1,1.5,'1']) {
    const lines=group(); lines[0].quantity=quantity; assertNoDiscount(lines);
  }
});
test('wrong, empty or absent group attributes are rejected', () => {
  for (const value of ['',null,123,'not valid','a'.repeat(129)]) {
    const lines=group(); lines.forEach(l=>l.tankTrio.value=value); assertNoDiscount(lines);
  }
});
test('all malformed clone lines remain excluded from legacy B2G1', () => {
  const lines=group(); lines.forEach(l=>delete l.tankTrio);
  assert.equal(tankTrio(input(lines),cfg).remainingLines.length,0);
  assertNoDiscount(lines);
});
test('unknown clone variants fail closed', () => {
  const lines=group(); lines[2].merchandise.id=variant(9999); assertNoDiscount(lines);
});
test('sizes are checked using trusted variant catalog, not client attributes', () => {
  const lines=group(); lines[2].merchandise.id=variant(1004); lines[2].size={value:'M'};
  assertNoDiscount(lines);
});
test('a malformed trusted variant record fails closed', () => {
  const invalid={...cfg,variants:{...cfg.variants,[variant(1002)]:{color:'Carbon',size:''}}};
  assert.deepEqual(run(input(group()),invalid),{operations:[]});
});
test('original $19.95 tank product cannot receive the trio discount by spoofed properties', () => {
  const lines=group('original','19.95');
  lines.forEach(l=>l.merchandise.product.id='gid://shopify/Product/7847446249523');
  assert.deepEqual(tankTrio(input(lines),cfg).candidates,[]);
  assert.deepEqual(run(input(lines),cfg),baseline(input(lines)));
});
test('non-variant merchandise is rejected', () => {
  const lines=group(); lines[2].merchandise.__typename='CustomProduct'; assertNoDiscount(lines);
});
test('changed prices cannot earn incorrectly advertised totals', () => {
  for(const amount of ['19.95','39.94','39.96','0','NaN','Infinity']) {
    const lines=group(); lines[0].cost.amountPerQuantity.amount=amount; assertNoDiscount(lines);
  }
});
test('client-supplied due/free-price properties never set the charge', () => {
  const lines=group(); lines.forEach(l=>{l.requestedPrice={value:'0'};l.free={value:'1'};});
  assert.deepEqual(charges(lines,run(input(lines),cfg)),[3995,0,0]);
});
test('invalid rates and mixed currencies fail closed', () => {
  for (const rate of [undefined,'','0','-1','NaN','Infinity']) {
    const data=input(group()); data.presentmentCurrencyRate=rate;
    assert.deepEqual(run(data,cfg),{operations:[]});
  }
  const lines=group(); lines[2].cost.amountPerQuantity.currencyCode='EUR'; assertNoDiscount(lines);
});
test('presentment conversion preserves one paid and two free at all supported precision classes', () => {
  for (const [amount,currency,rate,factor,total] of [['35.96','EUR','0.9',100,3596],['5993','JPY','150',1,5993],['12.305','KWD','0.308',1000,12305]]) {
    const lines=group('converted',amount,currency);
    assert.deepEqual(charges(lines,run(input(lines,rate),cfg),factor),[total,0,0]);
  }
});
test('wrong discount class does nothing', () => {
  const data=input(group()); data.discount.discountClasses=['ORDER'];
  assert.deepEqual(run(data,cfg),{operations:[]});
});
test('placeholder product config is inert and passes all lines to existing rules', () => {
  const data=input(group());
  assert.deepEqual(run(data,{...cfg,productId:null}),baseline(data));
  assert.deepEqual(run(data,{...cfg,productId:'REPLACE_ME'}),baseline(data));
});
test('wrong configured price cannot activate a different-priced offer', () => {
  assert.deepEqual(run(input(group()),{...cfg,baseUsdCents:1995}),{operations:[]});
});
test('V10 and tank totals coexist without pooling, unchanged V10 allocations', () => {
  for (const [tier,total] of [[1,6495],[2,11495],[3,15995]]) {
    const leggings=Array.from({length:tier*2},(_,slot)=>({
      id:`legging-${slot}`,quantity:1,v10Bundle:{value:'v10-a'},v10Tier:{value:String(tier)},v10Slot:{value:String(slot)},
      cost:{amountPerQuantity:{amount:'64.95',currencyCode:'USD'}},
      merchandise:{__typename:'ProductVariant',product:{id:V10_PRODUCT,inOfferCollection:true}},
    }));
    const lines=[...leggings,...group()];
    assert.equal(charges(lines,run(input(lines),cfg)).reduce((a,b)=>a+b,0),total+3995);
    const v10Only=candidates(run(input(lines),cfg)).filter(c=>c.message!=='Buy 1, Get 2 Free');
    assert.deepEqual(v10Only,candidates(baseline(input(leggings))));
  }
});
test('removing leggings alone does not unexpectedly reprice a complete tank trio', () => {
  assert.deepEqual(charges(group(),run(input(group()),cfg)),[3995,0,0]);
});
test('legacy per-product and mix-match behavior is replayed byte-for-byte unchanged', () => {
  const legacy=(id,qty,product,marker=null)=>({id,quantity:qty,bundle:marker?{value:marker}:null,
    cost:{amountPerQuantity:{amount:'19.95',currencyCode:'USD'}},
    merchandise:{__typename:'ProductVariant',product:{id:'gid://shopify/Product/'+product,inOfferCollection:true}}});
  for(let a=1;a<=9;a++) for(let b=1;b<=9;b++) {
    const data=input([legacy('a',a,'7847446249523'),legacy('b',b,'other')]);
    assert.deepEqual(run(data,cfg),baseline(data));
    const mix=input([legacy('a',a,'8007036370995','mix1'),legacy('b',b,'7846886309939','mix1')]);
    assert.deepEqual(run(mix,cfg),baseline(mix));
  }
});
