"""Render local, self-contained research readers; no network access."""
from pathlib import Path
import json, re, html, collections

D = Path(__file__).resolve().parent
B = D.parent
def readj(p): return json.loads(p.read_text(encoding='utf-8-sig'))
def writej(p, x): p.write_text(json.dumps(x, ensure_ascii=False, indent=2)+'\n', encoding='utf-8')
def media_id(url):
    m=re.search(r'/images/I/([^/.]+)',url or '')
    return m.group(1) if m else None

idx=readj(B/'review-archive/review-index.json')
media=readj(B/'review-archive/media-download-manifest.json')
quality=readj(D/'ad-audit/coverage-quality-check.json')
reviews=readj(D/'review-expansion-b/reviews.json')
original_assets=[a for a in media['assets'] if a.get('fileDownloaded') and a.get('mediaType')=='high_resolution_as_labeled_in_capture']
saved_ids={media_id(a.get('url')) for a in original_assets}
pending=[]
for r in reviews:
    urls=[i.get('src') or i.get('url') for i in r.get('images',[]) if media_id(i.get('src') or i.get('url'))]
    missing=[u for u in urls if media_id(u) not in saved_ids]
    if missing:
        pending.append({'reviewId':r['id'],'reviewUrl':next((l['url'] for l in r.get('links',[]) if '/srp/-/' in l.get('url','')),''),'rating':float(re.search(r'(\d(?:\.\d)?) out of 5',r['text']).group(1)),'observedThumbnailUrls':list(dict.fromkeys(missing)),'status':'original_gallery_file_not_preserved'})
