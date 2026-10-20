import fs from 'node:fs/promises';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import vm from 'node:vm';

// Run after the evidence merge. --dry-run validates and prints totals without writing.
const base = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const dryRun = process.argv.includes('--dry-run');
const readJson = async name => JSON.parse(await fs.readFile(path.join(base, name), 'utf8'));
const [evidence, sources, definitions, contradictions, ads, comparison, manifest, archiveIndex, mediaManifest] = await Promise.all([
  'evidence-ledger.json', 'source-register.json', 'theme-codebook.json',
  'contradictions.json', 'active-ad-register.json', 'desire-comparison.json',
  'amazon-inspection-manifest.json', 'review-archive/review-index.json',
  'review-archive/media-download-manifest.json'
].map(readJson));
let html = await fs.readFile(path.join(base, 'evidence-explorer.html'), 'utf8');
const esc = value => String(value ?? '').replace(/[&<>"']/g, c => ({
  '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;'
}[c]));
const byId = new Map(evidence.map(row => [row.id, row]));
const sourceIds = new Set(sources.map(source => source.id));
if (byId.size !== evidence.length) throw new Error('Duplicate observation IDs');
if (sourceIds.size !== sources.length) throw new Error('Duplicate source IDs');
for (const row of evidence) {
  if (!sourceIds.has(row.sourceId)) throw new Error(`Missing source ${row.sourceId} for ${row.id}`);
  if (!Array.isArray(row.codes)) throw new Error(`Missing codes for ${row.id}`);
}
for (const item of contradictions) {
  for (const id of [...item.a, ...item.b]) if (!byId.has(id)) throw new Error(`Missing contradiction row ${id}`);
}
for (const item of comparison.candidates) {
  for (const id of [...item.support, ...item.counter]) if (!byId.has(id)) throw new Error(`Missing comparison row ${id}`);
}

const platformTotals = Object.fromEntries([...new Set(evidence.map(row => row.platform))]
  .sort().map(platform => [platform, evidence.filter(row => row.platform === platform).length]));
const count = platform => platformTotals[platform] || 0;
const sourceCount = platform => sources.filter(source => source.platform === platform).length;
const codebook = [...new Set(evidence.flatMap(row => row.codes))].sort().map(code => ({
  code,
  definition: definitions.find(item => item.code === code)?.definition || 'Definition not supplied in the current codebook.',
  observations: evidence.filter(row => row.codes.includes(code)).length,
  sourceGroups: new Set(evidence.filter(row => row.codes.includes(code)).map(row => row.sourceId)).size
}));
const pages = manifest.pages || [];
const amazonReviewIds = new Set(pages.flatMap(page => page.reviewIds || []).filter(Boolean));
// The manifest's pages are family aggregates, with IDs repeated only if a family has another capture.
const amazonFamilies = new Set(pages.map(page => page.familyId || page.sourceId || page.id || page.asin).filter(Boolean));
const archiveReviews = archiveIndex.reviews || [];
const archiveReviewIds = new Set(archiveReviews.map(review => review.reviewId));
const archiveUsReviews = archiveReviews.filter(review => review.countryText === 'the United States').length;
const savedMediaFiles = new Map();
for (const asset of mediaManifest.assets || []) {
  if (!asset.fileDownloaded) continue;
  for (const version of asset.versions || []) if (version.file) savedMediaFiles.set(version.file, asset.mediaType || asset.kind || 'unspecified');
}
const mediaTypeCounts = {};
for (const type of savedMediaFiles.values()) mediaTypeCounts[type] = (mediaTypeCounts[type] || 0) + 1;
const failedVideoAssets = new Set((mediaManifest.assets || []).filter(asset => asset.kind === 'video' && asset.status === 'download_failed').map(asset => asset.url)).size;
const observedVideoReviewIds = new Set(archiveReviews.filter(review => review.maxObservedVideoElementsInOneCapture > 0 || review.videoUrlCount > 0).map(review => review.reviewId));
for (const asset of mediaManifest.assets || []) if (asset.kind === 'video') for (const id of asset.reviewIds || []) observedVideoReviewIds.add(id);
const archiveCoverage = {
  reviews: archiveReviewIds.size,
  unitedStatesReviews: archiveUsReviews,
  otherOrUnspecifiedCountryReviews: archiveReviewIds.size - archiveUsReviews,
  savedMediaFiles: savedMediaFiles.size,
  mediaTypeCounts,
  reviewsWithObservedVideo: observedVideoReviewIds.size,
  failedVideoAssets,
  savedVideoFiles: mediaTypeCounts.video || 0,
  incompleteOrExpandableBodies: archiveReviews.filter(review => review.bodyCompleteness !== 'visible_body_captured_no_truncation_marker').length,
  snapshot: archiveIndex.generatedAt
};
const mediaBreakdown = Object.entries(mediaTypeCounts).map(([type, total]) => `${total} ${type.replaceAll('_', ' ')}`).join(', ');
const redditCommunities = new Set(sources.filter(source => source.platform === 'Reddit')
  .map(source => source.url?.match(/reddit\.com\/r\/([^/]+)/i)?.[1]?.toLowerCase()).filter(Boolean));
