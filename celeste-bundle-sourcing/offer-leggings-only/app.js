const colors=[['Black','#171717'],['Grey','#72787b'],['Brown','#382426'],['Red','#df201f'],['Army Green','#444e31'],['Heather Grey','#626464']];
const sizeMap={'Small':'Small-Medium','Medium':'Small-Medium','Large':'Large-X-Large','X-Large':'Large-X-Large','2XL':'XX-Large','3XL':'3X-Large','4XL':'4X-Large'};
const lengths=['Full Length','Capri'];
const offerImage='assets/leggings-model-cutout.png';
const image=(i,length='Full Length')=>length==='Capri'&&supplierCatalog.images[colors[i][0]].Capri?supplierCatalog.images[colors[i][0]].Capri.file:`assets/gallery/${colors[i][0].toLowerCase().replaceAll(' ','-')}/walking.png`;


const galleryNames=['Walking view','Waistband detail','Shape and support','Stretch pose','Front view','Back view','Pocket detail','Rear detail'];
const gallerySlugs=['walking','waistband','shape-support','stretch-pose','front','back','pocket','rear-detail'];
function galleryItems(i,length){
 const color=colors[i][0].toLowerCase().replaceAll(' ','-');
 if(length==='Capri'&&supplierCatalog.images[colors[i][0]].Capri)return [{src:image(i,length),name:'Capri supplier photo',zoom:false}];
 return gallerySlugs.map((slug,k)=>{
  let source=slug,zoom=false;
  if(i!==0&&k===7){source='back';zoom=true;}
  if(i===5&&k===1){source='front';zoom=true;}
  if(i===5&&k===2)source='walking';
  return {src:`assets/gallery/${color}/${source}.png`,name:galleryNames[k],zoom};
 });
}
function renderGallery(length){
 const galleryKey=`${previewColor}:${length||'Full Length'}`;
 if(renderGallery.lastKey!==galleryKey){galleryIndex=0;renderGallery.lastKey=galleryKey;}
 const items=galleryItems(previewColor,length);galleryIndex=Math.min(galleryIndex,items.length-1);const selected=items[galleryIndex];
 $('hero').src=selected.src;$('hero').alt=`${colors[previewColor][0]} leggings — ${selected.name}`;$('hero').classList.toggle('detail-zoom',selected.zoom);
 $('gallerycaption').textContent=`${colors[previewColor][0]} · ${galleryIndex+1} / ${items.length} · ${selected.name}`;
 $('galleryviews').innerHTML=items.map((v,i)=>`<button data-view="${i}" aria-label="${v.name}" aria-pressed="${i===galleryIndex}"><img src="${v.src}" class="${v.zoom?'detail-zoom':''}" alt="${v.name}"></button>`).join('');
 document.querySelectorAll('[data-view]').forEach(b=>b.onclick=()=>{galleryIndex=+b.dataset.view;renderGallery(length)});
}

function matches(p){return Object.entries(supplierCatalog.variants).filter(([id,v])=>(p.color===null||v[2]===colors[p.color][0])&&(!p.size||v[1]===sizeMap[p.size])&&(!p.length||v[0]===p.length));}
function allowed(k,value){const targets=shared?pairs.slice(0,tiers[tier].n):[pairs[active]];return targets.every(p=>matches({...p,[k]:value}).length);}
function normalize(){pairs.forEach(p=>{if(!matches(p).length)p.size='';if(!matches(p).length)p.length='';});if(shared&&pairs.slice(0,tiers[tier].n).some(p=>p.size!==pairs[active].size||p.length!==pairs[active].length))shared=false;}
const tiers=[{price:109.99,n:2,title:'Buy 1, Get 1 FREE',detail:'2 leggings total'},{price:159,n:4,title:'Buy 2, Get 2 FREE',detail:'4 leggings total',badge:'RECOMMENDED'},{price:189,n:6,title:'Buy 3, Get 3 FREE',detail:'6 leggings total',badge:'BEST VALUE'}];

