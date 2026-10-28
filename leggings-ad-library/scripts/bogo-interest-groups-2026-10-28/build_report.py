"""Package the 30 source-faithful BOGO creatives and all 150 copy pairings."""
import csv
import hashlib
import html
import json
import re
import shutil
import zipfile
from pathlib import Path

OUT=Path(__file__).resolve().parent
LIB=OUT.parents[1]
data=json.loads((LIB/'.foreplay-build/data/library.json').read_text(encoding='utf-8'))
ads=[a for a in data['ads'] if a.get('adSet')=='BOGO']
groups=json.loads((OUT/'ranked-audiences.json').read_text(encoding='utf-8'))
number=lambda a:int(a['id'].split('-')[1])
by_number={number(a):a for a in ads}
assignment={n:g for g in groups if g['id']<=10 for n in g['ads']}
assert len(ads)==30 and sorted(assignment)==list(range(1,31))
assert all(len(a['copyVariations'])==4 and len(a['versions'])==1 for a in ads)
esc=lambda s:html.escape(str(s))
def estimate(g):
    d=g['estimate']['data']
    assert d['estimate_ready']
    return f"{d['users_lower_bound']/1e6:.1f}–{d['users_upper_bound']/1e6:.1f}M"

copy_flags={
 7:'Hold: inherited 2cm thigh-reduction and age-comparison testimonial; not verified Celeste evidence.',
 8:'Hold: inherited testimonials, 6,000 five-star reviews and 200,000+ customers need Celeste evidence; squat-proof claim needs support.',
 14:'Hold: cellulite-removal claim is not supported by the library.',
 18:'Hold: mom-pooch / instant flat-tummy transformation copy needs replacement or substantiation.',
 6:'Confirm that the archive-opening story is true.',
 9:'Confirm a real Celeste anniversary event.',
 12:'Confirm warehouse clearance, deepest-discount and limited-stock claims.',
 15:'Confirm restock, bestseller and scarcity claims.',
 22:'Confirm final restock, final units and no second drop.',
 25:'Confirm bestseller / stock claims; offer is open to everyone.',
 26:'Confirm a real Celeste birthday event.',
 29:'Confirm the limited-time deadline.'
}
image_flags={
 5:'Limited-stock claim in image needs current inventory support.',
 7:'Clearance label in image needs a real clearance event.',
 12:'Warehouse-clearance image needs a real event.',
 13:'Image says too much stock / empty our warehouse; confirm operational story.',
 14:'Image says goodbye / offer ending soon / trusted by thousands; confirm these claims.',
 15:'Image claims warehouse cannot keep up and supplies almost gone; confirm operational story.',
 18:'Clearance image needs a real event; main copy has a transformation claim.',
 22:'Last-chance image needs a true deadline.',
 26:'Birthday image needs a real Celeste birthday event.',
 27:'Image promises we will not do this again; confirm this commitment.',
 29:'Image says limited time only; confirm deadline.',
 30:'Sellout-again image needs stock-history support.'
}
base_notice='All assets remain review drafts. Confirm the $49.95 BOGO offer, shipping, returns, 4.6 rating and 10,837 reviews before launch. Seasonal sale labels require the matching event. Source copy is preserved, not endorsed.'
rows=[]; bundles=[]; sections=[]; manifest=[]
for g in groups:
    folder=OUT/'groups'/f"{g['id']:02d}-{re.sub('[^a-z0-9]+','-',g['name'].lower()).strip('-')}"
    folder.mkdir(parents=True,exist_ok=True)
    cards=[]
    group_rows=[]
    for n in g['ads']:
        a=by_number[n]; v=a['versions'][0]
        source=LIB/v['image'].lstrip('/')
        target=folder/(a['id']+'.png')
        shutil.copyfile(source,target)
        rel=target.relative_to(OUT).as_posix()
        digest=hashlib.sha256(target.read_bytes()).hexdigest()
        assert digest==hashlib.sha256(source.read_bytes()).hexdigest()
        manifest.append({'ad_id':a['id'],'file':rel,'source_image_url':'https://leggings-ad-library.vercel.app'+v['image'],'sha256':digest})
        copies=[{'sourceAdId':a['id'],'sourceTitle':a['title'],'copy':v['copy']}]+a['copyVariations']
        candidates=[i for i,c in enumerate(copies) if number({'id':c['sourceAdId']}) not in [7,8,14,18]]
        best=min(candidates,key=lambda i:g['bestCopy'].index(number({'id':copies[i]['sourceAdId']})) if number({'id':copies[i]['sourceAdId']}) in g['bestCopy'] else 99)
        copy_html=[]; texts=[]
        for i,c in enumerate(copies):
            sn=number({'id':c['sourceAdId']}); cp=c['copy']; flag=copy_flags.get(sn,'Confirm offer, proof and any seasonal / stock language before launch.')
            row={'group_id':g['id'],'group':g['name'],'ad_id':a['id'],'image_title':a['title'],'image_file':rel,'copy_option':i+1,'recommended_first':i==best,'copy_source_ad_id':c['sourceAdId'],'copy_secondary_interest_group':assignment[sn]['name'],'primary_text':cp['primary'],'headline':cp['headline'],'description':cp['description'],'copy_review_note':flag,'image_review_note':image_flags.get(n,'Check seasonal labels and any sale / scarcity claim in the artwork.'),'interest_names':' OR '.join(g['interests']),'interest_ids':' OR '.join(x['id'] for x in g['interest_records']),'us_audience_range':estimate(g)}
            rows.append(row); group_rows.append(row)
            label=f"Option {i+1}"+(' · main copy' if i==0 else ' · saved alternative')+(' · TEST FIRST' if i==best else '')
            copy_html.append(f'<details {"open" if i==best else ""}><summary>{esc(label)}</summary><p class="meta">Source {esc(c["sourceAdId"])} · secondary copy fit: {esc(assignment[sn]["name"])}</p><pre>{esc(cp["primary"])}</pre><b>Headline</b><pre>{esc(cp["headline"])}</pre><b>Description</b><pre>{esc(cp["description"])}</pre><p class="flag">{esc(flag)}</p></details>')
            texts.append(f"### {label}\nSource: {c['sourceAdId']}\nSecondary copy fit: {assignment[sn]['name']}\n\n{cp['primary']}\n\nHeadline: {cp['headline']}\n\nDescription: {cp['description']}\n\nReview: {flag}\n")
        (folder/(a['id']+'-copy.md')).write_text(f"# {a['id']} — {a['title']}\n\nPrimary interest group: {g['name']}\n\n{base_notice}\n\n"+'\n'.join(texts),encoding='utf-8')
        bundles.append({'group_id':g['id'],'group':g['name'],'ad_id':a['id'],'title':a['title'],'image':rel,'original_reference':'https://leggings-ad-library.vercel.app'+a['original'],'recommended_copy_option':best+1,'copies':copies})
        cards.append(f'<article data-search="{esc(a["id"]+" "+a["title"]+" "+g["name"])}"><div><a href="{rel}" target="_blank"><img loading="lazy" src="{rel}" alt="{esc(a["title"])}"></a><p><a href="{rel}" download>Download full PNG</a> · <a href="{folder.relative_to(OUT).as_posix()}/{a["id"]}-copy.md" download>Download all 5 copies</a></p><p class="flag">{esc(image_flags.get(n,"Check seasonal labels and sale / scarcity claims in the artwork."))}</p></div><div><p class="meta">{a["id"]} · {esc(a["brand"])} reference</p><h3>{esc(a["title"])}</h3>{"".join(copy_html)}</div></article>')
    with (folder/'all-copy-variations.csv').open('w',newline='',encoding='utf-8-sig') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(group_rows)
    sections.append(f'<section class="group" id="g{g["id"]}"><h2>{g["test_rank"]:02d} · {esc(g["name"])}</h2><p class="stats">{estimate(g)} estimated US audience · {len(g["ads"])} images / {len(g["ads"])*5} pairings · {esc(g["priority"])}</p><p><b>Interests (OR):</b> {esc(" OR ".join(g["interests"]))}</p><p>{esc(g["why"])}</p>{"".join(cards)}</section>')