const matchedAds = ads.filter(ad => ad.publicPost && ad.matchEvidence);
const detailPanels = ads.filter(ad => ad.detailPanelRead).length;
const platformSentence = Object.entries(platformTotals).map(([platform, total]) => `${total} ${platform}`).join(', ');
const rowLink = id => `<a class="evidence-ref" data-evidence="${esc(id)}" href="#evidence-${esc(id)}">${esc(id)} · ${esc(byId.get(id).platform)}</a>`;
const replaceOne = (pattern, replacement, label) => {
  const matches = [...html.matchAll(new RegExp(pattern.source, pattern.flags.includes('g') ? pattern.flags : pattern.flags + 'g'))];
  if (matches.length !== 1) throw new Error(`${label}: expected one target, found ${matches.length}`);
  html = html.replace(pattern, () => replacement);
};
const sectionPattern = id => new RegExp(`<section id="${id}"[\\s\\S]*?<\\/section>`);
const external = (url, label) => `<a href="${esc(url)}" target="_blank" rel="noopener">${esc(label)}</a>`;

replaceOne(/<div class="metrics">[\s\S]*?<\/header>/,
  `<div class="metrics"><div class="metric"><b>${evidence.length}</b><span>Coded observations</span></div><div class="metric"><b>${sourceCount('Reddit')}</b><span>Reddit discussions inspected</span></div><div class="metric"><b>${amazonReviewIds.size}</b><span>Unique US Amazon reviews recorded as read</span></div><div class="metric"><b>${sourceCount('Facebook')}</b><span>Facebook posts examined</span></div></div></header>`, 'header metrics');
replaceOne(/<nav aria-label="Evidence sections">[\s\S]*?<\/nav>/,
  '<nav aria-label="Evidence sections"><button data-tab="ledger" aria-selected="true">Customer evidence</button><button data-tab="contradictions" aria-selected="false">Contradictions</button><button data-tab="comparison" aria-selected="false">Schwartz comparison</button><button data-tab="product" aria-selected="false">Product &amp; proof</button><button data-tab="additional" aria-selected="false">Active ads &amp; added sources</button><button data-tab="coverage" aria-selected="false">Coverage &amp; method</button></nav>', 'navigation');
replaceOne(/<\/nav><div class="notice">[\s\S]*?<\/div>/,
  `</nav><div class="notice"><strong>Read this as qualitative evidence.</strong> These are selected, self-reported experiences. Counts are not market percentages, defect rates or desire rankings. ${matchedAds.length} ad record${matchedAds.length === 1 ? ' has' : 's have'} a documented public-creative match; paid-comment attribution remains unverified.<p><a class="download" href="review-archive/review-browser.html">Open the customer review archive</a> <a class="download" href="latest-findings.md">Read the latest findings</a></p><p>${archiveCoverage.reviews} review records are archived: ${archiveCoverage.unitedStatesReviews} US-labeled and ${archiveCoverage.otherOrUnspecifiedCountryReviews} other or unspecified country records. The curated ledger codes ${count('Amazon')} Amazon observations. The archive preserves ${archiveCoverage.savedMediaFiles} media files (${esc(mediaBreakdown)}); these are not a count of unique customer photos. ${archiveCoverage.reviewsWithObservedVideo} reviews have observed video evidence, ${archiveCoverage.failedVideoAssets} video assets have failed downloads, and ${archiveCoverage.savedVideoFiles} video files are saved.</p><a href="schwartz-desire-comparison.md">Desire comparison</a> · <a href="research-capture-status.md">Capture status and access limits</a>.</div>`, 'sample notice');