const $=id=>document.getElementById(id);let tier=1,active=0,shared=true,cart=null,previewColor=0,shipping=0;let galleryIndex=0;let pairs=Array.from({length:6},()=>({color:null,size:'',length:''}));
function isComplete(p){return p.color!==null&&p.size&&p.length&&matches(p).length>0}
function setTier(t){tier=t;active=Math.min(active,tiers[tier].n-1);previewColor=pairs[active].color??0;render()}
function offerDetails(i){
 const row=(title,sub)=>`<span class="offer-detail-row"><span class="detail-check" aria-hidden="true">✓</span><span><strong>${title}</strong><small>${sub}</small></span></span>`;
 return `<span class="offer-details" id="offer-details-${i}" ${tier===i?'':'hidden'}>${row(`${i+1} FREE leggings ${i===0?'pair':'pairs'}`,`Choose the color and fit of all ${(i+1)*2} pairs. Every free pair is yours to customize.`)}</span>`;
}
function render(){normalize();const t=tiers[tier],visible=pairs.slice(0,t.n),p=pairs[active],done=visible.filter(isComplete).length;
 $('offers').innerHTML=tiers.map((x,i)=>`<button class="offer ${i===tier?'selected':''}" data-tier="${i}" aria-pressed="${i===tier}" aria-expanded="${i===tier}" aria-controls="offer-details-${i}"><span class="bundle-art paid-free-art"><span class="paid-stack">${Array.from({length:i+1},()=>'<img src="'+offerImage+'" alt="paid leggings">').join('')}<small>${i+1} paid</small></span><b class="offer-plus">+</b><span class="free-stack">${Array.from({length:i+1},()=>'<img src="'+offerImage+'" alt="free leggings">').join('')}<small>${i+1} FREE</small></span></span><span class="offercopy"><strong>${x.title.replace(' + ',' + ')}</strong><span class="unitprice">$${(x.price/x.n).toFixed(2)} per pair</span><small>${x.detail}</small></span><span class="offerprice">$${x.price}</span>${x.badge?`<span class="badge">${x.badge}</span>`:''}${offerDetails(i)}</button>`).join('');
 $('offerbanner').textContent=t.title.toUpperCase();
 document.querySelector('.instruction').textContent=`✓ Choose a color for every pair — ${t.n/2} paid + ${t.n/2} FREE.`;
 document.querySelectorAll('[data-tier]').forEach(b=>b.onclick=()=>setTier(+b.dataset.tier));
 $('progress').textContent=`${done} of ${t.n} pairs ready`; $('pairs').style.setProperty('--count',t.n);
 $('pairs').innerHTML=visible.map((x,i)=>`<article class="pair ${i===active?'active':''}"><button class="pairtitle" data-pair="${i}" aria-label="Customize pair ${i+1}" aria-pressed="${i===active}"><span class="number ${i>=t.n/2?'free-number':''}">${i+1}</span>${i>=t.n/2?'Free '+(i-t.n/2+1):'Pair '+(i+1)}</button><button class="pairphoto" data-pair="${i}" aria-label="Preview pair ${i+1}"><img src="${image(x.color??0,x.length)}" alt="${colors[x.color??0][0]} leggings">${i>=t.n/2?'<span class="free-tag">FREE</span>':''}</button><div class="pair-swatches" role="group" aria-label="Pair ${i+1} colour">${colors.map((c,j)=>`<button data-paircolor="${i},${j}" title="${c[0]}" aria-label="Pair ${i+1}: ${c[0]}" aria-pressed="${x.color===j}" style="--swatch:${c[1]}"></button>`).join('')}</div><strong>${x.color===null?'Choose colour':colors[x.color][0]}</strong><button class="fit-summary" data-pair="${i}">${x.size?x.size+' · '+(x.length||'Choose length'):'Select fit below'}${!shared?' · Edit':''}</button></article>`).join('');
 document.querySelectorAll('[data-pair]').forEach(b=>b.onclick=()=>{active=+b.dataset.pair;previewColor=pairs[active].color??0;render()});
 document.querySelectorAll('[data-paircolor]').forEach(b=>b.onclick=()=>{const [i,c]=b.dataset.paircolor.split(',').map(Number);active=i;pairs[i].color=c;previewColor=c;render()});
 const sizes=Object.keys(sizeMap);
 const options=(k,values)=>values.map(x=>`<button data-fit="${k}" data-value="${x}" aria-pressed="${p[k]===x}" ${allowed(k,x)?'':'disabled'}>${x}</button>`).join('');
 $('fitbuttons').innerHTML=`<div class="fit-heading"><h3>Length <span>${p.length}</span></h3></div><div class="length-grid">${options('length',lengths)}</div><div class="fit-heading"><h3>Select Size</h3><span>${shared?'For every pair':'For pair '+(active+1)}</span></div><div class="size-grid">${options('size',sizes)}</div><p class="supplier-fit-note">Small & Medium share the supplier’s S–M fit; Large & X-Large share L–XL. Disabled options are not listed for your selected combination.</p>`;
 document.querySelectorAll('[data-fit]').forEach(b=>b.onclick=()=>{const k=b.dataset.fit;if(!allowed(k,b.dataset.value))return;if(shared)pairs.forEach(x=>x[k]=b.dataset.value);else pairs[active][k]=b.dataset.value;render()});
 for(const [k,values] of [['size',sizes],['length',lengths]])$(k).innerHTML=`<option value="">Choose ${k}</option>`+values.map(x=>`<option ${p[k]===x?'selected':''} ${allowed(k,x)?'':'disabled'}>${x}</option>`).join('');
 $('samefit').checked=shared;
 $('colortitle').textContent=p.color===null?'Choose your color':`Color: ${colors[p.color][0]}`;$('pairlabel').textContent=`Editing ${active>=t.n/2?'free pair '+(active-t.n/2+1):'pair '+(active+1)}`;
 $('swatches').innerHTML=colors.map((c,i)=>`<button class="swatch ${p.color===i?'selected':''}" data-color="${i}" aria-label="${c[0]}" title="${c[0]}" aria-pressed="${p.color===i}"><span style="background:${c[1]}">${p.color===i?'✓':''}</span><small>${c[0]}</small></button>`).join('');
 document.querySelectorAll('[data-color]').forEach(b=>b.onclick=()=>{p.color=+b.dataset.color;previewColor=p.color;render();$('selectionnote').textContent=`${colors[p.color][0]} selected for ${active>=t.n/2?'free pair '+(active-t.n/2+1):'pair '+(active+1)}.`});
 renderGallery(p.length);
 $('gallerycolors').innerHTML=colors.map((c,i)=>`<button data-gallery="${i}" class="${i===previewColor?'active':''}" aria-label="Preview ${c[0]}"><img src="${image(i)}" alt="${c[0]}"></button>`).join('');document.querySelectorAll('[data-gallery]').forEach(b=>b.onclick=()=>{previewColor=+b.dataset.gallery;render()});
 $('copycolor').disabled=p.color===null||t.n===1;$('next').disabled=t.n===1;$('next').textContent=active===t.n-1?'First pair →':'Next pair →';
 $('giftheading').textContent='GIFTS UNLOCKED';
 $('giftcards').innerHTML=Array.from({length:3},(_,i)=>`<div class="gift ${i<=tier?'':'locked'}"><img src="${offerImage}" alt="Free leggings pair ${i+1}"><strong>Free pair ${i+1}</strong><small>${i<=tier?'Choose your color & fit':'Unlocked with Buy '+(i+1)}</small><span class="status">${i<=tier?'✓ FREE':'🔒 Locked'}</span></div>`).join('');
 $('upgrade').hidden=tier===2;$('upgrade').textContent=`Add $${(tiers[Math.min(tier+1,2)].price-t.price).toFixed(2)}: get 2 more leggings pairs →`;
 $('add').textContent=done===t.n?`+ ADD TO BAG   $${(t.price+shipping).toFixed(2)}  →`:!p.size||!p.length?'SELECT YOUR SIZE & LENGTH →':`CHOOSE YOUR COLOURS · ${done}/${t.n} READY`; $('installment').textContent='$'+((t.price+shipping)/4).toFixed(2);
 $('stickyadd').textContent=done===t.n?'Add My Bundle':!p.size||!p.length?'Choose your fit':'Finish your colors';$('stickyprice').textContent=`$${(t.price+shipping).toFixed(2)}`;
 $('summary').textContent=`${t.n} leggings pairs · ${t.n/2} paid + ${t.n/2} FREE`;
 $('selectionnote').textContent=done===t.n?'All set. Every pair is ready to add.':shared?'Choose your fit once. Pick a color for each pair.':'Customize the size, length and color of each pair.';
}
for(const k of ['size','length'])$(k).onchange=()=>{const value=$(k).value;if(shared)pairs.forEach(p=>p[k]=value);else pairs[active][k]=value;render()};
 $('samefit').onchange=()=>{shared=$('samefit').checked;if(shared){const p=pairs[active];pairs.forEach(x=>{x.size=p.size;x.length=p.length})}render()};
 $('copycolor').onclick=()=>{pairs.slice(0,tiers[tier].n).forEach(p=>p.color=pairs[active].color);render()};$('next').onclick=()=>{active=(active+1)%tiers[tier].n;previewColor=pairs[active].color??previewColor;render()};$('upgrade').onclick=()=>setTier(tier+1);
