/* Individually reviewed videos and exact, traceable Foreplay copy selections. */
window.KaloRIP = (() => {
  const esc = s => String(s ?? '').replace(/[&<>"']/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
  const KEY = 'legads.kalorip.likes.v1';
  let data, pending, dialog, returnFocus, previousOverflow, q='', angle='', batch='', onlyLiked=false;
  let liked = new Set();
  try { const saved=JSON.parse(localStorage.getItem(KEY)||'[]'); if(Array.isArray(saved)) liked=new Set(saved); } catch {}
  const duration = n => `${Math.floor(n/60)}:${String(Math.round(n%60)).padStart(2,'0')}`;
  const sourceLink = id => `/foreplay/#${encodeURIComponent(id)}`;
  const originalUrls=new Map();
  async function originalUrl(v,button) {
    if(v.video)return v.video;
    if(originalUrls.has(v.id))return originalUrls.get(v.id);
    const task=(async()=>{const chunks=[];const parts=v.originalFile.parts;
      for(let i=0;i<parts.length;i++){button.textContent=`Loading original · part ${i+1}/${parts.length}…`;const url=new URL(parts[i].url);const response=await fetch(url.pathname);if(!response.ok)throw Error('Original part could not be loaded.');const bytes=await response.arrayBuffer();if(bytes.byteLength!==parts[i].bytes)throw Error('Original part is incomplete.');chunks.push(bytes);}
      button.textContent='Verifying original quality…';const blob=new Blob(chunks,{type:'video/mp4'});const hash=Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256',await blob.arrayBuffer())),n=>n.toString(16).padStart(2,'0')).join('');if(hash!==v.sha256)throw Error('Original checksum did not match.');return URL.createObjectURL(blob);
    })();originalUrls.set(v.id,task);try{return await task;}catch(error){originalUrls.delete(v.id);throw error;}
  }
  function downloadControl(v) {return v.video?`<a class="kr-download" href="${v.video}" download="${esc(v.filename)}">Download original video ↓</a>`:`<button class="kr-download" data-download-original="${v.id}">Download original video · ${(v.bytes/1000000).toFixed(1)} MB ↓</button>`;}
  function notify(text) { const el=document.querySelector('#kr-message'); if(el) el.textContent=text; }
  async function copy(text,button) {
    try { await navigator.clipboard.writeText(text); const before=button.textContent;button.textContent='Copied';setTimeout(()=>{if(button.isConnected)button.textContent=before;},1500); }
    catch { notify('Copy was blocked. Select the visible text to copy it.'); }
  }
  function likeButton(v) {return `<button type="button" class="kr-like" data-like="${v.id}" aria-pressed="${liked.has(v.id)}">${liked.has(v.id)?'♥ Liked':'♡ Like'}</button>`;}
  function originalFile(v) {
    const f=v.originalFile;
    return `<details class="kr-original"><summary>Original file · local / OneDrive</summary><p><strong>${v.width} × ${v.height} · ${(v.bytes/1000000).toFixed(1)} MB</strong><br>${esc(f.quality)}</p><p>Filename</p><code>${esc(v.filename)}</code><p>Local file</p><code>${esc(f.localPath)}</code><button data-original="${v.id}:local">Copy local path</button><p>OneDrive-relative file path</p><code>${esc(f.oneDriveRelativePath)}</code><button data-original="${v.id}:onedrive">Copy OneDrive path</button><p>${esc(f.accessNote)}</p>${f.parts?`<p>This original is hosted in ${f.parts.length} byte parts because of Vercel’s file limit. The player and download button reassemble the exact MP4 and verify its checksum.</p><a href="/kalorip/retrieve-original.py" download>Download original retrieval script</a>`:""}<p>If an upload tool reaches its file-size limit, retrieve this original file and use an upload method that supports its full size.</p><p>SHA-256</p><code>${esc(v.sha256)}</code><button data-original="${v.id}:handoff">Copy upload handoff</button></details>`;
  }
  function uploadHandoff(v) {const f=v.originalFile;return `KaloRIP #${v.id}: ${v.title}\n\nUse the original-quality video for the Meta creative upload.\nFilename: ${v.filename}\nResolution: ${v.width} x ${v.height}\nSize: ${v.bytes} bytes (${(v.bytes/1000000).toFixed(1)} MB)\nDuration: ${v.duration.toFixed(2)} seconds\nDirect original download: ${f.downloadUrl||"Multipart original; concatenate the following parts in order"}${f.parts?"\n"+f.parts.map((p,i)=>`Part ${i+1}: ${p.url} (${p.bytes} bytes; SHA-256 ${p.sha256})`).join("\n"):""}\nLocal original file: ${f.localPath}\nOneDrive-relative file path: ${f.oneDriveRelativePath}\nSHA-256: ${v.sha256}\nQuality: ${f.quality}\n\nIf your upload tool exceeds its file-size limit, retrieve this exact original locally or from OneDrive and use an upload method that supports the full file size. Do not substitute the poster or a compressed preview. ${f.accessNote}\n\nFive matched ad-copy options: https://leggings-ad-library.vercel.app/#/kalorip\nMachine-readable file and copy manifest: https://leggings-ad-library.vercel.app/data/kalorip.json\nOriginal retrieval script: https://leggings-ad-library.vercel.app/kalorip/retrieve-original.py`;}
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
      ${downloadControl(v)}
      ${originalFile(v)}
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
      <div class="kr-dialog-body"><aside class="kr-video-side"><video controls playsinline preload="metadata" poster="${v.poster}" ${v.video?`src="${v.video}"`:""}></video><a href="${v.video}" download="${esc(v.filename)}">Download video ↓</a><h3>Creative focus</h3><p>${esc(v.summary)}</p><details><summary>Video review notes</summary><p>${esc(v.review.visual)}</p><p>${esc(v.review.audio)}</p>${v.review.offerNote?`<p>${esc(v.review.offerNote)}</p>`:''}<small>Reviewed with timestamped frames and a local speech transcript.</small></details></aside>
      <div class="kr-copy-side"><div class="kr-copy-intro"><h2>Ad Copy Variations</h2><p>Five options selected for this video from Foreplay Static Winners. Offers stay in headlines; descriptions provide credibility.</p><button data-copy-five="${v.id}">Copy all 5 variations</button></div>${v.variations.map((_,i)=>variation(v,i)).join('')}</div></div>`;
    if(!v.video){const video=dialog.querySelector('video');video.removeAttribute('src');video.load();const link=dialog.querySelector('.kr-video-side>a');link.outerHTML=`<p>Original quality · ${(v.bytes/1000000).toFixed(1)} MB. Loaded from hosting parts without compression.</p><button data-load-original="${v.id}">Load original video</button>${downloadControl(v)}`;}
    dialog.querySelector('.kr-video-side').insertAdjacentHTML('beforeend',originalFile(v));
    document.body.append(dialog);dialog.addEventListener('cancel',e=>{e.preventDefault();close();});dialog.addEventListener('click',e=>{if(e.target===dialog)close();});
    dialog.showModal();document.body.style.overflow='hidden';
  }
  function block(x,i) {return `Variation ${i+1}\n\nPrimary text\n${x.copy.primary}\n\nHeadline\n${x.copy.headline}\n\nDescription\n${x.copy.description}`;}
  document.addEventListener('click',async e=>{
    const b=e.target.closest('button');if(!b||!b.closest('.kr-page,.kr-dialog'))return;
    if(b.hasAttribute('data-kr-close'))return close();
    if(!data)return;
    if(b.dataset.like)return toggle(b.dataset.like);
    if(b.dataset.open)return open(b.dataset.open,b);
    if(b.dataset.loadOriginal||b.dataset.downloadOriginal){const id=b.dataset.loadOriginal||b.dataset.downloadOriginal;const v=data.videos.find(x=>x.id===id);const before=b.textContent;b.disabled=true;try{const url=await originalUrl(v,b);if(b.dataset.loadOriginal){const player=b.closest('.kr-video-side')?.querySelector('video');if(player){player.src=url;player.load();}b.textContent='Original video ready';}else{const a=document.createElement('a');a.href=url;a.download=v.filename;a.click();b.textContent=before;}}catch(error){b.textContent='Could not load original · retry';notify(error.message);}finally{b.disabled=false;}return;}
    if(b.dataset.original){const[id,kind]=b.dataset.original.split(':');const v=data.videos.find(x=>x.id===id);return copy(kind==='local'?v.originalFile.localPath:kind==='onedrive'?v.originalFile.oneDriveRelativePath:uploadHandoff(v),b);}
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
    app.innerHTML=`<section class="kr-page"><div class="kr-heading"><div><p class="kr-eyebrow">VIDEO CREATIVE LIBRARY</p><h1>KaloRIP</h1><p>${data.videos.length} videos · ${data.videos.length*5} matched copy variations · Selected from <a href="/#/foreplay-static-winners">Foreplay Static Winners</a></p></div><p>Likes are saved on this browser.<br><a href="/data/kalorip.json" download="kalorip-upload-manifest.json">Download original-file &amp; copy manifest</a></p></div>
      <div class="kr-filters"><label>Search videos<input id="kr-search" type="search" value="${esc(q)}" placeholder="Hook, benefit or video number…"></label><label>Creative angle<select id="kr-angle"><option value="">All angles</option>${[...new Set(data.videos.map(v=>v.angle))].sort().map(a=>`<option ${angle===a?'selected':''}>${esc(a)}</option>`).join('')}</select></label><label>Batch<select id="kr-batch"><option value="">Both batches</option>${[...new Map(data.videos.map(v=>[v.batch,v.batchLabel]))].map(([id,name])=>`<option value="${id}" ${batch===id?'selected':''}>${name}</option>`).join('')}</select></label><label class="kr-liked-filter"><input type="checkbox" id="kr-liked" ${onlyLiked?'checked':''}> Liked only (<span id="kr-liked-count">${liked.size}</span>)</label><span id="kr-count"></span></div>
      <p id="kr-message" role="status" aria-live="polite"></p><div class="kr-grid" id="kr-grid"></div></section>`;
    document.querySelector('#kr-search').addEventListener('input',e=>{q=e.target.value;drawCards();});
    document.querySelector('#kr-angle').addEventListener('change',e=>{angle=e.target.value;drawCards();});
    document.querySelector('#kr-batch').addEventListener('change',e=>{batch=e.target.value;drawCards();});
    document.querySelector('#kr-liked').addEventListener('change',e=>{onlyLiked=e.target.checked;drawCards();});drawCards();
  }
  return {paint};
})();