writej(D/'remaining-media-queue.json',{'scope':'Observed SINOPHANT image references in collector B; gallery originals still missing. Thumbnails are not substituted for originals.','reviews':pending})
qmissing=len({media_id(u) for r in pending for u in r['observedThumbnailUrls']})
sino=[r for r in idx['reviews'] if 'B0CKZ4ZWYG' in r.get('sourceAsins',[])]
visual=readj(D/'customer-media-review/visual-review.json')
poster_count=idx['mediaTypeCounts'].get('video_poster',0)
video_review_ids=set(r['reviewId'] for r in idx['reviews'] if r.get('maxObservedVideoElementsInOneCapture',0)>0 or r.get('videoUrlCount',0)>0)
video_review_ids.update(r for a in media['assets'] if a.get('kind')=='video' for r in a.get('reviewIds',[]))
failed_video_ids=set(r for a in media['assets'] if a.get('kind')=='video' and a.get('status')=='download_failed' for r in a.get('reviewIds',[]))
failed_video_ids.update(idx.get('mediaDownloadFailedReviewIds',[]))
coverage=f'''# Collection audit

Snapshot: 19 October 2026, America/New_York. Counts are observed/captured scope, not the full marketplace.

| Evidence layer | Verified saved scope | Remaining limit |
|---|---|---|
| Coded customer ledger | 317 observations / 79 source groups: Amazon115, Reddit93, Facebook56, other retailer18, Mumsnet15, Walmart20 | An observation is not necessarily a unique customer. The new archive is larger than the manually coded ledger. |
| Amazon text archive | {idx['uniqueReviewsArchived']} unique reviews, {idx['reviewedCountryCounts']['the United States']} US and 37 other-country labels; {len(sino)} associated with SINOPHANT anchor | 11 older bodies retain expansion/truncation markers; two lack page metadata. Captured and manually read are separately tracked. |
| Expanded supplier reading | Assigned collector confirmed reading all 471 bodies in its expansion; root also read the original top/media windows and selected detailed cases | Overlap is not added twice. The total archive count is not represented as 725 newly read cases in this pass. |
| SINOPHANT media-review discovery | All 219 reviews currently displayed by media/rating filters: 65 one-star,16 two-star,17 three-star,16 four-star,105 five-star | Discovery/text completeness for these filters does not mean all media files were saved or every historical review retrieved. |
| Saved customer images | {idx['mediaFilesDownloaded']} files: {idx['mediaTypeCounts'].get('high_resolution_as_labeled_in_capture',0)} original-gallery images,71 thumbnails,9 larger display images,{poster_count} posters | Different versions can depict the same photo. {qmissing} observed supplier photo identities across {len(pending)} reviews still lack original files in this archive. This covers the discovered photo references, not every historical upload. |
| Customer-photo inspection | All {visual['reviewed']} original-gallery image files have inspection records, with sheet-level notes and selected individual exceptions | Review attachments include product-style images and a tiny image. They are not all authenticated customer-created photos or controlled performance tests. |
| Customer videos | {len(video_review_ids)} reviews with video evidence across the archive, including12 supplier video reviews; zero video files saved | {len(failed_video_ids)} review IDs have documented failed attempts. All12 discovered supplier-video posters are saved. Blob/media download limits remain; videos are not claimed watched. |
| Reddit | 93 coded observations /36 discussions | Purposive selection, historical and current contexts mixed and labeled. |
| Facebook | 56 coded observations /17 posts;209 text blocks across13 posts;four exposed no comments | One creative match to an Ad Library record; no proof those comments came from paid delivery. Some replies remain inaccessible. |
| Additional direct-customer channels | Mumsnet15 observations /5 threads; Walmart20 /4 product families | Five Walmart bodies were index-visible rather than confirmed in the current page rendering. |
| Supplied ads | 4,017 records /266 brand labels;2,185 captured-copy groups read and mapped | 197 records have no substantive captured copy; scraper omissions/truncation remain. No video/transcript or comment fields supplied. |
| Ad imagery | 5,698 unique original still/card thumbnail assets inspected;698 derived strips also inspected;181 larger files examined (138 original versions,43 strips) | Inspection at available resolution is not complete fine-print transcription. Derived strips are not additional original creatives. |

## Integrity checks

All prior226 Amazon review IDs and all115 coded Amazon references are preserved. Review IDs are unique. Source excerpts exclude account/navigation/cart content and reporting security URLs. The ad audit maps every record to a copy review and every referenced image to an inspection entry; no missing copy-group IDs, image references or carousel-card count mismatches were found.

One stale gallery produced an incorrect review label for a downloaded photo. The media-identity check detected it and relinked71S9uFoWZNL to R19FLK3F2UEHHZ; R2R4DFOG7RHYU8 has its correct61EoTM9lOHL photo. The original receipt and correction remain traceable. Exact known local filenames recovered some completed downloads whose tool receipt was lost; those are labeled separately.

## Incomplete work and reason

The strategy dossier and Part I application are complete as a conditional research recommendation. Original-photo coverage is checked in [the exact image audit queue](remaining-media-queue.json): {qmissing} discovered supplier photo identities remain missing. The initial pagination failures were resolved through exact individual review pages. **Video archival remains incomplete:** supported downloads failed, and posters are not relabeled as video files. Parallel workers stopped at an account usage limit; saved work was recovered and the remaining photo collection continued in the root task.

An independent reviewer completed the ad corpus coverage and provided strategic checks, but its final written dossier-audit memo was interrupted. The root audit verifies links, counts, assumptions, contradictions and phase outputs; it is not represented as a completed second independent sign-off.

This evidence is sufficient to choose and brief a first message hypothesis under the accepted product assumptions. It does not establish product consistency, demand shares, paid-ad effectiveness or a winning creative.
'''
(D/'collection-audit.md').write_text(coverage,encoding='utf-8')

def inline(s):
    s=html.escape(s)
    s=re.sub(r'\[([^\]]+)\]\(([^)]+)\)',lambda m:'<a href="'+m.group(2)+'">'+m.group(1)+'</a>',s)
    s=re.sub(r'\*\*([^*]+)\*\*',r'<strong>\1</strong>',s)
    s=re.sub(r'(?<!\*)\*([^*]+)\*(?!\*)',r'<em>\1</em>',s)
    s=re.sub(r'`([^`]+)`',r'<code>\1</code>',s)
    return s
