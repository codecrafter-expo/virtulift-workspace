(function(){
 'use strict';
 const escape=s=>String(s??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
 const money=n=>'$'+(n/100).toFixed(2);
 window.CelesteV8Packs={mount({root,section,variants,choose,getColour}){
  const offers=section.querySelector('[data-v8-offers]');if(!offers)return null;
  const config=JSON.parse(section.querySelector('[data-v8-packs-config]').textContent);
  const media=JSON.parse(document.querySelector('[data-clx-colour-media]').textContent);
  const colors=config.colors.filter(c=>variants.some(v=>v.option1===c.name));
  const sizes=[...new Set(variants.map(v=>v.option3))];
  const lengths=[...new Set(variants.map(v=>v.option2))];
  const roleList=n=>['paid','paid2','paid3'].slice(0,n).concat(['free','free2','free3'].slice(0,n));
  const find=p=>p.size&&p.length?variants.find(v=>v.option1===p.color&&v.option2===p.length&&v.option3===p.size):null;
  const ready=p=>{const v=find(p);return !!v&&v.available!==false;};
  const initialLength=section.querySelector('.pdp-option-selector.active[data-option-position="2"]')?.dataset.optionValue||lengths[0];
  const states={};let tier=2,editing=-1,draft=null,expanded=false,applying=false,priorOverflow='',confirmAll=false,fitOpen=false,lastEdited=-1,membershipSelected=false;
  const host=document.createElement('section');host.className='v8-pack-picker v8-simple';host.setAttribute('aria-label','Customize your leggings bundle');offers.after(host);
  const dialog=document.createElement('dialog');dialog.className='v8-pack-dialog';dialog.setAttribute('aria-label','Customize leggings');section.appendChild(dialog);
  section.classList.add('v8-packs-ready');
  function recipes(n){return (config.tiers[n]||[]).filter(p=>p.colors.length===n*2&&p.colors.every(c=>colors.some(v=>v.name===c)));}
  function state(n=tier){if(!states[n]){const p=recipes(n)[0];states[n]={preset:p?.id||null,pairs:(p?p.colors:Array(n*2).fill(colors[0].name)).map(color=>({color,size:'',length:initialLength}))};}return states[n];}
  function thumbnail(c){return config.tileImages?.[c]||(media[c]||[])[0]||'';}
  function gallery(c){return [...new Set([thumbnail(c),...(media[c]||[])].filter(Boolean))];}
  function fitValue(key){const vals=[...new Set(state().pairs.map(p=>p[key]))];return vals.length===1?vals[0]:'';}
  function fitLabel(){const ps=state().pairs;return ps.every(p=>p.size)?(fitValue('size')||'Mixed sizes'):'Choose a size';}
  function notify(){host.dispatchEvent(new CustomEvent('v8:packs-change',{bubbles:true}));}
  function sync(){applying=true;state().pairs.forEach((p,i)=>choose(roleList(tier)[i],p.color));applying=false;notify();}
  function swatch(c){const col=colors.find(x=>x.name===c);return col?col.hex:'#171717';}
  function presetChip(p){return `<button type="button" class="v8-preset ${state().preset===p.id?'is-selected':''}" data-pack="${escape(p.id)}" aria-pressed="${state().preset===p.id}"><span class="v8-preset-colours" aria-hidden="true">${[...new Set(p.colors)].slice(0,4).map(c=>`<i style="background:${escape(swatch(c))}"></i>`).join('')}</span><b>${escape(p.label)}</b></button>`;}
  function render(){
   const s=state(),shared=fitValue('size'),length=fitValue('length'),list=recipes(tier),custom=!list.some(p=>p.id===s.preset);
   const total=s.pairs.filter(ready).length,quote=window.CelesteV8.pricing(tier,membershipSelected),memberQuote=window.CelesteV8.pricing(tier,true);
   host.innerHTML=`<div class="v8-preset-heading"><span>Pick Your Colors</span><span class="v8-rail-controls"><button type="button" data-pack-scroll="-1" aria-label="Previous colour packs">‹</button><button type="button" data-pack-scroll="1" aria-label="More colour packs">›</button></span></div>
    <div class="v8-preset-rail" role="group" aria-label="Preset colour packs">${list.map(presetChip).join('')}${custom?'<span class="v8-custom-chip">Custom colours</span>':''}</div>
    <div class="v8-bundle-heading"><span><b>Your Bundle</b><span class="v8-tap-hint"> | tap to customize <span aria-hidden="true">↷</span></span></span><span>${tier*2} / ${tier*2}</span></div>
    <div class="v8-pair-grid" data-pair-count="${tier*2}" style="--pair-columns:${tier===1?2:tier===2?4:3}" role="group" aria-label="Your paid and free leggings">${s.pairs.map((p,i)=>`<button type="button" class="v8-pair-tile ${i===lastEdited?'was-edited':''}" data-edit-pair="${i}" aria-label="Customize ${i<tier?'pair '+(i+1):'free pair '+(i-tier+1)}, ${escape(p.color)}, ${escape(p.size||'choose size')}"><span class="v8-tile-photo"><img src="${escape(thumbnail(p.color))}" alt="${escape(p.color)} leggings" loading="eager"></span><b>${escape(p.color)}</b>${p.size?`<small>${escape(p.size)}</small>`:''}</button>`).join('')}</div>
    <div class="v8-pack-total"><span><b>${money(quote.subtotal/(tier*2))}</b><span class="v8-per-pair">/pair</span></span><span class="v8-pack-order">${membershipSelected?`<del>${money(quote.base)}</del>`:''}<strong>${money(quote.subtotal)}</strong></span></div>
    <div class="v8-pack-deal"><span>${tier} FREE ${tier===1?'PAIR':'PAIRS'}</span><b>Bundle Deal</b></div>
    <div class="v8-shared-fit" ${fitOpen?'':'hidden'}><div class="v8-fit-top"><label>Length: <select data-shared-length aria-label="Length for all pairs">${!length?'<option value="">Mixed lengths</option>':''}${lengths.map(l=>`<option value="${escape(l)}" ${l===length?'selected':''}>${escape(l)}</option>`).join('')}</select></label><button type="button" class="v8-text-link" data-guide="length">Compare length</button></div>
    <div class="v8-fit-heading"><span>Size: <b>${escape(fitLabel())}</b></span><button type="button" class="v8-text-link" data-guide="size">Size guide</button></div>
    <div class="v8-size-row" role="group" aria-label="Size for all pairs">${sizes.map(size=>`<button type="button" data-shared-size="${escape(size)}" aria-pressed="${shared===size}" class="${shared===size?'is-selected':''}">${escape(size)}</button>`).join('')}</div><p>One size for the bundle. Tap a pair to choose a different fit.</p></div>
    <button type="button" class="v8-pack-cta ${total===tier*2?'is-ready':''}" data-pack-continue>${total===tier*2?'Add To Cart':'Choose Legging Sizes'}</button>
    <div class="v8-circle" data-v8-circle><label class="v8-circle-row"><input type="checkbox" data-circle-toggle ${membershipSelected?'checked':''} aria-describedby="v8-circle-benefits v8-circle-terms"><span class="v8-circle-copy"><b>Join Celeste Circle · Save ${money(memberQuote.discount)}</b></span><span class="v8-circle-price"><del>${money(quote.base)}</del><strong>${money(memberQuote.subtotal)}</strong></span></label><p class="v8-circle-benefits" id="v8-circle-benefits">Free shipping/returns · 15% credit back</p><p class="v8-circle-terms" id="v8-circle-terms"><b>14-day free trial · $0 today</b><br>Then $14.95/mo from ${memberQuote.firstBillingLabel} → $14.95 store credit.<br>Billed on the 6th. Cancel anytime.</p></div>
    <div class="v8-pack-delivery"><span><svg viewBox="0 0 24 24" width="19" height="19" fill="none" stroke="currentColor" stroke-width="1.5" aria-hidden="true"><path d="M3 5h12v12H3zM15 9h4l3 4v4h-7M1 9h6M0 12h5"/><circle cx="6" cy="18" r="2"/><circle cx="18" cy="18" r="2"/></svg> Arrives <b data-v8-arrives>${escape(section.querySelector('[data-clx-ship-date]')?.textContent.trim()||'soon')}</b></span><b>✓ Ships Free</b></div>
    <p class="v8-fit-feedback" data-fit-feedback role="status"></p>`;
   window.CelesteDetails?.place(section.closest('.clx-v8'));
   const rail=host.querySelector('.v8-preset-rail');
   const mark=()=>{host.querySelector('[data-pack-scroll="-1"]').disabled=rail.scrollLeft<2;host.querySelector('[data-pack-scroll="1"]').disabled=rail.scrollWidth-rail.clientWidth-rail.scrollLeft<2;};
   rail.addEventListener('scroll',mark,{passive:true});requestAnimationFrame(()=>{const selected=rail.querySelector('.is-selected,.v8-custom-chip');if(selected)rail.scrollLeft=Math.max(0,selected.offsetLeft-rail.offsetLeft-10);mark();});
   notify();
  }
  function guide(kind){
   const trigger=section.querySelector(kind==='length'?'[data-clx-cmp-open]':'.pdp-size-option-block .pdp-size-chart-link');
   if(!trigger)return;
   if(!dialog.open){trigger.click();return;}
   // Suspend the editor, preserving uncommitted choices while the native guide is open.
   const chart=section.querySelector('[data-size-chart-modal]');
   if(!chart)return;
   dialog.close();document.documentElement.style.overflow=priorOverflow;
   const resume=()=>requestAnimationFrame(()=>{if(!draft)return;renderSheet();dialog.showModal();document.documentElement.style.overflow='hidden';dialog.querySelector('[data-sheet-guide]').focus({preventScroll:true});});
   const observer=new MutationObserver(()=>{if(chart.getAttribute('aria-hidden')==='true'){observer.disconnect();resume();}});
   trigger.click();
   if(chart.getAttribute('aria-hidden')==='true')resume();else observer.observe(chart,{attributes:true,attributeFilter:['aria-hidden']});
  }
  function chooseSharedSize(size){state().pairs.forEach(p=>p.size=size);const old=section.querySelector(`.pdp-option-selector[data-option-position="3"][data-option-value="${CSS.escape(size)}"]`);old?.click();render();host.querySelector(`[data-shared-size="${CSS.escape(size)}"]`)?.focus({preventScroll:true});}
  function showFit(){fitOpen=true;render();host.querySelector('.v8-shared-fit').scrollIntoView({behavior:'smooth',block:'center'});host.querySelector('[data-shared-size]')?.focus({preventScroll:true});}
  host.addEventListener('change',e=>{if(e.target.matches('[data-circle-toggle]')){membershipSelected=e.target.checked;render();host.dispatchEvent(new CustomEvent('v8:membership-change',{bubbles:true,detail:{selected:membershipSelected}}));host.querySelector('[data-circle-toggle]').focus({preventScroll:true});}else if(e.target.matches('[data-shared-length]')){state().pairs.forEach(p=>p.length=e.target.value);section.querySelector(`.pdp-option-selector[data-option-position="2"][data-option-value="${CSS.escape(e.target.value)}"]`)?.click();render();}});
  host.addEventListener('click',e=>{
   const b=e.target.closest('button');if(!b)return;
   if(b.hasAttribute('data-pack')){const p=recipes(tier).find(x=>x.id===b.dataset.pack);state().pairs.forEach((pair,i)=>pair.color=p.colors[i]);state().preset=p.id;sync();render();host.querySelector(`[data-pack="${CSS.escape(p.id)}"]`)?.focus({preventScroll:true});}
   else if(b.hasAttribute('data-shared-size'))chooseSharedSize(b.dataset.sharedSize);
   else if(b.hasAttribute('data-edit-pair'))open(+b.dataset.editPair);
   else if(b.hasAttribute('data-guide'))guide(b.dataset.guide);
   else if(b.hasAttribute('data-pack-continue')){if(state().pairs.every(ready))section.querySelector('[data-clx-atc]')?.click();else showFit();}
   else if(b.hasAttribute('data-pack-scroll'))host.querySelector('.v8-preset-rail').scrollBy({left:+b.dataset.packScroll*180,behavior:'smooth'});
  });
  function renderSheet(){
   const keepGallery=dialog.dataset.color===draft.color,galleryLeft=dialog.querySelector('.v8-sheet-gallery')?.scrollLeft||0,bodyTop=dialog.querySelector('.v8-sheet-scroll')?.scrollTop||0;
   dialog.dataset.color=draft.color;
   const group=editing<tier?'Pair '+(editing+1):'Free pair '+(editing-tier+1);
   let shown=expanded?colors:colors.slice(0,3);
   if(!shown.some(c=>c.name===draft.color))shown=[...shown.slice(0,-1),colors.find(c=>c.name===draft.color)];
   const v=find(draft),valid=!!v&&v.available!==false;
   dialog.innerHTML=`<div class="v8-sheet-top"><span class="v8-sheet-handle" aria-hidden="true"></span><h2>${group}</h2><button type="button" data-sheet-close aria-label="Close customization">×</button></div>
    <div class="v8-sheet-scroll"><div class="v8-sheet-gallery" aria-label="${escape(draft.color)} product photos">${gallery(draft.color).map((url,i)=>`<img src="${escape(url)}" alt="${escape(draft.color)} leggings, view ${i+1}" loading="${i<2?'eager':'lazy'}">`).join('')}</div>
    <div class="v8-sheet-fields"><div class="v8-fit-heading"><span>Size: <b>${escape(draft.size||'Choose a size')}</b></span><button type="button" class="v8-text-link" data-sheet-guide>Size guide</button></div>
    <div class="v8-size-row" role="group" aria-label="Size for this pair">${sizes.map(size=>`<button type="button" data-sheet-size="${escape(size)}" aria-pressed="${draft.size===size}" class="${draft.size===size?'is-selected':''}">${escape(size)}</button>`).join('')}</div>
    <div class="v8-sheet-length"><label>Length: <select data-sheet-length aria-label="Length for this pair">${lengths.map(l=>`<option value="${escape(l)}" ${draft.length===l?'selected':''}>${escape(l)}</option>`).join('')}</select></label></div>
    <div class="v8-sheet-color-title">Colour: <b>${escape(draft.color)}</b></div>
    <div class="v8-sheet-swatches" role="group" aria-label="Colour for this pair">${shown.map(c=>`<button type="button" data-sheet-color="${escape(c.name)}" class="${c.name===draft.color?'is-selected':''}" aria-pressed="${c.name===draft.color}" aria-label="${escape(c.name)}" title="${escape(c.name)}"><span style="background:${escape(c.hex)}"></span></button>`).join('')}<button type="button" class="v8-more-colours" data-more-colours aria-expanded="${expanded}">${expanded?'Less':'More'}</button></div>
    <p class="v8-sheet-message" role="status">${draft.size&&!valid?'This colour and fit combination is unavailable.':''}</p></div></div>
    <div class="v8-sheet-actions">${confirmAll?`<p class="v8-apply-confirm" role="alert">Apply ${escape(draft.color)} · ${escape(draft.size)} · ${escape(draft.length)} to all ${tier*2} pairs?</p><button type="button" data-cancel-all>Keep editing</button><button type="button" data-confirm-all>Apply to all</button>`:`<button type="button" data-apply-all ${valid?'':'disabled'}>Apply to all (${tier*2})</button><button type="button" data-save-pair ${valid?'':'disabled'}>${draft.size?'Save changes':'Select a size'}</button>`}</div>`;
   requestAnimationFrame(()=>{const gallery=dialog.querySelector('.v8-sheet-gallery'),body=dialog.querySelector('.v8-sheet-scroll');if(gallery&&keepGallery)gallery.scrollLeft=galleryLeft;if(body)body.scrollTop=bodyTop;});
  }
  function open(index){editing=index;lastEdited=index;host.querySelectorAll('[data-edit-pair]').forEach(b=>b.classList.toggle('was-edited',+b.dataset.editPair===index));draft={...state().pairs[index]};expanded=false;confirmAll=false;renderSheet();dialog.showModal();priorOverflow=document.documentElement.style.overflow;document.documentElement.style.overflow='hidden';dialog.querySelector('[data-sheet-close]').focus({preventScroll:true});}
  function close(save,all=false){const index=editing;if(save){if(!ready(draft))return;if(all)state().pairs=state().pairs.map(()=>({...draft}));else state().pairs[index]={...draft};const matched=recipes(tier).find(p=>p.colors.every((c,i)=>c===state().pairs[i].color));state().preset=matched?.id||null;sync();render();}dialog.close();document.documentElement.style.overflow=priorOverflow;draft=null;editing=-1;host.querySelector(`[data-edit-pair="${index}"]`)?.focus({preventScroll:true});}
  dialog.addEventListener('cancel',e=>{e.preventDefault();close(false);});
  dialog.addEventListener('click',e=>{
   if(e.target===dialog){const r=dialog.getBoundingClientRect();if(e.clientX<r.left||e.clientX>r.right||e.clientY<r.top||e.clientY>r.bottom)close(false);return;}
   const b=e.target.closest('button');if(!b)return;
   if(b.hasAttribute('data-sheet-close'))close(false);
   else if(b.hasAttribute('data-save-pair'))close(true);
   else if(b.hasAttribute('data-apply-all')){confirmAll=true;renderSheet();dialog.querySelector('[data-cancel-all]').focus({preventScroll:true});}
   else if(b.hasAttribute('data-confirm-all'))close(true,true);
   else if(b.hasAttribute('data-cancel-all')){confirmAll=false;renderSheet();dialog.querySelector('[data-apply-all]').focus({preventScroll:true});}
   else if(b.hasAttribute('data-sheet-guide'))guide('size');
   else {let selector;if(b.hasAttribute('data-sheet-size')){draft.size=b.dataset.sheetSize;selector=`[data-sheet-size="${CSS.escape(draft.size)}"]`;}
    else if(b.hasAttribute('data-sheet-color')){draft.color=b.dataset.sheetColor;selector=`[data-sheet-color="${CSS.escape(draft.color)}"]`;}
    else if(b.hasAttribute('data-more-colours')){expanded=!expanded;selector='[data-more-colours]';}
    if(selector){confirmAll=false;renderSheet();dialog.querySelector(selector)?.focus({preventScroll:true});}}
  });
  dialog.addEventListener('change',e=>{if(e.target.matches('[data-sheet-length]')){draft.length=e.target.value;confirmAll=false;renderSheet();dialog.querySelector('[data-sheet-length]').focus({preventScroll:true});}});
  document.addEventListener('clx:colour',()=>{if(applying)return;const color=getColour('paid');if(state().pairs[0].color!==color&&colors.some(c=>c.name===color)){state().pairs[0].color=color;state().preset=null;render();}});
  const ship=section.querySelector('.clx-ship');if(ship&&!ship.querySelector('.v8-delivery-options')){const details=document.createElement('details');details.className='v8-delivery-options';details.innerHTML='<summary>Delivery & returns</summary>';ship.prepend(details);['.clx-ship__opts','.clx-ship__trust'].forEach(sel=>{const e=ship.querySelector(sel);if(e)details.appendChild(e);});}
  const date=section.querySelector('[data-clx-ship-date]');if(date)new MutationObserver(()=>{const output=host.querySelector('[data-v8-arrives]');if(output)output.textContent=date.textContent.trim();}).observe(date,{childList:true,characterData:true,subtree:true});
  const controller={
   setTier(n){if(dialog.open)close(false);const size=states[tier]?fitValue('size'):'',length=states[tier]?fitValue('length'):initialLength,isNew=!states[n];tier=n;lastEdited=-1;fitOpen=false;state();if(isNew)state().pairs.forEach(p=>{p.size=size;p.length=length||initialLength;});sync();render();},
   selections(){return state().pairs.map((p,i)=>({role:roleList(tier)[i],colour:p.color,size:p.size,length:p.length,variant:find(p)}));},
   validate(){const missing=state().pairs.findIndex(p=>!ready(p));if(missing<0)return true;if(state().pairs.every(p=>!p.size))showFit();else open(missing);const message=host.querySelector('[data-fit-feedback]');message.textContent='Choose an available size for every pair to continue.';message.classList.add('is-error');return false;},
   getState(){return {tier,preset:state().preset,membershipSelected,pricing:window.CelesteV8.pricing(tier,membershipSelected),pairs:state().pairs.map(p=>({...p}))};}
  };
  controller.setTier(tier);return controller;
 }};
})();
