/* Individually reviewed videos and exact, traceable Foreplay copy selections. */
window.KaloRIP = (() => {
  const esc = s => String(s ?? '').replace(/[&<>"']/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
  const KEY = 'legads.kalorip.likes.v1';
  let data, pending, dialog, returnFocus, previousOverflow, q='', angle='', batch='', onlyLiked=false;
  let liked = new Set();
  try { const saved=JSON.parse(localStorage.getItem(KEY)||'[]'); if(Array.isArray(saved)) liked=new Set(saved); } catch {}
  const duration = n => `${Math.floor(n/60)}:${String(Math.round(n%60)).padStart(2,'0')}`;
  const sourceLink = id => `/foreplay/#${encodeURIComponent(id)}`;
  function notify(text) { const el=document.querySelector('#kr-message'); if(el) el.textContent=text; }
  async function copy(text,button) {
    try { await navigator.clipboard.writeText(text); const before=button.textContent;button.textContent='Copied';setTimeout(()=>{if(button.isConnected)button.textContent=before;},1500); }
    catch { notify('Copy was blocked. Select the visible text to copy it.'); }
  }
  function likeButton(v) {return `<button type="button" class="kr-like" data-like="${v.id}" aria-pressed="${liked.has(v.id)}">${liked.has(v.id)?'♥ Liked':'♡ Like'}</button>`;}
  function toggle(id) {
    liked.has(id)?liked.delete(id):liked.add(id);
    try { localStorage.setItem(KEY,JSON.stringify([...liked])); } catch { notify('Your browser could not save this like.'); }
    document.querySelectorAll(`[data-like="${id}"]`).forEach(b=>{b.textContent=liked.has(id)?'♥ Liked':'♡ Like';b.setAttribute('aria-pressed',String(liked.has(id)));});
    const count=document.querySelector('#kr-liked-count');if(count)count.textContent=liked.size;
    if(onlyLiked)drawCards();
  }
  function variation(v,i) {
    const x=v.variations[i];
    return `<section class="kr-variation" aria-label="Variation ${i+1}">
      <header><h3>Variation ${i+1} · ${esc(x.angle)}</h3><button data-copy-all="${v.id}:${i}">Copy complete variation</button></header>
      <p class="kr-match">${esc(x.reason)}</p>
      ${['primary','headline','description'].map(key=>`<div class="kr-copy-field"><div><strong>${key==='primary'?'Primary text':key==='headline'?'Headline':'Description / credibility'}</strong><button data-copy="${v.id}:${i}:${key}">Copy ${key==='primary'?'primary text':key}</button></div><p class="kr-copy">${esc(x.copy[key])}</p></div>`).join('')}
      <details class="kr-provenance"><summary>Source copy from Foreplay Static Winners</summary>
      <p>Primary text: <a href="${sourceLink(x.sourceAdId)}" target="_blank" rel="noopener">${esc(x.sourceAdId)} · ${esc(x.sourceTitle)}</a></p>
      <p>Headline: ${esc(x.fieldSources.headline.label)} · Description: ${esc(x.fieldSources.description.label)}</p>
      <p>Wording, emojis and line breaks preserved from the existing library.</p></details>
    </section>`;
  }
  function card(v) {
    const x=v.variations[0];
    return `<article class="kr-card" id="kalorip-${v.id}">
      <div class="kr-card-top"><span>#${v.id} · ${duration(v.duration)}</span>${likeButton(v)}</div>
      <h2><button data-open="${v.id}">${esc(v.title)}</button></h2>
      <button class="kr-poster" data-open="${v.id}" aria-label="Play video ${v.id}: ${esc(v.title)}"><img src="${v.poster}" alt="${esc(v.title)}" loading="lazy"><span>▶ Watch & review</span></button>
      <div class="kr-tags"><span>${esc(v.angle)}</span><span>${esc(v.batchLabel)}</span></div>
      <p class="kr-summary">${esc(v.summary)}</p>
      <div class="kr-card-copy"><strong>Primary text · Variation 1</strong><p class="kr-copy">${esc(x.copy.primary)}</p></div>
      <div class="kr-card-copy"><strong>Headline</strong><p class="kr-copy">${esc(x.copy.headline)}</p></div>
      <div class="kr-card-copy"><strong>Description / credibility</strong><p class="kr-copy">${esc(x.copy.description)}</p></div>
      <button class="kr-open" data-open="${v.id}">View all 5 copy variations ↗</button>
      <a class="kr-download" href="${v.video}" download="${esc(v.filename)}">Download video ↓</a>
    </article>`;
  }
  function drawCards() {
    const cards=document.querySelector('#kr-grid');if(!cards||!data)return;
    const rows=data.videos.filter(v=>(!angle||v.angle===angle)&&(!batch||v.batch===batch)&&(!onlyLiked||liked.has(v.id))&&(!q||`${v.id} ${v.title} ${v.summary} ${v.variations.map(x=>x.copy.primary).join(' ')}`.toLowerCase().includes(q.toLowerCase())));
    cards.innerHTML=rows.length?rows.map(card).join(''):'<p class="kr-empty">No videos match these filters.</p>';
    document.querySelector('#kr-count').textContent=`${rows.length} of ${data.videos.length} videos`;
  }
  function close() {if(!dialog)return;dialog.querySelector('video')?.pause();dialog.close();dialog.remove();dialog=null;document.body.style.overflow=previousOverflow;returnFocus?.focus({preventScroll:true});}
  function open(id,trigger) {
    const v=data.videos.find(x=>x.id===id);if(!v)return;close();returnFocus=trigger;previousOverflow=document.body.style.overflow;
    document.querySelectorAll('video').forEach(el=>el.pause());
    dialog=document.createElement('dialog');dialog.className='kr-dialog';dialog.setAttribute('aria-labelledby','kr-dialog-title');
    dialog.innerHTML=`<header class="kr-dialog-header"><div><small>KaloRIP · #${v.id} · ${duration(v.duration)}</small><h2 id="kr-dialog-title">${esc(v.title)}</h2></div><div>${likeButton(v)}<button data-kr-close autofocus aria-label="Close video details">Close ✕</button></div></header>
      <div class="kr-dialog-body"><aside class="kr-video-side"><video controls playsinline preload="metadata" poster="${v.poster}" src="${v.video}"></video><a href="${v.video}" download="${esc(v.filename)}">Download video ↓</a><h3>Creative focus</h3><p>${esc(v.summary)}</p><details><summary>Video review notes</summary><p>${esc(v.review.visual)}</p><p>${esc(v.review.audio)}</p>${v.review.offerNote?`<p>${esc(v.review.offerNote)}</p>`:''}<small>Reviewed with timestamped frames and a local speech transcript.</small></details></aside>
      <div class="kr-copy-side"><div class="kr-copy-intro"><h2>Ad Copy Variations</h2><p>Five options selected for this video from Foreplay Static Winners. Offers stay in headlines; descriptions provide credibility.</p><button data-copy-five="${v.id}">Copy all 5 variations</button></div>${v.variations.map((_,i)=>variation(v,i)).join('')}</div></div>`;
    document.body.append(dialog);dialog.addEventListener('cancel',e=>{e.preventDefault();close();});dialog.addEventListener('click',e=>{if(e.target===dialog)close();});
    dialog.showModal();document.body.style.overflow='hidden';
  }
  function block(x,i) {return `Variation ${i+1}\n\nPrimary text\n${x.copy.primary}\n\nHeadline\n${x.copy.headline}\n\nDescription\n${x.copy.description}`;}
  document.addEventListener('click',e=>{
    const b=e.target.closest('button');if(!b||!b.closest('.kr-page,.kr-dialog'))return;
    if(b.hasAttribute('data-kr-close'))return close();
    if(!data)return;
    if(b.dataset.like)return toggle(b.dataset.like);
    if(b.dataset.open)return open(b.dataset.open,b);
    if(b.dataset.copy){const[id,i,key]=b.dataset.copy.split(':');return copy(data.videos.find(v=>v.id===id).variations[+i].copy[key],b);}
    if(b.dataset.copyAll){const[id,i]=b.dataset.copyAll.split(':');return copy(block(data.videos.find(v=>v.id===id).variations[+i],+i),b);}
    if(b.dataset.copyFive)return copy(data.videos.find(v=>v.id===b.dataset.copyFive).variations.map(block).join('\n\n──────────\n\n'),b);
  });
  window.addEventListener('hashchange',()=>{if(!location.hash.startsWith('#/kalorip'))close();});
  async function paint() {
    const app=document.querySelector('#app');app.innerHTML='<p class="kr-loading">Loading KaloRIP videos…</p>';
    try { if(!data){pending ||=fetch('/data/kalorip.json',{cache:'no-cache'}).then(r=>{if(!r.ok)throw Error('load');return r.json();});data=await pending;} }
    catch {pending=null;if(location.hash.startsWith('#/kalorip'))app.innerHTML='<p>Could not load KaloRIP. <button id="kr-retry">Try again</button></p>';document.querySelector('#kr-retry')?.addEventListener('click',paint);return;}
    if(!location.hash.startsWith('#/kalorip'))return;
    app.innerHTML=`<section class="kr-page"><div class="kr-heading"><div><p class="kr-eyebrow">VIDEO CREATIVE LIBRARY</p><h1>KaloRIP</h1><p>${data.videos.length} videos · ${data.videos.length*5} matched copy variations · Selected from <a href="/#/foreplay-static-winners">Foreplay Static Winners</a></p></div><p>Likes are saved on this browser.</p></div>
      <div class="kr-filters"><label>Search videos<input id="kr-search" type="search" value="${esc(q)}" placeholder="Hook, benefit or video number…"></label><label>Creative angle<select id="kr-angle"><option value="">All angles</option>${[...new Set(data.videos.map(v=>v.angle))].sort().map(a=>`<option ${angle===a?'selected':''}>${esc(a)}</option>`).join('')}</select></label><label>Batch<select id="kr-batch"><option value="">Both batches</option>${[...new Map(data.videos.map(v=>[v.batch,v.batchLabel]))].map(([id,name])=>`<option value="${id}" ${batch===id?'selected':''}>${name}</option>`).join('')}</select></label><label class="kr-liked-filter"><input type="checkbox" id="kr-liked" ${onlyLiked?'checked':''}> Liked only (<span id="kr-liked-count">${liked.size}</span>)</label><span id="kr-count"></span></div>
      <p id="kr-message" role="status" aria-live="polite"></p><div class="kr-grid" id="kr-grid"></div></section>`;
    document.querySelector('#kr-search').addEventListener('input',e=>{q=e.target.value;drawCards();});
    document.querySelector('#kr-angle').addEventListener('change',e=>{angle=e.target.value;drawCards();});
    document.querySelector('#kr-batch').addEventListener('change',e=>{batch=e.target.value;drawCards();});
    document.querySelector('#kr-liked').addEventListener('change',e=>{onlyLiked=e.target.checked;drawCards();});drawCards();
  }
  return {paint};
})();