def markdown(text):
    lines=text.splitlines(); out=[]; i=0
    while i<len(lines):
        line=lines[i]
        if not line.strip(): i+=1; continue
        if line.startswith('|'):
            rows=[]
            while i<len(lines) and lines[i].startswith('|'):
                cells=[x.strip() for x in lines[i].strip().strip('|').split('|')]
                if not all(re.fullmatch(r'[: -]+',x) for x in cells): rows.append(cells)
                i+=1
            out.append('<div class="table-wrap"><table><thead><tr>'+''.join('<th>'+inline(c)+'</th>' for c in rows[0])+'</tr></thead><tbody>'+''.join('<tr>'+''.join('<td>'+inline(c)+'</td>' for c in row)+'</tr>' for row in rows[1:])+'</tbody></table></div>');continue
        if line.startswith('#'):
            m=re.match(r'^(#+) (.*)',line);level=min(4,len(m[1]));out.append(f'<h{level}>'+inline(m[2])+f'</h{level}>');i+=1;continue
        if re.match(r'^(?:\d+\. |[-*] )',line):
            ordered=bool(re.match(r'^\d+\.',line));tag='ol' if ordered else 'ul';items=[]
            while i<len(lines) and re.match(r'^(?:\d+\. |[-*] )',lines[i]):items.append(re.sub(r'^(?:\d+\. |[-*] )','',lines[i]));i+=1
            out.append('<'+tag+'>'+''.join('<li>'+inline(x)+'</li>' for x in items)+'</'+tag+'>');continue
        p=[]
        while i<len(lines) and lines[i].strip() and not re.match(r'^(#|\||\d+\. |[-*] )',lines[i]):p.append(lines[i]);i+=1
        out.append('<p>'+inline(' '.join(p))+'</p>')
    return '\n'.join(out)

css='''body{margin:0;background:#f5f4ef;color:#24332e;font:16px/1.65 system-ui,sans-serif}header{background:#183a32;color:white;padding:30px max(5vw,24px)}header p{max-width:950px;color:#dce8df}nav{display:flex;gap:8px;flex-wrap:wrap;position:sticky;top:0;background:#f5f4ef;padding:14px 5vw;border-bottom:1px solid #d5dcd5;z-index:2}button,input,select{font:inherit;padding:9px 14px;border:1px solid #b4c3b8;border-radius:6px;background:white}button{cursor:pointer}button.active{background:#285646;color:white}main{max-width:1240px;margin:auto;padding:20px 5vw 70px}.panel[hidden]{display:none}h1{font-size:2.1rem;line-height:1.2}h2{margin-top:40px;line-height:1.25;font-size:1.45rem}h3{font-size:1.15rem}a{color:#16644e}header a{color:#e7ffe2}.table-wrap{overflow:auto;background:white;border:1px solid #d7dfd7;border-radius:8px;margin:22px 0}table{border-collapse:collapse;width:100%;font-size:.93rem}td,th{text-align:left;vertical-align:top;padding:13px 15px;border-bottom:1px solid #e0e5df;min-width:130px}th{background:#e7eee7}td:first-child{font-weight:600}li{margin:10px 0}.notice{padding:18px;border-left:5px solid #bd8f35;background:#fff6df}.tools{display:flex;gap:14px;flex-wrap:wrap}details{background:white;border:1px solid #d2ded2;padding:18px;border-radius:8px;margin:12px 0}summary{cursor:pointer;font-weight:650}pre{white-space:pre-wrap;overflow-wrap:anywhere;font:14px/1.6 system-ui}small{color:#5a6c60}input{min-width:260px}footer{font-size:13px;color:#637568}'''
files=[('decision','Decision dossier','product-to-desire-decision.md'),('performance','Product → desire','product-performance-desire-map.md'),('headlines','38 treatments','headline-treatment-audit.md'),('phases','Phase audit','foundation-audit.md'),('collection','Collection coverage','collection-audit.md')]
panels=''.join('<section class="panel" id="'+key+'"'+(' hidden' if n else '')+'>'+markdown((D/f).read_text(encoding='utf-8'))+'</section>' for n,(key,label,f) in enumerate(files))
nav=''.join('<button data-tab="'+key+'" class="'+('active' if n==0 else '')+'">'+label+'</button>' for n,(key,label,f) in enumerate(files))
script="document.querySelectorAll('[data-tab]').forEach(b=>b.onclick=()=>{document.querySelectorAll('.panel').forEach(p=>p.hidden=p.id!==b.dataset.tab);document.querySelectorAll('[data-tab]').forEach(x=>x.classList.toggle('active',x===b));window.scrollTo(0,0)});"
page='<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>SINOPHANT — product-to-desire dossier</title><style>'+css+'</style><header><p>CELESTE RESEARCH · SCHWARTZ PART I · 19 OCTOBER 2026</p><h1>Choose the desire. Show the evidence.</h1><p>Supplier: SINOPHANT B0CKZ4ZWYG · Two pairs for $49.95 · All sizes and colors. Shaping and opacity accepted as your strategy assumptions. Recommended first angle: <strong>A smoother silhouette you can comfortably live in.</strong></p><p><a href="../review-archive/review-browser.html">Customer review reader</a> · <a href="ad-audit/ad-review-browser.html">All captured ad copy</a> · <a href="../evidence-explorer.html">Cross-platform evidence</a></p></header><nav>'+nav+'</nav><main>'+panels+'<footer>Internal research. Customer and advertiser accounts are evidence about claims and experiences, not independent performance verification.</footer></main><script>'+script+'</script></html>'
(D/'index.html').write_text(page,encoding='utf-8')

