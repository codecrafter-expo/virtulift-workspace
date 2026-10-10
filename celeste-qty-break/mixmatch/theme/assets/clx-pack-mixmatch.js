/* Isolated mix-and-match controller. The live product widget is never patched. */
(() => {
  'use strict';
  const esc = x => String(x ?? '').replace(/[&<>"']/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
  const start = async () => {
    const R = document.querySelector('[data-mixmatch]');
    if (!R || R.dataset.mmInit) return;
    R.dataset.mmInit = '1';
    const $ = s => R.querySelector(s), SID = R.dataset.sectionId;
    const section = document.getElementById('shopify-section-' + SID);
    const config = JSON.parse(document.querySelector('[data-mm-config]').textContent);
    const money = cents => new Intl.NumberFormat(document.documentElement.lang || 'en-US', {style:'currency', currency:window.Shopify?.currency?.active || config.currency}).format(cents / 100);
    const route = window.Shopify?.routes?.root || '/';
    const modal = $('[data-pk-overlay]');
    document.body.append(modal);
    const M = s => modal.querySelector(s);
    let products = [], slots = [], tier = 3, preset = 'leggings', edit = -1, draft = null, filter = 'All', returnFocus, busy = false, savedOverflow, resume=null, existingCount=0;
    const selected = (pos) => section?.querySelector('.pdp-option-selector[data-option-position="' + (pos + 1) + '"].active')?.dataset.optionValue || '';
    const optionName = (p, i) => typeof p.options[i] === 'string' ? p.options[i] : p.options[i].name;
    const variant = it => it && it.p.variants.find(v => v.options.every((o, i) => o === it.opts[i]));
    const valid = it => !!variant(it)?.available && !variant(it)?._needsVerify;
    const matrix=JSON.parse(document.querySelector('[data-mm-matrix]')?.textContent || 'null');
    function mergeFull(p) {
      if(p.handle!==config.products[0].handle || !matrix?.v || !matrix?.o)return p;
      const have=new Set(p.variants.map(v=>v.id));
      if(matrix.v.filter(row=>have.has(row[0])).length<Math.min(250,p.variants.length)*.5)throw Error('The full variant list does not match this product.');
      for(const row of matrix.v){if(have.has(row[0]))continue;const options=matrix.n.map((_,i)=>matrix.o[i][row[i+1]]);const i=1+matrix.n.length;p.variants.push({id:row[0],options,title:options.join(' / '),price:row[i],available:row[i+2]===1,_needsVerify:true});}
      return p;
    }
    async function liveVariant(p,id) {
      const url=route+'products/'+encodeURIComponent(p.handle)+'?view=mm-variant&variant='+id;
      const r=await fetch(url,{cache:'no-store'});if(!r.ok)throw Error('Could not verify this option. Please try again.');
      const result=await r.json();if(result.product_id!==p.id || result.variant?.id!==id)throw Error('This option is no longer available.');
      const v=result.variant;if(!v.options)v.options=[v.option1,v.option2,v.option3].filter(Boolean);
      return v;
    }
    const img = it => variant(it)?.featured_image?.src || it?.p.variants.find(v => v.options[0] === it.opts[0] && v.featured_image)?.featured_image.src || it?.p.featured_image || '';
    const fresh = (p, color) => ({p, manual:false, opts:p.options.map((_, i) => /size/i.test(optionName(p,i)) ? (p.category === 'Leggings' ? selected(i) : '') : color && /colou?r/i.test(optionName(p,i)) ? color : p.category === 'Leggings' && selected(i) ? selected(i) : p.variants[0].options[i])});
    const total = () => {
      const lines = slots.map((it,i) => ({i,price:variant(it)?.price ?? it?.p.price ?? 0}));
      const free = tier === 5 ? 2 : tier === 3 ? 1 : 0;
      const complete = slots.length === tier && slots.every(valid);
      const cheapest = slots.every(Boolean) ? [...lines].sort((a,b)=>a.price-b.price || a.i-b.i).slice(0,free) : [];
      const subtotal = lines.reduce((s,l)=>s+l.price,0), saving = cheapest.reduce((s,l)=>s+l.price,0);
      return {subtotal,saving,total:subtotal-saving,free:new Set(cheapest.map(x=>x.i)),complete};
    };
    const label = () => tier === 5 ? 'Buy 3, Get 2 Free' : tier === 3 ? 'Buy 2, Get 1 Free' : 'Single';
    function setPreset(name) {
      if(resume)return;
      preset = name;
      slots = Array.from({length:tier},(_,i) => name === 'custom' ? null : fresh(products[name === 'outfit' ? (i < tier-2 ? 0 : i === tier-2 ? 1 : 2) : 0], name === 'leggings' ? ['Black','Mood Indigo','Hot Fudge','Carbon','Almond Milk'][i] : null));
      render();
    }
    function render() {
      const t = total();
      R.dataset.mode = tier === 1 ? 'single' : 'bundle';
      R.querySelectorAll('[data-pk-tier]').forEach(e => {e.checked = Number(e.value) === tier;e.disabled=!!resume; e.closest('label').classList.toggle('is-active',e.checked);});
      $('[data-pk-qty-label]').textContent = label();
      $('[data-pk-colors-word]').textContent = tier === 1 ? 'Your item:' : 'Choose your bundle:';
      $('[data-pk-colors-value]').textContent = '';
      $('[data-pk-swatches]').hidden = true;
      $('[data-pk-qtysel]').hidden = true;
      const tiles = $('[data-pk-tiles]'); tiles.hidden = tier === 1 || !!resume;
      tiles.innerHTML = ['leggings','outfit','custom'].map((id,i) => '<div class="clx-pk__tile"><button type="button" class="clx-pk__tile-btn mm-preset" data-mm-preset="'+id+'" aria-pressed="'+(preset===id)+'">'+(i===2?'<div class="mm-preset-art">＋</div>':'<div class="mm-preset-art">'+Array.from({length:tier},(_,j)=>'<img src="'+esc(products[i===0?0:j<tier-2?0:j===tier-2?1:2].featured_image)+'" alt="" loading="lazy">').join('')+'</div>')+'<strong>'+['All Leggings','Everyday Outfit','Build Your Own'][i]+'</strong><small>'+ (i===2?'Choose every item':'Customize')+'</small></button></div>').join('');
      $('[data-pk-bundle]').hidden = false;
      $('[data-pk-slots]').dataset.count = tier;
      $('[data-pk-slots]').innerHTML = slots.map((it,i)=>'<button type="button" class="clx-pk__slot '+(it?'clx-pk__slot--filled':'clx-pk__slot--empty')+'" data-pk-slot="'+i+'" aria-label="'+(it?'Edit':'Add item to')+' slot '+(i+1)+'">'+(it?'<img class="clx-pk__slot-img" src="'+esc(img(it))+'" alt="'+esc(it.p.displayTitle)+'"><pk-t class="clx-pk__slot-text"><pk-t>'+esc(it.p.category)+'</pk-t><pk-t>'+esc(it.opts.filter(Boolean).join(' · '))+'</pk-t><pk-t>'+(!valid(it)?'Choose options':t.free.has(i)?'FREE':money(variant(it).price))+'</pk-t></pk-t>':'<pk-t class="clx-pk__slot-plus">+</pk-t>')+'</button>').join('');
      $('[data-pk-count]').textContent = slots.filter(valid).length+' / '+tier;
      $('[data-pk-total]').textContent = slots.every(Boolean) ? money(t.total) : 'Complete your bundle';
      $('[data-pk-was]').hidden = !slots.every(Boolean) || !t.saving;
      $('[data-pk-was]').textContent = money(t.subtotal);
      $('[data-pk-per]').hidden = !slots.every(Boolean) || tier===1;
      $('[data-pk-per-val]').textContent = money(Math.round(t.total/tier));
      $('.clx-pk__per-label').textContent = slots.every(it=>it?.p.category==='Leggings') ? '/legging' : ' average per item';
      $('[data-mm-price-note]').textContent = !config.enabled ? 'Preview only — no items will be added to your cart.' : tier===1 ? 'Price shown is for one item.' : (tier===5?'Two lowest-priced items free.':'Lowest-priced item free.')+' Offer applied automatically. Cannot be combined with other product offers.';
      $('[data-pk-atc]').textContent = busy ? 'Adding…' : !t.complete ? 'Choose your items & sizes' : config.enabled ? 'Add To Cart' : 'Preview Your Bundle';
      $('[data-pk-atc]').disabled = busy;
      $('[data-pk-atc]').setAttribute('aria-disabled',busy?'true':'false');
      if (section) section.querySelectorAll('.pdp-price-display').forEach(el=>{const value=el.querySelector('.pdp-sale-price'); if(value)value.textContent=slots.every(Boolean)?money(t.total):'Build your bundle'; const cmp=el.querySelector('.pdp-compare-price');if(cmp)cmp.textContent=t.saving?money(t.subtotal):''; el.querySelectorAll('.pdp-inline-promo-pill,.pdp-promo-pill').forEach(n=>n.hidden=true);});
      document.dispatchEvent(new CustomEvent('clx-pack:change',{detail:{sid:SID,tier,mode:'bundle',mixmatch:true,mainColour:slots[0]?.opts[0],colours:slots.filter(Boolean).map(it=>it.opts[0]),items:slots.filter(Boolean).map((it,i)=>({id:(variant(it)?.id||it.p.id)+'-'+i,image:img(it),title:it.p.displayTitle+' — '+it.opts.filter(Boolean).join(' / ')}))}}));
    }
    function show() {
      returnFocus = document.activeElement; savedOverflow=document.body.style.overflow;
      modal.inert=false; modal.setAttribute('aria-hidden','false'); modal.dataset.open='true'; document.body.style.overflow='hidden';
      M('[data-pk-close]').focus();
    }
    function close() {modal.dataset.open='false';modal.inert=true;modal.setAttribute('aria-hidden','true');document.body.style.overflow=savedOverflow||'';returnFocus?.focus();draft=null;}
    function catalog() {
      M('[data-mm-title]').textContent='Choose your item'; M('[data-mm-back]').hidden=true; M('[data-pk-confirm]').hidden=true;
      M('[data-mm-body]').innerHTML='<div class="mm-filters">'+['All','Leggings','Tops','Shorts'].map(c=>'<button type="button" data-mm-filter="'+c+'" aria-pressed="'+(c===filter)+'">'+c+'</button>').join('')+'</div><div class="mm-catalog">'+products.map((p,i)=>filter==='All'||p.category===filter?'<button type="button" data-mm-product="'+i+'"><img src="'+esc(p.featured_image)+'" alt="" loading="lazy"><strong>'+esc(p.displayTitle)+'</strong><small>'+money(p.price)+' · '+p.category+'</small></button>':'').join('')+'</div>';
    }
    function options() {
      const p=draft.p;
      M('[data-mm-title]').textContent=p.displayTitle; M('[data-mm-back]').hidden=false; M('[data-pk-confirm]').hidden=false;
      const v=variant(draft);M('[data-pk-confirm]').disabled=!v?.available;
      M('[data-pk-confirm]').textContent=v?.available?(slots[edit]?'Update Bundle':'Add to Bundle'):'Choose available options';
      if(v?._needsVerify){M('[data-pk-confirm]').disabled=true;M('[data-pk-confirm]').textContent='Checking availability…';
        liveVariant(p,v.id).then(fresh=>{Object.assign(v,fresh,{_needsVerify:false});if(draft?.p.id===p.id&&variant(draft)?.id===v.id)options();}).catch(()=>{if(draft?.p.id===p.id&&variant(draft)?.id===v.id){M('[data-pk-confirm]').disabled=true;M('[data-pk-confirm]').textContent='Could not verify — reselect to retry';}});
      }
      M('[data-mm-body]').innerHTML='<div class="mm-option-hero"><img src="'+esc(img(draft))+'" alt="'+esc(p.displayTitle)+'"><div>'+money(v?.price??p.price)+'<div class="mm-note">Choose this item’s own size.</div></div></div>'+p.options.map((_,i)=>i).sort((a,b)=>{const rank=i=>/length/i.test(optionName(p,i))?0:/size/i.test(optionName(p,i))?1:2;return rank(a)-rank(b);}).map(i=>'<fieldset class="mm-options"><legend>'+esc(optionName(p,i))+': <strong>'+esc(draft.opts[i]||'Choose')+'</strong></legend><div class="clx-pk-sheet__chips">'+[...new Set(p.variants.map(v=>v.options[i]))].map(value=>{const available=p.variants.some(v=>v.available&&v.options[i]===value&&v.options.every((o,j)=>j===i||!draft.opts[j]||draft.opts[j]===o));return '<button type="button" class="clx-pk-sheet__chip" data-mm-axis="'+i+'" data-mm-value="'+esc(value)+'" aria-pressed="'+(draft.opts[i]===value)+'" '+(!available?'disabled':'')+'>'+esc(value)+'</button>';}).join('')+'</div></fieldset>').join('')+'<button type="button" data-mm-reset>Reset options</button>';
    }
    function openSlot(i) {if(slots[i]?.locked){$('[data-mm-price-note]').textContent='This item is already in your cart. Edit it in the cart, or fill an empty slot here.';return;}edit=i;draft=slots[i]?{...slots[i],opts:[...slots[i].opts]}:null; filter='All';catalog();show();}
    function preview() {
      const t=total();M('[data-mm-title]').textContent='Your bundle';M('[data-mm-back]').hidden=true;M('[data-pk-confirm]').hidden=true;
      M('[data-mm-body]').innerHTML='<div class="mm-review">'+slots.map((it,i)=>'<div><img src="'+esc(img(it))+'" alt=""><div><strong>'+esc(it.p.displayTitle)+'</strong><small>'+esc(it.opts.join(' / '))+'</small></div><strong>'+(t.free.has(i)?'FREE':money(variant(it).price))+'</strong></div>').join('')+'<hr><strong>'+label()+' · '+money(t.total)+'</strong><p>This is an unpublished preview. Items have not been added to your live cart. Checkout testing becomes available after the new discount is activated.</p></div>';show();
    }
    async function add() {
      if(busy)return;
      if(!total().complete){openSlot(Math.max(0,slots.findIndex(it=>!valid(it))));return;}
      if(!config.enabled){preview();return;}
      busy=true;render();
      let transaction=null;
      try {
        // Refresh prices and availability immediately before submitting all lines together.
        const latest = await Promise.all(slots.map(it=>liveVariant(it.p,variant(it).id)));
        let changed=false;
        slots=slots.map((it,i)=>{const v=latest[i],old=variant(it);if(!v.available||v.price!==old.price)changed=true;Object.assign(old,v,{_needsVerify:false});return it;});
        if(changed)throw Error('Availability or price changed. Review your selections and try again.');
        const cr=await fetch(route+'cart.js');if(!cr.ok)throw Error('Could not verify your cart.');const cart=await cr.json();
        if(resume&&cart.items.filter(it=>it.properties?._clx_mixmatch===resume).reduce((s,it)=>s+it.quantity,0)!==existingCount)throw Error('Your cart changed. Reopen Complete your offer from the cart.');
        const id=resume||crypto.randomUUID();
        if(tier>1)transaction={id,before:cart.items.filter(it=>it.properties?._clx_mixmatch===id)};
        const response=await fetch(route+'cart/add.js',{clxManagedCart:true,method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({items:slots.filter(it=>!it.locked).map(it=>({id:variant(it).id,quantity:1,...(tier>1?{properties:{_clx_mixmatch:id,_clx_tier:String(tier)}}:{})}))})});
        const result=await response.json();if(!response.ok)throw Error(result.description||'Could not add the complete bundle.');
        location.assign(window.HL_BAG_URL || route+'cart?view=halara');
      } catch(e) {
        let message=e.message;
        if(transaction){
          try{
            const afterResponse=await fetch(route+'cart.js');if(!afterResponse.ok)throw Error();const after=await afterResponse.json();
            const quantities=new Map();transaction.before.forEach(it=>quantities.set(it.variant_id,(quantities.get(it.variant_id)||0)+it.quantity));
            const updates={};after.items.filter(it=>it.properties?._clx_mixmatch===transaction.id).forEach(it=>{const keep=Math.min(it.quantity,quantities.get(it.variant_id)||0);quantities.set(it.variant_id,(quantities.get(it.variant_id)||0)-keep);updates[it.key]=keep;});
            if(Object.keys(updates).length){const restored=await fetch(route+'cart/update.js',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({updates})});if(!restored.ok)throw Error();}
            message+=' Your bundle was not added.';
          }catch{message+=' Please review your cart before retrying; we could not confirm whether items were added.';}
        }
        $('[data-mm-price-note]').textContent=message;
      }
      finally {busy=false;const note=$('[data-mm-price-note]').textContent;render();$('[data-mm-price-note]').textContent=note;}
    }
    R.addEventListener('click',e=>{const p=e.target.closest('[data-mm-preset]'),slot=e.target.closest('[data-pk-slot]');if(p)setPreset(p.dataset.mmPreset);if(slot)openSlot(+slot.dataset.pkSlot);if(e.target.closest('[data-pk-atc]'))add();if(e.target.closest('[data-pk-cta]'))openSlot(0);});
    R.addEventListener('change',e=>{if(e.target.matches('[data-pk-tier]')){tier=+e.target.value;slots=slots.slice(0,tier);while(slots.length<tier)slots.push(null);if(tier===1&&!slots[0])slots[0]=fresh(products[0]);render();}});
    modal.addEventListener('click',e=>{
      if(e.target===modal||e.target.closest('[data-pk-close]'))return close();
      const f=e.target.closest('[data-mm-filter]'),p=e.target.closest('[data-mm-product]'),opt=e.target.closest('[data-mm-axis]');
      if(f){filter=f.dataset.mmFilter;catalog();}
      if(p){const item=products[+p.dataset.mmProduct];draft=draft?.p.id===item.id?draft:slots[edit]?.p.id===item.id?{...slots[edit],opts:[...slots[edit].opts]}:fresh(item);options();}
      if(opt){draft.opts[+opt.dataset.mmAxis]=opt.dataset.mmValue;options();M('[data-mm-axis="'+opt.dataset.mmAxis+'"][data-mm-value="'+CSS.escape(opt.dataset.mmValue)+'"]')?.focus();}
      if(e.target.closest('[data-mm-reset]')){draft.opts=draft.opts.map(()=> '');options();}
      if(e.target.closest('[data-mm-back]'))catalog();
      if(e.target.closest('[data-pk-confirm]')&&valid(draft)){slots[edit]={...draft,manual:true,opts:[...draft.opts]};preset='custom';close();render();$('[data-pk-slot="'+edit+'"]').focus();}
    });
    document.addEventListener('keydown',e=>{
      if(modal.dataset.open!=='true')return;
      if(e.key==='Escape'){e.preventDefault();e.stopImmediatePropagation();close();return;}
      if(e.key==='Tab'){const els=[...modal.querySelectorAll('button:not(:disabled),a,input')].filter(el=>el.getClientRects().length),first=els[0],last=els.at(-1);if(e.shiftKey&&document.activeElement===first){e.preventDefault();last.focus();}else if(!e.shiftKey&&document.activeElement===last){e.preventDefault();first.focus();}}
    },true);
    // Scope every native-control override to this section in the unpublished template.
    const css=document.createElement('style');css.textContent='.pp-section-'+SID+' .pdp-color-option-block{display:none!important}[data-hl-block="add_to_bag"]:has(#pdp-add-to-bag-'+CSS.escape(SID)+'){height:0!important;min-height:0!important;margin:0!important;padding:0!important;visibility:hidden!important}#pp-sticky-atc-'+CSS.escape(SID)+' .pp-sticky-product-info{display:none!important}';document.head.append(css);
    window.clxMixmatchAdd=window.clxMixmatchAdd||{};window.clxMixmatchAdd[SID]=add;
    section?.addEventListener('click',e=>{if(e.target.closest('.pdp-option-selector'))setTimeout(()=>{slots=slots.map(it=>{if(!it||it.locked||it.manual||it.p.category!=='Leggings')return it;return {...it,opts:it.opts.map((x,i)=>/size|length/i.test(optionName(it.p,i))?selected(i)||x:x)};});render();},0);});
    $('[data-pk-atc]').disabled=true;$('[data-pk-atc]').textContent='Loading bundle options…';
    try {
      products=await Promise.all(config.products.map(async spec=>{const r=await fetch(route+'products/'+encodeURIComponent(spec.handle)+'.js');if(!r.ok)throw Error('Bundle options could not load. Refresh to retry.');const p=await r.json();if(!p.variants?.length)throw Error('A bundle product is unavailable.');return {...mergeFull(p),category:spec.category,displayTitle:spec.title};}));
      R.dataset.mmVariantCounts=products.map(p=>p.variants.length).join(',');
      R.dataset.mmReady='true'; tier=[1,3,5].includes(+(new URLSearchParams(location.search).get('pack')))?+(new URLSearchParams(location.search).get('pack')):3;
      $('[data-pk-atc]').disabled=false;
      const resumeId=new URLSearchParams(location.search).get('complete_bundle');
      if(resumeId){
        const response=await fetch(route+'cart.js');if(!response.ok)throw Error('Could not restore your cart.');const cart=await response.json();
        const existing=cart.items.filter(it=>it.properties?._clx_mixmatch===resumeId);
        existingCount=existing.reduce((s,it)=>s+it.quantity,0);
        tier=existing[0]?.properties?._clx_tier==='5'?5:3;
        if(!existingCount||existingCount>=tier)throw Error('This bundle no longer needs completion. Return to your cart.');
        resume=resumeId;preset='custom';slots=[];
        for(const line of existing){const p=products.find(p=>p.id===line.product_id),v=p?.variants.find(v=>v.id===line.variant_id);if(!v)throw Error('A cart item is no longer eligible. Review your cart.');for(let i=0;i<line.quantity;i++)slots.push({p,opts:[...v.options],manual:true,locked:true});}
        while(slots.length<tier)slots.push(null);render();
      }else setPreset('leggings');
    } catch(e){$('[data-mm-price-note]').textContent=e.message;$('[data-pk-atc]').textContent='Bundle unavailable — refresh to retry';}
  };
  if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',start);else start();
})();
