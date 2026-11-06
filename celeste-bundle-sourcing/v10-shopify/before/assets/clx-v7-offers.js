(function(){
 'use strict';
 const prices=[6495,11495,15995];
 const proposedUnitValue=6495;
 const money=c=>'$'+(c/100).toFixed(2).replace(/\.00$/,'');
 const esc=s=>String(s).replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
 const lock='<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M7 10V7a5 5 0 0 1 10 0v3" fill="none" stroke="currentColor" stroke-width="2.5"/><rect x="4" y="9" width="16" height="13" rx="3" fill="currentColor"/><circle cx="12" cy="14" r="1.5" fill="white"/><path d="M12 15v3" stroke="white" stroke-width="1.5"/></svg>';
 const shipping='<svg class="v7-shipping-icon" viewBox="0 0 96 72" aria-hidden="true"><path d="M7 53h82V14H37v13H21L7 45Z" fill="currentColor" stroke="#e1e7dc" stroke-width="3" stroke-linejoin="round"/><path d="M15 42h18V31H23Z" fill="white"/><path d="M3 34h9M1 42h7" stroke="currentColor" stroke-width="2" stroke-linecap="round"/><circle cx="24" cy="54" r="8" fill="currentColor" stroke="white" stroke-width="3"/><circle cx="73" cy="54" r="8" fill="currentColor" stroke="white" stroke-width="3"/><text x="62" y="32" text-anchor="middle" fill="white" font-family="Arial,sans-serif" font-size="13" font-weight="700">FREE</text><text x="62" y="43" text-anchor="middle" fill="white" font-family="Arial,sans-serif" font-size="8" font-weight="700">SHIPPING</text></svg>';
 window.CelesteV7={
  mount({root,section,setTier,applyColours,getColours}){
   const host=section.querySelector('[data-v7-offers]');if(!host||host.dataset.ready)return;host.dataset.ready='1';
   const image=esc(host.dataset.cutout);let selected=2;
   if(window.CelesteV7Gallery)window.CelesteV7Gallery.mount(section);
   const presetUI=window.CelesteV7Presets?.mount({root,applyColours,getColours});
   const stack=n=>`<span class="v7-stack" style="--n:${n}">${Array.from({length:n},(_,i)=>`<img src="${image}" alt="" style="--i:${i}" width="32" height="56">`).join('')}</span>`;
   const group=n=>`<span class="v7-item-group">${stack(n)}</span>`;
   const freeRow=n=>`<span class="v7-detail-row"><span class="v7-check" aria-hidden="true">&#10003;</span><span><b>${n} FREE ${n===1?'pair':'pairs'} <span class="v7-inline-value">(${money(proposedUnitValue*n)} value)</span></b><small>Pick the colours you love.</small></span></span>`;
   const details=n=>n<3?freeRow(n):`<span class="v7-included"><span class="v7-check-circle" aria-hidden="true">&#10003;</span><b>${n} UltraSculpt leggings</b></span>
     <span class="v7-gift-divider">PLUS FREE GIFTS</span>
     ${freeRow(n)}
     <span class="v7-detail-row"><span class="v7-check" aria-hidden="true">&#10003;</span><b>FREE standard shipping</b></span>`;
   host.querySelector('[data-v7-tiers]').innerHTML=[1,2,3].map(n=>`<button type="button" class="v7-tier" data-v7-tier="${n}" aria-pressed="${n===2}" aria-expanded="${n===2}" aria-controls="v7-details-${n}-${esc(root.dataset.sectionId)}">
     ${n>1?`<span class="v7-badge">${n===2?'Most Popular':'Best Value'}</span>`:''}
     <span class="v7-tier-top"><span class="v7-products" aria-hidden="true">${group(n)}<span class="v7-plus">+</span>${group(n)}</span>
     <span class="v7-copy"><b>Buy ${n}, Get ${n} FREE</b><span>${money(prices[n-1]/(n*2))} per pair</span></span>
     <span class="v7-price"><b>${money(prices[n-1])}</b><del aria-label="Bundle value at $64.95 per pair">${money(proposedUnitValue*n*2)}</del></span></span>
     <span class="v7-details" id="v7-details-${n}-${esc(root.dataset.sectionId)}" ${n===2?'':'hidden'}>${details(n)}</span>
     </button>`).join('');
   function render(n){
    selected=n;setTier(n);
    host.querySelectorAll('[data-v7-tier]').forEach(b=>{const active=+b.dataset.v7Tier===n;b.classList.toggle('is-selected',active);b.setAttribute('aria-pressed',String(active));b.setAttribute('aria-expanded',String(active&&n>1));b.querySelector('.v7-details').hidden=!active||n===1;});
    host.querySelector('[data-v7-price]').textContent=money(prices[n-1]);
    host.querySelector('[data-v7-compare]').textContent=money(proposedUnitValue*n*2);
    host.querySelector('[data-v7-compare]').hidden=false;
    host.querySelector('[data-v7-save]').textContent=`${n} FREE ${n===1?'pair':'pairs'} included`;
    const shippingGift=`<div class="v7-gift v7-shipping" aria-label="Free standard shipping included with every offer, zero dollars"><div class="v7-gift-content">${shipping}<span class="v7-gift-value">$0.00</span><b>FREE Shipping</b></div></div>`;
    const freePairs=[1,2,3].map(i=>`<div class="v7-gift ${i>n?'is-locked':''}" aria-label="Free leggings pair ${i}, proposed value ${money(proposedUnitValue)}, ${i>n?'locked, unlock with Buy '+i:'included'}"><div class="v7-gift-content" ${i>n?'aria-hidden="true"':''}><img src="${image}" alt="" width="64" height="64"><del class="v7-gift-value" aria-label="Proposed pair value">${money(proposedUnitValue)}</del><b>FREE Pair ${i}</b></div>${i>n?`<div class="v7-lock" aria-hidden="true">${lock}<span>Locked</span></div>`:''}</div>`);
    host.querySelector('[data-v7-gifts]').innerHTML=[shippingGift,...freePairs].join('<span class="v7-gift-plus" aria-hidden="true">+</span>');
    root.querySelectorAll('[data-v7-group]').forEach((step,i)=>{const g=+step.dataset.v7Group;step.hidden=g>n;step.querySelector('.clx-pair__num').textContent=i+1;step.querySelector('.clx-pair__labtext').textContent=i%2?(n===1?'Free pair':`Free pair ${g}`):(n===1?'Colour':`Pair ${g}`);});
    root.querySelector('.clx-pair__offer b').textContent=`BUY ${n}, GET ${n} FREE`;
    root.querySelector('.clx-pair__prompt > span:last-child').textContent=n===1?'Choose a colour for each pair — your second pair is free.':`Choose a colour for each pair — ${n} pairs are free.`;
    presetUI?.update(n);
    requestAnimationFrame(()=>window.dispatchEvent(new Event('resize')));
   }
   host.addEventListener('click',e=>{const b=e.target.closest('[data-v7-tier]');if(b)render(+b.dataset.v7Tier);});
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
