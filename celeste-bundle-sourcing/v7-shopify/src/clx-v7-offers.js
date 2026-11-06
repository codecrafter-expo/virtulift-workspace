(function(){
 'use strict';
 const prices=[6495,11995,16995];
 const proposedUnitValue=6495;
 const money=c=>'$'+(c/100).toFixed(2).replace(/\.00$/,'');
 const esc=s=>String(s).replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
 const lock='<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M7 10V7a5 5 0 0 1 10 0v3" fill="none" stroke="currentColor" stroke-width="2.5"/><rect x="4" y="9" width="16" height="13" rx="3" fill="currentColor"/><circle cx="12" cy="14" r="1.5" fill="white"/><path d="M12 15v3" stroke="white" stroke-width="1.5"/></svg>';
 window.CelesteV7={
  mount({root,section,setTier}){
   const host=section.querySelector('[data-v7-offers]');if(!host||host.dataset.ready)return;host.dataset.ready='1';
   const image=esc(host.dataset.cutout);let selected=2;
   if(window.CelesteV7Gallery)window.CelesteV7Gallery.mount(section);
   const stack=n=>`<span class="v7-stack" style="--n:${n}">${Array.from({length:n},(_,i)=>`<img src="${image}" alt="" style="--i:${i}" width="32" height="56">`).join('')}</span>`;
   const group=(n,free)=>`<span class="v7-item-group">${stack(n)}<small>${n} ${free?'FREE':'paid'}</small></span>`;
   host.querySelector('[data-v7-tiers]').innerHTML=[1,2,3].map(n=>`<button type="button" class="v7-tier" data-v7-tier="${n}" aria-pressed="${n===2}" aria-expanded="${n===2}" aria-controls="v7-details-${n}-${esc(root.dataset.sectionId)}">${n>1?`<span class="v7-badge">${n===2?'Most Popular':'Best Value'}</span>`:''}<span class="v7-tier-top"><span class="v7-products" aria-hidden="true">${group(n,false)}<span class="v7-plus">+</span>${group(n,true)}</span><span class="v7-copy"><b>Buy ${n}, Get ${n} FREE</b><span>${money(prices[n-1]/(n*2))} per pair</span><small>${n*2} pairs total</small></span><span class="v7-price"><b>${money(prices[n-1])}</b><del aria-label="Proposed bundle value">${money(proposedUnitValue*n*2)}</del></span></span><span class="v7-details" id="v7-details-${n}-${esc(root.dataset.sectionId)}" ${n===2?'':'hidden'}><span class="v7-check">✓</span><span><b>${n} FREE leggings pairs included</b><small>Choose every colour · ${n>1?'Save '+money(prices[0]*n-prices[n-1])+' vs '+n+' two-pair offers':'Your second pair is free'}</small></span></span></button>`).join('');
   function render(n){
    selected=n;setTier(n);
    host.querySelectorAll('[data-v7-tier]').forEach(b=>{const active=+b.dataset.v7Tier===n;b.classList.toggle('is-selected',active);b.setAttribute('aria-pressed',String(active));b.setAttribute('aria-expanded',String(active&&n>1));b.querySelector('.v7-details').hidden=!active||n===1;});
    host.querySelector('[data-v7-price]').textContent=money(prices[n-1]);
    host.querySelector('[data-v7-compare]').textContent=money(proposedUnitValue*n*2);
    host.querySelector('[data-v7-compare]').hidden=false;
    host.querySelector('[data-v7-save]').textContent=`${n} FREE ${n===1?'PAIR':'PAIRS'} INCLUDED`;
    host.querySelector('[data-v7-basis]').textContent='Proposed bundle value at $64.95 per pair; not a previous selling price.';
    host.querySelector('[data-v7-gifts]').innerHTML=[1,2,3].map(i=>`<div class="v7-gift ${i>n?'is-locked':''}" aria-label="Free leggings pair ${i}, ${i>n?'locked, unlock with Buy '+i:'included'}"><div class="v7-gift-content" ${i>n?'aria-hidden="true"':''}><img src="${image}" alt="" width="42" height="68"><small>Pair ${i}</small><b>FREE Leggings</b></div>${i>n?`<div class="v7-lock" aria-hidden="true">${lock}<span>Locked</span></div>`:''}</div>`).join('<span class="v7-gift-plus" aria-hidden="true">+</span>');
    root.querySelectorAll('[data-v7-group]').forEach((step,i)=>{const g=+step.dataset.v7Group;step.hidden=g>n;step.querySelector('.clx-pair__num').textContent=i+1;step.querySelector('.clx-pair__labtext').textContent=i%2?(n===1?'Free pair':`Free pair ${g}`):(n===1?'Colour':`Pair ${g}`);});
    root.querySelector('.clx-pair__offer b').textContent=`BUY ${n}, GET ${n} FREE`;
    root.querySelector('.clx-pair__prompt > span:last-child').textContent=n===1?'Choose a colour for each pair — your second pair is free.':`Choose a colour for each pair — ${n} pairs are free.`;
    requestAnimationFrame(()=>window.dispatchEvent(new Event('resize')));
   }
   host.addEventListener('click',e=>{const b=e.target.closest('[data-v7-tier]');if(b)render(+b.dataset.v7Tier);});
   const note=document.createElement('p');note.className='v7-draft-note';note.setAttribute('role','status');note.textContent='V7 draft preview · Offers are for review. Checkout is disabled pending bundle-price validation.';
   const atc=section.querySelector('[data-clx-atc]');if(atc)atc.closest('form').after(note);
   render(selected);
  },
  review(section,pairs,n){
   let dialog=section.querySelector('.v7-review');
   if(!dialog){dialog=document.createElement('dialog');dialog.className='v7-review';section.appendChild(dialog);}
   const hasSize=!!section.querySelector('.pdp-option-selector.active[data-option-position="3"]');
   dialog.innerHTML=`<button type="button" class="v7-close" aria-label="Close bundle review">×</button><h2>Your ${n*2}-pair bundle</h2><p>${pairs.map((p,i)=>`${i%2?'FREE':'Paid'} pair ${Math.floor(i/2)+1}: ${esc(p.colour)}${hasSize&&p.variant?' · '+esc(p.variant.option2)+' · '+esc(p.variant.option3):' · Select size'}`).join('<br>')}</p><p><b>Offer total: ${money(prices[n-1])}</b></p><p>This is a draft preview. Nothing has been added to your bag. Shopify checkout pricing must be connected and validated before launch.</p>`;
   dialog.querySelector('button').onclick=()=>dialog.close();dialog.showModal();
  }
 };
})();
