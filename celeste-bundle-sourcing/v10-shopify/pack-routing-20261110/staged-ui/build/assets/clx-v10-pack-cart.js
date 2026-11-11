/* One ordinary Shopify line = one supplier pack. Never adds component leggings. */
(function(win) {
  'use strict';
  let pending=false;
  const route=name => {
    const root=win.Shopify?.routes?.root;
    return (typeof root==='string' && /^\/(?!\/)/.test(root) ? root.replace(/\/?$/,'/') : '/')+name;
  };
  const own=(cart,attempt) => (cart.items||[]).filter(i => i.properties?._clx_pack_attempt===attempt);
  function message(section,text,error) {
    let el=section.querySelector('[data-v10-cart-message]');
    if(!el){el=win.document.createElement('p');el.dataset.v10CartMessage='';el.style.cssText='margin:10px 0;font:inherit;font-size:14px;line-height:1.4';section.querySelector('[data-clx-atc]').insertAdjacentElement('afterend',el);}
    el.setAttribute('role',error?'alert':'status');el.style.color=error?'#a32020':'#095946';el.textContent=text;
    return el;
  }
  async function request(call,path,data) {
    const response=await call(route(path),{method:data?'POST':'GET',credentials:'same-origin',cache:'no-store',headers:{Accept:'application/json',...(data?{'Content-Type':'application/json'}:{})},...(data?{body:JSON.stringify(data)}:{})});
    let body;try{body=await response.json();}catch(_){throw new Error('Your bag returned an unreadable response.');}
    if(!response.ok)throw new Error(typeof body.description==='string'?body.description:'This pack could not be added.');
    return body;
  }
  function verify(cart,resolved,attempt) {
    const lines=own(cart,attempt);
    if(cart.currency!=='USD'||lines.length!==1)return false;
    const line=lines[0];
    return line.quantity===1 && String(line.variant_id||line.id)===String(resolved.item.id) &&
      String(line.product_id)===resolved.route.shopifyProductId && line.sku===resolved.route.sku &&
      line.final_line_price===resolved.expectedTotalCents && line.original_line_price===resolved.expectedTotalCents &&
      !Object.keys(line.properties||{}).some(k=>k.startsWith('_clx_v10_')||k.startsWith('_sb_'));
  }
  async function rollback(call,attempt) {
    const before=await request(call,'cart.js'),lines=own(before,attempt);
    if(!lines.length)return true;
    const updates={};
    for(const line of lines){if(typeof line.key!=='string'||!line.key)throw new Error('Missing safe cart key.');updates[line.key]=0;}
    await request(call,'cart/update.js',{updates});
    return own(await request(call,'cart.js'),attempt).length===0;
  }
  win.CelesteV10PackCart={
    async add({section,selection,catalog,fetcher}) {
      const drop=()=>{if(fetcher&&typeof fetcher.drop==='function')fetcher.drop();};
      if(pending){drop();return {ok:false,busy:true};}
      if(!section||typeof section.querySelector!=='function'){drop();return {ok:false,error:'Missing product section.'};}
      const call=typeof fetcher==='function'?fetcher:fetcher?.call;
      const attempt='pack-'+(win.crypto?.randomUUID?win.crypto.randomUUID():Date.now().toString(36)+'-'+Math.random().toString(36).slice(2));
      const resolve=win.CelesteV10PackResolver?.resolveSupplierPack;
      const resolved=typeof resolve==='function'?resolve({...selection,attemptId:attempt},catalog):{ok:false,message:'Your pack could not load. Please refresh.'};
      if(!resolved.ok||typeof call!=='function'){
        const text=resolved.message||'Your bag could not load. Please refresh.';
        message(section,text,true);drop();return {ok:false,error:text,code:resolved.code};
      }
      pending=true;
      const buttons=[...section.querySelectorAll('[data-clx-atc],.pp-sticky-btn')].map(button=>({button,disabled:button.disabled,busy:button.getAttribute('aria-busy')}));
      buttons.forEach(({button})=>{button.disabled=true;button.setAttribute('aria-busy','true');});
      let attempted=false;
      try{
        const catalogRow=catalog.rows.find(row=>String(row.shopify?.variantId)===String(resolved.item.id));
        const handle=catalogRow?.shopify?.handle;
        if(typeof handle!=='string'||!/^[-a-z0-9]+$/.test(handle))throw new Error('This pack is not ready to order yet.');
        const product=await request(call,'products/'+encodeURIComponent(handle)+'.js');
        const variant=product.variants?.find(v=>String(v.id)===String(resolved.item.id));
        if(String(product.id)!==resolved.route.shopifyProductId || !variant || variant.available!==true || variant.sku!==resolved.route.sku || variant.price!==resolved.expectedTotalCents)throw new Error('This pack is unavailable or its price has changed. Please refresh your selection.');
        message(section,'Adding your '+resolved.route.garments+'-pair pack…',false);
        attempted=true;
        // Exactly one payload entry, quantity one. No component fallback.
        await request(call,'cart/add.js',{items:[resolved.item]});
        let cart=null;
        for(const delay of [0,250,750]){
          if(delay)await new Promise(resolve=>win.setTimeout(resolve,delay));
          const candidate=await request(call,'cart.js');
          if(verify(candidate,resolved,attempt)){cart=candidate;break;}
        }
        if(!cart)throw new Error('The pack contents or price could not be confirmed.');
        message(section,'Your '+resolved.route.garments+'-pair pack is in your bag.',false);
        if(win.SBCart&&typeof win.SBCart.open==='function'){try{win.SBCart.open();}catch(_){win.location.assign(route('cart'));}}
        else win.location.assign(route('cart'));
        return {ok:true,attemptId:attempt,cart,total:resolved.expectedTotalCents};
      }catch(error){
        let cleaned=!attempted;
        if(attempted){try{cleaned=await rollback(call,attempt);}catch(_){cleaned=false;}}
        const text=cleaned?error.message+' No new pack was kept. Your existing bag is unchanged.':'We could not confirm this pack. Please check your bag before trying again.';
        const el=message(section,text,true);
        if(!cleaned){const link=win.document.createElement('a');link.href=route('cart');link.textContent=' View bag';el.appendChild(link);}
        return {ok:false,error:text,cleanupConfirmed:cleaned};
      }finally{
        buttons.forEach(({button,disabled,busy})=>{button.disabled=disabled;if(busy==null)button.removeAttribute('aria-busy');else button.setAttribute('aria-busy',busy);});
        pending=false;drop();
      }
    },
    verify
  };
})(window);
