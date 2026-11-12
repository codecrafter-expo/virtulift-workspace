// Staged successor logic: run before the existing per-product discount, passing
// remainingLines to that rule. No discount or app version is activated here.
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
    const quantity=lines.reduce((s,l)=>s+l.qty,0);
    // Complete five-item offers first, then a three-item offer from the remainder.
    let free=Math.floor(quantity/5)*2+Math.floor((quantity%5)/3);
    lines.sort((a,b)=>a.cents-b.cents || a.id.localeCompare(b.id));
    for(const line of lines) {
      if(!free)break;
      const take=Math.min(free,line.qty);free-=take;
      if(line.cents===0)continue;
      candidates.push({message:quantity>=5?'Buy 3, Get 2 Free':'Buy 2, Get 1 Free',targets:[{cartLine:{id:line.id,quantity:take}}],value:{fixedAmount:{amount:(line.cents/100).toFixed(2),appliesToEachItem:true}}});
    }
  }
  return {candidates,remainingLines};
}
