(function(){
 'use strict';
 const prices=[6495,11495,15995];
 const money=c=>'$'+(c/100).toFixed(2).replace(/\.00$/,'');
 const esc=s=>String(s).replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
 window.CelesteV10={
  mount({root,section,setTier,applyColours,getColours}){
   const selector=root.querySelector('[data-v10-select-offer]');
   if(!selector||root.dataset.v10Ready)return;root.dataset.v10Ready='1';
   if(window.CelesteV10Gallery)window.CelesteV10Gallery.mount(section);
   const presetUI=window.CelesteV10Presets?.mount({root,applyColours,getColours});
   const inputs=[...selector.querySelectorAll('[data-v10-offer-choice]')];
   function selectOffer(n,announce=false){
    if(![1,2,3].includes(n))return;
    setTier(n);root.dataset.v10Tier=String(n);selector.classList.toggle('is-multi',n>1);
    inputs.forEach(input=>{input.checked=Number(input.value)===n;});
    root.querySelectorAll('[data-v10-group]').forEach((step,i)=>{
     const group=+step.dataset.v10Group;step.hidden=group>n;
     step.querySelector('.clx-pair__num').textContent=i+1;
     step.querySelector('.clx-pair__labtext').textContent=i%2?(n===1?'Free pair':`Free pair ${group}`):(n===1?'Colour':`Pair ${group}`);
    });
    root.querySelector('.clx-pair__prompt > span:last-child').textContent=n===1?'Choose a colour for each pair — your second pair is free.':`Choose a colour for each pair — ${n} pairs are free.`;
    presetUI?.update(n);
    if(announce)selector.querySelector('[data-v10-offer-announcement]').textContent=`Buy ${n}, Get ${n} Free selected. ${n*2} pairs for ${money(prices[n-1])}.`;
    requestAnimationFrame(()=>window.dispatchEvent(new Event('resize')));
   }
   selector.addEventListener('change',event=>{
    if(event.target.matches('[data-v10-offer-choice]'))selectOffer(Number(event.target.value),true);
   });
   selectOffer(Number(inputs.find(input=>input.checked)?.value)||__DEFAULT_TIER__);
  },
  review(section,pairs,n){
   let dialog=section.querySelector('.v10-review');
   if(!dialog){dialog=document.createElement('dialog');dialog.className='v10-review';section.appendChild(dialog);}
   const hasSize=!!section.querySelector('.pdp-option-selector.active[data-option-position="3"]');
   dialog.innerHTML=`<button type="button" class="v10-close" aria-label="Close bundle review">×</button><h2>Your ${n*2}-pair bundle</h2><p>${pairs.map((p,i)=>`${i%2?'FREE':'Paid'} pair ${Math.floor(i/2)+1}: ${esc(p.colour)}${hasSize&&p.variant?' · '+esc(p.variant.option2)+' · '+esc(p.variant.option3):' · Select size'}`).join('<br>')}</p><p><b>Offer total: ${money(prices[n-1])}</b></p><p>This is a draft preview. Nothing has been added to your bag. Shopify checkout pricing must be connected and validated before launch.</p>`;
   dialog.querySelector('button').onclick=()=>dialog.close();dialog.showModal();
  }
 };
})();