const ledger = html.match(sectionPattern('ledger'))?.[0];
if (!ledger) throw new Error('Missing ledger section');
const newLedger = ledger
  .replace(/<p class="muted">[\s\S]*?<\/p>/, `<p class="muted">${esc(platformSentence)} observations are coded. Every row separates the report, behavior, source access and uncertainty. These are observations, not unique people.</p>`)
  .replace(/<select id="platform">[\s\S]*?<\/select>/, `<select id="platform"><option value="">All platforms</option>${Object.keys(platformTotals).map(platform => `<option>${esc(platform)}</option>`).join('')}</select>`);
replaceOne(sectionPattern('ledger'), newLedger, 'ledger section');
const contradictionSection = html.match(sectionPattern('contradictions'))?.[0];
if (!contradictionSection) throw new Error('Missing contradiction section');
replaceOne(sectionPattern('contradictions'), contradictionSection.replace(/<div class="notranked">[\s\S]*?<\/div>/,
  `<div class="notranked">${contradictions.length} open comparisons · no winner selected</div>`), 'contradiction section');

const comparisonCards = comparison.candidates.map(candidate => `<article class="card"><div class="id">Candidate ${esc(candidate.id)} · hypothesis, not a selected angle</div><h3>${esc(candidate.desire)}</h3><p><strong>Intensity / urgency:</strong> ${esc(candidate.intensity)}</p><p><strong>Staying power:</strong> ${esc(candidate.persistence)}</p><p><strong>Scope:</strong> ${esc(candidate.breadth)}</p><p class="links"><strong>Supporting observations:</strong> ${candidate.support.map(rowLink).join(' · ')}</p><p class="links"><strong>Counterexamples / limits:</strong> ${candidate.counter.map(rowLink).join(' · ')}</p><p><strong>Principal risk:</strong> ${esc(candidate.risk)}</p><p class="question"><strong>Product proof needed:</strong> ${esc(candidate.proof)}</p></article>`).join('');
const comparisonSection = `<section id="comparison" class="panel" hidden><div class="notranked">Desire comparison before angle selection</div><h2>Compare the wants, preserve the trade-offs</h2><p>${esc(comparison.framework)}</p><p class="muted">${esc(comparison.rubric)}</p><div class="notice"><strong>${esc(comparison.status)}.</strong> Support and counterexample links open the exact coded row. A source mention is not a vote. Read the <a href="schwartz-desire-comparison.md">full assessment of awareness, sophistication and remaining foundations</a>.</div><div class="cards">${comparisonCards}</div></section>`;
if (sectionPattern('comparison').test(html)) replaceOne(sectionPattern('comparison'), comparisonSection, 'comparison section');
else html = html.replace('<section id="coverage"', comparisonSection + '\n<section id="coverage"');

const adRows = ads.map(ad => `<tr><td>${external(ad.url, ad.advertiser)}<div class="small">${esc(ad.id)} · ${esc(ad.libraryId)}</div></td><td>${esc(ad.status)}<br><span class="small">Started ${esc(ad.startedRunning)} · ${esc(ad.countryFilter)}<br>${ad.detailPanelRead ? 'Detail panel read' : 'Card read; detail panel not recorded as read'}</span></td><td>${esc(ad.pitch)}<p class="small">${esc(ad.comments)}</p>${ad.publicPost ? `<p>${external(ad.publicPost, 'Matched public creative and comments')}</p>` : ''}${ad.matchEvidence ? `<p class="small">${esc(ad.matchEvidence)}</p>` : ''}<p class="small">${esc(ad.performance)}</p></td></tr>`).join('');
const additional = html.match(sectionPattern('additional'))?.[0];
if (!additional) throw new Error('Missing additional-sources section');
const newAdditional = additional.replace(/<tbody>[\s\S]*?<\/tbody>/, `<tbody>${adRows}</tbody>`);
replaceOne(sectionPattern('additional'), newAdditional, 'active-ad table');