groups=readj(D/'ad-audit/copy-groups-complete.json');notes=readj(D/'ad-audit/copy-review-combined.json')['group_notes']; note_map={n['group']:n for n in notes}
joined=[dict(g,notes=note_map[g['group']]) for g in groups]
data=json.dumps(joined,ensure_ascii=False).replace('</','<\\/')
adscript='''const DATA=__DATA__;const q=document.querySelector('#q'),out=document.querySelector('#results'),count=document.querySelector('#count');let limit=60;function render(){const term=q.value.toLowerCase();const rows=DATA.filter(x=>JSON.stringify(x).toLowerCase().includes(term));count.textContent=rows.length+' of '+DATA.length+' groups; showing '+Math.min(limit,rows.length);out.replaceChildren();rows.slice(0,limit).forEach(x=>{const d=document.createElement('details'),s=document.createElement('summary');s.textContent=x.group+' · '+x.brands.join(', ')+' · '+x.ids.length+' ad records';d.append(s);const p=document.createElement('p');p.textContent='Source IDs: '+x.ids.join(', ');d.append(p);const h=document.createElement('h3');h.textContent='Captured advertiser copy';d.append(h);const c=document.createElement('pre');c.textContent=x.copy.filter(Boolean).join('\\n\\n');d.append(c);const h2=document.createElement('h3');h2.textContent='Research interpretation and limits';d.append(h2);const n=document.createElement('pre');n.textContent=JSON.stringify(x.notes,null,2);d.append(n);out.append(d)});}q.oninput=()=>{limit=60;render()};document.querySelector('#more').onclick=()=>{limit+=100;render()};render();'''.replace('__DATA__',data)
adpage='<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>Captured ad-copy review</title><style>'+css+'</style><header><h1>4,017 ad records. 2,185 captured-copy groups.</h1><p>Search every captured copy group and its interpretation. All referenced imagery was separately inspected at the available resolution. This is not an ad-performance ranking. 197 records contain no substantive captured copy; no videos or comments were supplied.</p><a href="../index.html">Back to decision dossier</a></header><main><div class="tools"><input id="q" aria-label="Search ads" placeholder="Search brand, claim, desire or ad ID"><span id="count"></span></div><div id="results"></div><button id="more">Show 100 more</button></main><script>'+adscript+'</script></html>'
(D/'ad-audit/ad-review-browser.html').write_text(adpage,encoding='utf-8')

all_ids={r['reviewId'] for r in idx['reviews']}
text=(D/'product-to-desire-decision.md').read_text(encoding='utf-8')
cited=set(re.findall(r'/srp/-/(R[A-Z0-9]+)',text))
checks={'all_dossier_amazon_citations_archived':cited<=all_ids,'headline_treatments_38':len(re.findall(r'^\| \d+ \|',(D/'headline-treatment-audit.md').read_text(encoding='utf-8'),re.M))==38,'all_ad_groups_joined':len(joined)==2185,'all_ad_records_mapped':sum(len(g['ids']) for g in groups)==4017,'review_ids_unique':len(all_ids)==idx['uniqueReviewsArchived']}
writej(D/'dossier-quality-check.json',{'status':'PASS' if all(checks.values()) else 'REVIEW_REQUIRED','checks':checks,'missing_cited_review_ids':sorted(cited-all_ids),'pending_supplier_original_photo_ids':qmissing,'pending_photo_review_count':len(pending),'archive_reviews':idx['uniqueReviewsArchived'],'supplier_reviews':len(sino),'saved_image_files':idx['mediaFilesDownloaded'],'strategy_status':'complete_conditional_research_recommendation','media_status':'partial','independent_final_dossier_audit':'interrupted; root consistency audit completed'})
print(json.dumps({'checks':checks,'pendingImages':qmissing,'pendingReviews':len(pending),'supplierReviews':len(sino)}))
