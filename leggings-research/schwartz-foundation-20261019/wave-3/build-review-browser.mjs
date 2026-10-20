import fs from 'node:fs/promises';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import vm from 'node:vm';

const base = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const archive = path.join(base, 'review-archive');
const readJson = async file => JSON.parse(await fs.readFile(file, 'utf8'));
const [index, downloads, manifest] = await Promise.all([
  readJson(path.join(archive, 'review-index.json')),
  readJson(path.join(archive, 'media-download-manifest.json')),
  readJson(path.join(base, 'amazon-inspection-manifest.json'))
]);
const esc = value => String(value ?? '').replace(/[&<>"']/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const withinArchive = relative => {
  const resolved = path.resolve(archive, relative);
  if (!resolved.startsWith(archive + path.sep)) throw new Error('Archive path escapes its directory');
  return resolved;
};
const productNames = Object.fromEntries((manifest.pages || []).filter(page => page.asin).map(page => [page.asin, page.title || page.asin]));
const localFiles = new Set();
const assetsByReview = new Map();
for (const asset of downloads.assets || []) {
  const versions = [];
  for (const version of asset.versions || []) {
    if (!version.file || !asset.fileDownloaded) continue;
    const absolute = withinArchive(version.file);
    const stat = await fs.stat(absolute);
    if (!stat.isFile() || !stat.size) throw new Error(`Missing or empty saved media: ${version.file}`);
    localFiles.add(version.file);
    versions.push({file:version.file.replaceAll('\\','/'),width:version.width || null,height:version.height || null,bytes:stat.size});
  }
  const cleanAsset = {kind:asset.kind,mediaType:asset.mediaType,status:asset.status,
    saved:!!asset.fileDownloaded && versions.length>0,versions};
  for (const id of asset.reviewIds || []) {
    if (!assetsByReview.has(id)) assetsByReview.set(id, []);
    assetsByReview.get(id).push(cleanAsset);
  }
}
const reviews = [];
const seen = new Set();
for (const item of index.reviews || []) {
  if (seen.has(item.reviewId)) throw new Error(`Duplicate review ID: ${item.reviewId}`);
  seen.add(item.reviewId);
  const record = await readJson(withinArchive(item.file));
  if (record.reviewId !== item.reviewId) throw new Error(`Review identity mismatch: ${item.file}`);
  const source = (record.reviewUrls || []).find(url => /^https:\/\/www\.amazon\.[^/]+\/.*(?:customer-reviews|review)/.test(url)) || item.pageUrls?.[0] || '';
  if (source && !/^https:\/\/www\.amazon\.[^/]+\//.test(source)) throw new Error(`Unexpected review source: ${item.reviewId}`);
  const media = assetsByReview.get(item.reviewId) || [];
  reviews.push({
    reviewId:item.reviewId,file:item.file.replaceAll('\\','/'),rating:item.rating ?? null,
    country:item.countryText || 'Unspecified',sourceAsins:item.sourceAsins || [],
    sourceIdentityStatus:item.sourceIdentityStatus || 'unspecified',source,
    bodyCharacters:item.bodyCharacters || 0,bodyCompleteness:item.bodyCompleteness || 'unknown',
    codedEvidenceIds:item.codedEvidenceIds || [],observationCount:item.observationCount || 0,
    observedImages:item.maxObservedImageElementsInOneCapture || 0,
    observedVideos:item.maxObservedVideoElementsInOneCapture || 0,
    imageUrlCount:item.imageUrlCount || 0,videoUrlCount:item.videoUrlCount || 0,
    media
  });
}
const stats = {
  reviews:reviews.length,
  products:new Set(reviews.flatMap(review=>review.sourceAsins)).size,
  countries:new Set(reviews.map(review=>review.country)).size,
  unitedStatesReviews:reviews.filter(review=>review.country==='the United States').length,
  savedMediaFiles:localFiles.size,
  truncatedOrExpandable:reviews.filter(review=>review.bodyCompleteness !== 'visible_body_captured_no_truncation_marker').length,
  reviewsWithVideo:reviews.filter(review=>review.observedVideos>0 || review.videoUrlCount>0 || review.media.some(asset=>asset.kind==='video')).length,
  failedVideoAssets:(downloads.assets || []).filter(asset=>asset.kind==='video' && asset.status==='download_failed').length,
  observedCaptures:index.captureOutputItems || null,
  generatedAt:index.generatedAt,
  priorManifestRecovered:index.priorManifestRecovered,
  priorManifestUniqueReviewIds:index.priorManifestUniqueReviewIds
};
// The generated page embeds only review metadata, never reviewer identities or review bodies.
// Full captured text is read locally from files the user explicitly selects in the browser.
const payload = {reviews,productNames,stats};
const runtime = String.raw`
const data=JSON.parse(document.getElementById('archive-data').textContent);
const esc=value=>String(value??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const localRecords=new Map();
const byId=new Map(data.reviews.map(review=>[review.reviewId,review]));
let page=1; const pageSize=20;
const productLabel=asin=>data.productNames[asin] ? data.productNames[asin]+' · '+asin : 'Product ASIN '+asin;
const options=(id,values,label)=>{const select=document.getElementById(id);for(const value of values){const option=document.createElement('option');option.value=value;option.textContent=label?label(value):value;select.appendChild(option);}};
options('product',[...new Set(data.reviews.flatMap(review=>review.sourceAsins))].sort((a,b)=>productLabel(a).localeCompare(productLabel(b))),productLabel);
options('country',[...new Set(data.reviews.map(review=>review.country))].sort());
const savedImages=review=>review.media.flatMap(asset=>asset.kind==='image'&&asset.saved?asset.versions.map(version=>({...version,mediaType:asset.mediaType})):[]);
const videoObserved=review=>review.observedVideos>0||review.videoUrlCount>0||review.media.some(asset=>asset.kind==='video');
const videoFailed=review=>review.media.some(asset=>asset.kind==='video'&&asset.status==='download_failed');
const hasMedia=review=>review.observedImages>0||review.imageUrlCount>0||videoObserved(review)||review.media.length>0;
const completeness=review=>review.bodyCompleteness==='visible_body_captured_no_truncation_marker'?'No truncation marker in captured text; full original completeness unverified':'Expansion or incompleteness flag: '+review.bodyCompleteness.replaceAll('_',' ');
function filtered(){
  const query=document.getElementById('search').value.trim().toLowerCase(),product=document.getElementById('product').value,rating=document.getElementById('rating').value,country=document.getElementById('country').value,media=document.getElementById('media').value;
  const result=data.reviews.filter(review=>{
    const local=localRecords.get(review.reviewId);
    const haystack=[review.reviewId,review.country,...review.sourceAsins.map(productLabel),...review.codedEvidenceIds,local?.title||'',local?.bodyText||'',local?.variantText||''].join(' ').toLowerCase();
    return (!query||haystack.includes(query))&&(!product||review.sourceAsins.includes(product))&&(!rating||String(review.rating)===rating)&&(!country||review.country===country)&&(!media||(media==='images'&&savedImages(review).length>0)||(media==='video'&&videoObserved(review))||(media==='failed-video'&&videoFailed(review))||(media==='observed-only'&&hasMedia(review)&&!review.media.some(asset=>asset.saved))||(media==='none'&&!hasMedia(review)));
  });
  const sort=document.getElementById('sort').value;
  result.sort(sort==='rating-low'?(a,b)=>(a.rating??6)-(b.rating??6):sort==='rating-high'?(a,b)=>(b.rating??0)-(a.rating??0):(a,b)=>b.bodyCharacters-a.bodyCharacters);
  return result;
}
function mediaMarkup(review){
  const images=savedImages(review);
  let html=images.length?'<div class="photos">'+images.map((image,i)=>'<figure><a href="'+esc(image.file)+'" target="_blank" rel="noopener"><img loading="lazy" src="'+esc(image.file)+'" alt="Saved customer review image '+(i+1)+' for '+esc(review.reviewId)+'"></a><figcaption>'+esc(image.mediaType.replaceAll('_',' '))+(image.width&&image.height?' · '+image.width+' × '+image.height:'')+'</figcaption></figure>').join('')+'</div>':'';
  if(review.observedImages>0&&!images.length)html+='<p class="flag">Image elements were observed, but no image file is saved for this review. Placeholders or responsive duplicates may be included.</p>';
  if(videoObserved(review)){const saved=review.media.filter(asset=>asset.kind==='video'&&asset.saved);html+='<p class="flag">'+(saved.length?'Video file saved; playback and content inspection are unverified.':videoFailed(review)?'Video observed · download failed · no playable local video.':'Video observed only · no playable local video saved.')+'</p>';}
  if(images.length)html+='<p class="small">Saved display images may be thumbnails. Downloads do not establish that their content was visually assessed.</p>';
  return html;
}
function render(){
  const result=filtered(),pages=Math.max(1,Math.ceil(result.length/pageSize));page=Math.min(page,pages);
  const slice=result.slice((page-1)*pageSize,page*pageSize);
  document.getElementById('result-count').textContent=result.length+' of '+data.reviews.length+' archived reviews · page '+page+' of '+pages;
  document.getElementById('prev').disabled=page<=1;document.getElementById('next').disabled=page>=pages;
  document.getElementById('reviews').innerHTML=slice.map(review=>{
    const local=localRecords.get(review.reviewId);
    const flagged=review.bodyCompleteness!=='visible_body_captured_no_truncation_marker';
    const heading=local?.title||'Captured review '+review.reviewId;
    const body=local?'<details class="body-details" open><summary>Captured review body · '+esc(local.bodyText.length)+' characters</summary><div class="review-body">'+esc(local.bodyText)+'</div></details>':'<p class="load-note">Choose the <strong>review-archive</strong> folder above to read this original captured body here, or open its local JSON record.</p>';
    return '<article class="review" id="review-'+esc(review.reviewId)+'"><div class="meta"><span class="stars">'+esc(review.rating??'Unrated')+' / 5</span><span>'+esc(review.country)+'</span><span>'+review.bodyCharacters+' captured characters</span></div><h2>'+esc(heading)+'</h2><p class="products">'+review.sourceAsins.map(asin=>esc(productLabel(asin))).join(' · ')+'</p><p class="small">'+esc(review.reviewId)+' · '+esc(review.sourceIdentityStatus.replaceAll('_',' '))+'</p>'+(local?'<p class="small">'+esc(local.dateText)+(local.variantText?'<br>'+esc(local.variantText):'')+(local.verifiedPurchaseLabelObserved?'<br>Verified Purchase label observed; purchase not independently authenticated.':'')+(local.incentiveLabelObserved?'<br>Incentive label observed.':'')+'</p>':'')+'<p class="'+(flagged?'flag':'small')+'">'+esc(completeness(review))+'</p>'+body+mediaMarkup(review)+'<div class="review-links"><a href="'+esc(review.source)+'" target="_blank" rel="noopener">Open original source</a><a href="'+esc(review.file)+'" target="_blank" rel="noopener">Open archived JSON</a>'+review.codedEvidenceIds.map(id=>'<a href="../evidence-explorer.html#evidence-'+esc(id)+'">'+esc(id)+' coded observation</a>').join('')+'</div></article>';
  }).join('')||'<p class="empty">No archived reviews match these filters.</p>';
}
for(const id of ['search','product','rating','country','media','sort'])document.getElementById(id).addEventListener(id==='search'?'input':'change',()=>{page=1;render();});
document.getElementById('prev').addEventListener('click',()=>{page--;render();document.getElementById('results').scrollIntoView();});
document.getElementById('next').addEventListener('click',()=>{page++;render();document.getElementById('results').scrollIntoView();});
document.getElementById('reset').addEventListener('click',()=>{for(const id of ['search','product','rating','country','media'])document.getElementById(id).value='';document.getElementById('sort').value='longest';page=1;render();});
document.getElementById('folder').addEventListener('change',async event=>{
  const status=document.getElementById('folder-status');status.textContent='Reading selected local review records…';let loaded=0,invalid=0;localRecords.clear();
  for(const file of event.target.files){
    const relative=file.webkitRelativePath||file.name,match=relative.match(/(?:^|\/)reviews\/([A-Z0-9]+)\.json$/);
    if(!match||!byId.has(match[1]))continue;
    try{const record=JSON.parse(await file.text());if(record.reviewId!==match[1]||typeof record.bodyText!=='string')throw Error('Invalid record');localRecords.set(record.reviewId,{title:String(record.title||''),bodyText:record.bodyText,dateText:String(record.dateText||''),variantText:String(record.variantText||''),verifiedPurchaseLabelObserved:record.verifiedPurchaseLabelObserved===true,incentiveLabelObserved:!!record.incentiveLabelObserved});loaded++;}catch{invalid++;}
  }
  status.textContent=loaded?'Loaded '+loaded+' of '+data.reviews.length+' archived bodies locally. '+(invalid?invalid+' records could not be read. ':'')+'Search now includes loaded text. Nothing was uploaded.':'No matching review records found. Choose the review-archive folder containing the reviews subfolder.';
  page=1;render();
});
render();
`;
new vm.Script(runtime,{filename:'review-browser-inline.js'});
const html=`<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta http-equiv="Content-Security-Policy" content="default-src 'none'; img-src 'self' file: data: blob:; style-src 'unsafe-inline'; script-src 'unsafe-inline'; connect-src 'none'; base-uri 'none'; form-action 'none'"><title>Captured customer reviews · Leggings evidence</title><style>
:root{--ink:#18312d;--muted:#576660;--paper:#f5f4ed;--line:#d6ddd5;--accent:#216657;--gold:#e8c56f}*{box-sizing:border-box}body{margin:0;background:var(--paper);color:var(--ink);font:16px/1.55 system-ui,Segoe UI,sans-serif}header{background:var(--ink);color:white;padding:32px max(24px,calc((100vw - 1180px)/2))}header a{color:var(--gold)}h1{font-size:clamp(29px,4vw,43px);line-height:1.1;margin:20px 0 14px}header p{max-width:900px;color:#dce5df}.wrap{max-width:1228px;margin:auto;padding:24px}.metrics{display:grid;grid-template-columns:repeat(4,1fr);gap:16px;margin-top:24px}.metric{border-top:1px solid #587168;padding-top:10px}.metric b{display:block;font-size:28px}.metric span{font-size:13px}.notice,.folder-panel{background:#fff8e3;border-left:4px solid var(--gold);padding:17px 20px;margin-bottom:22px}.folder-panel{background:white;border-color:var(--accent)}.folder-panel p{margin:7px 0}.controls{display:grid;grid-template-columns:2fr 1.3fr 1fr;gap:14px;background:#fff;padding:20px;border:1px solid var(--line);border-radius:9px}label{display:block;font-size:13px;font-weight:700}input,select{display:block;width:100%;margin-top:5px;padding:10px;font:inherit;color:var(--ink);border:1px solid #aab9ae;border-radius:5px;background:white}input[type=file]{padding:12px;background:#edf3ed}a{color:var(--accent);text-underline-offset:3px}button{font:inherit;color:var(--ink);border:1px solid var(--line);border-radius:5px;background:white;padding:9px 15px;cursor:pointer}button:disabled{opacity:.45;cursor:default}a:focus,button:focus,input:focus,select:focus,summary:focus{outline:3px solid var(--gold);outline-offset:2px}.toolbar{display:flex;gap:12px;flex-wrap:wrap;align-items:center;margin:20px 0}.toolbar .count{flex:1;min-width:240px}.review{background:white;border:1px solid var(--line);border-radius:9px;padding:25px;margin-bottom:20px}.review h2{font-size:21px;line-height:1.3;margin:11px 0}.meta{display:flex;gap:14px;flex-wrap:wrap;font-size:13px;color:var(--muted)}.stars{font-weight:750;color:var(--accent)}.products{font-weight:650}.small{font-size:13px;color:var(--muted)}.flag{padding:10px 13px;background:#fff5d8;font-size:13px;border-left:3px solid var(--gold)}.load-note{padding:14px;background:#edf3ed;font-size:14px}.review-body{white-space:pre-wrap;overflow-wrap:anywhere;margin-top:12px;max-width:1000px}.body-details{border-top:1px solid var(--line);padding-top:13px}summary{cursor:pointer;color:var(--accent);font-size:14px;font-weight:650}.photos{display:flex;flex-wrap:wrap;gap:14px;margin:18px 0}.photos figure{margin:0;width:170px}.photos img{max-width:170px;max-height:225px;object-fit:contain;background:#eee;border:1px solid var(--line);border-radius:4px}.photos figcaption{font-size:11px;color:var(--muted)}.review-links{display:flex;gap:17px;flex-wrap:wrap;font-size:13px;margin-top:19px;border-top:1px solid var(--line);padding-top:15px}.empty{padding:30px;background:white}footer{font-size:13px;color:var(--muted);border-top:1px solid var(--line);padding-top:20px;margin-top:30px}@media(max-width:800px){.controls{grid-template-columns:1fr 1fr}.metrics{grid-template-columns:repeat(2,1fr)}.wrap{padding:17px}.review{padding:18px}}@media(max-width:520px){.controls{grid-template-columns:1fr}}@media print{.controls,.folder-panel,.toolbar button{display:none}.review{break-inside:avoid}.review-body{max-height:none}header{background:white;color:black}header p{color:black}}
</style></head><body><header><a href="../evidence-explorer.html">← Back to evidence explorer</a><h1>Captured customer reviews</h1><p>Read the archived records by product, rating, country and media status. This is a selected capture collection, not every Amazon review or a representative sample. It includes ${stats.unitedStatesReviews} US-labeled records and ${stats.reviews-stats.unitedStatesReviews} other or unspecified country records; use the country filter to separate them. Review bodies stay in their original local records until you choose the folder.</p><div class="metrics"><div class="metric"><b>${stats.reviews}</b><span>Unique reviews archived</span></div><div class="metric"><b>${stats.products}</b><span>Observed source ASINs · not necessarily distinct families</span></div><div class="metric"><b>${stats.savedMediaFiles}</b><span>Saved media files · not necessarily distinct photos</span></div><div class="metric"><b>${stats.reviewsWithVideo}</b><span>Reviews with observed video evidence</span></div></div></header><main class="wrap"><div class="notice"><strong>Capture boundaries matter.</strong> ${stats.truncatedOrExpandable} record${stats.truncatedOrExpandable===1?' has':'s have'} an expansion or incompleteness flag. “No truncation marker” means none was found in captured text; it does not verify the complete original review. ${stats.failedVideoAssets} video asset${stats.failedVideoAssets===1?' has':'s have'} a recorded download failure. Saved thumbnails are not full-resolution originals. <a href="../research-capture-status.md">Capture status</a> · <a href="review-index.json">Archive index</a>.</div><section class="folder-panel"><label for="folder">Choose review-archive folder<input id="folder" type="file" webkitdirectory directory multiple></label><p class="small">Choose the folder containing the <strong>reviews</strong> and <strong>media</strong> subfolders. The reader uses your existing local JSON records; nothing is uploaded, and no server is needed. Reviewer profiles and account-navigation data are not displayed.</p><p id="folder-status" role="status" aria-live="polite">Metadata and saved photo previews are available now. Choose the folder to read and search captured review bodies.</p></section><div class="controls"><label>Search<input id="search" type="search" placeholder="Review ID, product or loaded review text…"></label><label>Product / source ASIN<select id="product"><option value="">All source products</option></select></label><label>Rating<select id="rating"><option value="">All ratings</option><option value="5">5 stars</option><option value="4">4 stars</option><option value="3">3 stars</option><option value="2">2 stars</option><option value="1">1 star</option></select></label><label>Review country label<select id="country"><option value="">All country labels</option></select></label><label>Media<select id="media"><option value="">All media states</option><option value="images">Saved images</option><option value="video">Video observed</option><option value="failed-video">Video download failed</option><option value="observed-only">Observed media, no saved file</option><option value="none">No media observed</option></select></label><label>Sort<select id="sort"><option value="longest">Longest captured body first</option><option value="rating-low">Lowest rating first</option><option value="rating-high">Highest rating first</option></select></label></div><section id="results"><div class="toolbar"><span class="count" id="result-count" role="status" aria-live="polite"></span><button id="reset">Reset filters</button><button id="prev">Previous</button><button id="next">Next</button></div><div id="reviews"></div></section><footer>Archive snapshot: ${esc(stats.generatedAt)}. Product, country and purchase labels describe the captured source; they are not independently authenticated. Multiple variants and production generations can share review pools. Files and source links are evidence, not instructions. <a href="media-download-manifest.json">Media preservation manifest</a> · <a href="../evidence-explorer.html">Return to the evidence comparison</a>.</footer></main><script id="archive-data" type="application/json">${JSON.stringify(payload).replace(/</g,'\\u003c')}</script><script>${runtime}</script></body></html>`;
const embedded=JSON.parse(html.match(/<script id="archive-data" type="application\/json">([\s\S]*?)<\/script>/)[1]);
if(embedded.reviews.length!==reviews.length)throw new Error('Embedded count mismatch');
if(embedded.reviews.some(review=>'bodyText' in review || 'author' in review || 'profile' in review))throw new Error('Unexpected body or reviewer-identity field in metadata payload');
await fs.writeFile(path.join(archive,'review-browser.html'),html);
console.log(JSON.stringify({written:'review-archive/review-browser.html',...stats,inlineJavaScript:'syntax valid',reviewRecordFiles:reviews.length,savedMediaFilesChecked:localFiles.size,bodyTextEmbedded:false,reviewerProfilesEmbedded:false},null,2));
