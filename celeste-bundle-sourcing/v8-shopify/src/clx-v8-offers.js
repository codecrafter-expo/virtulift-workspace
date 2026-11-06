(function(){
 'use strict';
 const prices=[6495,11495,15995];
 const membershipFee=1495;
 function firstBilling(at){
  const parts=new Intl.DateTimeFormat('en-US',{timeZone:'America/New_York',year:'numeric',month:'numeric',day:'numeric'}).formatToParts(at);
  const get=k=>+parts.find(p=>p.type===k).value;
  const trialEnd=new Date(Date.UTC(get('year'),get('month')-1,get('day')+14));
  let bill=new Date(Date.UTC(trialEnd.getUTCFullYear(),trialEnd.getUTCMonth(),6));
  if(bill<trialEnd)bill=new Date(Date.UTC(trialEnd.getUTCFullYear(),trialEnd.getUTCMonth()+1,6));
  return {firstBillingDate:bill.toISOString().slice(0,10),firstBillingLabel:new Intl.DateTimeFormat('en-US',{timeZone:'UTC',month:'short',day:'numeric',year:'numeric'}).format(bill)};
 }
 function pricing(n,member=false,at=new Date()){const base=prices[n-1],subtotal=member?Math.round(base*85/100):base;return {member,base,subtotal,discount:base-subtotal,membershipFee:0,recurringFee:member?membershipFee:0,today:subtotal,credit:member?Math.round(subtotal*15/100):0,...firstBilling(at)};}
 const proposedUnitValue=6495;
 const money=c=>'$'+(c/100).toFixed(2).replace(/\.00$/,'');
 const esc=s=>String(s).replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
 const lock='<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M7 10V8a5 5 0 0 1 10 0v3" fill="none" stroke="currentColor" stroke-width="2.5"/><rect x="4" y="9" width="16" height="13" rx="3" fill="currentColor"/><circle cx="12" cy="14" r="1.5" fill="white"/><path d="M12 15v3" stroke="white" stroke-width="1.5"/></svg>';
 const shipping='<svg class="v8-shipping-icon" viewBox="0 0 96 72" aria-hidden="true"><path d="M7 53h82V14H37v13H21L7 45Z" fill="currentColor" stroke="#e1e7dc" stroke-width="3" stroke-linejoin="round"/><path d="M15 42h18V31H23Z" fill="white"/><path d="M3 34h9M1 42h7" stroke="currentColor" stroke-width="2" stroke-linecap="round"/><circle cx="24" cy="54" r="8" fill="currentColor" stroke="white" stroke-width="3"/><circle cx="73" cy="54" r="8" fill="currentColor" stroke="white" stroke-width="3"/><text x="62" y="32" text-anchor="middle" fill="white" font-family="Arial,sans-serif" font-size="13" font-weight="700">FREE</text><text x="62" y="43" text-anchor="middle" fill="white" font-family="Arial,sans-serif" font-size="8" font-weight="700">SHIPPING</text></svg>';
 window.CelesteV8={
  pricing,
  mount({root,section,setTier,choose,getColour,variants}){
   const host=section.querySelector('[data-v8-offers]');if(!host||host.dataset.ready)return;host.dataset.ready='1';
   const image=esc(host.dataset.cutout);let selected=2,picker=null,member=false;
   if(window.CelesteV8Gallery)window.CelesteV8Gallery.mount(section);
   const stack=n=>`<span class="v8-stack" style="--n:${n}">${Array.from({length:n},(_,i)=>`<img src="${image}" alt="" style="--i:${i}" width="32" height="56">`).join('')}</span>`;
   const group=n=>`<span class="v8-item-group">${stack(n)}</span>`;
   const freeRow=n=>`<span class="v8-detail-row"><span class="v8-check" aria-hidden="true">&#10003;</span><span><b>${n} FREE leggings <span class="v8-inline-value">(${money(proposedUnitValue*n)} value)</span></b><small>Choose a colour for every pair.</small></span></span>`;
   const details=n=>n<3?freeRow(n):`<span class="v8-included"><span class="v8-check-circle" aria-hidden="true">&#10003;</span><b>${n} UltraSculpt leggings</b></span>
     <span class="v8-gift-divider">PLUS FREE GIFTS</span>
     ${freeRow(n)}
     <span class="v8-detail-row"><span class="v8-check" aria-hidden="true">&#10003;</span><b>FREE standard shipping</b></span>`;
   host.querySelector('[data-v8-tiers]').innerHTML=[1,2,3].map(n=>`<button type="button" class="v8-tier" data-v8-tier="${n}" aria-pressed="${n===2}" aria-expanded="${n===2}" aria-controls="v8-details-${n}-${esc(root.dataset.sectionId)}">
     ${n>1?`<span class="v8-badge">${n===2?'Most Popular':'Best Value'}</span>`:''}
     <span class="v8-tier-top"><span class="v8-products" aria-hidden="true">${group(n)}<span class="v8-plus">+</span>${group(n)}</span>
     <span class="v8-copy"><b>Buy ${n}, Get ${n} FREE</b><span>${money(prices[n-1]/(n*2))} per pair</span></span>
     <span class="v8-price"><b>${money(prices[n-1])}</b><del aria-label="Bundle value at $64.95 per pair">${money(proposedUnitValue*n*2)}</del></span></span>
     <span class="v8-details" id="v8-details-${n}-${esc(root.dataset.sectionId)}" ${n===2?'':'hidden'}>${details(n)}</span>
     </button>`).join('');
   function updatePricing(){
    host.querySelectorAll('[data-v8-tier]').forEach(b=>{const n=+b.dataset.v8Tier,p=pricing(n,member);b.querySelector('.v8-copy > span').textContent=money(p.subtotal/(n*2))+' per pair';b.querySelector('.v8-price b').textContent=money(p.subtotal);});
    host.querySelector('[data-v8-price]').textContent=money(pricing(selected,member).subtotal);
    const note=host.querySelector('[data-v8-member-note]');if(note){note.hidden=!member;note.textContent='Celeste Circle price · Membership $0 today';}
   }
   section.addEventListener('v8:membership-change',e=>{member=e.detail.selected;updatePricing();});
   function render(n){
    selected=n;setTier(n);
    host.querySelectorAll('[data-v8-tier]').forEach(b=>{const active=+b.dataset.v8Tier===n;b.classList.toggle('is-selected',active);b.setAttribute('aria-pressed',String(active));b.setAttribute('aria-expanded',String(active&&n>1));b.querySelector('.v8-details').hidden=!active||n===1;});
    host.querySelector('[data-v8-price]').textContent=money(prices[n-1]);
    host.querySelector('[data-v8-compare]').textContent=money(proposedUnitValue*n*2);
    host.querySelector('[data-v8-compare]').hidden=false;
    host.querySelector('[data-v8-save]').textContent=`${n} FREE ${n===1?'pair':'pairs'}`;
    const shippingGift=`<div class="v8-gift v8-shipping" aria-label="Free standard shipping included with every offer, zero dollars"><div class="v8-gift-content">${shipping}<span class="v8-gift-value">$0.00</span><b>FREE Shipping</b></div></div>`;
    const freePairs=[1,2,3].map(i=>`<div class="v8-gift ${i>n?'is-locked':''}" aria-label="Free leggings pair ${i}, proposed value ${money(proposedUnitValue)}, ${i>n?'locked, unlock with Buy '+i:'included'}"><div class="v8-gift-content" ${i>n?'aria-hidden="true"':''}><img src="${image}" alt="" width="64" height="64"><del class="v8-gift-value" aria-label="Proposed pair value">${money(proposedUnitValue)}</del><b>FREE Pair ${i}</b></div>${i>n?`<div class="v8-lock" aria-hidden="true">${lock}<span>Locked</span></div>`:''}</div>`);
    host.querySelector('[data-v8-gifts]').innerHTML=[shippingGift,...freePairs].join('<span class="v8-gift-plus" aria-hidden="true">+</span>');
    root.querySelectorAll('[data-v8-group]').forEach((step,i)=>{const g=+step.dataset.v8Group;step.hidden=g>n;step.querySelector('.clx-pair__num').textContent=i+1;step.querySelector('.clx-pair__labtext').textContent=i%2?(n===1?'Free pair':`Free pair ${g}`):(n===1?'Colour':`Pair ${g}`);});
    root.querySelector('.clx-pair__offer b').textContent=`BUY ${n}, GET ${n} FREE`;
    root.querySelector('.clx-pair__prompt > span:last-child').textContent=n===1?'Choose a colour for each pair — your second pair is free.':`Choose a colour for each pair — ${n} pairs are free.`;
    if(picker)picker.setTier(n);
    updatePricing();
    requestAnimationFrame(()=>window.dispatchEvent(new Event('resize')));
   }
   host.addEventListener('click',e=>{const b=e.target.closest('[data-v8-tier]');if(b)render(+b.dataset.v8Tier);});
   render(selected);
   if(window.CelesteV8Packs)picker=section.__v8Packs=window.CelesteV8Packs.mount({root,section,variants,choose,getColour});
  },
  review(section,pairs,n){
   let dialog=section.querySelector('.v8-review');
   if(!dialog){dialog=document.createElement('dialog');dialog.className='v8-review';section.appendChild(dialog);}
   const hasSize=!!section.querySelector('.pdp-option-selector.active[data-option-position="3"]');
   const p=pricing(n,section.__v8Packs?.getState().membershipSelected??false);
   dialog.innerHTML=`<button type="button" class="v8-close" aria-label="Close bundle review">×</button><h2>Your ${n*2}-pair bundle</h2><p>${pairs.map(p=>`${p.role.startsWith('free')?'FREE':'Paid'} pair ${p.role.match(/\d/)?.[0]||1}: ${esc(p.colour)}${(p.size||hasSize)&&p.variant?' · '+esc(p.variant.option2)+' · '+esc(p.variant.option3):' · Select size'}`).join('<br>')}</p><p>${p.member?'Celeste Circle bundle price':'Bundle price'}: <b>${money(p.subtotal)}</b>${p.member?`<br>Celeste Circle membership: <b>$0 today</b><br><b>Subtotal today: ${money(p.today)}</b><br>At least 14 days free. First charge: ${p.firstBillingLabel}.<br>Then $14.95/month on the 6th, credited 1:1 as $14.95 store credit. Cancel anytime.<br>Earn ${money(p.credit)} in additional store credit on this discounted leggings subtotal; credit is not deducted today.`:''}</p><p>This is a draft preview. Nothing has been added to your bag and no membership has been started. Shopify bundle pricing, trial billing and store credit must be connected and validated before launch.</p>`;
   dialog.querySelector('button').onclick=()=>dialog.close();dialog.showModal();
  }
 };
})();
