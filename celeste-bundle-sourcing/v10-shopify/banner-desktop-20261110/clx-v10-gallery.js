(function(){
 'use strict';
 window.CelesteV10Gallery={mount(section){
  const panel=section.querySelector('.pdp-media-panel');
  const grid=panel&&panel.querySelector('.pdp-image-grid');
  const config=section.querySelector('[data-v10-portraits]');
  if(!grid||!config||grid.dataset.v10Portraits)return;
  grid.dataset.v10Portraits='1';
  const groups=JSON.parse(config.dataset.images),map={};
  Object.values(groups).flat().forEach(item=>map[item.alt]=item);
  const desktop=matchMedia('(min-width:1024px)');
  const original=[...grid.querySelectorAll('.pdp-media-item[data-media-alt]')].map(el=>{
   const img=el.querySelector('img');
   return {el,img,portrait:map[el.dataset.mediaAlt],attrs:img?Object.fromEntries(['src','srcset','sizes','width','height'].map(k=>[k,img.getAttribute(k)])):{},elStyle:el.getAttribute('style'),imgStyle:img&&img.getAttribute('style')};
  });
  function measure(){
   if(!desktop.matches)return;
   const css=getComputedStyle(document.documentElement);
   // The bar only costs the page its height while it is FIXED. From 1024 up it
   // sits in the flow and scrolls away, so reserving --clx-annc as well would
   // start the sticky column ~44px low. Asked, not assumed, so this stays right
   // if the breakpoint ever moves.
   const bar=document.querySelector('.clx-annc');
   const barFixed=!!bar&&getComputedStyle(bar).position==='fixed';
   const header=(parseFloat(css.getPropertyValue('--clx-hdr'))||0)+(barFixed?(parseFloat(css.getPropertyValue('--clx-annc'))||0):0)+12;
   // Keep the final image row visible beside a longer purchase form, without
   // replacing the grid or fixing a tall gallery to the top of the viewport.
   const top=Math.min(header,innerHeight-panel.getBoundingClientRect().height-16);
   panel.style.setProperty('--v10-gallery-top',top+'px');
  }
  function layout(){
   original.forEach(({el,img,portrait,attrs,elStyle,imgStyle})=>{
    if(!img||!portrait)return;
    if(desktop.matches){
     img.removeAttribute('srcset');img.removeAttribute('sizes');
     img.src=portrait.url+(portrait.url.includes('?')?'&':'?')+'width=920';
     img.width=portrait.width||1164;img.height=portrait.height||1351;
     el.style.setProperty('aspect-ratio','auto','important');el.style.setProperty('height','auto','important');
     img.style.setProperty('aspect-ratio','auto','important');img.style.setProperty('height','auto','important');img.style.setProperty('object-fit','contain','important');
    }else{
     Object.entries(attrs).forEach(([k,v])=>v===null?img.removeAttribute(k):img.setAttribute(k,v));
     elStyle===null?el.removeAttribute('style'):el.setAttribute('style',elStyle);
     imgStyle===null?img.removeAttribute('style'):img.setAttribute('style',imgStyle);
     panel.style.removeProperty('--v10-gallery-top');
    }
   });requestAnimationFrame(measure);
  }
  new ResizeObserver(measure).observe(panel);
  document.addEventListener('clx:colour',()=>setTimeout(measure,120));
  addEventListener('resize',measure,{passive:true});
  desktop.addEventListener('change',layout);layout();
 }};
})();
