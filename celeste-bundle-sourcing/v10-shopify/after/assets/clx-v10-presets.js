/* Optional presets for the existing V10 pair picker; no cart or supplier writes. */
(function(){
 'use strict';
 const data={"colors":[{"name":"Black","hex":"#080808"},{"name":"Hot Fudge","hex":"#3e2723"},{"name":"Volcanic Ash","hex":"#5b5d5b"},{"name":"Carbon","hex":"#243640"},{"name":"Evening Red","hex":"#8e2033"},{"name":"Grass Grey Green","hex":"#707c64"}],"tiers":{"1":[{"id":"two-1","label":"Everyday Duo","colors":["Black","Carbon"]},{"id":"two-2","label":"All Black","colors":["Black","Black"]},{"id":"two-3","label":"Soft Neutrals","colors":["Black","Volcanic Ash"]},{"id":"two-4","label":"Earth Tones","colors":["Black","Grass Grey Green"]}],"2":[{"id":"four-2","label":"Everyday Mix","colors":["Black","Volcanic Ash","Carbon","Evening Red"]},{"id":"four-1","label":"All Black","colors":["Black","Black","Black","Black"]},{"id":"four-3","label":"Cool Neutrals","colors":["Black","Volcanic Ash","Carbon","Grass Grey Green"]},{"id":"four-4","label":"Rich Neutrals","colors":["Black","Carbon","Hot Fudge","Evening Red"]}],"3":[{"id":"six-4","label":"Complete Palette","colors":["Black","Volcanic Ash","Carbon","Evening Red","Grass Grey Green","Hot Fudge"]},{"id":"six-1","label":"All Black","colors":["Black","Black","Black","Black","Black","Black"]},{"id":"six-2","label":"Daily Neutrals","colors":["Black","Black","Black","Volcanic Ash","Carbon","Hot Fudge"]},{"id":"six-3","label":"Core Rotation","colors":["Black","Black","Volcanic Ash","Volcanic Ash","Carbon","Carbon"]}]}};
 const esc=value=>String(value).replace(/[&<>"']/g,char=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[char]));
 const colours=new Map(data.colors.map(colour=>[colour.name,colour.hex]));
 const names={'two-1':'Everyday','two-2':'All Black','two-3':'Soft Mix','two-4':'Earth Mix','four-2':'Everyday','four-1':'All Black','four-3':'Cool Mix','four-4':'Rich Mix','six-4':'All Colours','six-1':'All Black','six-2':'Dark Mix','six-3':'Core Mix'};
 const label=pack=>names[pack.id]||pack.label;
 window.CelesteV10Presets={mount({root,applyColours,getColours}){
  const offer=root.querySelector('[data-v10-select-offer]');
  if(!offer||root.querySelector('[data-v10-presets]'))return null;
  const host=document.createElement('section');
  host.className='v10-presets';host.dataset.v10Presets='';
  host.setAttribute('aria-label','Select Bundle');
  host.innerHTML='<div class="v10-presets-heading"><h3>Select Bundle</h3></div><div class="v10-presets-grid" role="group" aria-label="Colour bundle choices"></div><span class="v10-presets-status" aria-live="polite" aria-atomic="true"></span>';
  offer.after(host);
  const grid=host.querySelector('.v10-presets-grid');
  const status=host.querySelector('.v10-presets-status');
  let tier=0,applying=false,queued=false;
  function matchPreset(){
   const current=getColours();
   return (data.tiers[tier]||[]).find(pack=>pack.colors.length===current.length&&pack.colors.every((colour,i)=>colour===current[i]));
  }
  function sync(announce=false){
   if(applying)return;
   const match=matchPreset();
   grid.querySelectorAll('[data-v10-preset]').forEach(button=>{
    const selected=button.dataset.v10Preset===match?.id;
    button.classList.toggle('is-selected',selected);button.setAttribute('aria-pressed',String(selected));
   });
   root.dataset.v10Preset=match?.id||'custom';
   if(announce)status.textContent=match?`${label(match)} selected. All ${tier*2} pair colours updated: ${contents(match)}.`:'Custom colours selected. Your individual choices are kept.';
  }
  function schedule(){if(queued)return;queued=true;requestAnimationFrame(()=>{queued=false;sync();});}
  function contents(pack){
   const counts=new Map();pack.colors.forEach(colour=>counts.set(colour,(counts.get(colour)||0)+1));
   return [...counts].map(([colour,count])=>`${count>1?count+' × ':''}${colour}`).join(' · ');
  }
  function update(n){
   tier=n;
   grid.innerHTML=(data.tiers[n]||[]).map(pack=>`<button type="button" class="v10-preset" data-v10-preset="${esc(pack.id)}" aria-pressed="false" aria-label="${esc(label(pack)+': '+contents(pack)+', '+pack.colors.length+' pairs')}"><span class="v10-preset-title">${esc(label(pack))}</span><span class="v10-preset-swatches" aria-hidden="true">${pack.colors.map(colour=>`<i style="--preset-colour:${colours.get(colour)}"></i>`).join('')}</span></button>`).join('');
   status.textContent='';sync();
  }
  grid.addEventListener('click',event=>{
   const button=event.target.closest('[data-v10-preset]');if(!button)return;
   const pack=(data.tiers[tier]||[]).find(pack=>pack.id===button.dataset.v10Preset);if(!pack)return;
   applying=true;
   try{applyColours(pack.colors.slice());}finally{applying=false;}
   sync(true);
  });
  root.addEventListener('clx:pair-change',schedule);
  return {update};
 }};
})();
