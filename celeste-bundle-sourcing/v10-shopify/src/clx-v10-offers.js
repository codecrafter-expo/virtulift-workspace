(function(){
 'use strict';
 const prices=[6495,11495,15995];
 const money=c=>'$'+(c/100).toFixed(2).replace(/\.00$/,'');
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
    presetUI?.update(n);
    if(announce)selector.querySelector('[data-v10-offer-announcement]').textContent=`Buy ${n}, Get ${n} Free selected. ${n*2} pairs for ${money(prices[n-1])}.`;
    requestAnimationFrame(()=>window.dispatchEvent(new Event('resize')));
   }
   selector.addEventListener('change',event=>{
    if(event.target.matches('[data-v10-offer-choice]'))selectOffer(Number(event.target.value),true);
   });
   selectOffer(Number(inputs.find(input=>input.checked)?.value)||__DEFAULT_TIER__);
  }
 };
})();
