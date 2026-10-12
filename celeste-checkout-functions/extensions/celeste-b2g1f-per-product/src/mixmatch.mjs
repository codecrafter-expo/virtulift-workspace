// Staged successor logic: run before the existing per-product discount, passing
// remainingLines to that rule. No discount or app version is activated here.
//
// The free-item arithmetic lives in free_allocator.mjs, shared with the PDP widget, so the
// previewed price and the charged price cannot drift apart. This file keeps only what is
// specific to the Function: reading the cart, deciding what is eligible, grouping bundles, and
// shaping Shopify's discount candidates.
import {allocateFree, offerLabel} from './free_allocator.mjs';

export const eligible = new Set(['8007036370995','7846886309939','7846886277171'].map(id=>'gid://shopify/Product/'+id));
export function mixmatch(input) {
  const buckets=new Map(), remainingLines=[];
  for(const line of input.cart?.lines||[]) {
    const group=line.bundle?.value;
    const product=line.merchandise?.product?.id;
    if(!group || !eligible.has(product) || line.merchandise?.__typename!=='ProductVariant') {remainingLines.push(line);continue;}
    const qty=Number(line.quantity), cents=Math.round(Number(line.cost?.amountPerQuantity?.amount)*100);
    if(!Number.isInteger(qty)||qty<=0||!Number.isFinite(cents)||cents<0)continue;
    const b=buckets.get(group)||[];b.push({id:line.id,qty,cents});buckets.set(group,b);
  }
  const candidates=[];
  if(!input.discount?.discountClasses?.includes('PRODUCT'))return {candidates,remainingLines};
  for(const lines of buckets.values()) {
    const {quantity,freeUnits}=allocateFree(lines);
    const message=offerLabel(quantity);
    for(const unit of freeUnits) {
      candidates.push({message,targets:[{cartLine:{id:unit.id,quantity:unit.qty}}],value:{fixedAmount:{amount:(unit.cents/100).toFixed(2),appliesToEachItem:true}}});
    }
  }
  return {candidates,remainingLines};
}
