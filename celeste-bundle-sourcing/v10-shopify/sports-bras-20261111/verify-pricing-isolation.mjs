// Read-only fixture replay against existing local source; not remote checkout proof.
import assert from 'node:assert/strict';
import {writeFileSync} from 'node:fs';
import {cartLinesDiscountsGenerateRun as run} from '../../../celeste-checkout-functions/extensions/celeste-b2g1f-per-product/src/run.mjs';

const product='gid://shopify/Product/NEW_FIXED_SPORTS_BRA_PACK';
const pack=(quantity=1,inOfferCollection=false)=>({id:'gid://shopify/CartLine/pack',quantity,
  merchandise:{__typename:'ProductVariant',product:{id:product,inOfferCollection}},
  cost:{amountPerQuantity:{amount:'39.95',currencyCode:'USD'}}});
const input=lines=>({presentmentCurrencyRate:'1',discount:{discountClasses:['PRODUCT']},cart:{lines}});
const cases=[];
for(const quantity of [1,2,3,6]){
  assert.deepEqual(run(input([pack(quantity)])),{operations:[]});
  cases.push({name:`${quantity} pack units outside offer collection`,passed:true});
}
const dangerous=run(input([pack(3,true)]));
assert.equal(dangerous.operations[0].productDiscountsAdd.candidates[0].value.fixedAmount.amount,'39.95');
cases.push({name:'negative control: accidental offer membership would free a whole third pack',passed:true});
for(let tier=1;tier<=3;tier++){
  const legs=Array.from({length:tier*2},(_,slot)=>({id:`gid://shopify/CartLine/leg${slot}`,quantity:1,
    v10Bundle:{value:'fixture'},v10Tier:{value:String(tier)},v10Slot:{value:String(slot)},
    cost:{amountPerQuantity:{amount:'64.95',currencyCode:'USD'}},
    merchandise:{__typename:'ProductVariant',product:{id:'gid://shopify/Product/8057659490355',inOfferCollection:true}}}));
  const result=run(input([...legs,pack()]));
  const reductions=result.operations.flatMap(x=>x.productDiscountsAdd.candidates);
  assert(reductions.every(x=>x.targets.every(t=>t.cartLine.id!=='gid://shopify/CartLine/pack')));
  const total=tier*2*6495+3995-reductions.reduce((s,c)=>s+Math.round(Number(c.value.fixedAmount.amount)*100),0);
  assert.equal(total,[10490,15490,19990][tier-1]);
  cases.push({name:`V10 tier${tier} plus one pack`,totalCents:total,passed:true});
}
const report={mode:'local source fixture replay only',mutations:false,cases,passed:true};
writeFileSync(new URL('pricing-isolation-results.json',import.meta.url),JSON.stringify(report,null,2)+'\n');
console.log(`${cases.length} isolation checks passed; no remote changes.`);