const coverageRows = [
  ['Reddit', `${sourceCount('Reddit')} discussions / ${redditCommunities.size} communities`, `${count('Reddit')} observations`, 'Available substantive replies; collapsed replies are not assumed read. Dates and selected access are retained.'],
  ['Amazon', `${amazonReviewIds.size} unique US review IDs / ${amazonFamilies.size} product families in the inspection manifest`, `${count('Amazon')} observations`, 'Manifest totals record read scope, not full-text archival completeness or authenticated purchases. Variant and generation pooling remains possible; see capture status.'],
  ['Review archive', `${archiveCoverage.reviews} archived records: ${archiveCoverage.unitedStatesReviews} US-labeled + ${archiveCoverage.otherOrUnspecifiedCountryReviews} other or unspecified country records`, 'Archive scope and coded scope are separate', `${archiveCoverage.incompleteOrExpandableBodies} captured bodies have an expansion or incompleteness flag. Archived text is the accessible text captured, not a claim that every original review was read completely or every listing review was collected.`],
  ['Saved review media', `${archiveCoverage.savedMediaFiles} local files: ${mediaBreakdown}`, `${archiveCoverage.reviewsWithObservedVideo} reviews with observed video evidence / ${archiveCoverage.failedVideoAssets} failed video assets / ${archiveCoverage.savedVideoFiles} saved video files`, 'Files, observed elements and unique customer photos are different units. A video poster is an image, not a playable video. Downloading does not establish visual inspection or playback.'],
  ['Facebook', `${sourceCount('Facebook')} posts; historical screening included 209 textual blocks across 13 posts`, `${count('Facebook')} observations`, 'Four earlier posts exposed no comments; nested replies partly unread. Additional active-ad cards do not increase comment counts.'],
  ['Mumsnet', `${sourceCount('Mumsnet')} discussions`, `${count('Mumsnet')} observations`, 'UK-oriented, partly historical self-reports. Selected/page-one coverage and author/date locators are retained.'],
  ['Walmart', `${sourceCount('Walmart')} product families`, `${count('Walmart')} observations`, 'Opened review bodies and complete indexed bodies are distinguished per row. Current direct rendering is unverified for indexed-only bodies.'],
  ['Other retailer reviews / questions', `${sourceCount('Retailer review')} source groups`, `${count('Retailer review')} observations`, 'Target Plus, Shapermint and Halara hosted evidence; questions are identified and do not establish use outcomes.'],
  ['Active ads', `${ads.length} selected records / ${detailPanels} detail panels / ${matchedAds.length} documented public-creative match${matchedAds.length === 1 ? '' : 'es'}`, 'Separate register; no automatic customer observations', 'Active status, seller claims and matching creative do not establish sales, garment performance or paid-comment attribution.']
].map(cells => `<tr>${cells.map(cell => `<td>${esc(cell)}</td>`).join('')}</tr>`).join('');
const coverageSection = `<section id="coverage" class="panel" hidden><div class="notranked">Read scope separately from coded evidence</div><h2>Coverage and remaining gaps</h2><div class="table-wrap"><table class="proof"><thead><tr><th>Channel</th><th>Inspected</th><th>Coded</th><th>Limit</th></tr></thead><tbody>${coverageRows}</tbody></table></div><div class="two section"><div class="card"><h3>Breadth and stopping limits</h3><p>Initial adjustable targets were 25–40 Reddit threads, 10–15 Amazon families, 20–30 Facebook posts and roughly 350–600 usable observations. The current ledger contains ${evidence.length} observations across ${sources.length} source groups; Facebook coverage remains ${sourceCount('Facebook')} posts. ${evidence.length < 350 ? 'The ledger remains below the initial observation range.' : 'Reaching a numerical range does not establish saturation.'}</p><p>No claim of exhaustive coverage or research saturation. Broader matched-ad comments, customer priorities and exact-product physical tests remain distinct needs.</p></div><div class="card"><h3>How to interpret the sample</h3><p>Search terms, platform sorting, lower-star filters, moderation and access shape this purposive sample. Coded rows may overlap in person or source. They are not representative market shares or independently tested performance.</p><p>Historical pairs cannot verify current prices, policies, construction or stock. <a href="research-capture-status.md">Read capture status and access limitations</a> before interpreting the read counts as archived full text.</p></div></div><h3>Theme codebook · alphabetical, not ranked</h3><p class="small">Counts are recomputed from the current ledger when this explorer is refreshed. A row can have multiple codes. Source groups are discussion/listing/post groups, not independently verified people.</p><div class="table-wrap"><table class="proof"><thead><tr><th>Theme</th><th>Definition</th><th>Rows</th><th>Source groups</th></tr></thead><tbody id="codes"></tbody></table></div><div class="section"><h3>Source register</h3><div class="sourcegrid" id="sources"></div></div><p><a href="review-archive/review-browser.html">Browse archived customer reviews</a> · <a href="latest-findings.md">Latest findings</a> · <a href="amazon-inspection-manifest.json">Amazon inspection manifest</a> · <a href="review-archive/review-index.json">Review archive index</a> · <a href="review-archive/media-download-manifest.json">Media preservation manifest</a> · <a href="research-capture-status.md">Capture status</a> · <a href="exclusions-and-caveats.json">Exclusions and caveats</a> · <a href="schwartz-desire-comparison.md">Current desire comparison</a> · <a href="phase-1-2-evidence-review.md">Earlier written evidence review</a></p></section>`;
replaceOne(sectionPattern('coverage'), coverageSection, 'coverage section');

