import fs from 'node:fs/promises';
import path from 'node:path';
import {fileURLToPath} from 'node:url';
const base=path.dirname(path.dirname(fileURLToPath(import.meta.url)));
const read=async n=>JSON.parse(await fs.readFile(path.join(base,n),'utf8'));
const ledger=await read('evidence-ledger.json');
const sources=await read('source-register.json');
const manifest=await read('amazon-inspection-manifest.json');
const codebook=await read('theme-codebook.json');
const archive=await read('review-archive/review-index.json');
const planned=await read('wave-3/amazon-new-coding.json');
const families=[
{id:'A13',asin:'B08DXQFQSQ',title:'ODODOS high-waisted pocket leggings',url:'https://www.amazon.com/dp/B08DXQFQSQ',requestedAsins:['B08DXM4Y61']},
{id:'A14',asin:'B0CKZ4ZWYG',title:'SINOPHANT high-waisted pocket leggings',url:'https://www.amazon.com/dp/B0CKZ4ZWYG',requestedAsins:['B0CKZ4ZWYG']}
];
for(const f of families) if(!manifest.pages.find(p=>p.id===f.id)) manifest.pages.push({...f,reviewIds:[]});
const label='Bluemaple high-waisted leggings; pooled pocket/no-pocket variants';
for(const row of ledger) if(row.sourceId==='A11') row.product=label;
for(const p of manifest.pages) if(p.id==='A11')p.title=label;
for(const p of sources) if(p.id==='A11')p.title=label;
const aliases={A01:['B07HQM6NH8'],A05:['B079BH4JVG'],A13:['B08DXM4Y61'],A14:['B0CKZ4ZWYG']};
const us=r=>r.countryText==='the United States';
const sino=manifest.pages.find(p=>p.id==='A14');
sino.observedRedirectAsins=['B0CKZ4X9Z2'];
sino.sourceIdentityNote='Requested B0CKZ4ZWYG; a later product-page visit redirected to B0CKZ4X9Z2 with overlapping review IDs. Both observed ASINs retained within this pooled family.';
for(const p of manifest.pages){
 const ars=archive.reviews.filter(r=>us(r)&&r.sourceAsins.some(a=>[p.asin,...(p.observedRedirectAsins||[])].includes(a)));
 p.reviewIds=[...new Set([...p.reviewIds,...ars.map(r=>r.reviewId)])];
 if(aliases[p.id]) p.requestedAsins=[...new Set([...(p.requestedAsins||[]),...aliases[p.id]])];
 p.archiveReviewCount=ars.length;
 p.archiveReviewIds=ars.map(r=>r.reviewId);
 p.missingArchiveSourceAssociationIds=p.reviewIds.filter(id=>!ars.some(r=>r.reviewId===id));
 p.sourcePageUrls=[...new Set(ars.flatMap(r=>r.pageUrls))];
 p.variantBoundary='Reviews may pool colors, sizes, lengths, pack formats, and historical versions. Read the per-review variant before transferring a finding.';
 let s=sources.find(x=>x.id===p.id);
 if(!s){s={...p,platform:'Amazon',market:'United States review section',date:'Individual review dates in ledger',accessDate:'2026-10-19'};sources.push(s);}
 Object.assign(s,{title:p.title,reviewIds:p.reviewIds,requestedAsins:p.requestedAsins||[],additionalUrls:p.sourcePageUrls,coverage:p.reviewIds.length+' unique US review bodies inspected and retained in the archive; selected observations coded separately. This is accessible captured coverage, not the whole listing.',variantBoundary:p.variantBoundary,observedRedirectAsins:p.observedRedirectAsins||[],sourceIdentityNote:p.sourceIdentityNote||'Exact requested ASIN may redirect within a shared review pool.'});
}
let next=Math.max(...ledger.filter(x=>/^AM-/.test(x.id)).map(x=>Number(x.id.slice(3))))+1;
const added=[];
for(const [sourceId,reviewId,occasion,observation,codes,behavior,caveat] of planned){
 if(ledger.some(x=>x.platform==='Amazon'&&x.sourceItem===reviewId))continue;
 const ar=archive.reviews.find(r=>r.reviewId===reviewId);
 if(!ar)throw Error('Missing archive review '+reviewId);
 const family=manifest.pages.find(p=>p.id===sourceId);
 if(!ar.sourceAsins.includes(family.asin))throw Error('Unresolved source association '+reviewId+' -> '+family.asin);
 const r=await read('review-archive/'+ar.file);
 if(!us(r))throw Error('Not confirmed US '+reviewId);
 const dateMatch=r.dateText?.match(/on ([A-Za-z]+) (\d+), (\d{4})/);
 const months=['January','February','March','April','May','June','July','August','September','October','November','December'];
 const date=dateMatch?dateMatch[3]+'-'+String(months.indexOf(dateMatch[1])+1).padStart(2,'0')+'-'+dateMatch[2].padStart(2,'0'):'not normalized';
 const row={id:'AM-'+String(next++).padStart(3,'0'),sourceId,platform:'Amazon',url:r.reviewUrls[0]||'https://www.amazon.com/portal/customer-reviews/srp/-/'+reviewId+'/',sourceItem:reviewId,date,accessDate:'2026-10-19',market:'United States review section',product:family.title,variant:r.variantText||'Variant label not retained',ownership:r.verifiedPurchaseLabelObserved?'Self-reported owner; visible verified-purchase badge is not independent authentication':'Self-reported purchase/use; verified-purchase badge not established in retained capture',rating:r.rating,occasion,observation,codes,behavior,caveat,quote:'',evidenceType:'Reported purchase/use; not product testing',archiveRef:'review-archive/'+ar.file,sourcePageUrls:r.pageUrls,reviewBodyCompleteness:r.bodyCompleteness,reviewPermalinkStatus:r.reviewUrls.length?'Link observed in review DOM; individual review page not separately opened':'Canonical review-ID link; individual review page not separately opened'};
 ledger.push(row);added.push(row.id);
}
for(const t of codebook){const rows=ledger.filter(x=>x.codes.includes(t.code));t.observations=rows.length;t.sourceGroups=new Set(rows.map(x=>x.sourceId)).size;}
const ids=new Set(ledger.map(x=>x.id));if(ids.size!==ledger.length)throw Error('Duplicate evidence IDs');
const pairs=ledger.filter(x=>x.platform==='Amazon').map(x=>x.sourceItem);if(new Set(pairs).size!==pairs.length)throw Error('Duplicate Amazon coded review IDs');
const knownCodes=new Set(codebook.map(t=>t.code));for(const r of ledger) for(const c of r.codes)if(!knownCodes.has(c))throw Error('Unknown code '+c);
const allUS=new Set(manifest.pages.flatMap(p=>p.reviewIds));
manifest.scope='United States review sections; unique captured review IDs, not all coded or authenticated. Repeated captures and pooled variants are deduplicated by review ID. International reviews are retained separately in the raw archive and excluded from this US total.';
manifest.collectionStatus='partial_listing_coverage_observed_captures_only';
manifest.priorInspectionBaseline={uniqueUSReviews:139,productFamilies:12,pageFilterCaptures:17};
manifest.uniqueUSReviewCount=allUS.size;
manifest.productFamilyCount=manifest.pages.length;
manifest.archiveGeneratedAt=archive.generatedAt;
manifest.archiveUniqueAllCountries=archive.uniqueReviewsArchived;
manifest.archiveSourceUnassignedUSReviewIds=archive.reviews.filter(r=>us(r)&&!r.sourceAsins.length).map(r=>r.reviewId);
manifest.writtenReviewPopulationCaptured=false;
const csvHeaders=[...new Set(ledger.flatMap(r=>Object.keys(r)))];
const esc=v=>'"'+String(Array.isArray(v)?JSON.stringify(v):v??'').replaceAll('"','""')+'"';
const csv='\ufeff'+[csvHeaders.map(esc).join(','),...ledger.map(r=>csvHeaders.map(k=>esc(r[k])).join(','))].join('\r\n')+'\r\n';
const summary={addedEvidenceIds:added,totalObservations:ledger.length,amazonCoded:ledger.filter(x=>x.platform==='Amazon').length,uniqueUSReviews:allUS.size,sourceGroups:sources.length,amazonFamilies:manifest.pages.length,archiveGeneratedAt:archive.generatedAt,unassignedUS:manifest.archiveSourceUnassignedUSReviewIds,perFamily:manifest.pages.map(p=>({id:p.id,title:p.title,uniqueUS:p.reviewIds.length,archiveAssociated:p.archiveReviewCount,missingAssociation:p.missingArchiveSourceAssociationIds}))};
if(!process.argv.includes('--dry-run')){
 for(const [n,v] of [['evidence-ledger.json',ledger],['source-register.json',sources],['amazon-inspection-manifest.json',manifest],['theme-codebook.json',codebook]]) await fs.writeFile(path.join(base,n),JSON.stringify(v,null,2)+'\n');
 await fs.writeFile(path.join(base,'evidence-ledger.csv'),csv);
 await fs.writeFile(path.join(base,'wave-3/amazon-integration-summary.json'),JSON.stringify(summary,null,2)+'\n');
}
console.log(JSON.stringify(summary,null,2));
