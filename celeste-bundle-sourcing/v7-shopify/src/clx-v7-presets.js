/* Optional presets for the existing V7 pair picker; no cart or supplier writes. */
(function(){
 'use strict';
 const data=__CLX_V7_PRESETS__;
 const esc=value=>String(value).replace(/[&<>"']/g,char=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[char]));
 const colours=new Map(data.colors.map(colour=>[colour.name,colour.hex]));
 window.CelesteV7Presets={mount({root,applyColours,getColours}){
  const prompt=root.querySelector('.clx-pair__prompt');
  if(!prompt||root.querySelector('[data-v7-presets]'))return null;
  const host=document.createElement('section');
  host.className='v7-presets';host.dataset.v7Presets='';
  host.setAttribute('aria-label','Ready-made colour bundles');
  host.innerHTML='<div class="v7-presets-heading"><h3>Ready-made colour bundles</h3></div><p class="v7-presets-help">Pick a mix, then change any colour below.</p><div class="v7-presets-grid" role="group" aria-label="Colour bundle choices"></div><span class="v7-presets-status" aria-live="polite" aria-atomic="true"></span>';
  prompt.after(host);
  const grid=host.querySelector('.v7-presets-grid');
  const status=host.querySelector('.v7-presets-status');
  let tier=0,applying=false,queued=false;
  function matchPreset(){
   const current=getColours();
   return (data.tiers[tier]||[]).find(pack=>pack.colors.length===current.length&&pack.colors.every((colour,i)=>colour===current[i]));
  }
  function sync(announce=false){
   if(applying)return;
   const match=matchPreset();
   grid.querySelectorAll('[data-v7-preset]').forEach(button=>{
    const selected=button.dataset.v7Preset===match?.id;
    button.classList.toggle('is-selected',selected);button.setAttribute('aria-pressed',String(selected));
   });
   root.dataset.v7Preset=match?.id||'custom';
   if(announce)status.textContent=match?`${match.label} selected. All ${tier*2} pair colours updated.`:'Custom colours selected. Your individual choices are kept.';
  }
  function schedule(){if(queued)return;queued=true;requestAnimationFrame(()=>{queued=false;sync();});}
  function contents(pack){
   const counts=new Map();pack.colors.forEach(colour=>counts.set(colour,(counts.get(colour)||0)+1));
   return [...counts].map(([colour,count])=>`${count>1?count+' × ':''}${colour}`).join(' · ');
  }
  function update(n){
   tier=n;
   grid.innerHTML=(data.tiers[n]||[]).map(pack=>`<button type="button" class="v7-preset" data-v7-preset="${esc(pack.id)}" aria-pressed="false" aria-label="${esc(pack.label+': '+contents(pack)+', '+pack.colors.length+' pairs')}"><span class="v7-preset-top"><b>${esc(pack.label)}</b><span class="v7-preset-tick" aria-hidden="true">✓</span></span><span class="v7-preset-swatches" aria-hidden="true">${pack.colors.map(colour=>`<i style="--preset-colour:${colours.get(colour)}"></i>`).join('')}</span><span class="v7-preset-colours">${esc(contents(pack))}</span></button>`).join('');
   status.textContent='';sync();
  }
  grid.addEventListener('click',event=>{
   const button=event.target.closest('[data-v7-preset]');if(!button)return;
   const pack=(data.tiers[tier]||[]).find(pack=>pack.id===button.dataset.v7Preset);if(!pack)return;
   applying=true;
   try{applyColours(pack.colors.slice());}finally{applying=false;}
   sync(true);
  });
  root.addEventListener('clx:pair-change',schedule);
  return {update};
 }};
})();