const payload = { evidence, contradictions, codebook, sources, comparison, ads, archiveCoverage,
  coverage: { platformTotals, sourceGroups: sources.length, amazonReviews: amazonReviewIds.size, amazonFamilies: amazonFamilies.size } };
replaceOne(/<script id="data" type="application\/json">[\s\S]*?<\/script>/,
  `<script id="data" type="application/json">${JSON.stringify(payload).replace(/</g, '\\u003c')}</script>`, 'embedded evidence');

const runtime = String.raw`
const data = JSON.parse(document.getElementById('data').textContent);
const esc = value => String(value ?? '').replace(/[&<>"']/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const byId = new Map(data.evidence.map(row => [row.id, row]));
const sourceLink = id => '<a class="evidence-ref" data-evidence="'+esc(id)+'" href="#evidence-'+esc(id)+'">'+esc(id)+' · '+esc(byId.get(id)?.platform)+'</a>';
for (const code of data.codebook) { const option = document.createElement('option'); option.value=code.code; option.textContent=code.code.toLowerCase().replaceAll('_',' '); document.getElementById('theme').appendChild(option); }
function selectTab(id) { document.querySelectorAll('[data-tab]').forEach(button => button.setAttribute('aria-selected', String(button.dataset.tab===id))); document.querySelectorAll('.panel').forEach(panel => panel.hidden=panel.id!==id); }
function render() {
  const query=document.getElementById('search').value.toLowerCase().trim(), platform=document.getElementById('platform').value, theme=document.getElementById('theme').value;
  const rows=data.evidence.filter(row => (!platform||row.platform===platform)&&(!theme||row.codes.includes(theme))&&(!query||JSON.stringify(row).toLowerCase().includes(query)));
  document.getElementById('resultCount').textContent=rows.length+' of '+data.evidence.length+' observations'; document.getElementById('empty').hidden=rows.length!==0;
  document.getElementById('rows').innerHTML=rows.map(row => '<tr id="evidence-'+esc(row.id)+'"><td><div class="id">'+esc(row.id)+'</div><a href="'+esc(row.url)+'" target="_blank" rel="noopener">'+esc(row.platform)+' · '+esc(row.sourceId)+'</a><p class="small">'+esc(row.date)+'</p><details><summary>Find this observation</summary><p class="small">'+esc(row.sourceItem)+'</p></details></td><td><div class="row-title">'+esc(row.product)+'</div><div>'+esc(row.occasion)+'</div><p class="small">'+esc(row.variant)+'</p></td><td>'+esc(row.observation)+(row.quote?'<div class="quote">“'+esc(row.quote)+'”</div>':'')+'<div>'+row.codes.map(code => '<span class="tag">'+esc(code.toLowerCase())+'</span>').join('')+'</div></td><td><div class="row-title">'+esc(row.behavior)+'</div><p class="small">'+esc(row.caveat)+'</p><details><summary>Evidence status</summary><p class="small">'+esc(row.ownership)+'<br>'+esc(row.evidenceType||'')+'<br>'+esc(row.reviewTextAccess||'')+'<br>'+esc(row.market)+'<br>Accessed '+esc(row.accessDate)+'</p></details></td></tr>').join('');
}
function showEvidence(id) { if(!byId.has(id)) return; selectTab('ledger'); document.getElementById('search').value=id; document.getElementById('platform').value=''; document.getElementById('theme').value=''; render(); document.getElementById('evidence-'+id)?.scrollIntoView({block:'center'}); }
document.getElementById('search').addEventListener('input',render); document.getElementById('platform').addEventListener('change',render); document.getElementById('theme').addEventListener('change',render);
document.querySelectorAll('[data-tab]').forEach(button => button.addEventListener('click',()=>selectTab(button.dataset.tab)));
document.addEventListener('click',event=>{const link=event.target.closest('a.evidence-ref');if(link){event.preventDefault();showEvidence(link.dataset.evidence);history.replaceState(null,'','#evidence-'+link.dataset.evidence);}});
document.getElementById('contradictionCards').innerHTML=data.contradictions.map(item => '<article class="card"><div class="id">'+esc(item.id)+'</div><h3>'+esc(item.question)+'</h3><p>'+esc(item.reading)+'</p><div class="links">'+[...item.a,...item.b].map(sourceLink).join(' · ')+'</div><p class="question"><strong>Open question:</strong> '+esc(item.unresolved)+'</p></article>').join('');
document.getElementById('codes').innerHTML=data.codebook.map(code => '<tr><td>'+esc(code.code.toLowerCase())+'</td><td>'+esc(code.definition)+'</td><td>'+code.observations+'</td><td>'+code.sourceGroups+'</td></tr>').join('');
document.getElementById('sources').innerHTML=data.sources.map(source => '<div class="source"><div class="id">'+esc(source.id)+' · '+esc(source.platform)+'</div><a href="'+esc(source.url)+'" target="_blank" rel="noopener">'+esc(source.title)+'</a><p class="small">'+esc(source.coverage)+'</p><p class="small">'+esc(source.caveat||'')+'</p></div>').join('');
render(); if(location.hash.startsWith('#evidence-')) showEvidence(decodeURIComponent(location.hash.slice(10)));
`;
new vm.Script(runtime, { filename: 'evidence-explorer-inline.js' });
replaceOne(/<script>[^]*?<\/script>/, `<script>${runtime}</script>`, 'interactive script');
const embedded = JSON.parse(html.match(/<script id="data" type="application\/json">([\s\S]*?)<\/script>/)[1]);
if (embedded.evidence.length !== evidence.length) throw new Error('Embedded row-count mismatch');
const panels = [...html.matchAll(/<section id="([^"]+)" class="panel"/g)].map(match => match[1]);
if (panels.length !== 6 || new Set(panels).size !== 6) throw new Error('Expected six unique explorer panels');
const summary = { dryRun, observations: evidence.length, sourceGroups: sources.length, platformTotals,
  redditThreads: sourceCount('Reddit'), mumsnetThreads: sourceCount('Mumsnet'), walmartFamilies: sourceCount('Walmart'),
  facebookPosts: sourceCount('Facebook'), amazonUniqueReviewIds: amazonReviewIds.size,
  amazonFamilies: amazonFamilies.size, activeAdRecords: ads.length, detailPanels, matchedPublicCreatives: matchedAds.length,
  contradictions: contradictions.length, candidates: comparison.candidates.length, themeCodes: codebook.length, panels };
summary.archiveCoverage = archiveCoverage;
if (!dryRun) await fs.writeFile(path.join(base, 'evidence-explorer.html'), html);
console.log(JSON.stringify(summary, null, 2));