assert len(rows)==sum(len(g['ads'])*5 for g in groups)
assert len({b['ad_id'] for b in bundles})==30
with (OUT/'all-150-copy-pairings.csv').open('w',newline='',encoding='utf-8-sig') as f:
    w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(r for r in rows if r['group_id']<=10)
with (OUT/'all-group-copy-pairings.csv').open('w',newline='',encoding='utf-8-sig') as f:
    w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
(OUT/'creative-bundles.json').write_text(json.dumps(bundles,ensure_ascii=False,indent=2),encoding='utf-8')
(OUT/'image-manifest.json').write_text(json.dumps(manifest,indent=2),encoding='utf-8')
table=''.join(f'<tr><td><a href="#g{g["id"]}">{g["test_rank"]:02d} · {esc(g["name"])}</a></td><td>{esc(" OR ".join(g["interests"]))}</td><td>{estimate(g)}</td><td>{", ".join(f"{n:02d}" for n in g["ads"])}</td></tr>' for g in groups)
style='''*{box-sizing:border-box}body{margin:0;background:#f4f1eb;color:#24252a;font:16px/1.55 system-ui,sans-serif}main{max-width:1240px;margin:auto;padding:36px 24px}header{background:#183e39;color:#fff;padding:36px;border-radius:20px}h1{font-size:42px;line-height:1.1;margin:12px 0}h2{font-size:28px}h3{font-size:24px;line-height:1.2}a{color:#146b61}header a{color:#fff}.eyebrow,.meta{font-size:13px;letter-spacing:.02em}.meta{color:#666}.stats{font-weight:650}.intro,.notice{padding:22px;background:white;border-radius:12px;margin:20px 0}.flag{background:#fff4d9;padding:10px 14px;font-size:13px;border-radius:8px}table{border-collapse:collapse;width:100%;font-size:14px}td,th{padding:12px;text-align:left;border-bottom:1px solid #ddd}section.group{padding-top:30px}article{display:grid;grid-template-columns:minmax(220px,38%) 1fr;gap:26px;background:#fff;border:1px solid #ddd;border-radius:14px;padding:24px;margin:24px 0}img{width:100%;height:auto;max-height:680px;object-fit:contain;border-radius:8px}details{border:1px solid #ddd;border-radius:9px;margin:10px 0;padding:12px}summary{font-weight:650;cursor:pointer}pre{font:15px/1.55 system-ui;white-space:pre-wrap;overflow-wrap:anywhere}input{padding:14px;width:100%;font:inherit;border:1px solid #bbb;border-radius:8px}nav{position:sticky;top:0;background:#f4f1eb;padding:12px 0;z-index:2}.hide{display:none}@media(max-width:700px){main{padding:12px}article{grid-template-columns:1fr;padding:16px}h1{font-size:31px}header{padding:24px}.tablewrap{overflow:auto}}'''
report=f'''<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Celeste BOGO — 30 Meta Interest Groups</title><style>{style}</style><main><header><div class="eyebrow">CELESTE L’AMOUR · AUDIENCE RESEARCH · OCTOBER 28, 2026</div><h1>30 BOGO images.<br>23 videos. 30 ranked audiences.</h1><p>All 30 images with five saved copies each, plus 23 supplied videos, matched to ranked United States audiences.</p><a href="all-group-copy-pairings.csv" download>Download all audience assignments</a> · <a href="audience-estimates.json">Meta estimate evidence</a></header><div class="intro"><b>Suggested first tests:</b> test ranks 1, 2 and 3, plus a broad control. This prioritization is based on creative fit, not historical ROAS. Do not launch all 150 combinations at once. For a clean audience comparison, keep the same reviewed creative and copy across audiences; use this group-specific mapping for a later creative-fit test.</div><div class="notice"><b>Verified scope.</b> The live /foreplay/ HTML matched the local export byte-for-byte. Source snapshot: {esc(data['syncedAt'])}. Exactly 30 entries have Ad Set = BOGO. Each includes its main copy plus four saved alternatives; companion copy is reused across images, so 150 pairings does not mean 150 unique texts.<p><b>Estimate method.</b> Meta Marketing API GET /reachestimate, US, women, age_min 18 / age_max 65 (65+ API upper bucket), Facebook and Instagram, one OR interest group, targeting_optimization=none and advantage_audience=0. All 30 returned estimate_ready=true. These are API audience estimates, not guaranteed reach, buyers or independent populations. Audiences overlap; do not add the sizes together. A broad control returned 134.5–158.3M. These unusually large estimates warrant rechecking in the final Sales ad-set configuration. No campaign was created or changed.</p><p>{esc(base_notice)}</p><p><b>Grouping method.</b> The original ten groups retain one primary assignment per image. Groups 11–30 add three matched images each, reusing the existing creatives. There are 90 image placements and 450 copy assignments across 30 audiences, drawn from the same 30 unique images and 150 saved pairings. All five original copy options remain attached, with a secondary group based on each copy’s source package and one suggested first option. Secondary copy fit is editorial classification, not a Meta audience tag. No copy was rewritten.</p></div><div class="tablewrap"><table><thead><tr><th>Interest group</th><th>Exact Meta interests</th><th>US estimate</th><th>Image numbers</th></tr></thead><tbody>{table}</tbody></table></div><nav><input id="search" aria-label="Filter images by ID, title or audience" placeholder="Filter images by ID, title or audience…"></nav>{''.join(sections)}<footer><p>Read-only research. Prepared for review; no Meta activation and no live library publication.</p></footer></main><script>document.getElementById('search').addEventListener('input',e=>{{const q=e.target.value.toLowerCase();document.querySelectorAll('article').forEach(a=>a.classList.toggle('hide',!a.dataset.search.toLowerCase().includes(q)));document.querySelectorAll('.group').forEach(s=>s.classList.toggle('hide',!s.querySelector('article:not(.hide)')))}});</script></html>'''
from video_report import enrich
report=enrich(report,groups)
(OUT/'index.html').write_text(report,encoding='utf-8')
md=['# Celeste BOGO: 30 Meta interest groups','', 'Verified 2026-10-28. US women 18–65+. 30 unique images and 150 saved image/copy pairings, reused in 90 placements / 450 copy assignments across 30 groups.','',base_notice,'','| Group | Exact interests (OR) | Meta US estimate | Images |','|---|---|---|---|']
md += [f"| {g['test_rank']:02d}. {g['name']} | {' OR '.join(g['interests'])} | {estimate(g)} | {', '.join(str(n).zfill(2) for n in g['ads'])} |" for g in groups]
md += ['', 'Start with test ranks 1, 2 and 3 plus a broad control; this is a fit hypothesis, not a proven performance ranking. Use identical reviewed creative across audiences to isolate audience effects. Then test the matched creative packages. Never sum these overlapping audience estimates. Recheck final Sales configuration before spending.', '', 'Open index.html for all images and all five copies. Each group folder contains original PNGs, one Markdown file per image with all five copies, and a CSV. all-group-copy-pairings.csv contains all 450 audience assignments. all-150-copy-pairings.csv preserves the original ten-group mapping. audience-estimates.json contains exact IDs, targeting specs, raw estimates and fetch timestamps.', '', 'The live library HTML matched the local snapshot byte-for-byte. Source snapshot: '+data['syncedAt'], '', 'Video mappings cover 23 exact files from both requested folders. See ranked-audiences.csv for the 1–30 order and video-audience-mapping.csv for every video. Review used eight sampled frames per render and saved source transcripts, not full playback/audio QA. Source MP4 files remain in their original folders and are linked rather than bundled.', '', 'No campaign or live library changes were made.']
(OUT/'README.md').write_text('\n'.join(md)+'\n',encoding='utf-8')
with zipfile.ZipFile(OUT/'bogo-30-interest-groups.zip','w',compression=zipfile.ZIP_DEFLATED) as z:
    for p in [OUT/'index.html',OUT/'README.md',OUT/'all-150-copy-pairings.csv',OUT/'all-group-copy-pairings.csv',OUT/'audience-estimates.json',OUT/'creative-bundles.json',OUT/'image-manifest.json',OUT/'ranked-audiences.csv',OUT/'ranked-audiences.json',OUT/'video-audience-mapping.csv',OUT/'video-audience-mapping.json',OUT/'video-inventory.json',*sorted((OUT/'video-review').glob('video-*.jpg')),*sorted((OUT/'groups').rglob('*'))]:
        if p.is_file():z.write(p,p.relative_to(OUT))
print(json.dumps({'unique_images':len({m['ad_id'] for m in manifest}),'image_placements':len(manifest),'copy_assignments':len(rows),'groups':len(groups),'all_image_hashes_match':True,'zip_mb':round((OUT/'bogo-30-interest-groups.zip').stat().st_size/1e6,1)}))