function showCart(){const dialog=$('cart');if(!cart){$('cartlines').innerHTML='<p>Your preview bag is empty. Choose an offer and customize your pairs first.</p>';$('carttotal').textContent='$0'}else{$('cartlines').innerHTML=cart.pairs.map((p,i)=>`<div class="cartline"><img src="${image(p.color,p.length)}" alt="${colors[p.color][0]} leggings"><div><strong>${colors[p.color][0]} leggings</strong><small>${p.size} · ${p.length}</small><small>Supplier: ${sizeMap[p.size]} · ASIN ${matches(p)[0][0]}</small></div><span>${i>=cart.pairs.length/2?'FREE pair':'Included'}</span></div>`).join('');$('cartlines').insertAdjacentHTML('beforeend',`<p>${cart.shipping?'Express shipping · $9.99':'Standard shipping · FREE'}</p>`);$('carttotal').textContent=`$${cart.price.toFixed(2)}`}dialog.showModal()}
function add(){const t=tiers[tier],missing=pairs.slice(0,t.n).findIndex(p=>!isComplete(p));if(missing>=0){active=missing;render();$('customizer').scrollIntoView({behavior:'smooth',block:'center'});if(!pairs[active].size||!pairs[active].length)$('fitbuttons').querySelector('button').focus();else $('swatches').querySelector('button').focus();return}cart={tier,price:t.price+shipping,shipping,pairs:pairs.slice(0,t.n).map(p=>({...p,supplierSize:sizeMap[p.size],asin:matches(p)[0][0]}))};$('bagcount').textContent=t.n;showCart()}
 $('add').onclick=add;$('stickyadd').onclick=add;$('bag').onclick=showCart;$('closecart').onclick=$('continue').onclick=()=>$('cart').close();
function view(mobile){document.body.classList.toggle('mobile',mobile);$('desktop').setAttribute('aria-pressed',!mobile);$('mobile').setAttribute('aria-pressed',mobile)}$('mobile').onclick=()=>view(true);$('desktop').onclick=()=>view(false);
 document.querySelectorAll('[data-shipping]').forEach(b=>b.onclick=()=>{shipping=+b.dataset.shipping;document.querySelectorAll('[data-shipping]').forEach(x=>{x.classList.toggle('selected',x===b);x.setAttribute('aria-pressed',x===b)});render()});
 $('reset').onclick=()=>{tier=1;active=0;shared=true;previewColor=0;cart=null;shipping=0;document.querySelectorAll('[data-shipping]').forEach(b=>{b.classList.toggle('selected',+b.dataset.shipping===0);b.setAttribute('aria-pressed',+b.dataset.shipping===0)});pairs=Array.from({length:6},()=>({color:null,size:'',length:''}));$('bagcount').textContent='0';if($('cart').open)$('cart').close();render()};
if(new URLSearchParams(location.search).get('view')==='mobile')view(true);render();
