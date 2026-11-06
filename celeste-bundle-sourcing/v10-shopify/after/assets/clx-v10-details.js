/* V10/V8 only: reuse the native product details without moving its custom element. */
(function(){
 'use strict';
 if(window.CelesteDetails)return;
 const states=new WeakMap();
 const mobile=window.matchMedia('(max-width:767px)');
 const versions='.clx-v10,.clx-v8';
 const nativeSource='[id$="__blocks_PamEi8"]';
 function cleanClone(node){
  const clone=node.cloneNode(true);
  clone.removeAttribute('id');
  clone.removeAttribute('data-clx-details-source-hidden');
  clone.removeAttribute('hidden');
  clone.querySelectorAll('[id]').forEach(el=>el.removeAttribute('id'));
  clone.querySelectorAll('script,.hl-product-id').forEach(el=>el.remove());
  return clone;
 }
 function sourceFor(section){
  const main=section.closest('#MainContent')||document;
  const exact=main.querySelector(nativeSource);
  if(exact&&exact.querySelectorAll('[data-accordion-item]').length===4)return exact;
  return [...main.querySelectorAll('.shopify-section')].find(el=>el!==section&&!el.matches(versions)&&el.querySelectorAll('[data-accordion-item]').length===4)||null;
 }
 function create(section){
  const source=sourceFor(section);
  if(!source)return null;
  const items=[...source.querySelectorAll('[data-accordion-item]')];
  const fabricBlock=section.querySelector('[data-hl-block="fabric_info"]');
  const fabric=fabricBlock?.querySelector('.pdp-fabric-info-shell');
  const wrapper=document.createElement('div');
  wrapper.className='clx-post-details';
  wrapper.setAttribute('data-clx-product-details','');
  wrapper.setAttribute('aria-label','Product details');
  let fabricCloned=false;
  for(let index=0;index<items.length;index++){
   const item=items[index];
   const title=item.querySelector('[class*="ai-accordion-title-"]');
   const inner=item.querySelector('[class*="ai-accordion-content-inner-"]');
   if(!title||!inner)return null;
   const details=document.createElement('details');
   details.className='clx-detail';
   const summary=document.createElement('summary');
   summary.className='clx-detail-summary';
   const heading=document.createElement('span');
   heading.className='clx-detail-title';
   heading.textContent=title.textContent.trim();
   const icon=document.createElement('span');
   icon.className='clx-detail-icon';
   icon.setAttribute('aria-hidden','true');
   summary.append(heading,icon);
   const content=document.createElement('div');
   content.className='clx-detail-content';
   if(index===1&&fabric){
    const copy=cleanClone(fabric);
    copy.querySelector('.pdp-fabric-intro .pdp-fabric-heading')?.remove();
    content.append(copy);
    fabricCloned=true;
   }else{
    const copy=cleanClone(inner);
    // Preserve source content and images; discard the accordion's height/spacing shell.
    while(copy.firstChild)content.append(copy.firstChild);
   }
   details.append(summary,content);
   wrapper.append(details);
  }
  wrapper.addEventListener('toggle',event=>{
   const opened=event.target;
   if(!opened.matches('.clx-detail')||!opened.open)return;
   wrapper.querySelectorAll('.clx-detail[open]').forEach(el=>{if(el!==opened)el.open=false;});
  },true);
  const state={wrapper,source,fabricBlock,fabricCloned,activated:false,queued:false,observer:null};
  states.set(section,state);
  state.observer=new MutationObserver(()=>schedule(section));
  state.observer.observe(section,{childList:true,subtree:true});
  return state;
 }
 function isVisible(node){return !!node&&node.getClientRects().length>0&&getComputedStyle(node).visibility!=='hidden';}
 function hideNative(node){
  node.dataset.clxDetailsSourceHidden='true';
  node.hidden=true;
  // The theme's later parity stylesheet forces marked source blocks to display:block.
  // Inline priority is limited to original nodes, never the copied content.
  node.style.setProperty('display','none','important');
 }
 function target(section){
  const service=section.querySelector('[data-hl-block="shipping_returns"]');
  if(!mobile.matches&&service)return {anchor:service,before:true};
  const packCTA=section.querySelector('[data-pack-continue]');
  if(isVisible(packCTA))return {anchor:packCTA,before:false};
  const button=section.querySelector('[data-clx-atc]');
  if(isVisible(button))return {anchor:button.closest('[data-hl-block="add_to_bag"]')||button,before:false};
  return null;
 }
 function place(section){
  if(!section?.matches?.(versions))return;
  const state=states.get(section)||create(section);
  if(!state)return;
  const destination=target(section);
  if(!destination)return;
  const {anchor,before}=destination;
  const expected=before?anchor.previousElementSibling:anchor.nextElementSibling;
  if(expected!==state.wrapper){
   if(before)anchor.before(state.wrapper);else anchor.after(state.wrapper);
  }
  if(!state.activated){
   // Only hide native content once a complete replacement has a valid position.
   hideNative(state.source);
   if(state.fabricCloned&&state.fabricBlock){
    hideNative(state.fabricBlock);
   }
   state.activated=true;
  }
 }
 function schedule(section){
  const state=states.get(section);
  if(state?.queued)return;
  if(state)state.queued=true;
  requestAnimationFrame(()=>{if(state)state.queued=false;if(section.isConnected)place(section);});
 }
 function boot(){document.querySelectorAll(versions).forEach(place);}
 window.CelesteDetails={place};
 document.addEventListener('v8:packs-change',event=>{const section=event.target.closest(versions);if(section)schedule(section);});
 document.addEventListener('shopify:section:load',boot);
 if(mobile.addEventListener)mobile.addEventListener('change',boot);else mobile.addListener(boot);
 if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',boot,{once:true});else boot();
})();
