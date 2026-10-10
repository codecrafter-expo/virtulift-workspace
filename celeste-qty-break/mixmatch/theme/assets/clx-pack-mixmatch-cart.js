/* Offers a return to the same picker only for incomplete, explicitly marked bundles. */
(() => {
  if(!/\/cart\/?$/.test(location.pathname))return;
  // Shopify's preview toolbar otherwise covers the inherited fixed checkout bar.
  const previewStyle=document.createElement('style');
  previewStyle.textContent='@media(max-width:989px){body:has(#PBarNextFrame) .hl-foot{bottom:64px!important}}';
  document.head.append(previewStyle);
  const route=window.Shopify?.routes?.root||'/';
  let pending=false;
  async function refresh(){
    if(pending)return;pending=true;
    try{
      const r=await fetch(route+'cart.js');if(!r.ok)return;
      const cart=await r.json(), groups=new Map();
      for(const item of cart.items){const id=item.properties?._clx_mixmatch;if(!id)continue;const g=groups.get(id)||{qty:0,tier:item.properties._clx_tier==='5'?5:3};g.qty+=item.quantity;groups.set(id,g);}
      const host=document.querySelector('main');if(!host)return;
      let box=document.getElementById('mm-cart-complete');
      if(!box){box=document.createElement('div');box.id='mm-cart-complete';host.prepend(box);}
      box.replaceChildren();
      for(const [id,g] of groups){if(g.qty>=g.tier||g.tier===1)continue;
        const a=document.createElement('a');a.textContent='Complete your offer — choose '+(g.tier-g.qty)+' more '+(g.tier-g.qty===1?'item':'items');
        const url=new URL(route+'products/ultrasculpt%E2%84%A2-high-rise-pocket-legging-packs-working-copy',location.origin);url.searchParams.set('complete_bundle',id);url.searchParams.set('view','tc-pack-mixmatch');a.href=url.href;
        a.style.cssText='display:block;padding:16px;margin:12px;border:1px solid #ddd;border-radius:5px;color:#111;text-align:center';box.append(a);
      }
    }finally{pending=false;}
  }
  const ready=()=>{refresh();let timer;document.addEventListener('change',()=>{clearTimeout(timer);timer=setTimeout(refresh,1200);});document.addEventListener('click',e=>{if(e.target.closest('button,a[href*="cart/change"]')){clearTimeout(timer);timer=setTimeout(refresh,1200);}});document.addEventListener('cart:updated',refresh);};
  if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',ready);else ready();
})();
