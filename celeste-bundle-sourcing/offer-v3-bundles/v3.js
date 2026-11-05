// V3-style selectors layered over the preserved offer and supplier-mapping logic.
const baseRender=render;
const pairViews=Array(6).fill(0);
function choosePairColor(i,c){active=i;pairs[i].color=c;previewColor=c;pairViews[i]=0;render();}
render=function(){
 baseRender();
 const t=tiers[tier],p=pairs[active],half=t.n/2;
 const order=Array.from({length:half},(_,i)=>[i,i+half]).flat();
 $('pairs').innerHTML=order.map(i=>{
  const x=pairs[i],free=i>=half,label=free?(half===1?'Free pair':`Free pair ${i-half+1}`):(half===1?'Colour':`Pair ${i+1}`);
  const views=galleryItems(x.color??0,x.length);pairViews[i]=Math.min(pairViews[i],views.length-1);const photo=views[pairViews[i]];
  return `<article class="pair ${!shared&&active===i?'editing':''}" data-index="${i}">
   <button class="pairtitle" data-edit="${i}" aria-label="Edit fit for ${free?'free ':''}pair ${i+1}"><span class="number ${free?'free-number':''}">${i+1}</span>${label}</button>
   <div class="pair-image-wrap"><button class="pairphoto" data-photo="${i}" aria-label="Next photo of pair ${i+1}"><img src="${photo.src}" class="${photo.zoom?'detail-zoom':''}" alt="${colors[x.color??0][0]} leggings — ${photo.name}"></button>${free?'<span class="free-tag">FREE</span>':''}<div class="pair-dots" aria-label="Pair ${i+1} photos">${views.map((v,j)=>`<button data-pairview="${i},${j}" aria-label="Pair ${i+1}: ${v.name}" aria-pressed="${j===pairViews[i]}"><span></span></button>`).join('')}</div></div>
   <div class="pair-swatches" role="group" aria-label="Pair ${i+1} colour">${colors.map((c,j)=>`<button data-paircolor="${i},${j}" title="${c[0]}" aria-label="Pair ${i+1}: ${c[0]}" aria-pressed="${x.color===j}" style="--swatch:${c[1]}"><span></span></button>`).join('')}</div>
   <strong class="pair-color-name">${x.color===null?'Choose colour':colors[x.color][0]}</strong>
   ${shared?'':`<button class="fit-summary" data-edit="${i}">${x.size||'Choose size'} · ${x.length||'Choose length'} <span>Edit</span></button>`}
  </article>`;
 }).join('');
 document.querySelectorAll('[data-paircolor]').forEach(b=>b.onclick=()=>choosePairColor(...b.dataset.paircolor.split(',').map(Number)));
 document.querySelectorAll('[data-edit]').forEach(b=>b.onclick=()=>{active=+b.dataset.edit;previewColor=pairs[active].color??0;render();if(!shared)$('fitbuttons').scrollIntoView({behavior:'smooth',block:'center'});});
 document.querySelectorAll('[data-photo]').forEach(b=>b.onclick=()=>{const i=+b.dataset.photo;pairViews[i]=(pairViews[i]+1)%galleryItems(pairs[i].color??0,pairs[i].length).length;render();});
 document.querySelectorAll('[data-pairview]').forEach(b=>b.onclick=()=>{const [i,j]=b.dataset.pairview.split(',').map(Number);pairViews[i]=j;render();});
 $('gallerycolorname').textContent=colors[previewColor][0];
 $('gallerycolors').innerHTML=colors.map((c,i)=>`<button data-gallery="${i}" aria-label="Preview ${c[0]}" aria-pressed="${i===previewColor}" style="--swatch:${c[1]}"><span></span></button>`).join('');
 document.querySelectorAll('[data-gallery]').forEach(b=>b.onclick=()=>choosePairColor(active,+b.dataset.gallery));
 $('fitcontext').textContent=shared?`Choose one size and length for all ${t.n} pairs.`:`Choosing fit for ${active>=half?'free pair '+(active-half+1):'pair '+(active+1)}. Tap another pair to edit it.`;
 const headings=$('fitbuttons').querySelectorAll('.fit-heading');
 headings[0].insertAdjacentHTML('beforeend','<button class="guide-link" data-guide="length">▱ Compare Length</button>');
 headings[1].querySelector('span').remove();
 headings[1].insertAdjacentHTML('beforeend','<button class="guide-link" data-guide="size">▱ Size Guide</button>');
 document.querySelectorAll('[data-guide]').forEach(b=>b.onclick=()=>openGuide(b.dataset.guide));
 $('fitbuttons').querySelector('.supplier-fit-note').textContent='Choose your usual size. Options unavailable for your color and length are disabled.';
 $('selectionnote').textContent=pairs.slice(0,t.n).every(isComplete)?'✓ Your bundle is ready.':shared?'Select your size to complete your bundle.':'Choose a size and length for every pair.';
};
function openGuide(kind){
 $('guidecontent').innerHTML=kind==='length'?`<h2>Compare Length</h2><div class="length-guide"><figure><img src="${image(0)}" alt="Full-length black leggings"><figcaption><b>Full Length</b><br>Coverage to the ankle</figcaption></figure><figure><img src="${image(0,'Capri')}" alt="Black Capri leggings"><figcaption><b>Capri</b><br>Shorter leg length</figcaption></figure></div><p>Available lengths depend on your selected color and size. Exact inseam measurements vary by supplier variant.</p>`:`<h2>Size Guide</h2><p>Your selection maps to the supplier fit below.</p><table><thead><tr><th>Choose on this page</th><th>Supplier size</th></tr></thead><tbody>${Object.entries(sizeMap).map(([a,b])=>`<tr><td>${a}</td><td>${b.replaceAll('-','–')}</td></tr>`).join('')}</tbody></table><p>Small and Medium share one fit; Large and X-Large share one fit. These are not separate supplier measurements. Body measurements will be added after supplier verification.</p>`;
 $('guide').showModal();
}
const originalAdd=add;
add=function(){
 const missing=pairs.slice(0,tiers[tier].n).findIndex(p=>!isComplete(p));
 if(missing>=0){active=missing;render();$('customizer').scrollIntoView({behavior:'smooth',block:'start'});if(!pairs[missing].size||!pairs[missing].length)$('fitbuttons').querySelector('button:not([disabled])').focus({preventScroll:true});else document.querySelector(`[data-paircolor^="${missing},"]`).focus({preventScroll:true});return;}
 originalAdd();
};
const resetBase=$('reset').onclick;
function defaults(){pairs.forEach(p=>{p.color=0;p.length='Full Length'});pairViews.fill(0);galleryIndex=0;renderGallery.lastKey=null;}
defaults();render();
$('reset').onclick=()=>{resetBase();defaults();render();};
$('add').onclick=$('stickyadd').onclick=()=>add();
$('closeguide').onclick=()=>$('guide').close();
$('help').onclick=$('footerfit').onclick=()=>openGuide('size');
$('menu').onclick=()=>$('navigation').showModal();$('closenav').onclick=()=>$('navigation').close();
document.querySelectorAll('#navigation a').forEach(a=>a.onclick=()=>$('navigation').close());
$('searchbutton').onclick=()=>{$('related').scrollIntoView({behavior:'smooth',block:'start'});$('stylesearch').focus({preventScroll:true});};
$('stylesearch').oninput=()=>{const query=$('stylesearch').value.toLowerCase();document.querySelectorAll('[data-related]').forEach(b=>b.hidden=!referenceProducts[+b.dataset.related].name.toLowerCase().includes(query));};
document.querySelectorAll('[data-related]').forEach(b=>b.onclick=()=>{
 const product=referenceProducts[+b.dataset.related];
 $('guidecontent').innerHTML=`<h2>${product.name}</h2><img src="${product.image}" alt="${product.name}" style="max-height:45vh;max-width:100%;display:block;margin:auto"><p><s>${product.compare}</s> <b>${product.price}</b></p><p>Related style from your existing store. This preview does not place orders for recommended products.</p>`;
 $('guide').showModal();
});
